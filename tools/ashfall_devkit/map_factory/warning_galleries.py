#!/usr/bin/env python3
"""The Warning Galleries (docs/obsidian-story.md): a hall cut into the black glass on the way up from the mine, and five pictures carved in its wall by the first people of Nereth. They tell what Nereth is: a round world
that stopped turning, so that one side always has the sun and the other never does. The last picture has been cut away. The figures are the games' own small people and houses, flattened into stone.
`warning_galleries.py [--png OUT.png] [--write] [--murals OUT.png]`"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
import deepberth as D
import glass_cave as V
import last_quays as L
import old_hall as O
from cinderpost import ROCK, basalt, art, recolour, over
from lava_altar import main, old_stone

W, H = 52, 28
ROOMS = ((3, 10, 49, 19, 2.5), (5, 17, 11, 30, 1.6))
WAYS = (((8, 30), (8, 22), (9, 16), (16, 14.6), (30, 15.4), (42, 14.8), (46, 12), (46, 10)),)
AT, WIDE, TALL = (5, 13, 21, 29, 37), 64, 56                          # the left square of each picture
CHEST = (45, 17)
WAY = 45                                                             # the left square of the way on, to the seal
STONE = [(24, 20, 36), (56, 50, 74), (88, 80, 108), (120, 112, 140), (160, 150, 176), (200, 190, 212)]


def cut(n, frame=0, game='tla', size=32):
    im = Image.open(L.Path(__file__).resolve().parents[3] / f'games/{game}/src/graphics/sprite/spr_{n:03}.png') if hasattr(L, 'Path') else Image.open(__import__('pathlib').Path(__file__).resolve().parents[3] / f'games/{game}/src/graphics/sprite/spr_{n:03}.png')
    im = im.crop((0, frame * 32, 32, frame * 32 + 32)); a = np.asarray(im) > 0; g = np.asarray(im.convert('L')).astype(float); return a, g


def relief(p, a, g, x, z, flip=False):
    """a figure raised out of the slab: lit from the left top, dark along its right and its foot"""
    if flip: a, g = a[:, ::-1], g[:, ::-1]
    for y in range(a.shape[0]):
        for q in range(a.shape[1]):
            if not a[y, q] or not (3 <= z + y < TALL - 3 and 3 <= x + q < WIDE - 3): continue
            l = lambda dy, dx: 0 <= y + dy < a.shape[0] and 0 <= q + dx < a.shape[1] and a[y + dy, q + dx]
            edge = not (l(-1, 0) and l(0, -1) and l(1, 0) and l(0, 1)); k = 0 if edge else 1 if g[y, q] < 60 else 3 if g[y, q] < 125 else 4 if g[y, q] < 190 else 5; p[z + y, x + q, :3] = STONE[k]


def slab(rng):
    p = np.zeros((TALL, WIDE, 4), np.uint8); Z, X = np.mgrid[:TALL, :WIDE]; from_ = recolour(art(216, (12, 14, 14, 16), (0, 1)), old_stone); p[...] = (*STONE[1], 255); d = np.minimum(np.minimum(X, WIDE - 1 - X), np.minimum(Z, TALL - 1 - Z))
    p[(d >= 0) & (d < 3), :3] = STONE[3]; p[(d == 0), :3] = STONE[0]; p[(d == 3), :3] = STONE[0]; p[((X < 2) | (Z < 2)) & (d == 1), :3] = STONE[5]; return p, X, Z, d


def sun(p, X, Z, cx, cz, r, rays=True):
    q = np.hypot(X - cx, Z - cz); t = np.arctan2(Z - cz, X - cx); inside = (X > 3) & (X < WIDE - 4) & (Z > 3) & (Z < TALL - 4)
    if rays: m = inside & (q > r + 2) & (q < r + 12) & (np.abs(((t / (2 * np.pi) * 12) % 1) - .5) * 2 * np.pi * q / 12 < 1.1); p[m, :3] = STONE[4]
    m = inside & (q < r); p[m, :3] = STONE[4]; p[m & (X + Z < cx + cz - r * .4), :3] = STONE[5]; p[inside & (np.abs(q - r) < .8), :3] = STONE[0]


def picture(k):
    p, X, Z, d = slab(None); man, woman, old, child = 118, 120, 124, 126
    ground = lambda z: p.__setitem__((slice(z, TALL - 4), slice(4, WIDE - 4), slice(0, 3)), STONE[2]) or p.__setitem__((z, slice(4, WIDE - 4), slice(0, 3)), STONE[4])
    if k == 0:                                                        # people and houses, and the sun over them
        ground(42); sun(p, X, Z, 46, 14, 6); relief(p, *cut(458), 3, 14); relief(p, *cut(man), 27, 19); relief(p, *cut(child), 37, 20)
    if k == 1:                                                        # a round world, half of it lit
        sun(p, X, Z, 9, 28, 5); q = np.hypot(X - 41, Z - 28); m = q < 17; p[m, :3] = STONE[3]; p[m & (X > 41), :3] = STONE[0]; p[np.abs(q - 17) < .9, :3] = STONE[5]; p[(np.abs(X - 41) < 1) & m, :3] = STONE[5]
        for a, b, c in ((35, 22, 3), (33, 33, 4), (38, 28, 2)): p[(np.hypot((X - a) / 1.3, Z - b) < c) & m & (X < 41), :3] = STONE[4]
    if k == 2:                                                        # they walk toward the light
        ground(44); sun(p, X, Z, 6, 30, 9); [relief(p, *cut(n, 16), x, 20) for n, x in ((man, 13), (old, 23), (woman, 33))]
        p[(X > 46) & (d > 3), :3] = (p[(X > 46) & (d > 3), :3] * .55).astype(np.uint8)
    if k == 3:                                                        # a round door is shut, and some are left before it
        ground(44); q = np.hypot(X - 17, Z - 30); m = q < 13; p[m, :3] = STONE[3]
        for c in (13, 9, 4): p[np.abs(q - c) < .9, :3] = STONE[0]
        [relief(p, *cut(n, 17), x, 20) for n, x in ((woman, 26), (child, 35))]
    if k == 4:                                                        # cut away with a chisel; a hand is left of it
        ground(44); relief(p, *cut(man), 3, 19); sun(p, X, Z, 50, 14, 6); rng = np.random.default_rng(5)
        for _ in range(90):
            x, z, l, s = rng.integers(8, 52), rng.integers(8, 48), rng.integers(4, 9), rng.choice((-1, 1))
            for i in range(l):
                a, b = z + i, x + i * s
                if 5 <= a < TALL - 5 and 5 <= b < WIDE - 5: p[a, b, :3] = STONE[0]; p[a, b - 1, :3] = STONE[3]
    return p


COLUMN = O.tint(.70, .13, .80)


def cut_stone(low, m, up, noise):
    """the wall is laid as well as the floor, but for its ends, where the glass has come through"""
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; run = np.zeros(W * 16, int) + 9999
    brick = O.tiled(recolour(art(265, (8, 3, 9, 5)), O.tint(.72, .15, .56)), H, W)
    for y in range(H * 16 - 1, -1, -1):
        run = np.where(up[y], run + 1, 0); k = (run > 0) & (run < 96) & (X[y] > 3.9) & (X[y] < 48.4) & (y < 12 * 16); low[y, k] = brick[y, k]; low[y, k & (run > 91), :3] = (120, 108, 140); low[y, k & (run > 88) & (run <= 91), :3] = (32, 24, 44)
    laid = m & (Z < 18.2) & (X > 4) & (X < 48) | m & (Z >= 17.4) & (X > 5.8) & (X < 10.4); hole = (noise(14) > 2.15) & (distance_transform_edt(laid) > 8); laid = O.floor(low, laid & ~hole, noise, O.tint(.71, .15, 1.02, .02), .8)
    d = np.minimum(np.minimum(X - 5, 47 - X), np.minimum(Z - 11.25, 17.25 - Z)); k = laid & (np.abs(d) < .26); low[k, :3] = np.clip(low[k, :3] * 1.32 + 10, 0, 248).astype(np.uint8) & 248          # a paler row of stones runs round it


def compose():
    noise = V.noises(W, H, 23); m = V.rooms(W, H, ROOMS, noise, .16); none = np.zeros(m.shape, bool); V.FACE = 100; low, up = V.cave(W, H, m, none, (), noise); V.FACE = 52; low = V.light(low, none); cut_stone(low, m, up, noise); high = np.zeros_like(low)
    ev = np.where(up.reshape(H, 16, W, 16).mean((1, 3)) > .42, 255, 0); todo = []
    for i, x in enumerate(AT):
        over(low, picture(i), x * 16, 6 * 16); f = next(z for z in range(H) if (ev[z, x:x + 4] == 0).all()); ev[f - 1, x:x + 4] = 60 + i
    whole, half = O.column(COLUMN), O.column(COLUMN, 30)
    for x, q in ((3.6, half), (11, whole), (19, whole), (27, half), (35, whole), (43, whole)):
        f = int(np.argmin(up[10 * 16 - 60:10 * 16 + 60, int(x * 16) + 8])) + 100 + 6; over(low, q, int(x * 16), f - q.shape[0])
    foot = max(int(np.argmin(up[10 * 16 - 60:10 * 16 + 60, WAY * 16 + q])) + 100 for q in (4, 16, 28)); foot = (foot + 15) // 16 * 16; V.mouth(low, WAY, foot); f = foot // 16; ev[f - 4:f, WAY - 1:WAY + 3] = 255; ev[f, WAY:WAY + 2] = 0; ev[f - 1, WAY:WAY + 2] = 2
    for k, x, z in (('one', 4, 12), ('stack', 42, 12), ('one', 48, 13), ('two', 20, 17), ('one', 33, 18), ('one', 15, 12), ('two', 27, 12), ('stack', 13, 18), ('one', 10, 22), ('two', 38, 18), ('one', 24, 18)):
        q = art(213, (*ROCK[k], ROCK[k][0] + 1, ROCK[k][1] + 1), (0, 1)); r, g, b = (q[..., i].astype(int) for i in range(3)); q = q.copy(); q[~(r > b + 24)] = 0
        if ev[z, x] == 0: todo.append((z + 1, x, z, recolour(q, basalt))); ev[z, x] = 255
        else: print('no room for', k, x, z)
    for _, x, z, q in todo:
        s = np.zeros_like(low); p = q.copy(); p[:q.shape[0] // 2] = 0; over(s, p, int(x * 16) + 4, int(z * 16) + 3); k_ = (s[..., 3] > 0) & ~up; low[k_, :3] = (low[k_, :3] * .66).astype(np.uint8) & 248
    for _, x, z, q in sorted(todo, key=lambda q: q[0]): over(high, V.light(q.copy(), np.zeros(q.shape[:2], bool)), int(x * 16), int(z * 16))
    ev[CHEST[1], CHEST[0]] = 100; ev[H - 1, ev[H - 1] == 0] = 1; print('squares', V.reach(ev, (8, 25))); return low, high, ev


if __name__ == '__main__':
    if '--murals' in sys.argv:
        o = np.concatenate([picture(i) for i in range(5)], 1); Image.fromarray(o).resize((o.shape[1] * 4, o.shape[0] * 4), 0).save(sys.argv[-1]); raise SystemExit
    main(compose, 'fab_warning_galleries', 'Field_FabWarningGalleries', __doc__, W, H, 1498)
