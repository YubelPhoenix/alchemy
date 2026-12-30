#!/usr/bin/env python3
"""The violet forest of Namaris, by squares: three clearings, and two stretches of trees between them where Lethe looks for the party. `violet_plan.py` walks it
with a clock: from each clearing there is a way to the next that she never sees, at a walk, whenever one sets out. scene/violet_forest.c has the same eyes."""
import math
W, H = 48, 60
OPEN = ((34, 56.5, 8, 3.6), (14, 35, 8, 3.6), (32, 8.5, 10, 5.2))                    # the clearings: middle, half width, half height
FIELDS = ((5, 41, 43, 53), (5, 18, 43, 30))                                            # left, top, right, bottom: she walks here
EDGE = (0, 2, 1, 0, 1, 2, 0)                                                           # no side of it is straight
NECKS = ((34, 60, 34, 52, 1.4), (14, 42, 14, 38, 1.4), (14, 32, 14, 29, 1.4), (32, 19, 32, 13, 1.4), (32, 4, 32, -1, 1.4))
TREES = ((30, 50), (24, 51), (18, 49), (37, 47), (29, 45), (23, 46), (13, 50), (16, 44), (34, 43), (38, 50), (8, 45), (21, 42),
         (17, 27), (23, 28), (30, 26), (10, 25), (36, 28), (20, 22), (26, 22), (33, 22), (39, 24), (9, 21), (14, 21), (28, 19))      # the square its trunk stands in; the next one to the right is trunk as well
THICKETS = ((26, 48, 3), (33, 49, 2), (13, 49, 3), (20, 48, 2), (31, 47, 2), (18, 45, 2), (10, 42, 2),
            (13, 26, 2), (19, 25, 3), (25, 25, 2), (28, 23, 2), (34, 25, 2), (22, 20, 2), (30, 21, 2), (16, 23, 2))                       # square, width
STONES = ((27, 57), (39, 57), (8, 34), (19, 36), (24, 9), (39, 9), (38, 6), (7, 27), (36, 46))
CHESTS = ((8, 51), (40, 27))                                                         # in the corners she passes
ROUTES = (((9, 48), (11, 47), (18, 47), (26, 43), (32, 44), (38, 44), (32, 44), (26, 43), (18, 47), (11, 47)),
          ((40, 21), (37, 22), (31, 24), (23, 24), (17, 24), (9, 23), (17, 24), (23, 24), (31, 24), (37, 22)))
SEES, NEAR, STEP, HERS = 5, 1.3, 16, 16                                              # squares ahead; and all round; frames a square takes the party at a walk, and her


def grid():
    g = [[1] * W for _ in range(H)]
    for z in range(H):
        for x in range(W):
            X, Z = x + .5, z + .5; o = any(((X - a) / c) ** 2 + ((Z - b) / d) ** 2 < 1 for a, b, c, d in OPEN) or any(l + EDGE[(z // 2) % 7] <= x < r - EDGE[(z // 2 + 3) % 7] and t + EDGE[(x // 3 + t) % 7] <= z < b - EDGE[(x // 3 + b) % 7] for l, t, r, b in FIELDS)
            for x0, z0, x1, z1, r in NECKS: o = o or abs(X - x0) < r and min(z0, z1) <= Z <= max(z0, z1)
            if o: g[z][x] = 0
    for x, z in TREES: g[z][x] = g[z][x + 1] = 2
    for x, z, n in THICKETS:
        for i in range(n): g[z][x + i] = 3
    for x, z in STONES + CHESTS: g[z][x] = 3
    return g


def beat(route):
    """where she is and which way she looks, every frame of one round"""
    out = []
    for (x0, z0), (x1, z1) in zip(route, route[1:] + route[:1]):
        d = math.hypot(x1 - x0, z1 - z0); n = max(1, round(d * HERS)); out += [(x0 + .5 + (x1 - x0) * i / n, z0 + .5 + (z1 - z0) * i / n, (x1 - x0) / d, (z1 - z0) / d) for i in range(n)]
    return out


def seen(g, her, x, z):
    hx, hz, dx, dz = her; X, Z = x + .5 - hx, z + .5 - hz; far = math.hypot(X, Z)
    if far > SEES: return False
    ahead = X * dx + Z * dz
    if far > NEAR and (ahead <= 0 or abs(X * dz - Z * dx) > ahead * .7): return False
    for i in range(1, int(far * 2) + 1):
        t = i / (far * 2); q = g[int(hz + Z * t)][int(hx + X * t)]
        if q: return False
    return True


def cross(g, field, start, goal, wait):
    her = beat(ROUTES[field]); n = len(her) // STEP; seen_at = [{(x, z) for z in range(H) for x in range(W) if not g[z][x] and seen(g, her[(k * STEP) % len(her)], x, z)} for k in range(n)]
    l, t, r, b = FIELDS[field]; here = {start: 0}; k = wait
    for turn in range(1, 160):
        k += 1; bad = seen_at[k % n]; new = {}
        for (x, z) in here:
            for q in ((x, z), (x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if not (0 <= q[0] < W and 0 <= q[1] < H) or g[q[1]][q[0]]: continue
                if t <= q[1] < b and q in bad: continue
                new[q] = turn
        here = new
        if goal in here: return turn
    return None


def write(path):
    g = grid(); out = '/* Written by tools/ashfall_devkit/map_factory/violet_plan.py: what stops her eyes, a bit for a square, and where she walks. */\n'
    out += '#define VIOLET_SEES %d\n#define VIOLET_NEAR %d\n' % (SEES * 16, NEAR * 16) + 'static const u8 sVioletStops[%d][%d] = {\n' % (H, W // 8)
    for r in g: out += '    {' + ', '.join('0x%02x' % sum((r[x + i] != 0) << i for i in range(8)) for x in range(0, W, 8)) + '},\n'
    out += '};\nstatic const s16 sVioletRounds[2][%d][2] = {\n' % len(ROUTES[0]) + ''.join('    {' + ', '.join('{%d, %d}' % (x * 16 + 8, z * 16 + 8) for x, z in r) + '},\n' for r in ROUTES) + '};\n'
    open(path, 'w').write(out)


if __name__ == '__main__':
    import pathlib, sys
    if sys.argv[1:] == ['--write']: write(pathlib.Path(__file__).resolve().parents[3] / 'games/tbs/src/scene/violet_plan.inc'); raise SystemExit
    g = grid(); ends = (((34, 54), (14, 38)), ((14, 32), (32, 14)))
    for f in (0, 1):
        her = beat(ROUTES[f]); n = len(her) // STEP; blocked = {(int(x), int(z)) for x, z, _, _ in her if g[int(z)][int(x)]}; took = [cross(g, f, *ends[f], w) for w in range(0, n, 3)]
        straight = 0
        print('field', f + 1, 'her round', len(her) // 60, 's', 'she walks through', blocked, 'crossings', min(t or 999 for t in took), 'to', max(t or 999 for t in took), 'squares; no way at', took.count(None), 'of', len(took))
    for z in range(H): print('%2d ' % z + ''.join('#' if v == 1 else 'T' if v == 2 else 't' if v == 3 else '.' for v in g[z]))
