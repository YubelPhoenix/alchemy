"""Deep Berth (scene/zealandia.c, map_factory/deepberth.py and deepberth_rooms.py): all its ground can be walked to, every door leads in and
back out to its own ladder, everybody can be spoken to, and nobody stands in the way."""
import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; TBS = ROOT / 'games/tbs'; SRC = (TBS / 'src/scene/zealandia.c').read_text(); PO = (TBS / 'text/en.po').read_text()
SIZE = {'Berth': ('fab_deepberth', 60, 50), 'Room': ('fab_deepberth_rooms', 61, 52), 'Ship': ('fab_deepberth_ship', 14, 43)}


def grid(k):
    n, w, h = SIZE[k]; return [[int(c.split(':')[1], 16) for c in r.split()][:w] for r in (TBS / f'src/map/{n}/map.txt').read_text().split('\n')[1:h + 1]]


def reach(g, start, shut=()):
    seen, q = {start}, deque([start])
    while q:
        x, z = q.popleft()
        for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if n not in seen and n not in shut and 0 <= n[0] < len(g[0]) and 0 <= n[1] < len(g) and g[n[1]][n[0]] < 40:
                seen.add(n)
                if g[n[1]][n[0]] == 0: q.append(n)
    return seen


def table(name): return re.search(r's%s\[\] = \{(.*?)SCENE_TABLE_END' % name, SRC, re.S)[1]
def entrances(k): return {int(n): (int(x) // 16, int(z) // 16) for n, x, z in re.findall(r'IN\((\d+), (\d+), (\d+),', table(k + 'Entrances'))}
def people(k): return [(int(x) // 16, int(z) // 16) for x, z in re.findall(r'\(SPRITE_\w+, (\d+), (\d+),', table(k + 'Actors'))]
def near(p, seen): return any((p[0] + a, p[1] + b) in seen for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)))


def test_no_ground_outside_is_out_of_reach():
    g = grid('Berth'); assert reach(g, (30, 47)) == {(x, z) for z in range(50) for x in range(60) if g[z][x] < 40}


def test_every_door_has_its_ladder_and_nobody_blocks_one():
    g, at, who = grid('Berth'), entrances('Berth'), people('Berth'); seen = reach(g, at[1], who)
    for n in range(2, 10):
        d = [(x, z) for z in range(50) for x in range(60) if g[z][x] == n]; assert len(d) == 1 and d[0] in seen and at[n] in seen
        assert at[n][0] == d[0][0] and 0 < at[n][1] - d[0][1] <= 2
    assert all(g[z][x] == 0 and near((x, z), seen) for x, z in who) and near((54, 39), seen) and g[39][54] == 40


def test_each_room_has_its_own_door_and_everybody_can_be_spoken_to():
    g, who, met = grid('Room'), people('Room'), set()
    for n, p in entrances('Room').items():
        seen = reach(g, p, who); assert g[p[1]][p[0]] == 0 and {g[z][x] for x, z in seen} == {0, n}, n
        met |= {w for w in who if near(w, seen)}
    assert met == set(who) and all(g[z][x] == 0 for x, z in who)


def test_the_ship_has_two_decks_and_a_stair():
    g, who, at = grid('Ship'), people('Ship'), entrances('Ship'); up, down = reach(g, at[9], who), reach(g, at[11], who)
    assert at[10] in up and {g[z][x] for x, z in up} == {0, 9, 10} and {g[z][x] for x, z in down} == {0, 11} and near(who[0], up) and near(who[1], down)


def test_every_line_is_written_and_every_flag_is_known():
    for m in set(re.findall(r'\bMsgBerth\w+', SRC)): assert f'msgctxt "{m}"' in PO, m
    flags = (TBS / 'include/flags.h').read_text()
    for f in set(re.findall(r'\bFLAG_BERTH_\w+', SRC)): assert f'#define {f} ' in flags, f


def test_it_stands_on_nereths_map():
    lw = (TBS / 'src/scene/lower_world.c').read_text(); assert 'SCENE_EXIT(LOWER_DEEP_BERTH + 1, DeepBerth, 1)' in lw and 'DOOR(LOWER_DEEP_BERTH)' in lw and 'LOWER_WORLD_FROM(LOWER_DEEP_BERTH)' in SRC
    assert lw.rindex('PLACE(SPRITE_NERETH_DEEP_BERTH') > lw.rindex('PLACE(SPRITE_NERETH_THRESHOLD')
