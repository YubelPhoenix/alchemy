#!/usr/bin/env python3
"""The Rift-Scar Trench (Zealandia): the hole where Alderwatch stood. Four ledges down one sheer wall, darker each time, and the lost river falling through all of them.
The plan is ours; the rock, the ledges' own ragged edges and the falling water are the Lost Age's Aqua Rock (map 148), in slate and violet night."""
import argparse
import colorsys
import numpy as np
from PIL import Image, ImageDraw
import deepberth as D
from deepberth import art, recolour

W, H = 64, 64; WIDE = 44                                               # the wall is forty-four wide; the rest is kept for the lamps' light
P = 16
# each ledge: its upper edge and its lower one, square by square, as (column, row) corners
LEDGES = [([(9, 6.4), (13, 4.6), (21, 5), (27, 5.4), (33, 4.4), (39, 6.6)], [(9, 7.6), (15, 9.8), (22, 8.6), (28, 8.4), (34, 10.4), (39, 8)]),       # the rim: Osk
          ([(3, 17.6), (7, 15.4), (15, 16.6), (22, 16), (29, 17.4), (36, 15.6), (40, 16.8)], [(3, 18.8), (8, 20.4), (16, 19), (23, 19.4), (30, 21.4), (37, 20), (40, 18.4)]),
          ([(2, 27.8), (7, 26.6), (14, 27.4), (20, 26.6), (28, 28.4), (34, 27), (42, 29.6)], [(2, 29), (7, 30.8), (12, 31.4), (21, 31.4), (27, 32), (36, 30.4), (42, 31)]),
          ([(2, 41.6), (8, 39), (17, 39.6), (24, 38.8), (32, 40.6), (38, 39.4), (42, 41)], [(2, 42.8), (9, 44.6), (18, 45.4), (26, 43.4), (34, 45.8), (42, 42.6)]),   # the drill camp
          ([(1, 23), (4, 21.9), (10, 22.8)], [(1, 24), (5, 25.3), (10, 24)])]                                                      # a shelf by itself: the Djinni
FLOOR = ([(1, 54), (6, 51.6), (14, 52.8), (22, 51.8), (30, 51), (38, 52.6), (43, 54.4)], [(1, 58), (7, 60.4), (14, 59.6), (20, 57.6), (27, 57.2), (33, 59.4), (39, 60.6), (43, 58.6)])    # the bottom, and the crack that runs all along it
FALL = (22, 25)                                                        # the river's columns
BRIDGES = [(21, 6), (21, 17), (21, 28), (21, 41), (21, 54)]
LADDERS = [(34, 9, 17), (12, 19, 28), (36, 29, 41), (12, 44, 53), (5, 24, 28)]       # column, and the rows it joins
CREASES = ((2, 0, 19), (30, 8, 19), (13, 18, 30), (38, 19, 30), (28, 30, 42), (6, 42, 57), (15, 0, 7), (37, 42, 57), (12, 30, 42))    # where the wall folds in: column, from row, to row
STREAKS = ((10, 8, 18), (26, 18, 30), (33, 30, 42), (19, 43, 57), (41, 0, 18), (3, 29, 43), (28, 43, 56))


LEVELS = (1., .92, .84, .76, .7, .66)
def dusk():
    """How dark it is: one step darker under every ledge. The step runs along the ledge's own far edge, where nobody sees it, and past its ends it follows the rock's rows of stones."""
    X = np.arange(W * P); Z = np.arange(H * P)[:, None]; n = np.zeros((H * P, W * P), int)
    for upper, lower in LEDGES[:4] + [FLOOR]: n += Z > edge(upper, X) - 9 + np.where((X < upper[0][0] * P) | (X > upper[-1][0] * P), 10 * np.sin(X / 9.), 0)
    return np.array(LEVELS)[n]


def night(z): return np.interp(z, (0, 5, 17, 28, 41, 53, 64), (1., .97, .89, .81, .74, .68, .66))


def slate(h, l, s):
    if .10 < h < .19 and s > .35: return (.66, (.70 + (l - .70) * 1.9) * .62, .17) if l > .45 else (.66, l * .55, .19)      # the pale ground: wet slate
    if .46 < h < .56 and s > .35: return (.71, l * .62 + .06, .34)                                     # the river, violet by moonlight
    return (.68 if l < .35 else .64, l * .60, .16)                                                     # the rock


SRC = {}
def src():
    if not SRC:
        raw = art(148, (0, 0, 60, 60)); a = raw[..., :3].astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
        SRC.update(raw=raw, sand=(r > 190) & (g > 150) & (b < 160) & (r > b + 60), col=recolour(raw, slate))
    return SRC


def rock():
    """One stretch of the wall that meets itself on every side."""
    return src()['col'][96:160, 545:609, :3]


def edge(points, X):
    return np.interp(X, [p[0] * P for p in points], [p[1] * P for p in points])


def profile(kind):
    """The ragged edge of one of the source's own ledges: for each pixel column, where it runs, and a strip of what is drawn there."""
    s = src(); x0, x1, z0, z1 = 16 * 16 + 4, 23 * 16 - 4, 23 * 16, 29 * 16; m = s['sand'][z0:z1, x0:x1]; cols = []
    for i in range(m.shape[1]):
        ys = np.nonzero(m[:, i])[0]
        if len(ys) < 12: continue
        y = ys.min() if kind == 'top' else ys.max(); cols.append((z0 + y, x0 + i))
    mid = np.median([c[0] for c in cols]); return [(c[0], c[1], np.clip(c[0] - mid, -5, 5)) for c in cols]


def bounce(i, n):
    """Along a strip and back again, so that it never jumps."""
    i %= 2 * n - 2; return i if i < n else 2 * n - 2 - i


def compose(lit=(), bridges=True, boards=True):
    s = src(); im = np.zeros((H * P, W * P, 4), np.uint8); im[..., 3] = 255; r = rock(); w = WIDE * P
    im[:, :w, :3] = np.tile(r, (H * P // 64 + 1, w // 64 + 1, 1))[:H * P, :w]
    fold(im, CREASES, 768, 48); fold(im, STREAKS, 672, 16)
    ground = np.zeros((H * P, W * P), bool); tops, foots = profile('top'), profile('foot')
    sand = s['col'][408:424, 328:360, :3]                               # the plain ground, which meets itself on every side
    strips = []
    for n, (upper, lower) in enumerate(LEDGES + [FLOOR]):
        x0, x1 = int(upper[0][0] * P), int(upper[-1][0] * P)
        for X in range(x0, x1):
            t = tops[bounce(X * (1 if n % 2 else 1) + n * 53, len(tops))]; end = min(1, (X - x0 + 1) / 14, (x1 - X) / 14); y0 = int(edge(upper, X) + t[2] + (1 - end) * 9)
            if lower:
                f = foots[bounce(X + 37 + n * 71, len(foots))]; y1 = int(edge(lower, X) + f[2] - (1 - end) * 9)
            else: f, y1 = None, H * P
            if y1 - y0 < 6: continue
            ground[y0:y1, X] = True; yy = np.arange(y0, y1); im[yy, X, :3] = sand[yy % 16, X % 32]
            strips.append((X, y0, t, y1, f))
    for X, y0, t, y1, f in strips:                                     # then the edges themselves, over both
        im[max(0, y0 - 5):y0 + 6, X, :3] = s['col'][t[0] - 5:t[0] + 6, t[1], :3][max(0, 5 - y0):]
        if f: im[y1 - 8:y1 + 9, X, :3] = s['col'][f[0] - 8:f[0] + 9, f[1], :3]
    furnish(im)
    im[:, :w, :3] = (im[:, :w, :3] * dusk()[:, :w, None]).astype(np.uint8)
    crack(im, ground); river(im, ground)
    if bridges:
        for x, z in BRIDGES:
            a = np.zeros_like(im); bridge(a, x, z); m = a[..., :3].any(-1); im[m, :3] = a[m, :3] * night(z)
    for x, z0, z1 in LADDERS:                                           # the ladders stay plain to see all the way down
        a = np.zeros_like(im); ladder(a, x, z0, z1); m = a[..., :3].any(-1); im[m, :3] = a[m, :3] * min(1, 1.25 * night(z1))
    for q in BOARDS if boards else (): board(im, *q)
    for n, (x, z) in enumerate(LAMPS): lamp(im, x, z, n in lit, n == CAGED)
    return im, ground


def crack(im, ground):
    """Below the last ground the rock goes on down, and what light there is comes from under it."""
    z0 = int(edge(FLOOR[1], np.arange(WIDE * P)).min()) - 8; a = im[z0:, :WIDE * P, :3]; Z, X = np.mgrid[:a.shape[0], :a.shape[1]]; low = edge(FLOOR[1], np.arange(WIDE * P))[X] - z0
    d = np.clip((Z - low - 6) / 70, 0, 1)[..., None]; dark = ~ground[z0:, :WIDE * P]; v = a.astype(float).mean(-1, keepdims=True); glow = v * np.array([1.25, .72, 1.95]) * (.75 + 1.1 * d); m = dark & (d[..., 0] > 0)
    a[m] = np.clip(a * (1 - d) + glow * d, 0, 255)[m] // 8 * 8


def fold(im, places, x, w):
    """Other stretches of the same wall, from one ledge to the next, so that it does not repeat like wallpaper. Each is joined along the line where the two are most alike."""
    b = 12
    for c, z0, z1 in places:
        X = c * P; t = np.tile(src()['col'][96:160, x - b:x + w + b, :3], (z1 - z0, 1, 1))[(z0 * P) % 64:][:(z1 - z0) * P].astype(int); old = im[z0 * P:z1 * P, max(0, X - b):X + w + b, :3].astype(int)
        if X < b: t = t[:, b - X:]
        new = np.ones(t.shape[:2], bool); n = t.shape[1]
        for side in (0, 1):
            if not side and X < b: continue
            k = 2 * b; e = np.abs(t - old).sum(-1); e = e[:, :k] if not side else e[:, n - k:]; cost = e.astype(float)
            for y in range(1, len(cost)): p = np.pad(cost[y - 1], 1, constant_values=1e9); cost[y] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
            u = int(cost[-1].argmin())
            for y in range(len(cost) - 1, -1, -1):
                if y < len(cost) - 1: lo = max(0, u - 1); u = lo + int(cost[y, lo:u + 2].argmin())
                if side: new[y, n - k + u:] = False
                else: new[y, :u] = False
        im[z0 * P:z1 * P, max(0, X - b):X + w + b, :3][new] = t[new]


FRAMES = 8
D.TEXTURE['pool'] = (160, (18, 14), .71, .33, .24)                      # the rippled water of the market and the locks, a little darker down here
SPRAY = np.array([(48, 32, 88), (64, 48, 112), (80, 64, 136), (104, 80, 160), (128, 104, 184), (168, 144, 216)], np.uint8)
def falling(k):
    """Four squares of the falling water by one, k frames on: the source's own streaks, dark to bright in violet, two pixels lower each time."""
    a = src()['raw'][22 * 16:23 * 16, 51 * 16:54 * 16, :3]; l = a.astype(int) @ (30, 59, 11); shade = sorted(set(l.ravel().tolist())); return np.roll(SPRAY[np.searchsorted(shade, l)], 2 * k, 0)


def water(ground, k):
    """The whole river, k frames on, and which of it falls. Its landings stand on whole tiles, so that one set of moving tiles serves them all."""
    s, x0 = src(), FALL[0] * P; raw = s['raw'][..., :3]; blue = {tuple(c) for c in raw[22 * 16:23 * 16, 51 * 16:54 * 16].reshape(-1, 3).tolist()}; on = ground[:, x0 + 24]; fall = np.tile(falling(k), (H, 1, 1)); out = fall.copy(); moves = np.ones(H * P, bool)
    pool = np.tile(D.texture('pool'), (H, 3, 1))
    turns = np.nonzero(np.diff(on.astype(int)))[0]; tops = [int(round((y + 1) / 8)) * 8 for y in turns if on[y + 1]]; foots = [int(round((y + 1) / 8)) * 8 for y in turns if not on[y + 1]]
    for a, b in zip(tops, foots): out[a:b] = pool[a:b]; moves[a:b] = False
    for at, (z0, z1), up in [(t, (13 * 16, 14 * 16 + 8), 8) for t in tops] + [(t, (18 * 16, 19 * 16 + 8), 16) for t in foots]:
        art_, y = raw[z0:z1, 51 * 16:54 * 16], at - up; n = len(art_); wet = np.array([tuple(c) in blue for c in art_.reshape(-1, 3).tolist()]).reshape(n, 48); still = s['col'][z0:z1, 51 * 16:54 * 16, :3] * .72
        flat = np.array([tuple(c) == tuple(raw[15 * 16 + 4, 51 * 16 + 4]) for c in art_.reshape(-1, 3)]).reshape(n, 48); rows = np.arange(n)[:, None]; low = rows > up + 4 if up and at in tops else rows < 0
        got = np.where(wet[..., None], fall[y:y + n], still); got = np.where((flat & low)[..., None], pool[y:y + n], got); got = np.where((flat & (at in foots) & (rows < 13))[..., None], pool[y:y + n], got); dirt = (art_[..., 0].astype(int) > art_[..., 2].astype(int) + 40) & (rows > 4); got = np.where((dirt & (at in tops))[..., None], pool[y:y + n], got); out[y:y + n] = got; moves[y:y + n] = True
    return out.astype(np.uint8), moves


def river(im, ground):
    x0, x1 = FALL[0] * P, FALL[1] * P; tops = profile('top'); n = len(tops); was = im[:, x0:x1].copy(); a, moves = water(ground, 0); im[:, x0:x1, :3] = a
    for y in np.nonzero(~moves)[0]:                                     # a pool's banks are as ragged as the ledges are
        a, b = (int(np.clip(4 + tops[bounce(y + k, n)][2], 0, 8)) for k in (0, 91))
        if a: im[y, x0:x0 + a] = was[y, :a]
        if b: im[y, x1 - b:x1] = was[y, -b:]
        for u in (x0 + a, x1 - b - 1): im[y, u, :3] = im[y, u, :3] * .55


def plank(h, l, s): return (.07, l * .60, .24)
def bridge(im, x, z):
    """The planks of the Lost Age's landing stage (map 134), laid low across the river: two squares deep, and no legs, for the water is level with the ground."""
    a = recolour(art(134, (8, 14, 12, 17)), lambda h, l, s: plank(h, l, s) if h < .14 else None); a = np.concatenate([a, a[:, 16:32]], 1); a = np.concatenate([a[:16], a[:16], a[16:20]]); a[-4:] = a[14:15]; a[-4:, :, :3] = a[-4:, :, :3] * .5; a[-4:, :, 3] = 255; m = a[..., 3] > 0; im[z * P:z * P + a.shape[0], x * P:x * P + a.shape[1], :3][m] = a[..., :3][m]


def ladder(im, x, z0, z1):
    """The ladder of map 251, as long as it has to be: its upper rungs again and again, and its foot once."""
    raw = art(251, (8, 22, 9, 24)); c = raw[..., :3].astype(int); a = recolour(raw, lambda h, l, s: (.08, l * .8, .3)); a[(c.max(-1) - c.min(-1)) < .56 * c.max(-1)] = 0
    over(im, np.concatenate([a[:16]] * (z1 - z0 - 1) + [a[16:]]), x * P, z0 * P)


# Lamps: ledge 2, one at each end; ledge 3, by the boards, and the one in a cage; the camp, the far one, and the one by the boards.
LAMPS = [(9, 18), (38, 17), (8, 29), (17, 28), (39, 40), (15, 42)]; CAGED = 3
BOARDS = [(5, 28), (12, 44)]                                           # what the drill crew nailed shut: the foot of the ladder to the shelf, and the head of the last one
SPARE = 44                                                             # from this column on, the ground round each lamp with the lamp lit, 5 by 5


def lamp_art():
    from weighhouse import Room, alone, piece
    return alone(piece(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))


def lamp(im, x, z, on, caged):
    """The Lost Age's lamp (map 252), cold or burning; what it lights is drawn as the game draws lamplight, in rings."""
    a = lamp_art().copy(); X, Z = x * P + 8, z * P + 8
    if on:
        z0, x0 = Z - 40, X - 40; b = im[z0:z0 + 80, x0:x0 + 80, :3].astype(float); zz, xx = np.mgrid[:80, :80]; d = np.hypot(xx - 40, (zz - 40) * 1.1)
        for far, k in ((39, (1.35, 1.2, 1.)), (28, (1.25, 1.15, .95)), (17, (1.2, 1.12, .9))): b[d < far] *= k
        im[z0:z0 + 80, x0:x0 + 80, :3] = np.minimum(248, b).astype(np.uint8)
    else: a[..., :3] = (a[..., :3].mean(-1, keepdims=True) * np.array([.62, .64, .78])).astype(np.uint8)
    over(im, a, X - a.shape[1] // 2, Z + 6 - a.shape[0])
    if caged: g = recolour(art(251, (8, 22, 9, 23)), lambda h, l, s: (.62, l * .5, .1)); g[(art(251, (8, 22, 9, 23))[..., 0].astype(int) - art(251, (8, 22, 9, 23))[..., 2]) < 100] = 0; over(im, g, X - 8, Z - 8)


def board(im, x, z, wide=2):
    """A length of the landing stage's planks, nailed across."""
    a = recolour(art(134, (8, 14, 12, 15)), lambda h, l, s: plank(h, l * .8, s) if h < .14 else None); a = np.concatenate([a] * 2, 1)[:, 16:16 + wide * P]
    for dz in (-9, 3): over(im, a[:10], x * P - 8, z * P + dz)


def over(im, a, X, Z):
    h, w = a.shape[:2]; m = a[..., 3] > 0; im[Z:Z + h, X:X + w, :3][m] = a[..., :3][m]


def paving(h, l, s): return (.62, l * .66, .15) if .48 < h < .72 and l > .2 else None
def ruin(h, l, s): return (.64, l * .55, .15) if .5 < h < .76 else (.6, .1, .2) if l < .17 else None
def goods(h, l, s): return (.08, l * .62, .28) if h < .14 and l < .56 and s > .12 or l < .15 else (.62, l * .55, .2) if .5 < h < .72 else None
def boulder(h, l, s): return (.66, l * .55, .13) if l < .55 or s < .3 else None
# what stands about: (piece, square), each a real one of the Lost Age's
STREET = [((6, 18, 17, 20), 3, 55), ((6, 18, 11, 20), 11, 55)]
WALLS = [((3, 29, 6, 32), 4, 56), ((12, 30, 17, 33), 33, 55), ((21, 30, 24, 33), 39, 55)]
BARREL, JAR, LOGS, ROCKS = (251, (4, 25, 5, 26), goods), (251, (3, 26, 4, 27), ruin), (251, (3, 25, 4, 26), goods), (251, (30, 26, 32, 28), boulder)
THINGS = [(BARREL, 14, 5), (LOGS, 15, 5), (JAR, 12, 6),                                                             # Osk's corner
          (D.CRATE, 28, 40), (D.CRATE, 31, 41), (D.CRATE, 32, 41), (D.CRATE, 31, 42), (BARREL, 34, 41), (BARREL, 35, 42), (D.CRATE, 5, 41), (JAR, 7, 41), (LOGS, 37, 43), (BARREL, 2, 23),   # the drill camp
          (ROCKS, 6, 16), (ROCKS, 33, 27), (ROCKS, 17, 54), (ROCKS, 28, 53), (JAR, 9, 58), (BARREL, 36, 59)]
PEBBLES = ((0, 26, 8), (1, 14, 8), (0, 36, 8), (1, 31, 19), (0, 35, 18), (1, 16, 17), (0, 6, 19), (1, 10, 30), (0, 19, 30), (0, 28, 30), (1, 38, 30), (0, 25, 42), (1, 10, 43), (0, 19, 43), (1, 33, 44), (0, 40, 42),
           (1, 19, 53), (0, 5, 53), (1, 31, 56), (0, 36, 53), (0, 15, 57), (1, 7, 23))
def furnish(im):
    for kind, x, z in PEBBLES:                                          # two of the source's own small stones: flat enough to walk over
        zz, xx, h, w = ((410, 290, 16, 16), (406, 274, 9, 14))[kind]; a = src()['col'][zz:zz + h, xx:xx + w].copy(); a[src()['sand'][zz:zz + h, xx:xx + w]] = 0; over(im, D.lone(a), x * P, z * P + 2)
    for box, x, z in STREET: over(im, recolour(art(251, box), paving), x * P, z * P)
    for box, x, z in WALLS: over(im, D.lone(recolour(art(251, box), ruin)), x * P, z * P)
    for t, x, z in THINGS: over(im, D.thing(t), x * P, z * P)


# ---------------------------------------------------------------- where the party can walk
START = (30, 7); OIL = (2, 23)                                          # the barrel on the shelf: oil for the lamp in the cage
TOP, FOOT = 10, 20                                                      # behaviours: the head of ladder n, and its foot


def solid():
    """Every square that something stands on, from the pieces themselves."""
    global PEBBLES; a = np.zeros((H * P, W * P, 4), np.uint8)
    flat = STREET[:], PEBBLES; STREET.clear(); PEBBLES = (); furnish(a); STREET.extend(flat[0]); PEBBLES = flat[1]; m = a[..., :3].any(-1)
    return {(x, z) for z, x in np.ndindex(H, W) if m[z * P:z * P + P, x * P:x * P + P].mean() > .12} | set(LAMPS)


GROUND = [None]
def hold(im):
    """The picture without its moving water, whose tiles are counted apart."""
    a = im.copy(); x0 = FALL[0] * P; one = water(GROUND[0], 0)[0]
    for z, x in np.ndindex(H * 2, (FALL[1] - FALL[0]) * 2):
        q, p = np.s_[z * 8:z * 8 + 8, x * 8:x * 8 + 8], np.s_[z * 8:z * 8 + 8, x0 + x * 8:x0 + x * 8 + 8]
        if (a[p][..., :3] == one[q]).all(): a[p] = 0
    return a


def layers():
    im, ground = compose(); GROUND[0] = ground; ev = np.full((H, W), 255); stop = solid()
    for z, x in np.ndindex(H, WIDE):
        if ground[z * P + 5:z * P + 13, x * P + 2:x * P + 14].all() and not FALL[0] <= x < FALL[1] and (x, z) not in stop: ev[z, x] = 0
    for x, z in BRIDGES: ev[z:z + 2, x:x + 5] = 0
    for n, (x, z0, z1) in enumerate(LADDERS):
        assert 0 in (ev[z0, x - 1], ev[z0, x + 1], ev[z0 - 1, x]) and 0 in (ev[z1, x - 1], ev[z1, x + 1], ev[z1 + 1, x]), (n, ev[z0 - 1:z0 + 2, x - 1:x + 2], ev[z1 - 1:z1 + 2, x - 1:x + 2]); ev[z0:z1, x] = 255; ev[z0, x] = TOP + n; ev[z1, x] = FOOT + n
    for n, (x, z) in enumerate(LAMPS): ev[z, x] = 40 + n
    ev[OIL[1], OIL[0]] = 47
    return im, ev


def reach(ev, start=START, boards=False):
    seen, todo = {start}, [start]
    while todo:
        x, z = todo.pop(); near = [(x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)]; e = int(ev[z, x])
        if TOP <= e < TOP + 9: near.append((LADDERS[e - TOP][0], LADDERS[e - TOP][2]))
        if FOOT <= e < FOOT + 9: near.append((LADDERS[e - FOOT][0], LADDERS[e - FOOT][1]))
        for q in near:
            if q in seen or not (0 <= q[0] < W and 0 <= q[1] < H): continue
            v = int(ev[q[1], q[0]])
            if (v == 0 or TOP <= v < 30) and (boards or q not in BOARDS): seen.add(q); todo.append(q)
    return seen


D.W, D.H = W, H                                                       # what is borrowed from Deep Berth measures by this map


def lay(im, a, box, to):
    x, z, w, h = box; im[to[1] * P:(to[1] + h) * P, to[0] * P:(to[0] + w) * P] = a[z * P:(z + h) * P, x * P:(x + w) * P]


class Fall:
    n, colours = 'fall', []


def flow(c, im, ground):
    """The falling water as tiles of its own that the game swaps for the next ones: gives the canvas the first picture and returns every picture of them, in order."""
    x0 = FALL[0] * P; strips = [water(ground, k)[0] for k in range(FRAMES)]; kinds, first = {}, []
    every = np.concatenate([a.reshape(-1, 3) for a in strips]); rock = Image.fromarray(np.array([c for c in every if not (SPRAY == c).all(-1).any()] or [[0, 0, 0]], np.uint8)[None]).quantize(9, Image.Quantize.MAXCOVERAGE, kmeans=3, dither=0)
    pal = np.concatenate([SPRAY, (np.array((rock.getpalette() + [0] * 27)[:27]).reshape(9, 3) // 8 * 8)]).astype(int); Fall.colours = [[[0, 0, 0]] + pal.tolist()]
    index = lambda a: (np.abs(a[:, :, None].astype(int) - pal).sum(-1).argmin(-1) + 1).astype(np.uint8)
    for z, x in np.ndindex(H * 2, (FALL[1] - FALL[0]) * 2):
        q = np.s_[z * 8:z * 8 + 8, x * 8:x * 8 + 8]; t = [a[q] for a in strips]
        if not (im[z * 8:z * 8 + 8, x0 + x * 8:x0 + x * 8 + 8, :3] == t[0]).all(): continue
        still = all((t[0] == u).all() for u in t)
        if still: c.tiles[0][z, FALL[0] * 2 + x] = (np.ascontiguousarray(index(t[0])).tobytes(), ('fall', 0)); continue      # still water, in the river's own colours
        key = tuple(np.ascontiguousarray(index(u)).tobytes() for u in t)
        for side in (key, tuple(np.ascontiguousarray(np.frombuffer(u, np.uint8).reshape(8, 8)[:, ::-1]).tobytes() for u in key)):
            if side in kinds: break
        else: kinds[key] = len(kinds); first.append((key[0], ('fall', 0)))
        c.tiles[0][z, FALL[0] * 2 + x] = (key[0], ('fall', 0))
    assert len({min(np.ascontiguousarray(np.frombuffer(k[0], np.uint8).reshape(8, 8)[::a, ::b]).tobytes() for a in (1, -1) for b in (1, -1)) for k in kinds}) == len(kinds), 'two moving tiles begin alike'
    return first, list(kinds)


def moving(kinds):
    """The pictures, and the list that tells the game when to show which."""
    from tla_import import MAPS
    f = MAPS / 'fab_trench/tiles_d.png'; im = Image.open(f); a = np.zeros((128, 256), np.uint8); n = len(kinds); rows = ['channel\t0x0']; assert n * FRAMES <= 512
    for k in range(FRAMES):
        for i, key in enumerate(kinds): at = k * n + i; a[at // 32 * 8:at // 32 * 8 + 8, at % 32 * 8:at % 32 * 8 + 8] = np.frombuffer(key[k], np.uint8).reshape(8, 8)
        rows.append(f'frame\t0x{0x600 + k * n:x}\t{n}\t0x1\t4')
    out = Image.fromarray(a, 'P'); out.putpalette(im.getpalette()); out.save(f); (MAPS / 'fab_trench/tileset_anims.tsv').write_text('\n'.join(rows + ['jump\t0', 'end']) + '\n')


def precious(im):
    """Tiles that must stay as they are: the plain ground, which is under everybody's feet, and what is left of the street."""
    t = im.reshape(H * 2, 8, W * 2, 8, 4).swapaxes(1, 2); from collections import Counter
    many = [n for n, k in Counter(t[z, x].tobytes() for z, x in np.ndindex(H * 2, WIDE * 2) if GROUND[0][z * 8:z * 8 + 8, x * 8:x * 8 + 8].all()).most_common(60) if k > 5]
    whole = [(x, z, 1, 1) for t, x, z in THINGS if t is not ROCKS] + [(x, z - 1, 1, 2) for x, z in LAMPS] + [(SPARE + 5 * (n % 3) + 2, 5 * (n // 3) + 1, 1, 2) for n in range(len(LAMPS))]
    many += [t[z, x].tobytes() for X, Z, w, h in whole for z in range(Z * 2, (Z + h) * 2) for x in range(X * 2, (X + w) * 2)]
    return set(many) | {t[z, x].tobytes() for (x0, z0, x1, z1), X, Z in STREET for z in range(Z * 2, (Z + z1 - z0) * 2) for x in range(X * 2, (X + x1 - x0) * 2)}


def tiles64(low):
    return D.tiles(low, np.zeros_like(low), rows=13)


def walls_everywhere():
    """A pushed thing reads its ground from the overhead layer's part of the grid: the same walls again in every part."""
    from tla_import import MAPS
    f = MAPS / 'fab_trench/map.txt'; head, *rows = f.read_text().rstrip('\n').split('\n'); g = [[c.split(':') for c in r.split()] for r in rows]
    for z, x in np.ndindex(128, 128): g[z][x][1:] = g[z % 64][x % 64][1:]
    f.write_text(head + '\n' + ''.join(' '.join(':'.join(c) for c in r) + '\n' for r in g))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png', required=True); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); im, ev = layers()
    pic = Image.fromarray(im[..., :3]).resize((W * 32, H * 32), 0); pic.save(a.png); d = ImageDraw.Draw(pic, 'RGBA'); got, more = reach(ev), reach(ev, boards=True)
    for z, x in np.ndindex(H, W):
        v = int(ev[z, x])
        if v != 255: d.rectangle((x * 32, z * 32, x * 32 + 31, z * 32 + 31), fill=(0, 255, 0, 70) if (x, z) in got else (80, 160, 255, 90) if (x, z) in more else (255, 0, 0, 120) if v == 0 else (255, 210, 0, 130)); v and d.text((x * 32 + 8, z * 32 + 8), str(v), fill='white')
    pic.save(a.png.replace('.png', '_walk.png')); print('never reached:', sorted((int(x), int(z)) for z, x in np.argwhere(ev == 0) if (x, z) not in more))
    if a.write:
        from tla_pieces import Canvas, pack
        shut = ev.copy()
        for x, z in BOARDS: shut[z, x] = 46
        for x, z in LAMPS: shut[z, x] = ev[z, x]
        shut[:, SPARE:] = 255; lit = compose(lit=range(len(LAMPS)))[0]; bare = compose(boards=False)[0]
        wet = im.copy()
        for n, (x, z) in enumerate(LAMPS): lay(im, lit, (x - 2, z - 2, 5, 5), (SPARE + 5 * (n % 3), 5 * (n // 3))); lay(im, wet, (x - 2, z - 2, 5, 5), (SPARE + 5 * (n % 3), 12 + 5 * (n // 3)))
        for n, (x, z) in enumerate(LAMPS):                              # the ground goes with the picture
            for row in (0, 12): shut[row + 5 * (n // 3):row + 5 * (n // 3) + 5, SPARE + 5 * (n % 3):SPARE + 5 * (n % 3) + 5] = shut[z - 2:z + 3, x - 2:x + 3]
        for n, (x, z) in enumerate(BOARDS): lay(im, bare, (x - 1, z - 1, 3, 2), (SPARE + 4 * n, 10)); shut[10:12, SPARE + 4 * n:SPARE + 4 * n + 3] = shut[z - 1:z + 1, x - 1:x + 2]; shut[11, SPARE + 4 * n + 1] = ev[z, x]
        wet = im.copy(); im[(im[..., :3] == 0).all(-1)] = 0; dry = hold(im); low = D.fewer(dry, 972, keep=precious(dry)); c = Canvas(W, H); c.event = shut; c.tiles = tiles64(low); first, kinds = flow(c, wet, GROUND[0]); print('moving tiles', len(kinds))
        for z, x in np.argwhere((shut >= 40) & (shut < 100)): c.shape[z][x] = (0, 16, 0, 0)
        print(pack(c, 'fab_trench', 'Field_FabTrench', 'Our own hole in the ground, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/trench.py', (D.Mixed, Fall, D.source(148)), anims='games/tbs/src/map/fab_trench/tileset_anims.script.lz', split=True, first=first)); walls_everywhere(); moving(kinds)
