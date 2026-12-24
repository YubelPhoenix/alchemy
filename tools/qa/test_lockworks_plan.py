"""The Sunken Lockworks, its plan (map_factory/lockworks.py): however the locks are set the party can get back to the door, all floor that looks walkable
is walked in some setting, nothing drawn on a floor is walked through, and the prize can't be reached on foot."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ashfall_devkit/map_factory'))
import lockworks as L

for _st in ((1, 1, 1), (0, 0, 0)): L.compose(_st)
SEEN, STUCK = L.solve(); TROD = set().union(*({q for q in r} for r in {k[:2] + k[3:]: r for k, r in SEEN.items()}.values()))
STATES = list(np.ndindex(2, 2, 2))


def test_nobody_is_ever_stuck():
    """with the crate anywhere it can be pushed to"""
    assert len(SEEN) > 20000 and not STUCK


def test_the_crate_opens_the_way_down():
    assert all(k[3] for k, r in SEEN.items() if any((x, 50) in r for x in range(7, 43))) and any(k[3] for k in SEEN)


def test_a_pushed_crate_meets_the_same_walls_as_the_party():
    f = Path(__file__).resolve().parents[2] / 'games/tbs/src/map/fab_lockworks/map.txt'; g = [[c.split(':')[1:] for c in r.split()] for r in f.read_text().rstrip('\n').split('\n')[1:]]
    assert all(g[z][x] == g[z % 64][x % 64] for z in range(128) for x in range(128))


def test_all_floor_is_reached_but_the_prize():
    left = {(int(x), int(z)) for st in STATES for z, x in np.argwhere(L.layers(st) == 0)} - TROD
    assert L.PRIZE in left and all(x > 32 and z < 13 for x, z in left)


def test_what_stands_on_a_floor_is_solid():
    assert len(L.SOLID) > 100
    for st in STATES:
        g = L.layers(st); assert all(g[z, x] != 0 for x, z in L.SOLID)


def test_nobody_stands_on_water():
    for st in STATES:
        g = L.layers(st)
        for (x, z), high, side in zip(L.LOCKS, st, L.SIDE):
            bx, bz = L.berth(x, z, high, side); deck = {(a, b) for a in range(bx, bx + 3) for b in range(bz, bz + 4)}
            assert {(a, b) for a in range(x, x + L.LW) for b in range(z, z + 9) if g[b, a] != 255} == deck and g[bz + 1, bx + 1] == 46


def test_the_way_to_the_prize_opens_only_with_the_bridge():
    g = L.layers((1, 1, 1), bridge=True); assert all(g[11, x] == 0 for x in range(26, 36)) and L.layers((0, 1, 1), bridge=True)[11, 30] == 255 and L.layers((1, 1, 1))[11, 30] == 255


def test_the_scene_agrees_with_the_plan():
    src = (Path(__file__).resolve().parents[2] / 'games/tbs/src/scene/lockworks.inc').read_text()
    rows = ', '.join('{%d, %d, %d, FLAG_LOCK_%d_LOW}' % (x, z, side == 'E', n) for n, ((x, z), side) in enumerate(zip(L.LOCKS, L.SIDE), 1)); assert '{%s}' % rows in src
    assert '#define LOCK_STAGES_X %d\n' % L.SPARE[0] in src and '#define LOCK_WIDTH %d\n' % L.LW in src
