"""Tests for the Narrative Continuity Engine.

1. Condition algebra (cflow AND/OR/NOT/force/implies/paths_without).
2. Catalogue parsing (parse_po).
3. Scene reading on a small synthetic scene: which lines show under which flags, which flags are set where,
   and that a branch's message does not leak into the other branch.
4. A regression on the real repository: a known false positive stays fixed (MsgWeyardFarewellAshQuestion,
   2026-12-09). The baseline check itself already runs as its own CI step (engine.py check).
"""
import sys
import tempfile
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import catalogue  # noqa: E402
import cflow  # noqa: E402
from cflow import AND, FALSE, NOT, OR, TRUE, force, implies, lit, paths_without  # noqa: E402

A, B, C = lit('a'), lit('b'), lit('c')


def test_algebra():
    assert AND(A, NOT(A)) == FALSE
    assert OR(A, NOT(A)) == OR(NOT(A), A)
    assert AND(A, TRUE) == A and OR(A, FALSE) == A
    assert OR(A, AND(A, B)) == A                          # absorption
    assert NOT(AND(A, B)) == OR(lit('a', False), lit('b', False))
    assert NOT(TRUE) == FALSE and NOT(FALSE) == TRUE
    assert implies(force(OR(A, B), 'c', True), 'c')       # a set flag holds on every path afterwards
    assert implies(AND(A, B), 'a') and not implies(OR(A, B), 'a')
    assert implies(lit('x'), 'a', closure={'x': {'a'}})   # through a verified implication
    assert paths_without(OR(A, B), 'a') == [frozenset({('b', True)})]
    assert paths_without(OR(lit('x'), B), 'a', closure={'x': {'a'}}) == [frozenset({('b', True)})]


def test_parse_po():
    text = textwrap.dedent('''\
        msgctxt "MsgOne"
        msgid "12"
        msgstr "Hello\\n"
        "there{page_break}Isaac said \\"hi\\"."

        msgctxt "MsgTwo"
        msgid "13"
        msgstr ""
    ''')
    po = catalogue.parse_po(text)
    assert po['MsgOne'] == (12, 'Hello\nthere{page_break}Isaac said "hi".')
    assert po['MsgTwo'] == (13, '')


SCENE = '''
static void Demo_Talk(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_NAME_LEARNED)) {
    Event_SetMessageId(MsgDemoNamed);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    GameFlag_Set(FLAG_MET_ASH);
  } else {
    Event_SetMessageId(MsgDemoUnnamed);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  }
  Event_SetMessageId(MsgDemoAlways);
  Event_ShowMessageAndWait(ACTOR_GARET, 0);
  Event_End();
}
'''


def _model():
    d = Path(tempfile.mkdtemp())
    (d / 'games/tbs/include').mkdir(parents=True)
    (d / 'games/tbs/src/scene').mkdir(parents=True)
    (d / 'games/tbs/include/flags.h').write_text('#define FLAG_MET_ASH 0x100\n#define FLAG_NAME_LEARNED 0x101\n')
    (d / 'games/tbs/src/scene/demo.c').write_text(SCENE)
    return cflow.SceneModel(d)


def test_scene_reading():
    m = _model()
    f = m.units['demo.c'].functions['Demo_Talk']
    shown = {d.symbol: d for d in f.displays}
    assert set(shown) == {'MsgDemoNamed', 'MsgDemoUnnamed', 'MsgDemoAlways'}
    assert implies(shown['MsgDemoNamed'].dnf, '0x101')
    assert implies(shown['MsgDemoUnnamed'].dnf, '0x101', False)
    assert not implies(shown['MsgDemoAlways'].dnf, '0x101') and shown['MsgDemoAlways'].dnf
    assert 'GARET' in shown['MsgDemoAlways'].speaker and 'PARTY_LEADER' in shown['MsgDemoNamed'].speaker
    sets = {k: dnf for k, dnf, *_ in m.set_sites()}
    assert implies(sets['0x100'], '0x101')                 # MET_ASH is only ever set after the name is learned


def test_known_false_positive_stays_fixed():
    """Real repository: Isaac's Venus farewell recall is gated through the Tolbi and Lalivero Ash Jenna actors,
    which are only placed after FLAG_DARK_FINALE_DONE (canon story_implies, verified 2026-12-09)."""
    import json
    import engine
    canon = json.loads((ROOT / engine.CANON).read_text())
    found = engine.Engine(root=ROOT, canon=canon, vanilla=engine.VANILLA).run(semantic=False)
    ids = [f['id'] for f in found]
    assert ids, 'engine produced no findings at all: it is probably not reading the scenes'
    assert not any('name-before-learned' in i and 'MsgWeyardFarewellAshQuestion' in i for i in ids), ids


if __name__ == '__main__':
    for name, fn in list(globals().items()):
        if name.startswith('test_'):
            fn()
            print(name, 'ok')


def test_external_clear_does_not_make_mutable_state_permanent():
    m = _model()
    assert '0x101' in m.implications()['0x100']
    assert '0x101' not in m.implications(external_cleared={'0x101'})['0x100']
    # The explicit current flag test must remain effective at its actual site.
    assert implies(m.units['demo.c'].functions['Demo_Talk'].displays[0].dnf, '0x101')


def test_heart_kalay_name_and_external_dock_source():
    import json, re
    canon = json.loads((ROOT / 'docs/ashfall-narrative-canon.json').read_text())
    assert {'FLAG_WEYARD_PAIR_KALAY','FLAG_WEYARD_PAIR_SURVEY','FLAG_WEYARD_TUNNEL_SURVEY'} <= set(canon['names']['Heart']['learned'])
    source = (ROOT / 'games/tbs/src/scene/kalay.c').read_text()
    assert source.index('Kalay_PairSay(MsgWeyardPairKalayMystery, ACTOR_PALACE_MYSTERY)') < source.index('GameFlag_Set(FLAG_WEYARD_PAIR_SURVEY)') < source.index('GameFlag_Set(FLAG_WEYARD_PAIR_KALAY)')
    gate = re.search(r'static s32 Kalay_TunnelSurveyAvailable\(void\) \{.*?^}', source, re.M | re.S)[0]
    assert 'GameFlag_Get(FLAG_WEYARD_PAIR_SURVEY)' in gate
    assert source.index('!Kalay_TunnelSurveyAvailable()) return;') < source.index('GameFlag_Set(FLAG_WEYARD_TUNNEL_SURVEY)')
    text = (ROOT / 'games/tbs/text/en.po').read_text()
    assert 'Heart.' in re.search(r'msgctxt "MsgWeyardPairKalayMystery"\nmsgid "11487"\nmsgstr "[^\n]*"', text)[0]
    path = canon['external_flag_clears']['FLAG_ASHFALL_NAVAL_EAST_DOCK']
    import engine
    assert engine.external_clear_evidence(ROOT, (ROOT/path).read_text(), 'FLAG_ASHFALL_NAVAL_EAST_DOCK')

def test_wrapped_external_clear_requires_exact_mapper():
    import engine
    flag = 'FLAG_ASHFALL_NAVAL_EAST_DOCK'
    wrapped = f'GameFlag_ClearFar(AshfallWorlds_NavalFlag({flag}));'
    assert engine.external_clear_evidence(ROOT, f'GameFlag_ClearFar({flag});', flag)
    assert engine.external_clear_evidence(ROOT, wrapped, flag)
    assert not engine.external_clear_evidence(ROOT, '// ' + wrapped, flag)
    assert not engine.external_clear_evidence(ROOT, wrapped.replace('AshfallWorlds_NavalFlag', 'OtherMapper'), flag)
    assert not engine.external_clear_evidence(ROOT, wrapped, 'FLAG_ASHFALL_NAVAL_OWNED')
    with tempfile.TemporaryDirectory() as path:
        root = Path(path)
        assert not engine.external_clear_evidence(root, wrapped, flag)
        mapper = root / 'games/tbs/src/field/ashfall_worlds.c'
        mapper.parent.mkdir(parents=True)
        mapper.write_text('int AshfallWorlds_NavalFlag(int flag) { return 0; }')
        assert not engine.external_clear_evidence(root, wrapped, flag)
        original = (ROOT / 'games/tbs/src/field/ashfall_worlds.c').read_text()
        mapper.write_text(original.replace('return flag;', 'return 0;', 1))
        assert not engine.external_clear_evidence(root, wrapped, flag)
        mapper.write_text(original.replace('case FLAG_ASHFALL_NAVAL_EAST_DOCK: return FLAG_LOWER_WORLD_SHIP_EAST_DOCK;', 'case FLAG_ASHFALL_NAVAL_EAST_DOCK: return 0;'))
        assert not engine.external_clear_evidence(root, wrapped, flag)
