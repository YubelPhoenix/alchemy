"""Quest Factory: generator v2 features, quest-graph lint, path simulation and scenario generation."""
import copy, json, os, subprocess, sys
from pathlib import Path
import pytest
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import quest_gen as q, quest_factory as f
TREE = Path(os.environ.get('ASHFALL_TREE', HERE.parents[2]))
DEMO = json.loads((HERE / 'examples/demo_watch_patrol.json').read_text())
needs_tree = pytest.mark.skipif(not (TREE / 'tools/ashfall_qa/flag_registry.py').exists(), reason='target tree not present')

T = '''static struct Trigger sT[] = {
{ TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 12, IF_FLAG_SET(FLAG_A), MSGNO(MsgAfter) },
    { TRIGGER_TALK, 12, FLAG_B, EVENT(B_Talk) },
    { TRIGGER_TALK, 12, CONDITION_ALWAYS, MSGNO(MsgPlain) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 12, CONDITION_ALWAYS, MSGNO(MsgMind) },
    { TRIGGER_TALK, ACTOR_ELDER, CONDITION_ALWAYS, MSGNO(MsgElder) },
{ TRIGGERS_END },
};'''
def test_rows_in_order_by_kind():
    r = q.self_rows(T, 'sT', 12, 'talk', {'ACTOR_ELDER': 7})
    assert [x['cond'] for x in r] == ['IF_FLAG_SET(FLAG_A)', 'FLAG_B', 'CONDITION_ALWAYS']
    assert [x['name'] for x in q.self_rows(T, 'sT', 12, 'mind_read', {'ACTOR_ELDER': 7})] == ['MsgMind']
def test_symbolic_actor_resolved():
    assert [x['name'] for x in q.self_rows(T, 'sT', 7, 'talk', {'ACTOR_ELDER': 7})] == ['MsgElder']
def test_symbolic_actor_unresolved_rejected():
    with pytest.raises(SystemExit): q.self_rows(T, 'sT', 12, 'talk', {})
def test_facing_row_for_actor_rejected():
    t = T.replace('{ TRIGGERS_END }', '    { TALK_TRIGGER_FACING(1), 12, CONDITION_ALWAYS, MSGNO(MsgX) },\n{ TRIGGERS_END }')
    with pytest.raises(SystemExit): q.self_rows(t, 'sT', 12, 'talk', {'ACTOR_ELDER': 7})
def test_condition_semantics():
    # A plain flag condition holds while the flag is CLEAR; IF_FLAG_SET while set (GameFlag_IsConditionActive).
    assert q.cond_c('CONDITION_ALWAYS') == '1'
    assert q.cond_c('IF_FLAG_SET(FLAG_A)') == 'GameFlag_Get(FLAG_A)'
    assert q.cond_c('FLAG_B') == '!GameFlag_Get(FLAG_B)'
    assert q.cond_c('0x1123') == 'GameFlag_Get(0x123)' and q.cond_c('0x123') == '!GameFlag_Get(0x123)'
def test_chain_is_first_match_and_stops_at_always():
    g = q.Gen({'id': 'x', 'scene_file': 's.c'}, Path('.'), 'o'); g.scene_sources = lambda: ['static void B_Talk(s32 actor) {']
    rows = q.self_rows(T, 'sT', 12, 'talk', {'ACTOR_ELDER': 7}); c = '\n'.join(g.chain(rows))
    assert c.index('GameFlag_Get(FLAG_A)') < c.index('!GameFlag_Get(FLAG_B)') < c.index('MsgPlain')
    assert 'B_Talk(actor);' in c and '} else {' in c and 'else if (1)' not in c
def test_resolver_enum_and_define():
    v = q.resolver(['#define ACTOR_A 9\nenum { ACTOR_B = 3, ACTOR_C, ACTOR_D = ACTOR_A };'])
    assert v == {'ACTOR_A': 9, 'ACTOR_B': 3, 'ACTOR_C': 4, 'ACTOR_D': 9}

def bad(mut):
    c = copy.deepcopy(DEMO); mut(c)
    with pytest.raises(SystemExit): q.validate(c)
def test_demo_validates(): q.validate(copy.deepcopy(DEMO))
def test_battle_must_be_last():
    bad(lambda c: c['npcs'][0]['when'][2]['script'][0]['yes'].append({'say': 'later'}))
def test_battle_needs_enter_hook(): bad(lambda c: c.pop('enter_hook'))
def test_battle_unknown(): bad(lambda c: c['npcs'][0]['when'][2]['script'][0]['yes'].__setitem__(0, {'battle': 'nope'}))
def test_battle_bad_zone(): bad(lambda c: c['battles']['patrol'].update(zone='GOMA'))
def test_multi_give_needs_stackable(): bad(lambda c: c['npcs'][0]['when'][1]['script'][1].pop('stackable'))
def test_unknown_stage(): bad(lambda c: c['npcs'][0]['script'][0]['yes'].__setitem__(0, {'stage': 'nope'}))
def test_flag_collides_with_generated(): bad(lambda c: c['flags'].append('stage_done'))
def test_no_battle_from_mind_read():
    bad(lambda c: c['npcs'][0]['mind_read']['when'][0]['script'].append({'battle': 'patrol'}))

def test_golden_path_simulation():
    p = f.simulate_paths(copy.deepcopy(DEMO)); g = p['golden']
    kinds = [(v['npc'], v['kind']) for v in g['visits']]
    assert kinds == [('gate_relief', 'talk'), ('gate_relief', 'mind_read'), ('gate_relief', 'talk'), ('gate_relief', 'fight'),
                     ('gate_relief', 'talk'), ('gate_watch', 'talk'), ('gate_watch', 'talk')]
    fin = g['final']; assert fin.coins == 170 and fin.items == {'ITEM_SMOKE_BOMB': 1}
    assert {'stage_done', 'patrol_won', 'thanked', 'traded'} <= fin.flags and 'patrol_pending' not in fin.flags
def test_decline_then_retry():
    d = f.simulate_paths(copy.deepcopy(DEMO))['decline']['visits']
    assert d[0]['info']['answers'] == ['no'] and 'stage_accepted' not in d[0]['after'].flags
    assert d[1]['info']['answers'] == ['yes'] and 'stage_accepted' in d[1]['after'].flags
def test_full_bag_keeps_reward_claimable():
    v = f.simulate_paths(copy.deepcopy(DEMO))['full_bag']['visits'][-1]
    assert v['info']['bag_full_hit'] and 'bombs_given' not in v['after'].flags and 'stage_done' not in v['after'].flags

@needs_tree
def test_demo_check_ok():
    rep = f.check(copy.deepcopy(DEMO), TREE, 'claude'); assert rep['ok'], rep['errors']
    assert rep['paths'] == {'golden': 7, 'decline': 2, 'full_bag': 5}
@needs_tree
def test_lint_finds_unused_message_and_dead_guard():
    c = copy.deepcopy(DEMO); c['messages']['spare'] = 'Nobody says this.'
    c['npcs'][1]['when'].append(copy.deepcopy(c['npcs'][1]['when'][0]))
    rep = f.check(c, TREE, 'claude')
    assert not rep['ok'] and any('"spare"' in e for e in rep['errors']) and any('repeats an earlier condition' in e for e in rep['errors'])
@needs_tree
def test_generated_source_shape():
    g = q.build(copy.deepcopy(DEMO), TREE, 'claude'); inc = g.files['games/tbs/src/scene/quest_watch_patrol.inc']
    tables = g.files['games/tbs/src/scene/alderwatch_scene_tables.inc']; scene = g.files['games/tbs/src/scene/alderwatch.c']
    assert 'QuestWatchPatrol_OnEnter();' in scene and scene.index('quest_watch_patrol.inc') < scene.index('QuestWatchPatrol_OnEnter();')
    head = tables.split('static struct Trigger sAlderwatchTriggers[] = {\n')[1].splitlines()[:3]
    assert all('QuestWatchPatrol_' in l for l in head)                     # first match for both actors
    assert 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 12' in head[1]
    assert 'gSaveBlock.sequenceResult == 3' in inc and 'Event_SetAfterBattleDestination((s32)&SceneId_Alderwatch, 1)' in inc
    assert inc.index('if (!QuestWatchPatrol_GiveBatch(ITEM_SMOKE_BOMB, 3))') < inc.index('GameFlag_Set(FLAG_WATCH_PATROL_BOMBS_GIVEN)') < inc.index('QuestWatchPatrol_BatchReceipt(ITEM_SMOKE_BOMB)')
    assert 'GameFlag_Get(FLAG_WEYARD_ALDERWATCH_AJA_REPORT)' in inc         # the original conditional rows are reproduced
    imp = g.files['games/tbs/src/scene/import/alderwatch.s']; assert all(f'.set import.{name}, 1' in imp for name in ('PartyInventory_Add', 'Party_ListMembers', 'Unit_Get', 'Item_GetDirect'))
@needs_tree
def test_scenarios_after_apply(tmp_path):
    w = tmp_path / 'w'; subprocess.run(['git', 'clone', '-q', '--depth', '1', 'file://' + str(TREE), str(w)], check=True)
    for p in HERE.glob('*.py'): (w / 'tools/ashfall_devkit/quest' / p.name).write_bytes(p.read_bytes())
    cp = tmp_path / 'c.json'; cp.write_text(json.dumps(DEMO)); q.run(['q', 'apply', str(cp), str(w), '--owner', 'claude'])
    sc = f.scenarios(copy.deepcopy(DEMO), w)
    gold = sc['quest-watch-patrol-golden.json']; kinds = [next(iter(s)) for s in gold['steps']]
    assert 'fight' in kinds and 'native_save' in kinds and 'reload' in kinds and kinds.count('walk_to') >= 4
    assert gold['start']['mode'] == 'diagnostic' and gold['start']['shortcut_l'] == '0x88d'
    dec = sc['quest-watch-patrol-decline.json']; assert any(s.get('pre') == 'RIGHT' for s in dec['steps'])
    assert sc['quest-watch-patrol-full_bag.json']['start']['fill_inventory'] == 'party'

@needs_tree
def test_owner_ranges_enforced():
    r = q.owner_ranges(TREE); assert r == {'gpt': (0xb13, 0xcff), 'claude': (0xd00, 0xebf)}
    c = q.allocate_values(TREE, 'FLAG_T', 3, 'claude'); g = q.allocate_values(TREE, 'FLAG_T', 3, 'gpt')
    assert all(0xd00 <= v <= 0xebf for v in c) and all(0xb13 <= v <= 0xcff for v in g)
    with pytest.raises(SystemExit): q.allocate_values(TREE, 'FLAG_T', 1, 'someone')
@needs_tree
def test_owner_required(tmp_path):
    cp = tmp_path / 'c.json'; cp.write_text(json.dumps(DEMO)); os.environ.pop('ASHFALL_OWNER', None)
    with pytest.raises(SystemExit): q.run(['q', 'plan', str(cp), str(TREE)])
