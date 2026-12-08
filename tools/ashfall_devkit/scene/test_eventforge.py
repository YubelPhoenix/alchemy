import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eventforge as ef  # noqa: E402

HERE = Path(__file__).resolve().parent
DEMO = json.loads((HERE / 'examples' / 'eventforge_gallery_demo.json').read_text())


def test_vocabulary_comes_from_the_game():
    v = ef.vocabulary()
    assert 'NORTH' in v['facing'] and 'QUESTION' in v['emote'] and 'NOD' in v['anim']


def test_demo_is_sound_and_wrapped():
    assert ef.check(DEMO, walkable=lambda x, z: True) == []
    c = ef.to_c(DEMO)
    assert c.index('Event_Start();') < c.index('Event_End();')
    assert c.count('Event_Start();') == 1 and c.count('Event_End();') == 1


def test_rejects_undeclared_actor_unknown_names_and_missing_message():
    bad = dict(DEMO, beats=[{'face': 'ACTOR_STRANGER', 'dir': 'NORTH'}, {'emote': 'ACTOR_PARTY_LEADER', 'kind': 'GRIN'},
                            {'say': 'ACTOR_PARTY_LEADER', 'msg': 'MsgDoesNotExist'}, {'dance': 1}])
    problems = ef.check(bad, walkable=lambda x, z: True)
    assert any('ACTOR_STRANGER' in p for p in problems)
    assert any('GRIN' in p for p in problems)
    assert any('MsgDoesNotExist' in p for p in problems)
    assert any('unknown beat' in p for p in problems)


def test_walk_onto_a_wall_is_refused():
    ev = dict(DEMO, beats=[{'walk': 'ACTOR_PARTY_LEADER', 'to': [8, 8]}])
    assert any('blocked' in p for p in ef.check(ev, walkable=lambda x, z: x > 100))


def test_flag_guard_and_timing():
    ev = dict(DEMO, flag='FLAG_AQUEDUCT_INSPECTED',
              beats=[{'walk': 'ACTOR_PARTY_LEADER', 'to': [0, 0]}, {'walk': 'ACTOR_PARTY_LEADER', 'to': [120, 0], 'speed': 2}])
    assert ef.check(ev, walkable=lambda x, z: True) == []
    c = ef.to_c(ev)
    assert c.index('GameFlag_Get(FLAG_AQUEDUCT_INSPECTED)') < c.index('Event_Start();')
    _, frames = ef.beat_sheet(ev)
    assert frames == 60
