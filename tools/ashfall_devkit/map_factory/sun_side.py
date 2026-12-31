#!/usr/bin/env python3
"""The side of Nereth that has the sun (docs/nereth-places-and-story.md, "The ending"): the old round door rolled open in a red cliff, a meadow, and the camp Wren's father left. The only place of
Nereth's in full daylight: the rock of map 209, the ground of map 204, the trees, the sky and the sea of map 88, the beach of map 129, as they are. Where the cliff ends the sea lies open, with the sun over it. `sun_side.py [--png OUT.png] [--write]`"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import glass_cave as V
import last_quays as L
from cinderpost import art, recolour, over, far
from lava_altar import main
from the_seal import door

W, H = 56, 42
AT = (20, 8.2)                                                        # the middle of the way through
CLIFF = 12.4
CAMP = (10, 25)
TREES = ((3, 18, 0), (5, 20, 1), (2, 21, 0), (4, 31, 1), (2, 33, 0), (6, 34, 0), (13, 33, 1), (15, 35, 0), (27, 33, 0), (30, 35, 1), (32, 32, 0), (31, 24, 1), (34, 26, 0), (44, 27, 0), (47, 29, 1), (42, 33, 0), (51, 24, 1), (52, 32, 0), (37, 36, 1), (24, 36, 0), (9, 37, 1), (48, 36, 0))
EDGE = [(x, z, (x * 7 + z * 3) % 3 == 0) for z in range(20, 41, 2) for x in (0 + (z // 2) % 2, W - 2 + (z // 2) % 2)] + [(x, 39 + (x // 2) % 2, (x * 5) % 3 == 1) for x in range(2, W - 2, 2) if not 18 < x < 23] + [(x, 42, x % 4 == 1) for x in range(1, W, 2) if not 18 < x < 23]      # the meadow runs on between them; nobody goes further
SEA = 14.6                                                            # the row where the water ends
SUN = (43.5, 2.9)


def pick(m, box, layers, keep):
    a = art(m, box, layers).copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[~keep(r, g, b)] = 0; return a


def grown(m, box, foot):
    """a tree: its crown from the layers above, and its trunk out of the grass"""
    top = art(m, box, (1, 2)); low = art(m, box, (0,)).copy(); r, g, b = (low[..., i].astype(int) for i in range(3)); trunk = ((r > g + 20) & (r > b + 30) & (r < 215)) | ((np.abs(r - g) < 14) & (b > r + 34) & (b < 175) & (r > 60)); trunk[:foot] = False; low[~trunk] = 0; from scipy.ndimage import label; n, _ = label(low[..., 3] > 0, np.ones((3, 3))); low[n != np.argmax(np.bincount(n.ravel())[1:]) + 1] = 0; over(low, top, 0, 0); return low


def bright_sea(low, X, Z, side):
    """sky, water and sand right of `side`, and the sun"""
    a = art(88, (28, 0, 36, 16), (0, 1, 2)); wide_ = art(88, (26, 0, 40, 6), (0, 1, 2)); q = np.tile(a, (1, 7, 1)); sk = np.concatenate([wide_, wide_[:, ::-1]], 1); plain = art(88, (28, 0, 30, 6), (0, 1, 2)); q[:16] = q[:16, :1]; q[16:90] = np.tile(sk, (1, 3, 1))[16:90, 32:32 + q.shape[1]]; Hh = int(SEA * 16) + 22; x0 = 26 * 16; w = low.shape[1] - x0; q = np.tile(q, (1, w // q.shape[1] + 1, 1))[:Hh, :w]; t = np.zeros_like(low); t[:Hh, x0:] = q; k = side & (Z * 16 < Hh) & (t[..., 3] > 0); low[k] = t[k]
    r = np.hypot((X - SUN[0]) * 16, (Z - SUN[1]) * 16); bayer = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (H * 4, W * 4)); sky = k & (Z < 5.9)
    for R, c in ((58, (152, 216, 240)), (44, (200, 232, 232)), (32, (240, 248, 208)), (24, (248, 248, 224))): h = sky & (r + bayer * 9 < R); low[h, :3] = c
    low[sky & (r < 17), :3] = (248, 240, 136); low[sky & (r < 15), :3] = (248, 248, 216)
    wide = 5 + (Z - 6) * 4.2; g = k & (Z >= 6) & (Z < SEA - .7) & (np.abs((X - SUN[0]) * 16 + 3 * np.sin(Z * 16 * 1.7)) < wide) & ((np.arange(H * 16)[:, None] // 2 + (np.arange(W * 16)[None] // 5)) % 3 == 0); low[g, :3] = (248, 248, 200)



def compose():
    noise = V.noises(W, H, 12); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; t = lambda a: np.tile(a, (H * 16 // a.shape[0] + 1, W * 16 // a.shape[1] + 1, 1))[:H * 16, :W * 16].copy()
    low = t(art(204, (28, 10, 29, 11), (0,))); dark = t(art(204, (28, 6, 29, 8), (0,))); sand = t(art(204, (2, 24, 4, 25), (0,)))
    m = (noise(22) + noise(5) * .18 > .62) & (Z < 37); low[m] = dark[m]; way = ((20, 12), (20.4, 18), (18, 22), (13, 24.4), (10.6, 25)); way2 = ((18.6, 21.4), (21, 28), (20.4, 34), (20.6, 38.6))
    foot = CLIFF + np.interp(X[0], (0, 8, 16, 24, 32, 34, 60), (3.2, 1.2, 0, 0, 2.0, 3.4, 3.4)); foot = np.round((foot + gaussian_filter(np.random.default_rng(4).standard_normal(W * 16), 20) * 2) * 16).astype(int); Y = np.arange(H * 16)[:, None]; end = 31.6 + (Z - 4) * .13 + noise(8) * .16; side = X > end; up = (Y < foot[None]) & ~side; coast = side & (Z < 21)
    beach = side & (Z < 18.6 + np.sin(X / 2.3) * .5 + noise(12) * .35)
    s = far(X, Z, (way, way2)) + noise(7) * .34 + noise(1.6) * .1 < 1.15; s |= (Y - foot[None] < 20 + noise(6) * 7) & ~side; s |= np.hypot((X - CAMP[0]) / 4.6, (Z - CAMP[1]) / 3.2) + noise(6) * .09 < 1; low[s] = sand[s]; e = s & (distance_transform_edt(s) < 2.2); low[e, :3] = (low[e, :3] * np.array([.86, .84, .70])).astype(np.uint8) & 248
    rock = art(209, (22, 25, 26, 27)); rock = np.concatenate([rock, np.roll(rock, 32, 1)], 0); rock = np.tile(rock, (H * 16 // 64 + 1, W * 16 // 64 + 1, 1)); step = (foot + 4) // 8 * 8; ys = (Y - step[None]) % 64; xs = np.broadcast_to(np.arange(W * 16), up.shape)
    face = up & (foot[None] - Y <= 150); low[face] = rock[ys[face], xs[face]]; top = up & ~face; g = t(art(209, (16, 13, 18, 14), (0,))); low[top] = g[top]; shore = t(art(88, (28, 17, 31, 19), (0, 1, 2))); low[beach] = shore[beach]; e = beach & (distance_transform_edt(beach) < 2.4) & (Z > 16); low[e, :3] = (low[e, :3] * np.array([.90, .92, .74])).astype(np.uint8) & 248; bright_sea(low, X, Z, side)
    rim = up & (distance_transform_edt(~side) < 3.2) & (X > 28); low[rim, :3] = (248, 200, 120); rim = up & (distance_transform_edt(~side) >= 3.2) & (distance_transform_edt(~side) < 5) & (X > 28); low[rim, :3] = (136, 48, 40)
    lip = up & (foot[None] - Y > 146) & (foot[None] - Y <= 152); low[lip, :3] = (248, 200, 120)
    low[up & ((foot[None] - Y) < 3), :3] = (88, 32, 32); below = ~up & ~side & (Y - foot[None] < 7); low[below, :3] = (low[below, :3] * .68).astype(np.uint8) & 248
    # the way through, and the door rolled to one side
    r = np.hypot((X - AT[0]) * 16, (Z - AT[1]) * 16); hole = r < 64; low[hole, :3] = (24, 8, 24); low[hole & (r > 60), :3] = (72, 40, 48); k = hole & (r > 52) & (r <= 60); low[k, :3] = (48, 24, 40)
    from scipy.ndimage import binary_dilation; a, crack = door(); crack = binary_dilation(crack, iterations=3); a[crack & (a[..., 3] > 0)] = (56, 32, 40, 255); a = recolour(a, lambda h, l, s: (h, l, s) if s > .5 else (.09, min(.86, l * 1.35 + .10), .20)); over(low, a, int(AT[0] * 16) + 34, int(AT[1] * 16) - 62)
    ev = np.where((up | side & (Z < SEA + .6)).reshape(H, 16, W, 16).mean((1, 3)) > .42, 255, 0); high = np.zeros_like(low); fz = int(max(foot[int((AT[0] + d) * 16)] for d in (-1, 0, 1)) + 15) // 16; ev[:fz, 16:29] = 255; ev[fz - 1, 19:21] = 1
    todo = []; kinds = (grown(88, (34, 17, 37, 21), 48), grown(88, (16, 19, 19, 23), 48))
    for x, z, k_ in (*TREES, *EDGE): q = kinds[int(k_)]; todo.append((z + 1, x - 1, z - 3, q)); ev[min(z, H - 1), max(x, 0):x + 1] = 255
    for z in range(16, H): ev[z, :2] = ev[z, W - 2:] = 255
    ev[39:, :] = 255; ev[39, 19:22] = 43                               # the path goes on
    flowers = art(209, (11, 17, 13, 19), (0, 1, 2)); r_, g_, b_ = (flowers[..., i].astype(int) for i in range(3)); f = flowers.copy(); f[~((g_ > r_ + 10) | (np.minimum(np.minimum(r_, g_), b_) > 225))] = 0; f = D.lone(f)
    ys_, xs_ = np.nonzero(f[..., 3]); f = f[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]
    for x, z in ((7, 20), (15, 28), (25, 23), (27, 31), (17, 35), (9, 31), (32, 28), (23, 18), (36, 24), (12, 36), (5, 24), (30, 30), (40, 23), (46, 25), (38, 30), (50, 28), (8, 29), (13, 30), (16, 31), (24, 28), (26, 26)): over(low, f, x * 16, z * 16)
    gold = pick(88, (13, 21, 15, 22), (0, 1), lambda r, g, b: (np.minimum(np.minimum(r, g), b) > 200) | (r > 230) & (g > 170) & (g < 226) & (b < 70)); rng = np.random.default_rng(6); field = noise(26) + 1.3 * np.exp(-((X - 13) ** 2 + (Z - 30) ** 2) / 50) + .8 * np.exp(-((X - 25) ** 2 + (Z - 22) ** 2) / 30) + .7 * np.exp(-((X - 40) ** 2 + (Z - 28) ** 2) / 60)
    for _ in range(560):          # they grow in drifts
        x, z = rng.uniform(2, W - 3), rng.uniform(17, 38)
        if field[int(z * 16), int(x * 16)] > .42 and not s[int(z * 16):int(z * 16) + 14, int(x * 16):int(x * 16) + 30].any() and not beach[int(z * 16), int(x * 16)]: m_ = m[int(z) * 16:int(z) * 16 + 16, int(x) * 16:int(x) * 16 + 32]; over(low, gold if rng.random() < .7 else f, int(x) * 16, int(z) * 16) if m_.all() or not m_.any() else None
    ash = np.hypot((X - CAMP[0] - .5) / 1.0, (Z - CAMP[1] - .5) / .62) + noise(3) * .06; low[ash < 1, :3] = (72, 64, 64); low[ash < .7, :3] = (40, 36, 40); ev[CAMP[1], CAMP[0]] = 41
    stuff = {'wood': L.item(L.WOODPILE), 'crate': L.item(D.CRATE)}
    for k_, x, z in (('wood', CAMP[0] - 3, CAMP[1] - 1), ('crate', CAMP[0] - 2, CAMP[1] + 1)): q = stuff[k_]; todo.append((z + 1, x, z + 1 - q.shape[0] / 16, recolour(q, lambda h, l, s: (h, min(.8, l * 1.5), s)))); ev[z, x] = 255
    roll = np.zeros((20, 40, 4), np.uint8); zz, xx = np.mgrid[:20, :40]; on = (xx > 0) & (xx < 39) & (zz > 1) & (zz < 19); roll[on] = (136, 72, 64, 255); roll[on & (zz < 4)] = (184, 112, 88, 255); roll[on & (zz > 16)] = (88, 40, 48, 255); roll[on & (xx < 10)] = (232, 216, 184, 255); roll[on & (xx < 10) & (zz > 15)] = (176, 152, 136, 255); roll[on & ((xx == 10) | (xx == 38) | (xx == 1))] = (88, 40, 48, 255); roll[on & (xx > 12) & ((xx // 6) % 2 == 0) & (zz > 4) & (zz < 16)] = (152, 88, 72, 255); over(low, roll, (CAMP[0] + 2) * 16, CAMP[1] * 16 - 10); ev[CAMP[1] - 1:CAMP[1] + 1, CAMP[0] + 2:CAMP[0] + 4] = 255
    for x, z in ((14, 16), (27, 17), (8, 17), (24, 26), (33, 34), (3, 33)):
        q = art(209, (19, 14, 20, 15), (0, 1, 2)); r_, g_, b_ = (q[..., i].astype(int) for i in range(3)); q = q.copy(); q[~(r_ > b_ + 70)] = 0; q = D.lone(q)
        if ev[z, x] == 0: todo.append((z + 1, x, z, q)); ev[z, x] = 255
    for _, x, z, q in todo:
        w = q.shape[1]; yy, xx = np.mgrid[:H * 16, :W * 16]; sh = (np.hypot((xx - (x * 16 + w / 2 + 3)) / (w * .36), (yy - (z * 16 + q.shape[0] - 2)) / 5.) < 1) & ~up; low[sh, :3] = (low[sh, :3] * .72).astype(np.uint8) & 248
    for _, x, z, q in sorted(todo, key=lambda q: q[0]): over(high, q, int(x * 16), int(z * 16))
    ev[:, 0] = ev[:, W - 1] = 255; ev[H - 2:] = 255; ev[:15, 31:] = 255; print('squares', V.reach(ev, (20, 20)), 'door row', fz); return low, high, ev


if __name__ == '__main__': main(compose, 'fab_sun_side', 'Field_FabSunSide', __doc__, W, H, 1498)
