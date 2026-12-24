#!/usr/bin/env python3
"""The Silent Threshold's sea cave: two chambers one above the other, under one tide.

The plan is ours. Every square of it is drawn with a square of the Lost Age's sea caves (maps 150 to 158) that has the same rock, floor and drop
round it. The sea lies under everything: where it stands, the rock is painted away pixel by pixel, so no water's edge follows the squares.
The map holds the caves twice, as they are at high tide and, 36 squares to the right and never in sight, at low; the scene copies one over the other.
"""
import argparse
import colorsys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from tla_import import HERE, MAPS
from tla_pieces import Canvas, Source, pack, pixels
from port_veylan import tint

VOID, WALL, FLOOR, PIT = range(4)
# . floor, ~ floor the tide covers, = a drop the sea never leaves
PLAN = """
|
|
|
|
|
|                  ......
|                 ........
|                .........
|                ........
|                 .......
|                ........
|               ==========
|               ==========
|               ==========
|               ==========
|               ..........
|    ....       ..........
|   .....        .........
|   ......      .........
|   ......     ...........
|   .....     ............
|   .....     ...........
|   ~~~~~     ...........
|   ~~~~~~   .............
|   ~~~~~~   ............
|   ~~~~~   .............
|   .....................
|   ....................
|    ..................
|   ...................
|     ...............
|            ...
|            ...
|            ....
|             ...
|             ...
|            ....
|         .........
|       .............
|      ...............
|      ................
|     .................
|     ~~~~~~~~~~~~~~~~~~
|    ~~~~~~~~~~~~~~~~~~~
|    ~~~~~~~~~~~~~~~~~~~
|     ~~~~~~~~~~~~~~~~~~
|     ................
|     .................
|    .............~~~~~
|    .............~~~~~~
|     ............~~~~~~
|     .............~~~~
|     ...............
|      .............
|            ...
|            ...
|            ....
|            ...
|            ...
|            ...
"""
ART, NAME = 'fab_silent_threshold', 'Field_FabSilentThreshold'
W, H, ROOM = 64, 60, 28
LOW = 32                                                            # squares to the right, where the ebb is kept
MAPS_ = (157, 152, 150, 151, 153, 154, 158)
KEY = 157                                                           # they share their art and palettes
INK = [[0, 0, 0], [0, 0, 0], [168, 160, 208]] + [[0, 0, 0]] * 13
RAFT, DRIFT = (49, (21, 5, 28, 10), (369, 119)), (49, (21, 10, 25, 15), (356, 193))
RAFT_AT, DRIFT_AT = (16, 10), (12, 40)
CRATE = 49, (20, 2, 23, 4), (334, 53)
CRATE_AT = (20, 48)                              # each box's corner


def sea_cave(key, k, c):
    """No sun: the rock is dark and green with weed, the ledges pale with salt, the deep nearly black."""
    if key[0] == 'ink':
        return list(c)
    if key[0] == 'wet':
        return [int(v) & 248 for v in c]
    if key[0] == 279:
        return tint(c, None, .7, .7)
    h, l, s = colorsys.rgb_to_hls(*(int(v) / 255 for v in c))
    if key[0] == 91:
        return tint(c, .725, .74, .46)
    if key[0] == 49:
        return tint(c, .09, .6, .4)
    if l < .22:
        return tint(c, .7, .5, .5)
    if h > .57 and l > .5:                                          # the ledges
        return tint(c, .62, .72, .2)
    return tint(c, .47, .6, .42)


def plan():
    k = np.full((H, ROOM), ' ')
    for z, r in enumerate(PLAN.strip('\n').split('\n')):
        for x, ch in enumerate(r[1:]):
            k[z, x] = ch
    return k


def source_picture(s):
    """What a cave looks like with the water let out, and what each square of it is."""
    C = np.array(s.colours, np.uint8)
    im = np.zeros((s.h * 16, s.w * 16, 3), np.uint8)
    for l in (0, 2):
        for z in range(s.h * 2):
            for x in range(s.w * 2):
                t = s.tile(l, x, z)
                if t:
                    p = pixels(t)
                    im[z * 8:z * 8 + 8, x * 8:x * 8 + 8][p > 0] = C[t[1][1]][p][p > 0]
    q = im.reshape(s.h, 16, s.w, 16, 3).transpose(0, 2, 1, 3, 4).reshape(s.h, s.w, 256, 3).astype(int)
    pale = ((q[..., 2] > 170) & (q[..., 0] > 95)).mean(-1)
    navy = ((q[..., 2] > 40) & (q[..., 0] < 12) & (q[..., 1] < 40)).mean(-1)
    dark = (q.sum(-1) < 30).mean(-1)
    kind = np.where(pale > .5, FLOOR, np.where(navy > .5, PIT, np.where(dark > .55, VOID, WALL)))
    return q.reshape(s.h, s.w, -1).astype(np.float32), kind, np.stack([pale, navy, dark], -1)


def wanted(k):
    t = np.where(k == '=', PIT, np.where(k == ' ', VOID, FLOOR))
    o = t.copy()
    for z in range(H):
        for x in range(ROOM):
            if t[z, x] == VOID and (t[z + 1:z + 3, x] >= FLOOR).any():
                o[z, x] = WALL
            if t[z, x] == PIT and (t[max(0, z - 2):z, x] == FLOOR).any():
                o[z, x] = WALL
    return o


# the cave mouth at the top, square for square (map 152), and where weed grows
PINS = {(2 + j, 19 + i): (1, 15 + j, 37 + i) for j in range(3) for i in range(3)}
WEED = ((7, 25), (10, 17), (17, 8), (20, 23), (23, 11), (28, 21), (29, 6), (25, 14), (38, 9), (39, 18), (46, 7), (47, 14), (52, 17), (49, 9), (53, 8), (43, 17), (41, 9))
_GROWS = ((6, 21, 24), (1, 19, 36), (1, 20, 35), (1, 20, 37))
_ROWS = [r[1:].ljust(28) for r in PLAN.strip('\n').split('\n')]
WEED = tuple((z, x) for z, x in WEED if all(_ROWS[z + a][x + b] in '.~' for a in (-1, 0, 1) for b in (-1, 0, 1)))
PINS.update({at: _GROWS[n % 4] for n, at in enumerate(WEED)})


def lay(sources, goal, starts=8, seed=2):
    """The Weighhouse's way of drawing a plan (weighhouse.py), here from seven maps at once."""
    look, kinds, share, spots = [], [], [], []
    for n in MAPS_:
        a, b, c = source_picture(sources[n])
        look.append(a); kinds.append(np.pad(b, 4)); share.append(c)
        near = np.pad(b, 2)
        foam = (a.reshape(*a.shape[:2], 256, 3)[..., 0] > 186).any(-1)      # spray, and the edge of falls
        for z in range(1, a.shape[0] - 1):
            for x in range(1, a.shape[1] - 1):
                if not foam[z, x] and near[z:z + 5, x:x + 5].any():
                    spots.append((len(look) - 1, z, x))
    print('squares to choose from', len(spots))
    T = np.pad(goal, 4)
    near = [(z, x, {0: 220, 1: 60, 2: 15, 3: 6}[max(abs(z), abs(x))] * (1.4 if x == 0 else 1)) for z in range(-3, 4) for x in range(-2, 3)]
    w = np.array([v for *_, v in near], np.float32)
    hood = np.array([[kinds[m][z + 4 + a, x + 4 + b] for a, b, _ in near] for m, z, x in spots])
    cost = np.zeros((H, ROOM, len(spots)), np.float32)
    P = np.array([share[m][z, x] for m, z, x in spots])
    rock = 1 - P.sum(1)
    for z in range(H):
        for x in range(ROOM):
            want = np.array([T[z + 4 + a, x + 4 + b] for a, b, _ in near])
            cost[z, x] = ((hood != want) * w).sum(1)
            around = T[z + 3:z + 6, x + 3:x + 6]
            if (around == FLOOR).all():
                cost[z, x] += 900 * (P[:, 0] < .98)
            elif (around == VOID).all():
                cost[z, x] += 900 * (P[:, 2] < .99)
            elif goal[z, x] == VOID and FLOOR in (T[z + 4, x + 3], T[z + 4, x + 5]):
                cost[z, x] += 500 * (rock < .05)                    # a wall's edge, never bare dark, beside a floor
            elif (around == PIT).all():
                cost[z, x] += 900 * (P[:, 1] < .9)
    # only squares that would suit some place in the plan, and of twins only one
    good = np.array([v in PINS.values() for v in spots])
    for pattern in {tuple(T[z + 1:z + 8, x + 2:x + 7].ravel()): (z, x) for z in range(H) for x in range(ROOM)}.values():
        good[np.argsort(cost[pattern] + np.arange(len(spots)) * 1e-4)[:26]] = True
    seen, keep = set(), []
    for i in np.nonzero(good)[0]:
        m, z, x = spots[i]
        twin = look[m][z, x].tobytes() + look[m][z, x + 1].tobytes() + look[m][z + 1, x].tobytes() + look[m][z, x - 1].tobytes() + look[m][z - 1, x].tobytes()
        if twin not in seen:
            seen.add(twin)
            keep.append(i)
    spots, cost = [spots[i] for i in keep], cost[:, :, keep]
    print('of use', len(spots), flush=True)
    for (z, x), spot in PINS.items():
        i = spots.index(spot)
        cost[z, x] = 1e6
        cost[z, x, i] = 0
    A = np.stack([look[m][z, x] for m, z, x in spots])
    fits = {}
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        B = np.stack([look[m][z + d[0], x + d[1]] for m, z, x in spots])
        far = np.empty((len(spots), len(spots)), np.float32)
        for i in range(0, len(spots), 64):                          # every fourth pixel tells enough
            far[i:i + 64] = np.abs(B[i:i + 64, None, ::4] - A[None, :, ::4]).mean(-1)
        fits[d] = 160 * np.minimum(1, far / 40)
    best = None
    for start in range(starts):
        rng = np.random.default_rng(seed + start)
        pick = (cost + rng.random(cost.shape, np.float32) * 60).argmin(-1)
        for it in range(45):
            for z in range(H):
                for x in range(ROOM):
                    e = cost[z, x] + (rng.random(len(spots), np.float32) * 60 * (1 - it / 34) if it < 34 else 0)
                    for dz, dx in fits:
                        if 0 <= z + dz < H and 0 <= x + dx < ROOM:
                            e = e + fits[-dz, -dx][pick[z + dz, x + dx]]
                    pick[z, x] = e.argmin()
        total = sum(cost[z, x, pick[z, x]] + sum(fits[d][pick[z, x], pick[z + d[0], x + d[1]]] for d in ((0, 1), (1, 0)) if z + d[0] < H and x + d[1] < ROOM) for z in range(H) for x in range(ROOM))
        print(' try', start, round(float(total)), flush=True)
        if best is None or total < best[0]:
            best = total, pick.copy()
    return [[spots[i] for i in r] for r in best[1]]


def solved(sources, k):
    import hashlib
    f = HERE / 'threshold_lay.npy'
    tag = int(hashlib.md5(str((k.tolist(), sorted(PINS.items()))).encode()).hexdigest()[:7], 16)
    if f.exists():
        a = np.load(f)
        if a[0, 0, 0] == tag:
            return a[1:]
    at = np.array(lay(sources, wanted(k)))
    np.save(f, np.concatenate([np.full((1, ROOM, 3), tag), at]))
    return at


def tide(k):
    """How far below the high water every pixel is, in squares; and the same for the ebb, when only the deep and the puddles hold water."""
    n = np.random.default_rng(31)
    big = np.kron(k == '~', np.ones((16, 16), bool))
    deep = np.kron(k == '=', np.ones((16, 16), bool))
    rock = np.kron(k == ' ', np.ones((16, 16), bool))
    noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(big.shape), q))
    slow, fine = noise(9), noise(2.4)
    reach = big | rock                                              # it runs up to the walls, and is uneven only where it meets dry floor
    d = np.where(reach, distance_transform_edt(reach), -distance_transform_edt(~reach)) / 16
    high = (d + slow * .3 + fine * .06 > .22) & ~rock
    high &= distance_transform_edt(~big) < 11                       # nowhere far from where it should be
    pools = big & (noise(6) + noise(14) * .7 > 1.1)
    return high | deep, pools, deep


def flood(t, wet, spray):
    """A rock tile with the water let in: its pixels go, and the edge turns to foam."""
    p = pixels(t).copy()
    p[wet] = 0
    ink = PALE.get(t[1], (1, (0, 0, 0)))
    if spray.any() and np.abs(np.array(ink[1]) - (168, 160, 208)).max() < 90:
        p[spray] = ink[0]
    return (p.astype(np.uint8).tobytes(), t[1]) if p.any() else None


PALE = {}


def black():
    return (np.ones((8, 8), np.uint8).tobytes(), ('ink', 0))


class Ink:
    n, colours = 'ink', [INK]


class Wet:
    n, colours = 'wet', [[]]


def wetted(t, damp):
    """Ground the sea has just left is darker, to the very line it stood at: both shades share a palette."""
    p = pixels(t)
    if not damp.any():
        return t
    if t[1] != (KEY, FLOOR_ROW[0]) or not (p > 0).all():
        return t
    return ((1 + SEVEN[p] + WIDE[0] * damp).astype(np.uint8).tobytes(), ('wet', 0))


FLOOR_ROW, WIDE, SEVEN = [0], [7], None


EVENTS = {1: [(12, 59), (13, 59), (14, 59)], 2: [(20, 4)], 41: [(21, 49)]}
RAFT_SQUARES = [(x, z) for x in range(17, 22) for z in range(11, 15)]
PLATES = ((8, 47), (5, 27))
TRACKS = [(8, z) for z in range(47, 52)] + [(5, z) for z in range(17, 28)]
SPARE = 60                                                          # the columns that hold the lower channel with driftwood in it
DRIFT_BOX = (12, 40, 3, 6)


def cave():
    from whole_pieces import whole
    sources = {n: Source(n) for n in MAPS_ + (49, 279, 91)}
    k = plan()
    at = solved(sources, k)
    for r in range(len(sources[KEY].colours)):
        c = [sea_cave((KEY, r), i, v) for i, v in enumerate(sources[KEY].colours[r])]
        i = 1 + int(np.argmax([sum(v) for v in c[1:]]))
        PALE[KEY, r] = i, c[i]
    global SEVEN
    from collections import Counter
    many = Counter()
    for m, a, b in at[plan() == '.']:
        for q in range(4):
            t = sources[MAPS_[m]].tile(0, b * 2 + q % 2, a * 2 + q // 2)
            if t:
                many.update({(t[1][1], int(i)): n for i, n in zip(*np.unique(pixels(t), return_counts=True)) if i})
    rows = Counter()
    for (r, i), n in many.items():
        rows[r] += n
    FLOOR_ROW[0] = rows.most_common(1)[0][0]
    row = np.array([sea_cave((KEY, FLOOR_ROW[0]), i, v) for i, v in enumerate(sources[KEY].colours[FLOOR_ROW[0]])], float)
    seven = [i for (r, i), n in many.most_common() if r == FLOOR_ROW[0]][:7]
    WIDE[0] = len(seven)
    SEVEN = np.abs(row[:, None] - row[seven]).sum(-1).argmin(1)
    print('floor in row', FLOOR_ROW[0], 'colours', sum(1 for r, i in many if r == FLOOR_ROW[0]))
    Wet.colours = [[[0, 0, 0]] + [list(row[i]) for i in seven] + [list(row[i] * (.74, .72, .86)) for i in seven]
                   + [[0, 0, 0]] * (15 - 2 * len(seven))]
    sources.update(wet=Wet, ink=Ink)
    c = Canvas(W, H)
    c.event[:] = 255
    high, pools, deep = tide(k)
    solid = np.zeros((2, H, ROOM), bool)
    own = lambda t: t and (t[0], (KEY, t[1][1]))
    for low in (0, 1):
        wet = pools | deep & False if low else high
        near = distance_transform_edt(~wet)
        damp = high & ~deep
        for z in range(H):
            for x in range(LOW):
                X = x + low * LOW
                if x >= ROOM or k[z, x] == ' ' and not any(k[a, b] != ' ' for a in range(max(0, z - 1), min(H, z + 4)) for b in range(max(0, x - 1), min(ROOM, x + 2))):
                    c.tiles[0][z * 2:z * 2 + 2, X * 2:X * 2 + 2] = [[black()] * 2] * 2
                    continue
                m, a, b = at[z, x]
                s = sources[MAPS_[m]]
                for q in range(4):
                    i, j = q % 2, q // 2
                    t, over = own(s.tile(0, b * 2 + i, a * 2 + j)), own(s.tile(2, b * 2 + i, a * 2 + j))
                    y0, x0 = z * 16 + j * 8, x * 16 + i * 8
                    w = wet[y0:y0 + 8, x0:x0 + 8]
                    f = (near[y0:y0 + 8, x0:x0 + 8] < 1.6) & ~w
                    if low and t:
                        t = wetted(t, damp[y0:y0 + 8, x0:x0 + 8])
                    if t and (w.any() or f.any()):
                        t = flood(t, w, f)
                    elif not t:
                        t = black()
                    c.tiles[0][z * 2 + j, X * 2 + i] = t
                    c.tiles[1][z * 2 + j, X * 2 + i] = over
                weed = (z, x) in WEED
                stand = k[z, x] in '.~' and not weed and (low or wet[z * 16:z * 16 + 16, x * 16:x * 16 + 16].mean() < .45)
                c.event[z, X] = 0 if stand else 255
    # the raft: afloat at high tide, on the bottom of the drop at low; and the driftwood that jams in the lower channel later
    x0, z0, w, h = DRIFT_BOX
    c.tiles[0][z0 * 2:(z0 + h) * 2, SPARE * 2:(SPARE + w) * 2] = c.tiles[0][z0 * 2:(z0 + h) * 2, x0 * 2:(x0 + w) * 2]
    c.event[z0:z0 + h, SPARE:SPARE + w] = 0
    for (n, box, seed), (X, Z), shift in ((RAFT, RAFT_AT, 0), (RAFT, (RAFT_AT[0] + LOW, RAFT_AT[1] + 1), 1), (DRIFT, (SPARE, DRIFT_AT[1]), 0), (CRATE, CRATE_AT, 0), (CRATE, (CRATE_AT[0] + LOW, CRATE_AT[1]), 0)):
        for (l, x, z), t in sorted(whole(sources[n], box, [seed]).items()):
            q = z + (Z - box[1]) * 2, x + (X - box[0]) * 2
            if shift and k[q[0] // 2, (q[1] - LOW * 2) // 2] != '=':
                continue
            c.tiles[0][q] = join(c.tiles[0][q], t, sources)
    for x, z in PLATES:
        for low in (0, LOW):
            for i in (0, 1):
                for j in (0, 1):
                    c.tiles[0][z * 2 + j, (x + low) * 2 + i] = sources[279].tile(0, 18 + i, 30 + j)
    for x, z in RAFT_SQUARES:
        if k[z, x] == '=':
            c.event[z, x] = 0
    settle(c)
    for n, squares in EVENTS.items():
        for x, z in squares:
            for low in (0, LOW):
                c.event[z, x + low] = n
    return sources, c, k


import mirehaven as M                                               # its way of painting two palettes' tiles as one
def join(under, t, sources):
    M.mire, M.INK[:] = sea_cave, INK
    return M.join(under, t, sources)


def settle(c):
    M.BLENDS = 1
    M.settle(c)


def picture(c, sources, name):
    b = sources[91]
    L = lambda k: INK if k[0] == 'ink' else M.BLEND[k[1]] if k[0] == 'blend' else [sea_cave(k, n, v) for n, v in enumerate(sources[k[0]].colours[k[1]])]
    seen = {}
    im = np.zeros((H * 16, W * 16, 3), np.uint8)
    for z in range(H * 2):
        for x in range(W * 2):
            for t in (b.tile(2, x % 8 + 8, z % 8), c.tiles[0][z, x], c.tiles[1][z, x]):
                if t:
                    if t[1] not in seen:
                        seen[t[1]] = np.array(L(t[1]), np.uint8)
                    p = pixels(t)
                    im[z * 8:z * 8 + 8, x * 8:x * 8 + 8][p > 0] = seen[t[1]][p][p > 0]
    Image.fromarray(im).save(name)
    for z, x in np.argwhere(c.event > 0):
        im[z * 16 + 6:z * 16 + 10, x * 16 + 6:x * 16 + 10] = (255, 0, 0) if c.event[z, x] == 255 else (0, 255, 0)
    Image.fromarray(im).save(name.replace('.png', '_walk.png'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    sources, c, k = cave()
    if args.png:
        picture(c, sources, args.png)
    if args.write:
        print(pack(c, ART, NAME, 'Our own caves, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/threshold.py',
                   (M.Blend, Ink, Wet, *(v for v in sources.values() if isinstance(v, Source))), sea=(sources[91], 2), recolour=sea_cave, anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
        f = MAPS / ART / 'map.txt'
        head, *g = f.read_text().rstrip('\n').split('\n')
        g = [r.split() for r in g]
        assert len(g) == H * 2 and len(g[0]) == W * 2 == 128
        for z in range(H):                                          # the high tide once more, to come back to
            for x in range(ROOM):
                g[H + z][64 + x], g[H + z][96 + x] = g[z][x], g[z][W + x]
        for x, z in TRACKS:                                         # stones read their ground from the third layer
            m, _, shape = g[H + z][x].split(':')
            g[H + z][x] = f'{m}:0:{shape}'
        f.write_text(head + '\n' + ''.join(' '.join(r) + '\n' for r in g))
