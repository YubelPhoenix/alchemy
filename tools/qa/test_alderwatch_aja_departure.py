"""Static regression of the shorter visible exit; native timing is a separate gate."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa/collision'))
import core
import sim

SRC = (ROOT / 'games/tbs/src/scene/alderwatch_events.inc').read_text()


def test_departure_is_short_and_southbound():
    points = SRC.split('sAlderwatchDeparture[] = {', 1)[1].split('};', 1)[0]
    path = [(int(x), int(z)) for x,z in re.findall(r'\{\s*(\d+),\s*(\d+)\s*\}', points)]
    assert path == [(20, 16), (20, 26)]
    assert path[-1][1]*16+8 - 280 == 144
    m = core.Map(ROOT, 'alderwatch/exterior')
    assert sim.edge(m, 21, 16, 'W')
    for z in range(16, 26):
        assert sim.edge(m, 20, z, 'S'), z
    actors = sim.parse_actors(ROOT, 'games/tbs/src/scene/alderwatch_actor_tables.inc', 'sAlderwatchActors')
    corridor = {(328, 264 + 16*i) for i in range(11)}
    for actor in actors:
        assert tuple(actor['pixel']) not in corridor
        assert not corridor.intersection(map(tuple,actor['waypoints']))


def test_aftermath_messages_and_cleanup_preserved():
    body = SRC.split('static void Alderwatch_TestAjaAftermath(void)', 1)[1].split('static void Alderwatch_ResolveAjaReturn', 1)[0]
    assert re.findall(r'Event_SetMessageId\((\d+)\)', body) == [str(i) for i in range(11348,11359)]
    assert 'GameFlag_Set(FLAG_ALDERWATCH_AJA_INTRO_DONE);' in body
    assert 'Actor_SetSpeed(ACTOR_ALDERWATCH_AJA,PIXELS(2),PIXELS(1)/2);' in body
    assert body.index('Actor_ReleaseById(ACTOR_ALDERWATCH_AJA);') < body.index('Alderwatch_TestResumeNPCs(paused);') < body.index('Event_End();')
    assert 'i<27' not in body
