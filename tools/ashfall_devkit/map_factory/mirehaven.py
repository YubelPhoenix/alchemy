#!/usr/bin/env python3
"""Mirehaven, the village that told Corvus no: dry ground in the west, and the sea standing in the rest of it.

Our own village, built from pieces of the Lost Age: stilt houses and palms (map 144), roofs, rafts and crates adrift (map 49), and the
harbour's sea (map 91). The ground is painted pixel by pixel with the Lost Age's own grass, sand and shallows, so no edge follows the squares.
"""
import argparse
import colorsys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import bleakwatch as BW
from tla_pieces import Canvas, Source, pack, pixels
from whole_pieces import whole

W, H = 46, 42
GRASS, DARK, MUD, FOAM, SHALLOW, DEEP = range(6)
FAR = 4096


def tint(c, h=None, l=1., s=1., cap=1.):
    return BW.tint(c, h, l, s, cap)


def mire(key, k, c):
    """No sun: green goes to grey teal, thatch to old straw, wood keeps a little brown, water is violet."""
    n, row = key
    if n in ('ground', 'blend'):
        return list(c)
    h, l, s = colorsys.rgb_to_hls(*(int(v) / 255 for v in c))
    if n == 91:
        return tint(c, .725, .74, .46, .5) if row == 0 else tint(c)
    if .45 < h < .75 and s > .3:                                    # jars, water round the wrecks
        return tint(c, .72, .6, .45, .5)
    if row == 12 or .3 < h <= .45:                                  # palm leaves
        return tint(c, .47, .5, .34)
    if .16 < h <= .3:                                               # leaves on the roofs: dry
        return tint(c, .13, .46, .3, .4)
    if .1 < h <= .16:                                               # straw
        return tint(c, .11, .58, .42, .5)
    return tint(c, .05, .56, .5)


# ---------------------------------------------------------------- the ground
SHORE = ((34.5, -2), (31.5, 5), (26, 9), (21.5, 13), (18.6, 18), (17.2, 24), (18.6, 30), (22.5, 35), (24, 45))
ISLES = ((40.2, 30.4, 3.9), (37.2, 32.6, 2.2))
# up from the road to Tilly and Hobb's; off to the pier; over to the small house
STREETS = (((9, 43, 1.5), (9.4, 37, 1.5), (11.2, 31, 1.5), (10.2, 25, 1.6), (8.6, 21, 1.4), (8.8, 17.6, 1.1)), ((10.4, 27, 1.2), (14, 26.2, 1.2), (18.5, 26, 1.3)),
           ((9.4, 22, 1.1), (13, 18, 1.), (15.4, 14.6, 1.), (15.8, 11.4, .8)), ((39.4, 29.4, .7), (40, 31, 1.)))


def ways(X, Z, lines):
    far = np.full(X.shape, 99.)
    for line in lines:
        for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1)
            far = np.minimum(far, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    return far


def plan():
    """What lies at every pixel, and how far from the water's edge it is (in squares, wet is positive)."""
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32
    n = np.random.default_rng(23)
    noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q))
    slow, quick, fine = noise(30), noise(9), noise(2.2)
    edge = np.interp(Z, [z for _, z in SHORE], [x for x, _ in SHORE])
    side = X > edge
    for x, z, r in ISLES:
        side &= np.hypot(X - x, (Z - z) * 1.15) > r
    wet = np.where(side, distance_transform_edt(side), -distance_transform_edt(~side)) / 16 + slow * .42 + quick * .16
    k = np.full(X.shape, GRASS)
    k[quick * .8 + slow * .7 + fine * .12 > 1.05] = DARK
    k[ways(X, Z, STREETS) + slow * .3 + quick * .22 + fine * .06 < 0] = MUD
    k[wet + quick * .25 + fine * .09 > -1.5] = MUD
    k[wet > 0] = SHALLOW
    k[wet + quick * .3 + fine * .1 > 2.1] = DEEP
    foam = distance_transform_edt(k >= FOAM)
    k[(foam < 1.6 + (fine > .2)) & (k == SHALLOW) & (quick > -.9)] = FOAM
    return k, wet


# the sixteen by sixteen squares of the Lost Age's ground, and what they look like without a sun
LOOK = {GRASS: ((7, 0), .38, .29, .19), DARK: ((1, 0), .45, .245, .22), MUD: ((4, 20), .78, .325, .09), SHALLOW: ((28, 25), .72, .42, .28)}
INK = []


def thin(out, most=640):
    """The painted ground with no more than so many different tiles: a shore tile that is all but another one becomes that one."""
    from collections import Counter
    t = out.reshape(H * 2, 8, W * 2, 8).swapaxes(1, 2).reshape(-1, 8, 8)
    count = Counter(v.tobytes() for v in t)
    kinds = [np.frombuffer(k, np.uint8).reshape(8, 8) for k, _ in count.most_common()]
    ink = np.array(INK, float)
    ink[0] = (72, 44, 128)                                          # the sea behind
    frame = np.ones((8, 8, 1))
    frame[[0, 7]] = frame[:, [0, 7]] = 2.5                          # edges matter more: they have to meet the next tile's
    look = np.stack([(ink[k] * frame).ravel() for k in kinds])
    far = np.stack([np.abs(look - v).mean(1) for v in look])
    low, high, best = 0., 60., None
    for _ in range(14):
        limit = (low + high) / 2
        kept, to = [], {}
        for i in range(len(kinds)):
            j = min(kept, key=lambda q: far[i, q]) if kept else None
            if j is not None and far[i, j] <= limit and (0 in kinds[i]) == (0 in kinds[j]):
                to[kinds[i].tobytes()] = kinds[j]
            else:
                kept.append(i)
                to[kinds[i].tobytes()] = kinds[i]
        if len(kept) > most:
            low = limit
        else:
            high, best = limit, (to, len(kept), limit)
    to, n, limit = best
    print('ground tiles', len(kinds), 'kept', n, 'difference allowed', round(limit, 1))
    return np.stack([to[v.tobytes()] for v in t]).reshape(H * 2, W * 2, 8, 8).swapaxes(1, 2).reshape(H * 16, W * 16)


def ground(c, s, k):
    """Paint it, in one palette, over the sea that shows wherever nothing is painted."""
    shade, colours = {}, []
    for kind, ((x, z), hue, light, sat) in LOOK.items():
        px = np.zeros((16, 16, 3), float)
        for q in range(4):
            t = s.tile(0, x * 2 + q % 2, z * 2 + q // 2)
            px[q // 2 * 8:q // 2 * 8 + 8, q % 2 * 8:q % 2 * 8 + 8] = np.array(s.colours[t[1][1]])[pixels(t)]
        v = px @ (.3, .59, .11)
        v = (v - v.min()) / max(1, v.max() - v.min())
        level = np.minimum(3, (v * 4).astype(int)) if kind in (GRASS, MUD) else np.minimum(2, (v * 3).astype(int))
        n = level.max() + 1
        shade[kind] = level + len(colours)
        for i in range(n):
            l = light * (.86 + .27 * i / max(1, n - 1))
            colours.append([int(round(255 * u / 8)) * 8 for u in colorsys.hls_to_rgb(hue, l, sat)])
    foam = len(colours)
    colours.append([184, 176, 208])
    INK[:] = [[0, 0, 0]] + [[min(248, v) for v in q] for q in colours]
    assert len(INK) <= 16, len(INK)
    INK.extend([[0, 0, 0]] * (16 - len(INK)))
    out = np.zeros(k.shape, np.uint8)
    for kind, a in shade.items():
        out = np.where(k == kind, np.tile(a, (H, W)) + 1, out)
    out = np.where(k == FOAM, foam + 1, out).astype(np.uint8)
    out = thin(out)
    for z in range(H * 2):
        for x in range(W * 2):
            t = out[z * 8:z * 8 + 8, x * 8:x * 8 + 8]
            c.tiles[0][z, x] = (t.tobytes(), ('ground', 0)) if t.any() else None


class Ink:
    n, colours = 'ground', [INK]


class Blend:
    n, colours = 'blend', []                                        # filled by `settle`


# ---------------------------------------------------------------- the things on it
HOME = 144, (4, 10, 11, 19), (120, 230), (), 12
HUT = 144, (27, 12, 32, 20), (480, 270), ((0, 0, 448, FAR),), 12
PALM = 144, (2, 17, 7, 23), (66, 310), ((0, 0, FAR, 288),), None
GROVE, SMALL_GROVE = (144, (28, 19, 38, 26), (479, 348), (), None), (144, (30, 13, 36, 20), (536, 255), (), None)
JAR, JAR2 = (144, (31, 17, 32, 18), (507, 279), (), None), (144, (10, 16, 11, 17), (171, 263), (), None)
STONE, STONE2 = (144, (15, 27, 17, 29), (241, 441), (), None), (144, (14, 28, 15, 30), (225, 457), (), None)
ROOF = 49, (16, 4, 21, 10), (295, 106), (), 4
RAFT, RAFT2, RAFT3 = (49, (21, 5, 28, 10), (369, 119), (), None), (49, (14, 9, 21, 14), (247, 182), (), None), (49, (21, 10, 25, 15), (356, 193), (), None)
FERN, RACK = (144, (22, 21, 23, 22), (363, 340), (), None), (144, (38, 5, 43, 10), (645, 112), (), None)
CRATE, CRATE2, KEG, KEG2 = (49, (20, 2, 23, 4), (334, 53), (), None), (49, (14, 3, 16, 5), (239, 62), (), None), (49, (22, 4, 24, 6), (372, 76), (), None), (49, (13, 6, 15, 8), (234, 108), (), None)
THINGS = (                                                          # and the square its box's corner comes to
    (GROVE, -3, -3), (GROVE, 1, -4), (GROVE, 5, -3), (GROVE, 9, -4), (GROVE, 13, -3), (GROVE, 17, -4), (GROVE, 20, -2), (SMALL_GROVE, 26, -2), (SMALL_GROVE, -2, 15), (SMALL_GROVE, -2, 34), (GROVE, 14, 38), (SMALL_GROVE, -2, 3), (SMALL_GROVE, -2, 9), (SMALL_GROVE, -2, 22), (SMALL_GROVE, -2, 28), (GROVE, -4, 36), (GROVE, 12, 37),
    (PALM, 18, 5), (PALM, 1, 17), (PALM, 14, 29), (PALM, 41, 26),
    (HOME, 5, 9), (HUT, 13, 4), (HUT, 29, 18), (HUT, 37, 22),
    (RACK, 6, 4), (RACK, 21, 5), (FERN, 3, 14), (FERN, 10, 7), (FERN, 16, 15), (FERN, 11, 21), (FERN, 4, 19), (FERN, 2, 26), (FERN, 5, 30), (FERN, 13, 24 + 9), (FERN, 16, 35), (FERN, 4, 36), (FERN, 19, 9),
    (JAR, 11, 16), (JAR2, 12, 17), (JAR, 17, 10), (JAR2, 41, 29), (STONE, 5, 24), (STONE2, 13, 22), (STONE, 15, 34), (STONE2, 3, 33), (STONE2, 38, 32),
    (ROOF, 23, 13), (ROOF, 35, 4, 58), (HOME, 34, 9, 82), (HUT, 40, 9, 66), (ROOF, 26, 34, 50), (HUT, 30, 32, 74), (HOME, 39, 34, 96), (ROOF, 41, 4),
    (HOME, 20, 17, 86), (HUT, 25, 16, 70),
    (RAFT2, 25, 28), (RAFT, 28, 9), (RAFT3, 33, 33), (RAFT3, 42, 18),
    (CRATE, 33, 12), (CRATE2, 35, 19), (KEG, 28, 16), (KEG2, 32, 30), (CRATE, 30, 38), (KEG, 24, 38), (CRATE2, 39, 11), (KEG2, 43, 23), (KEG, 38, 3), (CRATE2, 21, 32), (CRATE, 36, 39),
)
# The pier: each square of it, west to east and then down to the far house.
PIER = [(x, z) for x in range(17, 37) for z in (25, 26)] + [(x, z) for x in (35, 36) for z in (27, 28)] + [(x, z) for x in (35, 36, 37) for z in (29, 30)]
MIXED, BLEND = [], []
BLENDS = 3


def seen(t, sources):
    """A tile as it is shown: colours, and where it is open."""
    if t[1][0] == 'mix':
        return MIXED[t[1][1]]
    p = pixels(t)
    pal = INK if t[1][0] == 'ground' else [mire(t[1], n, v) for n, v in enumerate(sources[t[1][0]].colours[t[1][1]])]
    return np.array(pal, float)[p], p > 0


def join(under, t, sources):
    """One tile lying on another. Where both show and their palettes differ, the pair waits for a palette of its own (`settle`)."""
    if not under or t[1][0] != 'mix' and (pixels(t) > 0).all():
        return t
    if under[1] == t[1] and t[1][0] != 'mix':
        return (np.where(pixels(t) > 0, pixels(t), pixels(under)).astype(np.uint8).tobytes(), t[1])
    (a, m), (b, k) = seen(under, sources), seen(t, sources)
    MIXED.append((np.where(k[..., None], b, a), m | k))
    return ((m | k).astype(np.uint8).tobytes(), ('mix', len(MIXED) - 1))


def settle(c):
    """Sort the joined tiles into a few palettes made for them: every tile into the one that comes nearest, each palette then made anew from its tiles."""
    from scipy.cluster.vq import kmeans2
    used = sorted({t[1][1] for l in range(2) for t in c.tiles[l].ravel() if t and t[1][0] == 'mix'})
    lit = {i: MIXED[i][0][MIXED[i][1]] for i in used}
    group = kmeans2(np.array([np.concatenate([lit[i].mean(0), lit[i].std(0)]) for i in used]), BLENDS, minit='++', seed=3)[1]
    near = lambda px, P: np.abs(px[:, None] - P[None]).sum(-1)
    for step in range(8):
        pals = []
        for g in range(BLENDS):
            px = [lit[i] for i, j in zip(used, group) if j == g] or [np.zeros((1, 3))]
            im = Image.fromarray(np.concatenate(px)[None].astype(np.uint8)).quantize(15, Image.Quantize.MEDIANCUT, kmeans=4, dither=0)
            pals.append(np.array((im.getpalette() + [0] * 45)[:45]).reshape(15, 3).astype(float))
        cost = np.array([[near(lit[i], P).min(1).mean() for P in pals] for i in used])
        group = cost.argmin(1)
    BLEND[:] = [[[0, 0, 0]] + [[int(v) & 248 for v in q] for q in P] for P in pals]
    Blend.colours = BLEND
    say = dict(zip(used, group))
    for l in range(2):
        for z, x in np.ndindex(c.tiles[l].shape):
            t = c.tiles[l][z, x]
            if t and t[1][0] == 'mix':
                (px, on), g = MIXED[t[1][1]], int(say[t[1][1]])
                c.tiles[l][z, x] = (np.where(on, near(px.reshape(-1, 3), pals[g]).argmin(1).reshape(8, 8) + 1, 0).astype(np.uint8).tobytes(), ('blend', g))
    print('joined tiles', len(used), 'mean colour error', round(float(cost.min(1).mean()), 1), 'worst', round(float(cost.min(1).max()), 1))


def sink(c, sources):
    """The foot of everything lies on the ground's own layer, or it would be drawn over whoever stands in front of it."""
    for x in range(W * 2):
        for foot in range(2, H * 2 - 1):
            if not c.tiles[1][foot, x] or c.tiles[1][foot + 1, x] or c.event[(foot + 1) // 2, x // 2] == 255 and c.event[min(H - 1, (foot + 2) // 2), x // 2] == 255:
                continue
            for z in (foot, foot - 1, foot - 2):
                if not c.tiles[1][z, x]:
                    break
                c.tiles[0][z, x] = join(c.tiles[0][z, x], c.tiles[1][z, x], sources)
                c.tiles[1][z, x] = None


def set_down(c, sources, thing, X, Z, sunk=None):
    """A whole thing with its box's corner on this square; with `sunk`, only its first so many pixels show above the water."""
    n, box, seed, erase, leaves = thing
    s = sources[n]
    other = {s.tile(l, x, z) for l in (1, 2) for z in range(box[1] * 2 - 1, box[3] * 2 + 1) for x in range(box[0] * 2 - 1, box[2] * 2 + 1) if s.tile(l, x, z) and s.tile(l, x, z)[1][1] == leaves}
    tiles = whole(s, box, [seed], erase, other=other)
    if sunk:
        k = np.arange(FAR)
        line = box[1] * 16 + sunk + np.round(1.2 * np.sin(k / 3.1) + .9 * np.sin(k / 1.7)).astype(int)
        for (l, x, z), t in list(tiles.items()):
            p = pixels(t) * (np.arange(z * 8, z * 8 + 8)[:, None] < line[x * 8:x * 8 + 8])
            if p.any():
                tiles[l, x, z] = (p.astype(np.uint8).tobytes(), t[1])
            else:
                del tiles[l, x, z]
    lay = lambda x, z, t: (z + (Z - box[1]) * 2, x + (X - box[0]) * 2, t)
    down = [lay(x, z, t) for (l, x, z), t in sorted(tiles.items())]
    if sunk:                                                        # the water breaks against it
        feet, mark = {}, {}
        for (l, x, z), t in tiles.items():
            for i in range(8):
                col = np.nonzero(pixels(t)[:, i])[0]
                if len(col):
                    feet[x * 8 + i] = max(feet.get(x * 8 + i, 0), z * 8 + int(col[-1]))
        for x, y in feet.items():
            if y > box[1] * 16 + sunk - 6:
                for k in (1, 2) if x % 7 < 5 else (1,):
                    mark.setdefault((x // 8, (y + k) // 8), []).append((x % 8, (y + k) % 8))
        for (x, z), dots in mark.items():
            p = np.zeros((8, 8), np.uint8)
            for i, j in dots:
                p[j, i] = INK.index([184, 176, 208])
            down.append(lay(x, z, (p.tobytes(), ('ground', 0))))
    for z, x, t in down:
        if 0 <= z < H * 2 and 0 <= x < W * 2:
            l = 0 if thing is FERN else 1                           # low leaves are walked over
            c.tiles[l][z, x] = join(c.tiles[l][z, x], t, sources)


def pier(c, sources):
    """Planks from the stilt inn's terrace, and its posts wherever the deck ends towards us."""
    s, deck = sources[144], set(PIER)
    boards = sources[129], ((17, 5), (18, 5), (16, 6), (17, 6))
    for x, z in PIER:
        a, b = boards[1][(x * 7 + z * 5 + x * z) % 4]
        for i in (0, 1):
            for j in (0, 1):
                c.tiles[0][z * 2 + j, x * 2 + i] = boards[0].tile(1, a * 2 + i, b * 2 + j)
        if (x, z + 1) not in deck and z + 1 < H:
            for i in (0, 1):
                for j in (0, 1):
                    t, q = s.tile(1, (5 + x % 4) * 2 + i, 14 + j), ((z + 1) * 2 + j, x * 2 + i)
                    if t:
                        c.tiles[0][q] = join(c.tiles[0][q], t, sources)


def village():
    sources = {n: Source(n) for n in (144, 129, 49, 91)}
    c = Canvas(W, H)
    k, wet = plan()
    ground(c, sources[144], k)
    pier(c, sources)
    for thing, X, Z, *sunk in THINGS:
        set_down(c, sources, thing, X, Z, *sunk)
    blocked(c, k)
    sink(c, sources)
    settle(c)
    return sources, c


EVENTS = {1: [(x, 41) for x in range(7, 11)], 2: [(9, 16)], 3: [(15, 10)], 4: [(31, 24)], 5: [(39, 28)]}


def blocked(c, k):
    """What stops the party, read off the picture: water, and whatever stands on a square."""
    c.event[:] = 0
    deck = set(PIER)
    for z in range(H):
        for x in range(W):
            cover = sum(float((pixels(t) > 0).mean()) for t in c.tiles[1][z * 2:z * 2 + 2, x * 2:x * 2 + 2].ravel() if t) / 4
            water = (k[z * 16:z * 16 + 16, x * 16:x * 16 + 16] >= FOAM).mean()
            if cover > .22 or water > .4 and (x, z) not in deck or z < 2 or x < 1 or z == H - 1:
                c.event[z, x] = 255
    for n, squares in EVENTS.items():
        for x, z in squares:
            c.event[z, x] = n


def picture(c, sources, name, k=2):
    b = sources[91]
    L = lambda k: INK if k[0] == 'ground' else BLEND[k[1]] if k[0] == 'blend' else [mire(k, n, v) for n, v in enumerate(sources[k[0]].colours[k[1]])]
    im = np.zeros((H * 16, W * 16, 3), np.uint8)
    for z in range(H * 2):
        for x in range(W * 2):
            for t in (b.tile(2, x % 8 + 8, z % 8), c.tiles[0][z, x], c.tiles[1][z, x]):
                if t:
                    p = pixels(t)
                    im[z * 8:z * 8 + 8, x * 8:x * 8 + 8][p > 0] = np.array(L(t[1]), np.uint8)[p][p > 0]
    im = Image.fromarray(im).resize((W * 16 * k, H * 16 * k), 0)
    im.save(name)
    a = np.array(im)
    for z, x in np.argwhere(c.event > 0):
        a[z * 16 * k + 6 * k:z * 16 * k + 10 * k, x * 16 * k + 6 * k:x * 16 * k + 10 * k] = (255, 0, 0) if c.event[z, x] == 255 else (0, 255, 0)
    Image.fromarray(a).save(name.replace('.png', '_walk.png'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    sources, c = village()
    print('palettes', sorted({str(t[1]) for l in range(2) for t in c.tiles[l].ravel() if t}))
    if args.png:
        picture(c, sources, args.png)
    if args.write:
        print(pack(c, 'fab_mirehaven', 'Field_FabMirehaven', 'Our own village, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/mirehaven.py',
                   (Ink, Blend, *sources.values()), sea=(sources[91], 2), recolour=mire, anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
