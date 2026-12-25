"""The six houses of the Last Quays (map_factory/quays_rooms.py): every door leads in and back out, and no room shows the edge of the next."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'games/tbs/src'
C = (SRC / 'scene/drowned_reach.c').read_text()


def grid(name): return [[int(c.split(':')[1], 16) for c in r.split()] for r in (SRC / f'map/{name}/map.txt').read_text().split('\n')[1:] if ':' in r]


def inside():
    g = grid('fab_quays_rooms'); rooms = {}
    for n, x, z in re.findall(r'IN\((\d), (\d+), (\d+)', C[C.index('sHouseEntrances'):C.index('sHouseExits')]):
        start = (int(x) // 16, int(z) // 16); assert g[start[1]][start[0]] == 0, n; seen, q = {start}, [start]
        while q:
            a, b = q.pop()
            for c in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if c not in seen and 0 <= c[0] < 64 and g[c[1]][c[0]] == 0: seen.add(c); q.append(c)
        assert any(g[b + 1][a] == int(n) for a, b in seen), (n, 'has no way out'); rooms[int(n)] = seen
    return rooms


def test_every_door_leads_in_and_back_out():
    rooms = inside(); assert sorted(rooms) == [2, 3, 4, 5, 6, 7]
    town = grid('fab_last_quays')
    for n, x, z in re.findall(r'IN\((\d), (\d+), (\d+)', C[C.index('sQuayEntrances'):C.index('sHouseEntrances')])[1:]:
        if n == '8': continue                                       # the pier's end, down to the Lower Quays
        assert town[int(z) // 16][int(x) // 16] == 0 and town[int(z) // 16 - 1][int(x) // 16] == int(n)


def test_no_room_shows_the_next():
    rooms = inside()
    for n, a in rooms.items():
        for m, b in rooms.items():
            if m != n: assert not any(abs(p[0] - q[0]) <= 9 and abs(p[1] - q[1]) <= 6 for p in a for q in b), (n, m)
