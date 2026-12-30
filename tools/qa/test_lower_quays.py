"""The Lower Quays: one town, flooded and dry. Every door leads in and back out in both, and no house moves when the water goes."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
S = ROOT/'games/tbs/src'
C = (S/'scene/drowned_reach.c').read_text()


def grid(name): return [[int(c.split(':')[1], 16) for c in r.split()] for r in (S/f'map/{name}/map.txt').read_text().split('\n')[1:] if ':' in r]


def entrances(table):
    return {int(n): (int(x)//16, int(z)//16) for n, x, z in re.findall(r'IN\((\d), (\d+), (\d+)', C.split(table+'[] = {')[1].split('};')[0])}


def reach(g, start):
    seen, q = {start}, [start]
    while q:
        a, b = q.pop()
        for c in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
            if c not in seen and 0 <= c[1] < len(g) and 0 <= c[0] < len(g[0]) and g[c[1]][c[0]] == 0: seen.add(c); q.append(c)
    return seen


def test_every_street_door_is_reached_from_the_boardwalk():
    for name, table, doors in (('fab_lower_quays', 'sLowerEntrances', 4), ('fab_lower_quays_dry', 'sLowerEntrancesDry', 6)):
        g = grid(name); at = {n: v for n, v in entrances(table).items() if n <= doors}; walk = reach(g, at[1]); assert sorted(at) == list(range(1, doors+1))
        for n, (x, z) in at.items():
            assert (x, z) in walk and (n == 1 or g[z-1][x] == n), (name, n)
        assert 1 in g[0]


def test_every_room_has_its_way_out_and_shows_no_other():
    g = grid('fab_lower_rooms'); rooms = {n: reach(g, p) for n, p in entrances('sLowerRoomEntrances').items()}
    for n, a in rooms.items():
        assert any(g[z+1][x] == n for x, z in a), n
        for m, b in rooms.items():
            if m != n: assert not any(abs(p[0]-q[0]) <= 9 and abs(p[1]-q[1]) <= 6 for p in a for q in b), (n, m)


def test_people_and_companions_stand_on_floor():
    R = (S/'field/story_reach.inc').read_text()
    for table, name in (('sAtTamsins', 'fab_lower_quays'), ('sAtHales', 'fab_lower_rooms'), ('sAtTheBowl', 'fab_quays_rooms')):
        g = grid(name)
        for x, z in re.findall(r'\{(\d+), (\d+)\}', R.split(table+'[3][2] = {')[1].split('};')[0]): assert g[int(z)//16][int(x)//16] == 0, (table, x, z)
    for x, z, name in ((392, 136, 'fab_lower_quays'), (440, 72, 'fab_lower_rooms'), (504, 72, 'fab_lower_rooms')): assert grid(name)[z//16][x//16] == 0
