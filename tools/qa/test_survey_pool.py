"""The Survey Cavern's first two caves (survey_pool.inc, map_factory/survey.py), as the installed map and the scene's own tables have them."""
import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; TBS = ROOT / 'games/tbs'; SRC = (TBS / 'src/scene/survey_cavern.c').read_text(); POOL = (TBS / 'src/scene/survey_pool.inc').read_text(); PORTS = (TBS / 'src/scene/survey_port_tables.inc').read_text()
G = [[int(c.split(':')[1], 16) for c in r.split()] for r in (TBS / 'src/map/fab_survey/map.txt').read_text().split('\n')[1:] if r]
W, H = 62, 38


def actors(table):
    body = re.search(r'%s\[\] = \{(.*?)SCENE_TABLE_END' % table, SRC, re.S)[1]
    return [(n, int(x) // 16, int(z) // 16) for n, x, z in re.findall(r'\{ (SPRITE_\w+).*?PIXELS\((\d+)\), 0, PIXELS\((\d+)\)', body, re.S)]


def grid(right=None, table=None):
    g = [r[:W] for r in G[:H]]
    if right is not None:
        for z in range(9, 28): g[z][2:30] = G[H + z][W + 2 + right:W + 30 + right]
    for _, x, z in actors(table) if table else (): g[z][x] = 255
    return g


def reach(g, start):
    seen, q = {start}, deque([start])
    while q:
        x, z = q.popleft()
        for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if n not in seen and 0 <= n[0] < W and 0 <= n[1] < H and g[n[1]][n[0]] < 40: seen.add(n); q.append(n)
    return seen


def near(a, seen): return any((a[1] + dx, a[2] + dz) in seen for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)))


HIGH, LOW = grid(30, 'sSurveyFloodedActors'), grid(0, 'sSurveyFloodedActors'); THINGS = actors('sSurveyFloodedActors'); WINCHES = [a for a in THINGS if a[0] == 'SPRITE_MINE_WINCH']
SOUTH, NORTH = (16, 35), (22, 10)


def test_the_map_as_it_loads_is_the_pool_full(): assert grid() == grid(30)


def test_the_way_on_takes_the_water_down_and_up_again():
    bank, down = reach(HIGH, SOUTH), reach(LOW, SOUTH); south, shelf = WINCHES
    assert near(south, bank) and not near(shelf, bank) and NORTH not in bank      # full: only the bank's own winch
    assert near(shelf, down) and near(south, down) and NORTH not in down          # empty: across the bottom to the shelf
    assert (4, 17) in down and NORTH in reach(HIGH, (4, 17))                      # full again: over the pads
    assert all(near(a, down) for a in THINGS)                                    # the crew's supplies as well


def test_nobody_can_be_shut_in():
    back = reach(HIGH, NORTH); assert near(WINCHES[1], back)                       # from the north to the shelf's winch, and out over the bottom
    ends = [reach(HIGH, SOUTH), back, reach(LOW, SOUTH)]                            # wherever the water can leave you, one of the winches is in reach
    assert all(any(near(w, e) for w in WINCHES) for e in ends) and not ends[2] & {NORTH}
    for w in WINCHES:                                                              # and turning it leaves you where the other water also carries on
        for x, z in ((w[1], w[2] + 1),): assert HIGH[z][x] == LOW[z][x] == 0
    assert 'gSaveBlock.entrance == 2) GameFlag_Clear(FLAG_SURVEY_POOL_LOW)' in POOL


def test_the_high_ledge_answers_when_the_water_is_down():
    assert [LOW[12][x] for x in range(2, 24)].count(51) > 15 and 51 not in {e for r in HIGH for e in r}


def test_the_camp_is_open_from_end_to_end():
    g = grid(None, 'sSurveyEntranceActors'); seen = reach(g, (47, 35)); assert (52, 10) in seen and all(near(a, seen) for a in actors('sSurveyEntranceActors'))
    assert {(x, z) for z in range(H) for x in range(38, W) if g[z][x] < 40} == seen


def test_entrances_stand_on_open_ground():
    for name, n in (('Entrance', 2), ('Flooded', 2)):
        at = re.findall(r'\{ \d, CONDITION_ALWAYS, (\d+), 0, (\d+)', re.search(r'sSurveyCavern%sEntrances\[\] = \{(.*?)SCENE_TABLE_END' % name, PORTS, re.S)[1]); assert len(at) == n
        for x, z in at: assert HIGH[int(z) // 16][int(x) // 16] == 0
