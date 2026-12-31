#!/usr/bin/env python3
"""The side of Nereth that has the sun (docs/nereth-places-and-story.md, "The ending"): the old round door rolled open in a red cliff, a meadow, and the camp Wren's father left. The only place of
Nereth's in full daylight: the rock of map 209 and the ground and trees of map 204 as they are. `sun_side.py [--png OUT.png] [--write]`"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import glass_cave as V
import last_quays as L
from cinderpost import art, recolour, over, far
from lava_altar import main
from the_seal import door

W, H = 40, 42
AT = (20, 8.2)                                                        # the middle of the way through
CLIFF = 12.4
CAMP = (10, 25)
TREES = ((4, 17), (33, 15), (35, 22), (29, 27), (34, 32), (6, 35), (14, 33), (26, 35), (31, 19))
EDGE = [(x, z) for z in range(17, 41, 2) for x in (1 - (z // 2) % 2, 38 + (z // 2) % 2)] + [(x, 39 + (x // 2) % 2) for x in range(3, 37, 2) if not 18 < x < 23]      # the meadow runs on between them; nobody goes further


def compose():
    noise = V.noises(W, H, 12); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; t = lambda a: np.tile(a, (H * 16 // a.shape[0] + 1, W * 16 // a.shape[1] + 1, 1))[:H * 16, :W * 16].copy()
    low = t(art(204, (28, 10, 29, 11), (0,))); dark = t(art(204, (28, 6, 29, 8), (0,))); sand = t(art(204, (2, 24, 4, 25), (0,)))
    m = noise(17) + noise(5) * .25 > .15; low[m] = dark[m]; way = ((20, 12), (20.4, 18), (18, 22), (13, 24.4), (10.6, 25)); way2 = ((18.6, 21.4), (21, 28), (20.4, 34), (20.6, 38.6))
    foot = CLIFF + np.interp(X[0], (0, 8, 16, 24, 32, 40), (3.2, 1.2, 0, 0, 1.4, 3.6)); foot = np.round((foot + gaussian_filter(np.random.default_rng(4).standard_normal(W * 16), 20) * 3) * 16).astype(int); Y = np.arange(H * 16)[:, None]; up = Y < foot[None]
    s = far(X, Z, (way, way2)) + noise(7) * .34 + noise(1.6) * .1 < 1.15; s |= (Y - foot[None] < 20 + noise(6) * 7); s |= np.hypot((X - CAMP[0]) / 4.6, (Z - CAMP[1]) / 3.2) + noise(6) * .09 < 1; low[s] = sand[s]; e = s & (distance_transform_edt(s) < 2.2); low[e, :3] = (low[e, :3] * np.array([.86, .84, .70])).astype(np.uint8) & 248
    rock = art(209, (22, 25, 26, 27)); rock = np.concatenate([rock, np.roll(rock, 32, 1)], 0); rock = np.tile(rock, (H * 16 // 64 + 1, W * 16 // 64 + 1, 1)); step = (foot + 4) // 8 * 8; ys = (Y - step[None]) % 64; xs = np.broadcast_to(np.arange(W * 16), up.shape)
    face = up & (foot[None] - Y <= 150); low[face] = rock[ys[face], xs[face]]; top = up & ~face; g = t(art(209, (16, 13, 18, 14), (0,))); low[top] = g[top]; lip = up & (foot[None] - Y > 146) & (foot[None] - Y <= 152); low[lip, :3] = (248, 200, 120)
    low[up & ((foot[None] - Y) < 3), :3] = (88, 32, 32); below = ~up & (Y - foot[None] < 7); low[below, :3] = (low[below, :3] * .68).astype(np.uint8) & 248
    # the way through, and the door rolled to one side
    r = np.hypot((X - AT[0]) * 16, (Z - AT[1]) * 16); hole = r < 64; low[hole, :3] = (24, 8, 24); low[hole & (r > 60), :3] = (72, 40, 48); k = hole & (r > 52) & (r <= 60); low[k, :3] = (48, 24, 40)
    from scipy.ndimage import binary_dilation; a, crack = door(); crack = binary_dilation(crack, iterations=3); a[crack & (a[..., 3] > 0)] = (56, 32, 40, 255); a = recolour(a, lambda h, l, s: (h, l, s) if s > .5 else (.09, min(.86, l * 1.35 + .10), .20)); over(low, a, int(AT[0] * 16) + 34, int(AT[1] * 16) - 62)
    ev = np.where(up.reshape(H, 16, W, 16).mean((1, 3)) > .42, 255, 0); high = np.zeros_like(low); fz = int(max(foot[int((AT[0] + d) * 16)] for d in (-1, 0, 1)) + 15) // 16; ev[:fz, 16:29] = 255; ev[fz - 1, 19:21] = 1
    todo = []; tree = art(204, (4, 17, 7, 20), (0, 1, 2)); lum = tree[..., :3].astype(int); sandy = (lum[..., 0] > 200) & (lum[..., 0] > lum[..., 2] + 50) | (lum[..., 0] > lum[..., 1] + 60); b = tree.copy(); b[sandy | (lum[..., 0] > lum[..., 1] + 34) & (np.mgrid[:48, :48][0] < 32)] = 0; b[:, :8] = 0; b[:, 40:] = b[:, 40:]; b = D.lone(b); tree = b
    for x, z in (*TREES, *EDGE): todo.append((z + 1, x - 1, z - 2, tree)); ev[z, x] = 255
    for z in range(16, H): ev[z, :2] = ev[z, W - 2:] = 255
    ev[39:, :] = 255; ev[39, 19:22] = 43                              # the path goes on
    flowers = art(209, (11, 17, 13, 19), (0, 1, 2)); r_, g_, b_ = (flowers[..., i].astype(int) for i in range(3)); f = flowers.copy(); f[~((g_ > r_ + 10) | (np.minimum(np.minimum(r_, g_), b_) > 225))] = 0; f = D.lone(f)
    ys_, xs_ = np.nonzero(f[..., 3]); f = f[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]
    for x, z in ((7, 20), (15, 28), (25, 23), (27, 31), (17, 35), (9, 31), (32, 24), (23, 18), (34, 28), (12, 37), (5, 24), (30, 37)): over(low, f, x * 16 + 2, z * 16 + 6)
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
    ev[:, 0] = ev[:, W - 1] = 255; ev[H - 2:] = 255; print('squares', V.reach(ev, (20, 20)), 'door row', fz); return low, high, ev


if __name__ == '__main__': main(compose, 'fab_sun_side', 'Field_FabSunSide', __doc__, W, H, 1498)
