#!/usr/bin/env python3
"""The Undertow Cisterns, the plan: where the floor is, which way every square of water runs, and what the party can do about it.

A current takes whoever steps in and sets them down on the first stone it meets. Still spots in it can be frozen (Frost): the pillar stops the rider, who can
then step aside. Two wheels turn some of the currents about, and break the ice. `solve` tries everything that can be done, from every place it can be done."""
from collections import deque
import numpy as np

W, H = 48, 64
VOID, FLOOR, DEEP, POST = 0, 1, 2, 3
N, E, S, West = (0, -1), (1, 0), (0, 1), (-1, 0)
# floor: x0, z0, x1, z1 (ends not included)
FLOORS = [(4, 5, 11, 11), (25, 5, 32, 11), (27, 11, 29, 16),            # 1: the inlet, two streams side by side
          (26, 16, 33, 23), (3, 16, 10, 23), (5, 23, 7, 30), (17, 23, 18, 24), (16, 24, 21, 26),   # 2: the first basin, and the alcove of the first wheel
          (3, 30, 9, 41), (37, 30, 43, 41), (20, 37, 25, 40), (22, 43, 25, 45), (25, 47, 30, 48), (26, 48, 29, 51),   # 3: the long basin, the island of the second wheel
          (24, 51, 38, 54), (14, 54, 38, 57), (41, 51, 46, 57)]         # 4: the great drain, and the ledge across it
DEEPS = [(11, 5, 25, 11), (10, 16, 26, 23), (9, 30, 37, 47), (10, 51, 24, 54), (10, 54, 14, 62), (14, 57, 46, 62), (38, 51, 41, 57)]
# streams: x0, z0, x1, z1, way, the wheel that turns it (or None); with a wheel, `way` is how it runs before the wheel is touched
STREAMS = [(11, 5, 25, 7, West, None), (11, 8, 25, 11, E, None),
           (10, 16, 26, 17, E, None), (10, 18, 26, 23, West, None),
           (9, 30, 37, 31, West, None), (9, 32, 37, 37, West, 0), (25, 37, 30, 47, N, 1)]
ROWS = [(11, 7, 25, 8), (10, 17, 26, 18), (9, 31, 37, 32)]              # posts in a line between two streams
POSTS = [(13, 20), (15, 19), (15, 21), (20, 19), (24, 20), (24, 22), (12, 35), (19, 33), (22, 35), (27, 32), (28, 33), (33, 36), (27, 35), (31, 33), (35, 33), (25, 42)]
CUTS = [(4, 5), (4, 10), (31, 5), (31, 10), (30, 10), (32, 16), (32, 22), (31, 22), (3, 22), (3, 16), (3, 40), (4, 40), (42, 40), (41, 40), (42, 30), (20, 25), (16, 25)]   # corners broken away
STONES = []                                 # a square of floor in the middle of the water
SPOTS = [(11, 21), (12, 20), (15, 20), (16, 22), (17, 20), (18, 21), (19, 21), (19, 22), (25, 21), (11, 36), (12, 34), (14, 34), (15, 33), (16, 33), (17, 33), (21, 36), (34, 35), (36, 36)]
WHEELS = [(0, (19, 24)), (1, (22, 38)), (1, (27, 49))]                  # which wheel, and where it stands
START, GOAL = (7, 5), (30, 52)
CHESTS = [(39, 33), (23, 43)]
LAMPS = [(9, 5), (26, 5), (4, 17), (27, 16), (20, 24), (4, 31), (38, 30), (41, 38), (20, 39), (25, 51), (36, 51), (15, 54), (45, 51)]
CRATES = [(30, 5), (30, 6), (4, 21), (4, 20), (31, 21), (4, 38), (5, 39), (41, 31), (37, 56), (36, 56), (37, 55)]


def grid():
    g = np.zeros((H, W), int); way = {}
    for x0, z0, x1, z1 in DEEPS: g[z0:z1, x0:x1] = DEEP
    for x0, z0, x1, z1 in FLOORS: g[z0:z1, x0:x1] = FLOOR
    for x, z in CUTS: g[z, x] = VOID
    for x0, z0, x1, z1, d, wheel in STREAMS:
        for z in range(z0, z1):
            for x in range(x0, x1): way[x, z] = (d, wheel); g[z, x] = DEEP
    for x0, z0, x1, z1 in ROWS: g[z0:z1, x0:x1] = POST
    for x, z in POSTS: g[z, x] = POST; way.pop((x, z), None)
    for x, z in STONES: g[z, x] = FLOOR; way.pop((x, z), None)
    return g, way


def ride(q, g, way, turned, ice, posts):
    """Where the water sets down whoever is in it at q."""
    seen = 0
    while q in way:
        (dx, dz), wheel = way[q]
        if wheel is not None and turned[wheel]: dx, dz = -dx, -dz
        n = (q[0] + dx, q[1] + dz)
        if n in ice or n in posts or not (g[n[1], n[0]] == FLOOR or n in way): return q
        q = n; seen += 1
        if seen > 200: return None                                    # round and round
    return q


def solve(g, way, posts, spots, wheels, start=START, turned=(0, 0), limit=60000):
    """Every (place, wheels, ice) there is, with how few steps of thought (freezing or turning) it takes, and the moves between them."""
    near = (N, E, S, West); spots = frozenset(spots)
    first = (start, turned, frozenset()); cost = {first: 0}; back = {}; todo = deque([first])
    while todo:
        s = todo.popleft(); q, t, ice = s; out = []
        for d in near:
            n = (q[0] + d[0], q[1] + d[1])
            if n in ice or n in posts or any(n == w for _, w in wheels): continue
            if g[n[1], n[0]] == FLOOR: out.append(((n, t, ice), 0))
            elif n in way:
                r = ride(n, g, way, t, ice, posts)
                if r is None: return None, None, 'a ring'
                out.append(((r, t, ice), 0))
        for d in near:
            n = (q[0] + d[0], q[1] + d[1])                              # Frost reaches the next square and no further
            if n in spots and n not in ice: out.append(((q, t, ice | {n}), 1))
            for k, w in wheels:
                if (q[0] + d[0], q[1] + d[1]) == w and q not in way: out.append(((q, tuple(v ^ (i == k) for i, v in enumerate(t)), frozenset(i for i in ice if way[i][1] != k)), 1))
        for o, c in out:
            back.setdefault(o, []).append(s)
            if o not in cost or cost[o] > cost[s] + c:
                cost[o] = cost[s] + c; (todo.append if c else todo.appendleft)(o)
        if len(cost) > limit: return None, None, 'too many'
    return cost, back, None


def stuck(cost, back, home):
    ok = {s for s in cost if home(s)}; todo = deque(ok)
    while todo:
        for s in back.get(todo.popleft(), ()):
            if s not in ok: ok.add(s); todo.append(s)
    return [s for s in cost if s not in ok]


if __name__ == '__main__':
    g, way = grid(); posts = {(int(x), int(z)) for z, x in np.argwhere(g == POST)} | set(CHESTS) | set(LAMPS) | set(CRATES)
    for q in SPOTS: assert q in way, q
    for z in range(H): print('%2d ' % z + ''.join('*' if (x, z) in SPOTS else {N: '^', S: 'v', E: '>', West: '<'}[way[x, z][0]] if (x, z) in way else ' .~#'[g[z, x]] for x in range(W)))
    cost, back, wrong = solve(g, way, posts, SPOTS, WHEELS, limit=3000000)
    assert not wrong, wrong
    print(len(cost), 'places and settings;', len(stuck(cost, back, lambda s: s[0] == START)), 'from which the door is out of reach; to the drain:', min(v for s, v in cost.items() if s[0] == GOAL), 'freezings and turnings')
    for c in CHESTS: print('chest', c, min((v for s, v in cost.items() if abs(s[0][0] - c[0]) + abs(s[0][1] - c[1]) == 1), default=None))
    print('floor nobody can reach:', [(int(x), int(z)) for z, x in np.argwhere(g == FLOOR) if x < 40 and (int(x), int(z)) not in {s[0] for s in cost} and (int(x), int(z)) not in posts])
