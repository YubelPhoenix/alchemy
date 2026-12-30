#!/usr/bin/env python3
"""The Cascade Grotto, the plan: ledges, the falls that come down across them, and what Whirlwind does about it.

A fall stands in the way of whoever walks its ledge, or hides a way in the wall behind it. Blown aside it stays away a while (`stays`, in frames) and comes back.
The great one in the far cave is too heavy to move at its foot: it is made of the two above it, and is gone only while both of them are. `check` walks the place
with a clock in hand and tries every way through."""
import heapq
import numpy as np

W, H = 64, 64
VOID, WALL, FLOOR, PIT, WATER = 0, 1, 2, 3, 4
# name: left square (three wide), top row, first row over floor, rows of floor under it, foot row (last), mouth in the wall behind it, frames it stays away
FALLS = {'first': (16, 45, 48, 1, 48, True, 300), 'ledge': (13, 19, 22, 3, 30, True, 300), 'west': (40, 9, 12, 4, 18, False, 660), 'east': (50, 9, 12, 4, 18, True, 660),
         'heavy': (45, 23, 27, 1, 27, True, 0)}
SCENERY = [(23, 37, 45), (41, 37, 45)]              # falls nobody touches: left square, top, foot
MOUTHS = {'first': (17, 47), 'ledge': (14, 21), 'east': (51, 11), 'heavy': (46, 26), 'theirs': (33, 39)}
COMES_OUT = {'first': (5, 29), 'ledge': (53, 36), 'east': (11, 12)}       # the foot of a passage, and the squares under it lead back
WAY_IN = (31, 62)
CHESTS = [(23, 22), (59, 31)]
HOAR = (11, 7)
STONES = [(22, 58), (39, 59), (16, 53), (8, 23), (20, 25), (36, 29), (60, 28), (56, 32), (43, 31), (34, 13), (58, 12), (6, 7), (26, 41)]
CRYSTALS = [(19, 55), (40, 56), (28, 60), (15, 51), (4, 25), (26, 23), (47, 12), (33, 20), (60, 20), (34, 28), (49, 32), (57, 25), (9, 6), (15, 8), (45, 41), (29, 41)]


def disc(m, x, z, r, rz=None, v=1):
    Z, X = np.mgrid[:H, :W]; m[((X - x) / r) ** 2 + ((Z - z) / (rz or r)) ** 2 <= 1] = v


def path(m, pts, r=1.6):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = int(3 * max(abs(x1 - x0), abs(z1 - z0))) + 1
        for t in np.linspace(0, 1, n): disc(m, x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, r)


def plan():
    m = np.zeros((H, W), bool); box = lambda x0, z0, x1, z1, v=1: m.__setitem__((slice(z0, z1), slice(x0, x1)), v)
    # 1: the way in, the shore, the west bank, and their ledge over the water
    box(30, 60, 33, 64); disc(m, 31.5, 60, 3.6, 2.6); disc(m, 28, 57, 8.5, 3.4); disc(m, 37, 57, 7.6, 2.9); disc(m, 41, 55.5, 3.6, 2.4); box(26, 54, 44, 56)
    path(m, ((24, 57), (18.5, 55), (17, 50)), 2.2); disc(m, 17, 52, 3.3, 2.4); box(15, 48, 20, 51); disc(m, 16, 49, 2.6, 1.6); box(22, 40, 46, 43)
    # 2: the ledge over the drop
    box(4, 23, 26, 25); box(12, 22, 17, 25); box(4, 23, 7, 31); disc(m, 8, 23, 3.4, 2.3); disc(m, 23, 23, 4.2, 2.6); disc(m, 10, 25, 2.2, 1.6); disc(m, 19, 25, 2.4, 1.6); disc(m, 5, 27, 2.4, 2.2)
    # 3: the far cave: the floor, the ways up at both sides, the ledge above
    box(37, 27, 55, 31); disc(m, 38, 29.5, 5.6, 3.6); disc(m, 56, 29, 5.6, 4.2); disc(m, 47, 30, 6, 2.8); disc(m, 52, 27.5, 2.5, 1.8); disc(m, 41, 27.5, 2.5, 1.8); box(52, 30, 55, 38)
    path(m, ((34.5, 14), (33.5, 20), (35, 25), (36, 29)), 1.8); path(m, ((58, 14), (59.5, 19), (58, 24), (57, 28)), 1.8)
    box(34, 12, 59, 16); disc(m, 35, 13, 3, 2.8); disc(m, 46, 12.6, 3, 2.2); disc(m, 57.5, 13, 3, 2.8)
    # 4: the small cave
    disc(m, 11, 7, 6.6, 2.6); disc(m, 8, 8.4, 4, 2); disc(m, 14, 9, 3, 1.8); box(10, 9, 13, 14)
    m[43:46, 21:] = 0; m[45:52, 22:] = 0; m[51, 24:46] = 0
    from scipy.ndimage import binary_opening
    n = binary_opening(np.pad(m, ((0, 3), (0, 0)), mode='edge'), np.ones((3, 3)))[:H]
    for _ in range(2):                                                    # the rock runs aslant where a floor narrows toward us
        for z in range(2, H - 3):
            for x in range(2, W - 2):
                for d in (-1, 1):
                    if not n[z, x] and n[z - 1, x] and n[z, x - d] and n[z + 1, x - d] and n[z - 1, x + d] and not n[z + 1:z + 3, x].any() and not n[z, x + d]: n[z, x] = 1
    return n


def kinds():
    from scipy.ndimage import binary_dilation
    m = plan(); t = np.where(m, FLOOR, VOID); water = np.zeros((H, W), bool); pit = np.zeros((H, W), bool)
    water[45:54, 23:45] = 1; water[47:53, 20:47] = 1; water[49:55, 22:30] = 1; disc(water, 43, 52, 4, 2.4); water[18:24, 39:54] = 1; water[18, 39] = water[18, 53] = water[23, 39] = water[23, 53] = 0
    pit[25:32, 8:28] = 1
    t[water & ~m] = WATER; t[pit & ~m] = PIT
    t[binary_dilation(m, np.ones((3, 3))) & (t == PIT)] = WALL            # the lip of the drop
    solid = m | (t == WATER)
    for z, x in np.ndindex(H, W):
        if t[z, x] == VOID and solid[z + 1:z + 4, x].any(): t[z, x] = WALL
    t[binary_dilation(solid, np.ones((3, 3))) & (t == VOID)] = WALL       # one square of rock round every floor
    return m, t


def run(start, goal, wait=None, turned=0.2, square=1 / 5.5, cast=0.0):
    """The least time, in seconds, between blowing the first fall and standing at the goal with both of the upper two still away; None if it cannot be done."""
    m, t = kinds(); stays = {k: v[6] / 60 for k, v in FALLS.items()}
    block = {(x, z): k for k, (x0, _, z0, n, foot, _, _) in FALLS.items() for x in range(x0, x0 + 3) for z in range(z0, z0 + n)}
    best = None; first = (0.0, start, -1.0, -1.0); todo = [first]; seen = {}
    while todo:
        c, q, a, b = heapq.heappop(todo); key = (q, round(max(0, a - c), 1), round(max(0, b - c), 1))
        if key in seen: continue
        seen[key] = 1
        if q == goal and a > c and b > c: return min(a, b) - c
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (q[0] + d[0], q[1] + d[1])
            if not (0 <= n[0] < W and 0 <= n[1] < H) or not m[n[1], n[0]]: continue
            k = block.get(n); open_ = k is None or (k == 'west' and a > c) or (k == 'east' and b > c)
            if open_: heapq.heappush(todo, (c + square, n, a, b))
            elif k == 'west': heapq.heappush(todo, (c + turned, q, c + turned + stays['west'], b))
            elif k == 'east': heapq.heappush(todo, (c + turned, q, a, c + turned + stays['east']))
        if c > 60: return None
    return None


if __name__ == '__main__':
    m, t = kinds(); f = {(x, z) for k, (x0, top, z0, n, foot, _, _) in FALLS.items() for x in range(x0, x0 + 3) for z in range(top, foot + 1)} | {(x, z) for x0, a, b in SCENERY for x in range(x0, x0 + 3) for z in range(a, b + 1)}
    for z in range(H): print('%2d ' % z + ''.join('O' if (x, z) in MOUTHS.values() else '|' if (x, z) in f else ' #.v~'[t[z, x]] for x in range(W)))
    print('left on the clock at the great fall:', run((53, 34), (46, 28)))
