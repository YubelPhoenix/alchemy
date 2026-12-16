import copy
import json
from pathlib import Path
import pytest
from progression_review import review

HERE = Path(__file__).resolve().parent
FIX = HERE.parents[2] / 'docs/round279-evidence'


def patrol():
    return json.loads((FIX / 'Patrol-Contract.json').read_text())


def reasons(rep):
    return [e['reason'] if isinstance(e, dict) else e for e in rep['errors']]


def test_patrol_all_choices_and_bag_retry():
    r = review(patrol())
    assert r['status'] == 'static_pass'
    assert [c['states'] for c in r['cases']] == [6, 9, 5]


def test_second_refusal_softlock_witness():
    r = review(json.loads((FIX / 'Rejected-Patrol.json').read_text()))
    assert r['status'] == 'failed'
    assert any('no route' in e for e in reasons(r))
    assert r['errors'][0]['witness'][-1]['answers'] == ['no']


def test_missing_prerequisite():
    c = patrol(); c['npcs'][0]['script'][0]['yes'].append({'set': 'bombs_given'})
    assert 'invariant 1 violated' in reasons(review(c))


def test_full_bag_consumes_cost():
    c = patrol(); c['npcs'][0]['when'][1]['script'].append({'take_coins': 1})
    assert 'cost consumed despite full-bag reward failure' in reasons(review(c))


def test_repeated_award_detected_even_when_spent():
    c = patrol(); c['npcs'][0]['when'][0]['script'] += [{'give_coins': 1}, {'take_coins': 1}]
    assert 'award limit exceeded: coins' in reasons(review(c))


def test_bad_cost():
    c = patrol(); c['npcs'][0]['script'][0]['no'] += [{'take_item':'ITEM_HERB'}]
    assert 'unguarded cost: ITEM_HERB' in reasons(review(c))


def test_clue_must_precede_flag():
    c = patrol(); c['progression_review']['clues'] = {'stage_accepted':['offer']}
    assert 'missing prior clue for stage_accepted' in reasons(review(c))


def test_clue_reachable_before_action():
    c = patrol(); c['progression_review']['clues'] = {'bombs_given':['ready']}
    assert review(c)['status'] == 'static_pass'


def test_alternative_goal_never_reached():
    c = patrol(); c['progression_review']['goals']['unreachable'] = {'flag':'patrol_pending'}
    assert 'goal never reached: unreachable' in reasons(review(c))


def test_budget_exhaustion_not_a_pass():
    c = patrol(); c['progression_review']['max_states'] = 1
    r = review(c); assert r['status'] == 'unverified' and r['limits']


def test_puzzle_not_silently_ignored():
    c = patrol(); c['puzzles'] = {'physical': {}}
    assert review(c)['status'] == 'failed'


def test_malformed_contract():
    c = patrol(); c['progression_review']['goals'] = {'typo': {'flag':'unlisted'}}
    assert review(c)['status'] == 'failed'


def test_branch_alternatives_and_nested_choices():
    c = patrol(); c['flags'] += ['left','right']; c['npcs'] = [{'name':'choice','script':[{'if':{'not_flag':'left'},'then':[{'if':{'not_flag':'right'},'then':[{'ask':'offer','yes':[{'ask':'ready','yes':[{'set':'left'}],'no':[{'set':'right'}]}],'no':[]}]}]}]}]
    c['progression_review'] = {'cases':[{'name':'fresh'}],'goals':{'left':{'flag':'left'},'right':{'flag':'right'}},'invariants':[{'if':{'flag':'left'},'requires':{'not_flag':'right'}}]}
    r=review(c); assert r['status']=='static_pass' and r['cases'][0]['goals_reached']==['left','right']


def recovery():
    return json.loads((FIX.parent / 'round314-evidence/Recovery-Quest.json').read_text())


def test_required_recovery_paths_include_real_ordered_edges():
    r = review(recovery())
    assert r['status'] == 'static_pass'
    for case in r['cases']:
        route, = case['required_routes']
        assert route['reached']
        matched = [a for a in route['witness'] if a['matched_step'] is not None]
        expected = next(x['steps'] for x in recovery()['progression_review']['required_routes'] if x['case'] == case['name'])
        assert [a['matched_step'] for a in matched] == list(range(1, len(expected)+1))
        assert all(e in a['events'] for e,a in zip(expected,matched))


def test_unreachable_order_fails_even_when_goal_is_reachable():
    r = review(json.loads((FIX.parent / 'round314-evidence/Impossible-Recovery-Quest.json').read_text()))
    assert r['status'] == 'failed'
    assert 'required route never completed: full-bag-retry-reward' in reasons(r)
    assert r['cases'][1]['goals_reached'] == ['complete']


def test_route_requires_separate_edges_and_cannot_reuse_award():
    c = recovery(); route = c['progression_review']['required_routes'][0]
    route['steps'].append(copy.deepcopy(route['steps'][-1]))
    assert 'required route never completed: defeat-retry-reward' in reasons(review(c))


def test_required_route_defeat_self_loop_is_not_lost():
    c = recovery(); route = c['progression_review']['required_routes'][0]
    route['steps'].insert(0, copy.deepcopy(route['steps'][0]))
    r = review(c); assert r['status'] == 'static_pass'
    assert [a['action']['outcome'] for a in r['cases'][0]['required_routes'][0]['witness'] if isinstance(a['action'],dict) and 'outcome' in a['action']] == ['defeat','defeat','victory']


@pytest.mark.parametrize('bad', [{'event':'victory','battle':'typo'}, {'event':'award','reward':'coins','count':True}, {'event':'bag_full','extra':1}, {'event':'teleport'}])
def test_bad_route_step_rejected(bad):
    c = recovery(); c['progression_review']['required_routes'][0]['steps'] = [bad]
    assert review(c)['status'] == 'failed'


def test_required_route_budget_not_a_pass():
    c = recovery(); c['progression_review']['max_states'] = 1
    r = review(c); assert r['status'] == 'unverified'
    assert all(x['required_routes'][0]['reached'] is None for x in r['cases'])


def test_blocked_award_must_be_the_named_item_and_count():
    c = recovery()
    c['progression_review']['required_routes'][1]['steps'][1]['reward'] = 'ITEM_HERB'
    r = review(c)
    assert 'required route never completed: full-bag-retry-reward' in reasons(r)
