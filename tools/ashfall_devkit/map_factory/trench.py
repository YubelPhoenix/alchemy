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
          ([(6, 27), (14, 27.6), (20, 26.6), (28, 28.4), (34, 27), (42, 29.6)], [(6, 28.4), (12, 31.2), (21, 31.4), (27, 32), (36, 30.4), (42, 31)]),
          ([(2, 41.6), (8, 39), (17, 39.6), (24, 38.8), (32, 40.6), (38, 39.4), (42, 41)], [(2, 42.8), (9, 44.6), (18, 45.4), (26, 43.4), (34, 45.8), (42, 42.6)]),   # the drill camp
          ([(3, 24.4), (5, 23.6), (10, 24.2)], [(3, 25.4), (6, 26), (10, 25.4)])]                                                      # a shelf by itself: the Djinni
FLOOR = [(1, 57), (6, 54.4), (14, 55.6), (22, 54.6), (30, 53.8), (38, 55.4), (43, 57.4)]    # the bottom: open ground from here down
FALL = (22, 25)                                                        # the river's columns
BRIDGES = [(21, 6), (21, 17), (21, 28), (21, 41)]
LADDERS = [(34, 9, 17), (8, 19, 28), (36, 29, 41), (12, 44, 56), (5, 25, 28)]       # column, and the rows it joins
CREASES = ((2, 0, 14), (30, 9, 26), (14, 21, 40), (39, 30, 52), (27, 33, 54), (6, 43, 56), (17, 0, 6))    # where the wall folds in: column, from row, to row
STREAKS = ((10, 9, 16), (26, 20, 28), (33, 32, 40), (19, 46, 55), (41, 6, 16), (3, 31, 41))


def night(z):
    """How dark a row is: there is light at the top, and none at the bottom."""
    return np.interp(z, (0, 10, 24, 38, 52, 64), (1., .92, .74, .58, .46, .42))


def slate(h, l, s):
    if .10 < h < .19 and s > .35: return (.62, l * .62, .10) if l > .45 else (.66, l * .55, .14)      # the pale ground: wet slate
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


def compose(bridges=True):
    s = src(); im = np.zeros((H * P, W * P, 4), np.uint8); im[..., 3] = 255; r = rock(); w = WIDE * P
    im[:, :w, :3] = np.tile(r, (H * P // 64 + 1, w // 64 + 1, 1))[:H * P, :w]
    fold(im, CREASES, 768, 48); fold(im, STREAKS, 672, 16)
    ground = np.zeros((H * P, W * P), bool); tops, foots = profile('top'), profile('foot')
    sand = s['col'][25 * 16 + 4:26 * 16 + 12, 17 * 16:22 * 16, :3]
    strips = []
    for n, (upper, lower) in enumerate(LEDGES + [(FLOOR, None)]):
        x0, x1 = int(upper[0][0] * P), int(upper[-1][0] * P)
        for X in range(x0, x1):
            t = tops[bounce(X * (1 if n % 2 else 1) + n * 53, len(tops))]; end = min(1, (X - x0 + 1) / 14, (x1 - X) / 14); y0 = int(edge(upper, X) + t[2] + (1 - end) * 9)
            if lower:
                f = foots[bounce(X + 37 + n * 71, len(foots))]; y1 = int(edge(lower, X) + f[2] - (1 - end) * 9)
            else: f, y1 = None, H * P
            if y1 - y0 < 6: continue
            ground[y0:y1, X] = True; yy = np.arange(y0, y1); im[yy, X, :3] = sand[(yy + X // 40 * 5) % sand.shape[0], X % sand.shape[1]]
            strips.append((X, y0, t, y1, f))
    for X, y0, t, y1, f in strips:                                     # then the edges themselves, over both
        im[max(0, y0 - 5):y0 + 6, X, :3] = s['col'][t[0] - 5:t[0] + 6, t[1], :3][max(0, 5 - y0):]
        if f: im[y1 - 8:y1 + 9, X, :3] = s['col'][f[0] - 8:f[0] + 9, f[1], :3]
    river(im, ground)
    for x, z0, z1 in LADDERS: ladder(im, x, z0, z1)
    if bridges:
        for x, z in BRIDGES: bridge(im, x, z)
    y = np.arange(H * P) / P; im[:, :w, :3] = (im[:, :w, :3] * night(y)[:, None, None]).astype(np.uint8)
    return im, ground


def fold(im, places, x, w):
    for c, z0, z1 in places:                                           # other stretches of the same wall, over its whole height, so that it does not repeat like wallpaper
        t = src()['col'][96:160, x:x + w, :3]; im[z0 * P:z1 * P, c * P:c * P + w, :3] = np.tile(t, (z1 - z0, 1, 1))[(z0 * P) % 64:][:(z1 - z0) * P]


def river(im, ground):
    s = src()['col']; x0, x1 = FALL[0] * P, FALL[1] * P; fall = s[19 * 16:35 * 16, 51 * 16:54 * 16, :3]; pool = s[15 * 16:16 * 16, 51 * 16:54 * 16, :3]
    for y in range(int(FLOOR[2][1] * P) + 8):
        on = ground[y, x0 + 24]; im[y, x0:x1, :3] = pool[y % 16] if on else fall[y % 64]
    lip, foot = s[18 * 16 - 4:18 * 16 + 14, 51 * 16:54 * 16, :3], s[13 * 16 + 4:14 * 16 + 6, 51 * 16:54 * 16, :3]
    for y in np.nonzero(np.diff(ground[:, x0 + 24].astype(int)))[0]:
        if ground[y + 1, x0 + 24]: im[max(0, y - 9):y + 9, x0:x1, :3] = foot[max(0, 9 - y):18]
        else: im[y - 7:y + 11, x0:x1, :3] = lip
    z = int(FLOOR[2][1] * P) + 8                                        # it runs out over the floor and into the crack
    for y in range(z, H * P - 40): im[y, x0:x1, :3] = pool[y % 16]


def plank(h, l, s): return (.07, l * .60, .24)
def bridge(im, x, z):
    """The Lost Age's own landing stage (map 134), across the river."""
    a = recolour(art(134, (8, 14, 12, 17)), lambda h, l, s: plank(h, l, s) if h < .14 else None); a = np.concatenate([a, a[:, 16:32]], 1); m = a[..., 3] > 0; im[z * P:z * P + a.shape[0], x * P:x * P + a.shape[1], :3][m] = a[..., :3][m]


def ladder(im, x, z0, z1):
    """The ladder of map 163, as long as it has to be."""
    a = recolour(art(163, (8, 12, 9, 15)), lambda h, l, s: (.05, l * .9, .22) if (h > .9 or h < .06) and s > .25 else None); ys = np.nonzero((a[..., 3] > 0).any(1))[0]; a = a[ys[0]:ys[-1] + 1]; n = 12
    for y in range(z0 * P, z1 * P + 8):
        k = min(y - z0 * P, 8 + (y - z0 * P - 8) % n) if y - z0 * P > 8 else y - z0 * P; row = a[k]; m = row[:, 3] > 0; im[y, x * P:x * P + 16, :3][m] = row[m, :3]


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); a = ap.parse_args(); im, g = compose(); Image.fromarray(im[..., :3]).resize((W * 32, H * 32), 0).save(a.png)
