"""The Rift-Scar Trench (map_factory/trench.py), read back from the map the game uses: every open square can be walked to by its ladders and bridges, and the two boarded
ladders hold until they are broken."""
from collections import deque
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]; MAP = ROOT / 'games/tbs/src/map/fab_trench'; BOARDS = {(5, 28): 24, (12, 44): 13}


def grid(): return [[int(c.split(':')[1], 16) for c in r.split()] for r in (MAP / 'map.txt').read_text().rstrip('\n').split('\n')[1:]]
def ladders():
    s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text(); return [tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+), (\d+)\}', s.split('sTrenchLadders[] = ')[1].split(';')[0])]


def walked(g):
    seen, todo, links = {(30, 7)}, deque([(30, 7)]), {}
    for n, (x, top, foot) in enumerate(ladders()):
        if g[top][x] == 10 + n and g[foot][x] == 20 + n: links[x, top], links[x, foot] = (x, foot), (x, top)
    while todo:
        x, z = todo.popleft()
        for q in [(x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)] + ([links[x, z]] if (x, z) in links else []):
            if q not in seen and 0 <= q[0] < 44 and 0 <= q[1] < 64 and (g[q[1]][q[0]] == 0 or 10 <= g[q[1]][q[0]] < 30): seen.add(q); todo.append(q)
    return seen


def test_everything_open_can_be_reached_once_the_boards_are_gone():
    g = grid()
    for (x, z), n in BOARDS.items(): assert g[z][x] == 255; g[z][x] = n
    assert not [(x, z) for z in range(64) for x in range(44) if g[z][x] == 0 and (x, z) not in walked(g)]


def test_the_boards_hold():
    seen = walked(grid()); assert (12, 43) in seen and not any(z > 50 for _, z in seen) and not any(x < 10 and 21 < z < 25 for x, z in seen)


def test_a_pushed_thing_meets_the_same_walls():
    g = grid(); assert all(g[z][x] == g[z % 64][x % 64] for z in range(128) for x in range(128))


def test_the_river_moves():
    rows = [r.split() for r in (MAP / 'tileset_anims.tsv').read_text().split('\n') if r.startswith('frame')]; assert len(rows) == 8 and len({r[1] for r in rows}) == 8
