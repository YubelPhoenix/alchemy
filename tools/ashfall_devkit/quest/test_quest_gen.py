import sys, json, pytest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import quest_gen as q
T = '''static struct Trigger sT[] = {
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(A_Talk) },
    { TRIGGER_TALK, 9, 0x5, MSGNO(MsgOne) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgTwo) },
{ TRIGGERS_END },
};'''
def test_rows_single_always(): r = q.self_rows(T, 'sT', 8); assert len(r) == 1 and r[0]['cond'] == 'CONDITION_ALWAYS' and r[0]['name'] == 'A_Talk'
def test_rows_multi_detected(): assert len(q.self_rows(T, 'sT', 9)) == 2
def test_rows_none(): assert q.self_rows(T, 'sT', 3) == []
def test_wrap_limits():
    out = q.wrap('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen')
    for page in out.split('{page_break}'):
        rows = page.split(r'\n'); assert len(rows) <= 3 and all(len(r) <= 27 for r in rows)
def test_wrap_long_word_rejected():
    with pytest.raises(SystemExit): q.wrap('x' * 40)
def test_wrap_author_formatted_untouched(): assert q.wrap(r'a\nb') == r'a\nb'
def test_names(): assert q.pascal('herb_run') == 'HerbRun' and q.upper('herb run') == 'HERB_RUN'
def test_unknown_step_rejected():
    g = q.Gen({'id': 'x'}, Path('.'), 'o'); g.fn = 'Q'; g.flags = {}; g.msgname = {}
    for step in ({'battle': {}}, {'mind_read': 1}, {'bogus': 1}):
        with pytest.raises(SystemExit): g.code([step], 'a')
def test_unknown_flag_rejected():
    g = q.Gen({'id': 'x'}, Path('.'), 'o'); g.fn = 'Q'; g.flags = {}; g.msgname = {}
    with pytest.raises(SystemExit): g.cond({'flag': 'nope'})

# ---- Pass 245 regressions ----
import copy, os, shutil, subprocess
TREE = Path(os.environ.get('ASHFALL_TREE', '/home/claude/native245'))
BASE = json.loads((Path(__file__).parent / 'examples/example_delivery.json').read_text())
def bad(mut):
    c = copy.deepcopy(BASE); mut(c)
    with pytest.raises(SystemExit): q.validate(c)
def test_validate_accepts_example(): q.validate(copy.deepcopy(BASE))
def test_reject_missing_key(): bad(lambda c: c.pop('npcs'))
def test_reject_bad_id(): bad(lambda c: c.update(id='Bad Id'))
def test_reject_nonpositive_coins(): bad(lambda c: c['npcs'][0].update(script=[{'give_coins': 0}]))
def test_reject_negative_coins(): bad(lambda c: c['npcs'][0].update(script=[{'take_coins': -5}]))
def test_reject_bad_item(): bad(lambda c: c['npcs'][0].update(script=[{'give_item': 'sword'}]))
def test_reject_unsupported_op(): bad(lambda c: c['npcs'][0].update(script=[{'battle': 1}]))
def test_reject_two_actions(): bad(lambda c: c['npcs'][0].update(script=[{'set': 'x', 'clear': 'x'}]))
def test_reject_unknown_message(): bad(lambda c: c['npcs'][0].update(script=[{'say': 'nope'}]))
def test_reject_duplicate_actor(): bad(lambda c: c['npcs'].append(copy.deepcopy(c['npcs'][0])))
def test_reject_string_actor(): bad(lambda c: c['npcs'][0].update(actor='ACTOR_X'))
def test_symbolic_actor_row_rejected():
    t = 'static struct Trigger sT[] = {\n    { TRIGGER_TALK, ACTOR_ELDER, CONDITION_ALWAYS, EVENT(A) },\n{ TRIGGERS_END },\n};'
    with pytest.raises(SystemExit): q.self_rows(t, 'sT', 1)
def test_unparsed_talk_row_rejected():
    t = 'static struct Trigger sT[] = {\n    { TRIGGER_TALK, 1, IF_FLAG_SET(3), FOO(A) },\n{ TRIGGERS_END },\n};'
    with pytest.raises(SystemExit): q.self_rows(t, 'sT', 1)
needs_tree = pytest.mark.skipif(not (TREE / 'tools/ashfall_qa/flag_registry.py').exists(), reason='Pass 245 tree not present')
@needs_tree
def test_allocation_skips_reserved_0xa10():
    v = q.allocate_values(TREE, 'FLAG_T', 3); assert 0xa10 not in v and not set(v) & q.reserved_in_flags_h(TREE) and len(set(v)) == 3
@needs_tree
def test_reserved_includes_comment_values():
    r = q.reserved_in_flags_h(TREE); assert 0xa10 in r and 0xa03 in r
def test_missing_registry_fails_closed(tmp_path):
    (tmp_path / 'games/tbs/include').mkdir(parents=True); (tmp_path / 'games/tbs/include/flags.h').write_text('#endif\n')
    with pytest.raises(SystemExit): q.allocate_values(tmp_path, 'FLAG_T', 1)
@needs_tree
def test_give_item_flag_only_after_confirmed_give():
    g = q.Gen({'id': 'x', 'messages': {}}, TREE, 'o'); g.fn = 'Q'; g.msgname = {}; g.flags = {'f': ('FLAG_X_F', 0xaaa)}
    c = '\n'.join(g.code([{'give_item': 'ITEM_HERB', 'once_flag': 'f'}], 'actor', 1))
    assert c.index('PartyInventory_GiveItem') < c.index('GameFlag_Set') and '!= -1' in c and 'HasSpace' in c
@needs_tree
def test_two_npcs_same_table_both_wired(tmp_path):
    w = tmp_path / 'w'; subprocess.run(['git', 'clone', '-q', str(TREE), str(w)], check=True)
    c = copy.deepcopy(BASE); n0 = c['npcs'][0]; tbl = n0['table']
    txt = (w / subprocess.check_output(['git', '-C', str(w), 'grep', '-l', f'struct Trigger {tbl}\\[\\]'], text=True).split()[0]).read_text()
    import re as _re
    free = [a for a in range(60, 90) if not _re.search(r'TRIGGER_TALK,\s*%d\s*,' % a, txt)][0]
    c['npcs'].append({'name': 'extra', 'table': tbl, 'actor': free, 'script': [{'say': n0['script'][0].get('say', list(c['messages'])[0])}] if n0.get('script') and 'say' in n0['script'][0] else [{'say': list(c['messages'])[0]}]})
    cp = tmp_path / 'c.json'; cp.write_text(json.dumps(c))
    q.run(['q', 'apply', str(cp), str(w), '--owner', 'claude'])
    out = subprocess.check_output(['git', '-C', str(w), 'grep', '-h', 'Quest.*Talk', '--', 'games/tbs/src/scene'], text=True)
    assert out.count('TRIGGER_TALK') >= 2

# Pass 271: fit alone is not adequate; a page must read naturally.
def test_wrap_no_orphan_page():
    from dialogue_pagination import issues, plain_body
    text = 'That depends entirely upon whether they become an obstacle to me.'
    out = q.wrap(text)
    assert '{page_break}' not in out
    assert plain_body(out) == text and not issues(out)

def test_wrap_sentence_boundary_before_new_sentence():
    from dialogue_pagination import plain_body, SENTENCE
    text = 'There is nothing there for me. I once sought to bring down the government my clan had served for generations. Years of careful planning were undone by a handful of people.'
    out = q.wrap(text)
    assert plain_body(out) == text
    assert all(SENTENCE.search(page) for page in out.split('{page_break}')[:-1])

def test_wrap_plain_with_end_control():
    out = q.wrap('Remember this encounter, boy. You may come to regret having survived it.{end_wait}')
    assert out.endswith('{end_wait}') and '{page_break}' not in out

def test_explicit_orphan_rejected():
    with pytest.raises(SystemExit): q.wrap(r'That depends entirely\nupon whether they\nbecome an obstacle to{page_break}me.{end_wait}')

def test_explicit_special_controls_preserved():
    value = r'{actor_name:0}, are you ready?{end_now}'
    assert q.wrap(value) == value

# ---- Growth and Frost puzzles (written like Alpine Crossing's own events) ----
def _puzzle_gen(kind):
    cfg = {'id': 'roots_test', 'puzzles': {'vine': dict(kind=kind, table='sT', actor=12, scene='SceneId_Test',
                                                        cells=[5, 3, 1, 2], attrs_from=[30, 30], flag='grown')}}
    g = q.Gen(cfg, Path('.'), 'o'); g.fn = 'Q'; g.msgname = {}; g.flags = {'grown': ('FLAG_ROOTS_TEST_GROWN', 0xd10)}
    return g, cfg['puzzles']['vine']


def test_growth_vine_event_copies_climb_attributes():
    g, p = _puzzle_gen('growth_vine')
    name, lines = g.puzzle_fn('vine', p); text = '\n'.join(lines)
    assert name == 'Q_GrowVine'
    assert 'MapGrid_CopyCellAttributes(30, 30, 1, 2, 5, 3);' in text
    assert 'collisionFlags = (u8)~ACTOR_SOLID' in text and 'GameFlag_Set(FLAG_ROOTS_TEST_GROWN)' in text
    assert 'Event_Start();' in text and 'Event_End();' in text


def test_frost_pillar_event_stops_the_pillar():
    g, p = _puzzle_gen('frost_pillar')
    name, lines = g.puzzle_fn('vine', p); text = '\n'.join(lines)
    assert name == 'Q_FreezeVine' and '&= (u8)~ACTOR_PUSHABLE' in text and 'motionFlags = 0' in text


def test_solved_growth_is_restored_on_entry():
    g, p = _puzzle_gen('growth_vine')
    text = '\n'.join(g.on_enter())
    assert 'Import_ActorSetAnimation(12, ROOTS_TEST_SPROUT_GROWN);' in text and 'Q_GrowVine();' in text


def test_puzzle_kinds_validated():
    with pytest.raises(SystemExit):
        c = copy.deepcopy(BASE); c['flags'] = c.get('flags', []) + ['g']
        c['puzzles'] = {'v': dict(kind='lightning', table='t', actor=1, scene='SceneId_X', flag='g')}
        q.validate(c)
    with pytest.raises(SystemExit):
        c = copy.deepcopy(BASE); c['flags'] = c.get('flags', []) + ['g']
        c['puzzles'] = {'v': dict(kind='growth_vine', table='t', actor=1, scene='SceneId_X', flag='g', cells=[1, 2], attrs_from=[3, 4])}
        q.validate(c)


# ---- Reveal, Force, cross-floor state and chains ----
def _gen(puzzles, flags=('found', 'cleared')):
    cfg = {'id': 'roots_test', 'puzzles': puzzles}
    g = q.Gen(cfg, Path('.'), 'o'); g.fn = 'Q'; g.msgname = {}
    g.flags = {f: (f'FLAG_ROOTS_TEST_{f.upper()}', 0xd10 + i) for i, f in enumerate(flags)}
    return g


def test_reveal_hollow_copies_cells_once_and_restores():
    p = dict(kind='reveal_hollow', table='sT', scene='SceneId_Test', cells=[8, 4, 2, 3], open_from=[40, 40], flag='found')
    g = _gen({'hollow': p})
    name, lines = g.puzzle_fn('hollow', p); text = '\n'.join(lines)
    assert name == 'Q_RevealHollow' and 'MapGrid_CopyCells(40, 40, 2, 3, 8, 4);' in text
    assert 'if (GameFlag_Get(FLAG_ROOTS_TEST_FOUND)) return;' in text
    assert 'MapGrid_CopyCells(40, 40, 2, 3, 8, 4);' in '\n'.join(g.on_enter())


def test_force_topple_lands_actor_and_opens_cells():
    p = dict(kind='force_topple', table='sT', actor=7, scene='SceneId_Test', land=[6, 9], cells=[6, 8, 1, 3],
             attrs_from=[41, 41], flag='found')
    g = _gen({'trunk': p})
    name, lines = g.puzzle_fn('trunk', p); text = '\n'.join(lines)
    assert name == 'Q_ToppleTrunk' and 'Import_ActorSetPosition(7, PIXELS(104), PIXELS(152));' in text
    assert 'MapGrid_CopyCellAttributes(41, 41, 1, 3, 6, 8);' in text
    assert 'Import_ActorSetPosition(7' in '\n'.join(g.on_enter())


def test_flag_cells_shows_a_state_set_elsewhere_on_entry_only():
    p = dict(kind='flag_cells', scene='SceneId_Floor1', cells=[20, 6, 3, 8], open_from=[50, 6], flag='cleared')
    g = _gen({'drained': p})
    enter = '\n'.join(g.on_enter())
    assert 'gSaveBlock.sceneId == (s32)&SceneId_Floor1 && GameFlag_Get(FLAG_ROOTS_TEST_CLEARED)' in enter
    assert 'Q_StateDrained();' in enter


def test_requires_chains_a_puzzle_to_another_flag():
    p = dict(kind='reveal_hollow', table='sT', scene='SceneId_Test', cells=[8, 4, 2, 3], open_from=[40, 40],
             flag='found', requires='cleared')
    g = _gen({'hollow': p})
    text = '\n'.join(g.puzzle_fn('hollow', p)[1])
    assert 'if (!GameFlag_Get(FLAG_ROOTS_TEST_CLEARED)) return;' in text
    assert 'FLAG_ROOTS_TEST_CLEARED' not in '\n'.join(g.on_enter())   # restore does not depend on the chain
