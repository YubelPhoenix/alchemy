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
    assert L.PRIZE not in TROD and (36, 11) in left and all(x > 31 and z < 13 or x > 33 and 28 < z < 33 for x, z in left)    # Dresk's store, and the cage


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


def test_dresks_bars_shut_both_places_and_his_wheel_opens_both():
    from scipy.ndimage import label
    for st in STATES:
        shut, opened = (label(L.layers(st, o) == 0)[0] for o in (False, True))
        assert shut[11, 36] != shut[8, 28] and opened[11, 36] == opened[8, 28] and shut[31, 38] != shut[35, 38] and opened[31, 38] == opened[35, 38]
    assert L.layers((1, 1, 1))[L.DRILL_WHEEL[1] + 1, L.DRILL_WHEEL[0] + 1] == 50


def test_the_scene_agrees_with_the_plan():
    src = (Path(__file__).resolve().parents[2] / 'games/tbs/src/scene/lockworks.inc').read_text()
    rows = ', '.join('{%d, %d, %d, FLAG_LOCK_%d_LOW}' % (x, z, side == 'E', n) for n, ((x, z), side) in enumerate(zip(L.LOCKS, L.SIDE), 1)); assert '{%s}' % rows in src
    assert '#define LOCK_STAGES_X %d\n' % L.SPARE[0] in src and '#define LOCK_WIDTH %d\n' % L.LW in src


def test_everybody_stands_on_the_floor_and_nobody_blocks_the_way():
    import re
    root = Path(__file__).resolve().parents[2] / 'games/tbs'; src = (root / 'src/scene/lockworks.inc').read_text(); po = (root / 'text/en.po').read_text(); g = L.layers((1, 1, 1))
    who = [(int(x), int(z)) for x, z in re.findall(r'LOCK_SHIFT\(SPRITE_\w+, (\d+), (\d+),', src)]; assert len(who) == 10 and len(set(who)) == 10 and all(g[z, x] == 0 for x, z in who)
    assert sum(z < 33 and x > 33 for x, z in who) == 9                 # "nine people still in there"
    assert g[33, 38] == 47 and all(g[33, x] != 0 for x in range(33, 47))
    for n, x, z in re.findall(r'LOCK_GUARD\((SPRITE_\w+), (\d+), (\d+)\)', src): assert g[int(z), int(x)] == 0, n
    for k, (x, z) in (('STORE', L.STORE_BARS[0]), ('GATE', L.CAGE_BARS[0]), ('SHAFT', L.SHAFT[:2])): assert f'#define LOCK_{k}_X {x}\n' in src and f'#define LOCK_{k}_Z {z}\n' in src
    names = re.findall(r'LOCK_SHIFT\((SPRITE_\w+),', src); berth = (root / 'src/scene/zealandia.c').read_text(); assert len(set(names)) == 10 and not any(n in re.sub(r'BACK_HOME\([^)]*\)', '', berth) for n in names)     # at the harbour only once they are out
    for m in set(re.findall(r'\bMsgLock\w+', src)): assert f'msgctxt "{m}"' in po, m
    lw = (root / 'src/scene/lower_world.c').read_text(); assert 'SCENE_EXIT(LOWER_LOCKWORKS + 1, Lockworks, 1)' in lw and 'DOOR(LOWER_LOCKWORKS)' in lw
