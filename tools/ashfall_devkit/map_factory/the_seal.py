#!/usr/bin/env python3
"""The seal at the top of the climb out of the mine (docs/obsidian-story.md): a round door of old stone in the black glass, cracked by the drills, and the daylight of the world's other side coming through the
crack. The first people laid a hall before it, over a drop; the sun is in its floor. Vaelen is met here. The door is of map 216's stone and mark. `the_seal.py [--png OUT.png] [--write]`"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import glass_cave as V
import last_quays as L
import old_hall as O
from cinderpost import ROCK, basalt, art, recolour, over
from lava_altar import main, old_stone

W, H = 42, 46
ROOMS = ((3, 12, 33, 48, 4),)                                         # the hollow in the rock; what can be walked on is the hall that stands in it
HALL = ((9.5, 12, 26.5, 29.5), (15, 29, 21, 46))                      # the floor before the door, and the causeway to it
BITES = ((9.3, 20.2, 1.0), (26.8, 15.6, .9), (26.6, 29.7, 1.5), (14.8, 35.4, .8), (21.3, 41.2, .9), (9.4, 25.6, .5))        # where the edge has gone down
STANDS = ((11, 17.9, 0), (24, 17.9, 0), (11, 22.9, 0), (24, 22.9, 34), (11, 27.9, 46), (24, 27.9, 0))   # columns: left dot in squares, foot, how much is gone
SPARE = (32, 35)                                                     # nobody sees it there: the same squares with the door open
AT, R = (18, 8.2), 66                                                # the middle of the door in squares, and its half width in dots


def door():
    """rings of cut stone round the old mark, split from top to bottom"""
    n = 2 * R; Z, X = np.mgrid[:n, :n] - R + .5; r = np.hypot(X, Z); t = np.arctan2(Z, X); a = np.tile(recolour(art(216, (12, 11, 14, 14), (0, 1)), old_stone), (n // 48 + 1, n // 32 + 1, 1))[:n, :n].copy(); a[..., 3] = 255
    lum = lambda q, f: a.__setitem__((q, slice(0, 3)), np.clip(a[q][:, :3] * f, 0, 248).astype(np.uint8) & 248)
    lum(r > 50, 1.12); lum((r < 50) & (r > 30), .80); lum(r < 30, 1.0)
    for c in (R - 2, 50, 30): lum(np.abs(r - c) < 1.4, .35); lum(np.abs(r - c + 2.4) < 1.1, 1.35)
    seam = (r > 50) & (r < R - 3) & (np.abs(((t / (2 * np.pi) * 16) % 1) - .5) * 2 * np.pi * r / 16 < .9); lum(seam, .4); seam = (r > 31) & (r < 49) & (np.abs(((t / (2 * np.pi) * 8 + .5) % 1) - .5) * 2 * np.pi * r / 8 < .9); lum(seam, .4)
    m = art(216, (15, 19, 16, 21), (0, 1, 2)); g = m[..., 0].astype(int) > m[..., 2].astype(int) + 90; m = m.copy(); m[~g] = 0; m = m.repeat(2, 0)[::1].repeat(2, 1); mz, mx = R - 32, R - 16; q = a[mz:mz + 64, mx:mx + 32]; q[m[..., 3] > 0] = m[m[..., 3] > 0]
    rng = np.random.default_rng(3); w = np.interp(np.arange(n), np.linspace(0, n, 12), rng.uniform(-9, 9, 12)); wide = np.interp(np.arange(n), (0, 20, 60, 100, n), (1, 3.4, 5.2, 3.0, 1.2)); d = np.abs(X - w[:, None]) - wide[:, None]
    a[d < 3.0, :3] = (72, 48, 64); a[d < 1.2, :3] = (248, 208, 120); a[d < 0, :3] = (255, 248, 216); a[r > R - 1] = 0; return a, (d < 0) & (r < R - 2)


def opened():
    """the door broken through: its ring still stands, and past it is day"""
    a, _ = door(); n = 2 * R; Z, X = np.mgrid[:n, :n] - R + .5; r = np.hypot(X, Z) + gaussian_filter(np.random.default_rng(8).standard_normal((n, n)), 3) * 14; k = (r < 51) & (np.hypot(X, Z) < 62)
    a[k, :3] = (255, 252, 228); e = k & (r > 47); a[e, :3] = (248, 208, 120); e = (r >= 51) & (r < 53.5) & (a[..., 3] > 0); a[e, :3] = (72, 48, 64); return a


STONE = O.tint(.69, .15, .92, .02); LIT = O.tint(.10, .34, .98, .04)


def compose():
    noise = V.noises(W, H, 82); m = V.rooms(W, H, ROOMS, noise); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; none = np.zeros(m.shape, bool); V.FACE = 148; low, up = V.cave(W, H, m, none, (), noise); V.FACE = 52
    hall = np.zeros(m.shape, bool)
    for x0, z0, x1, z1 in HALL: hall |= (X > x0) & (X < x1) & (Z > z0) & (Z < z1)
    for bx, bz, br in BITES: hall &= np.hypot(X - bx, Z - bz) + noise(3) * .12 > br
    hall &= ~up; gulf = m & ~hall & ~up; low = V.light(low, none); rough = low.copy(); O.floor(low, hall, noise, O.tint(.71, .17, 1.08, .02), .25); O.drop(low, gulf, hall, O.tint(.74, .22, .62))
    rim = hall & (distance_transform_edt(hall) < 6) & (Z > 13); low[rim] = O.tiled(O.recolour(art(265, (4, 12, 6, 14)), O.tint(.70, .12, 1.4, .12)), H, W)[rim]; k = hall & (np.abs(distance_transform_edt(hall) - 6.5) < 1) & (Z > 13); low[k, :3] = (32, 24, 48)
    a, crack = door(); x0, z0 = int(AT[0] * 16) - R, int(AT[1] * 16) - R; c = (X - AT[0]) * 16; dz = Z * 16 - AT[1] * 16
    s = O.sun(O.tint(.11, .42, .80)); over(low, s, 18 * 16 - 32, 18 * 16 + 8); st = O.steps(O.tint(.70, .12, .62), 6); foot_ = z0 + 2 * R - 6; over(low, st, 18 * 16 - 48, foot_); over(low, st[8:24], 18 * 16 - 48, foot_ + 28)
    # daylight on the floor before it, widening
    spread = 7 + np.maximum(0, dz - 30) * .20 + noise(5) * 1.2; bayer = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (H * 4, W * 4))
    q = np.clip(1.25 - dz / 300, 0, 1) * np.clip((spread - np.abs(c + noise(30) * 2)) / 5, 0, 1) * hall; k = np.floor(q * 3 + bayer * .999) / 3; beam = k > 0
    low[beam, :3] = np.clip(low[beam, :3] * (1 + .34 * k[beam][:, None]) + np.array((64, 42, -16)) * k[beam][:, None], 0, 248).astype(np.uint8) & 248
    near = up & (np.hypot(c, dz) < R + 18); low[near, :3] = np.clip(low[near, :3] * 1.3 + (12, 8, 0), 0, 248).astype(np.uint8) & 248; over(low, a, x0, z0)
    ev = np.where((~hall).reshape(H, 16, W, 16).mean((1, 3)) > .42, 255, 0); high = np.zeros_like(low); foot = (z0 + 2 * R + 6) // 16; ev[:foot, :] = 255; ev[foot - 1, 17:19] = 46; todo = []
    for x, f, gone in STANDS:
        q = O.column(STONE, gone); q = q[gone and max(0, gone - 6) or 0:]; sq = int(x); q = q.copy(); side = q[:, 8:] if x < 18 else q[:, :8]; k = side[..., 3] > 0; side[k, :3] = np.clip(side[k, :3] * np.array((1.16, 1.06, .86)), 0, 248).astype(np.uint8) & 248    # the side toward the door's light
        todo.append((f, x, f - q.shape[0] / 16, q)); ev[int(f - .01), sq if x == sq else slice(sq, sq + 2)] = 255
    lying = np.rot90(O.column(STONE)[14:56], 1); todo.append((26.9, 21, 26.9 - lying.shape[0] / 16, lying)); ev[26, 21:24] = 255
    stuff = {'barrel': L.item(L.BARREL), 'crate': L.item(D.CRATE), 'crates': L.item(D.CRATES), 'wood': L.item(L.WOODPILE)}
    for k_, x, z in (('crates', 12, 27), ('barrel', 14, 28), ('crate', 23, 14), ('wood', 12, 14), ('barrel', 13, 14)):
        q = recolour(stuff[k_], lambda h, l, s: (h, l * .82, s * .8)); w = (q.shape[1] + 15) // 16
        if (ev[z, x:x + w] == 0).all(): todo.append((z + 1, x, z + 1 - q.shape[0] / 16, q)); ev[z, x:x + w] = 255
        else: print('no room for', k_, x, z)
    for k_, x, z in (('one', 13, 18), ('two', 22, 20), ('one', 22, 24), ('stack', 12, 23), ('one', 19, 33), ('two', 16, 39)):
        q = art(213, (*ROCK[k_], ROCK[k_][0] + 1, ROCK[k_][1] + 1), (0, 1)); r, g, b = (q[..., i].astype(int) for i in range(3)); q = q.copy(); q[~(r > b + 24)] = 0
        if ev[z, x] == 0: todo.append((z + 1, x, z, recolour(q, basalt))); ev[z, x] = 255
        else: print('no room for', k_, x, z)
    for _, x, z, q in todo:
        s = np.zeros_like(low); p = q.copy(); p[:max(0, q.shape[0] - 10)] = 0; over(s, p, int(x * 16) + 4, int(z * 16) + 3); k_ = (s[..., 3] > 0) & hall; low[k_, :3] = (low[k_, :3] * .62).astype(np.uint8) & 248
    for _, x, z, q in sorted(todo, key=lambda q: q[0]): over(high, q, int(x * 16), int(z * 16))
    ev[H - 1, ev[H - 1] == 0] = 1; low[45 * 16:, 15 * 16:21 * 16] = low[43 * 16:44 * 16, 15 * 16:21 * 16]; print('squares', V.reach(ev, (18, 43)), 'foot of the door', foot)
    sx, sz = SPARE; cx, cz = x0 // 16, z0 // 16; w = 9; b = low.copy(); over(b, opened(), x0, z0); low[sz * 16:(sz + w) * 16, sx * 16:(sx + w) * 16] = b[cz * 16:(cz + w) * 16, cx * 16:(cx + w) * 16]; print('the open door: from', (sx, sz), 'to', (cx, cz)); return low, high, ev


if __name__ == '__main__': main(compose, 'fab_the_seal', 'Field_FabTheSeal', __doc__, W, H)
