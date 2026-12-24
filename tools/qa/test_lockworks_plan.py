"""The Sunken Lockworks, its plan (map_factory/lockworks.py): however the locks are set the party can get back to the door, all floor that looks walkable
is walked in some setting, nothing drawn on a floor is walked through, and the prize can't be reached on foot."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ashfall_devkit/map_factory'))
import lockworks as L

for _st in ((1, 1, 1), (0, 0, 0)): L.compose(_st)
SEEN, STUCK = L.solve(); TROD = set().union(*SEEN.values())
STATES = list(np.ndindex(2, 2, 2))


def test_nobody_is_ever_stuck(): assert len(SEEN) > 20 and not STUCK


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
            assert {(a, b) for a in range(x, x + L.LW) for b in range(z, z + 9) if g[b, a] == 0} == deck


def test_the_way_to_the_prize_opens_only_with_the_bridge():
    g = L.layers((1, 1, 1), bridge=True); assert all(g[10, x] == 0 for x in range(26, 37)) and L.layers((0, 1, 1), bridge=True)[10, 30] == 255
