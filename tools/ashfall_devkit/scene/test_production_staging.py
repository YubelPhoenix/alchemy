"""Production cutscene admission must not silently skip a route or an actor."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eventforge as ef

A, B = 'ACTOR_PARTY_LEADER', 'ACTOR_GARET'


def plan(beats, **kwargs):
    return dict(scene='SceneId_Imil', map='Field_Map051', actors=[A, B],
                movement='routed', staging={'positions': {A: [8, 8], B: [24, 8]},
                                            'clearance_px': 8}, beats=beats) | kwargs


def test_production_refuses_endpoint_only_and_missing_stationary_actor():
    ev = plan([{'walk': A, 'to': [40, 8]}])
    assert not ef.production_staging_problems(ev)
    assert 'production movement requires full-path staging' in ef.production_staging_problems(dict(ev, staging=None))
    assert any(B in s for s in ef.production_staging_problems(dict(ev, staging={'positions': {A: [8, 8]}, 'clearance_px': 8})))
    assert any('stationary' in s for s in ef.review_staging(ev, lambda x, z: True)['problems'])
    assert any('blocked terrain' in s for s in ef.review_staging(ev, lambda x, z: x != 32)['problems'])


def test_conditional_walks_in_both_flag_branches_and_later_beats():
    ev = plan([{'when': 'FLAG_EXAMPLE', 'then': [{'walk': A, 'to': [8, 40]}],
                'else': [{'walk': A, 'to': [40, 8]}]}, {'walk': A, 'to': [40, 40]}])
    r = ef.review_staging(ev, lambda x, z: x != 32)
    assert r['paths'] == 1  # both branches end at the same point
    assert any('0.else.0' in s and 'stationary' in s for s in r['problems'])
    assert any('0.else.0' in s and 'blocked terrain' in s for s in r['problems'])
    assert any('1:' in s and 'blocked terrain' in s for s in r['problems'])


def test_production_refuses_unmodeled_call_and_nonrouted_movement():
    ev = plan([{'walk': A, 'to': [8, 40]}, {'call': 'UnknownEvent'}], movement='engine')
    errors = ef.production_staging_problems(ev)
    assert any('routed' in s for s in errors)
    assert any('opaque calls' in s for s in errors)


def test_parallel_group_inside_when_is_counted():
    group = [{'walk': A, 'to': [8, 40]}, {'walk': B, 'to': [24, 40]}]
    ev = plan([{'when': 'FLAG_EXAMPLE', 'then': [{'together': group}], 'else': []}])
    assert list(ef.walk_groups(ev)) == [group]


if __name__ == '__main__':
    test_production_refuses_endpoint_only_and_missing_stationary_actor()
    test_conditional_walks_in_both_flag_branches_and_later_beats()
    test_production_refuses_unmodeled_call_and_nonrouted_movement()
    test_parallel_group_inside_when_is_counted()
    print('4 Eventforge production staging regressions passed')
