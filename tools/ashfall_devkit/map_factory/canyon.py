#!/usr/bin/env python3
"""Keres's canyon in Namaris, drawn over canyon_plan.py: ledges of violet rock with snow on them, a drop with no floor to be seen, and one rope.

Our own place, from pieces of the Lost Age: the cliffs of map 98, the snow of map 199, the bridge of map 48, the stones of map 88. `canyon.py --png OUT.png [--open]`"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import violet_forest as V
import canyon_plan as P
from duskwatch import lifted

W, H = P.W, P.H
art, recolour, over = D.art, D.recolour, D.over
FACE = 8                                                              # rows of rock before the dark

FIRS = ((11, 48), (25, 50), (31, 47), (39, 50), (20, 47), (12, 32), (25, 33), (35, 34), (21, 20), (8, 20), (41, 20), (15, 6), (31, 5), (20, 4))


def rock(h, l, s):
    if .55 <= h < .8 or s < .3: return (.70, l * .72, min(.34, s))
    return (.68, l * .74, .22)


def solid():
    """the ground: every ledge a lump of rock of its own, and the walls of the canyon at the sides"""
    n = np.random.default_rng(7); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; wob = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); slow, quick = wob(20), wob(6); keep = np.zeros(X.shape, bool)
    for l, t, r, b in P.LEDGES.values():
        cx, cz, rx, rz = (l + r + 1) / 2, (t + b + 1) / 2, (r - l + 1) / 2 + .55, (b - t + 1) / 2 + .45; keep |= (np.abs(X - cx) / rx) ** 3.2 + (np.abs(Z - cz) / rz) ** 3.2 + slow * .13 + quick * .035 < 1
    left, right = 1.3 + slow * .4 + quick * .1, W - 1.3 + slow * .4 + quick * .1; walls = (X < left) | (X > right); keep |= (np.abs(X - 23) < 3.2 + quick * .12) & ((Z > 50) | (Z < 4))
    for _, _, x, z in P.ROPES.values():                                # firm where the posts stand
        for a, b in ((z - 1.2, z + 1), (z + P.GAP + 1, z + P.GAP + 3.2)): keep |= (np.abs(X - x - 2) < 2.5 + quick * .1) & (Z > a) & (Z < b)
        keep |= (np.abs(X - x - 2) / 3.6) ** 4 + (np.abs(Z - z - P.GAP - 3.4) / 2.3) ** 4 + quick * .05 < 1; keep |= (np.abs(X - x - 2) / 3.6) ** 4 + (np.abs(Z - z + 1.4) / 2.3) ** 4 + quick * .05 < 1
    for a, b, (x, z), (l, t, w, h) in P.STONES.values():
        keep |= np.hypot(X - x - .5, Z - z - .3) < 1.6
        for q in ((l - 1, t, l, t + h), (l + w, t, l + w + 1, t + h)) if w > h else ((l, t - 1, l + w, t), (l, t + h, l + w, t + h + 1)): keep |= (X > q[0] - .5) & (X < q[2] + .5) & (Z > q[1] - .5) & (Z < q[3] + .5) & (quick > -9)
    for _, x, z in P.CHESTS: keep |= np.hypot(X - x - .5, Z - z - .5) < 1.5
    keep = gaussian_filter(np.pad(keep, 32, mode='edge').astype(float), 3)[32:-32, 32:-32] > .5; keep[:16, 21 * 16:25 * 16] = 1; keep[-16:, 21 * 16:25 * 16] = 1; return keep, walls


def face(width, height):
    """a wall of rock: the tall face of map 98, as wide and deep as it takes"""
    a = art(98, (14, 10, 17, 13)); a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0); a = np.tile(a, (height // a.shape[0] + 1, width // a.shape[1] + 1, 1))[:height, :width]; return recolour(a, rock)


def bridge():
    a = art(48, (6, 7, 14, 17), (1,))[:, 32:96].copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[~((r > g) & (r > b + 40))] = 0; a[:32][:, 20:44] = 0; a[128:, 16:48] = 0
    mid = a[80:96]; rows = (P.GAP + 2) * 16; out = np.concatenate([a[16:32], a[32:48], np.tile(mid, ((rows - 64) // 16, 1, 1)), a[104:136]]); lum = out[..., :3].astype(float) @ (.3, .59, .11); out[(lum < 118) & (np.arange(64) > 8) & (np.arange(64) < 55)] = 0
    k = out[..., 3] > 0; rail = np.zeros_like(k); rail[:, 5:12] = 1; rail[:, 52:59] = 1; wood = recolour(out, lambda h, l, s: (.07, .05 + l * .48, .26)); rope = recolour(out, lambda h, l, s: (.09, .10 + l * .76, .22)); return np.where(rail[..., None], rope, wood) * k[..., None]


def posts(b):
    """what is left of it when the rope is off: the four posts"""
    a = np.zeros_like(b); a[:16] = b[:16]; a[-24:] = b[-24:]; a[:, 14:50] = 0; return a


def ground(X, Z):
    n = np.random.default_rng(12); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); quick, fine = noise(9), noise(1.8)
    t = lambda a: np.tile(a, (H, W, 1))[:H * 16, :W * 16]; snow = t(recolour(art(199, (15, 10, 17, 11)), lambda h, l, s: (.66, l * .84, .40))); bare = t(recolour(art(88, (16, 21, 18, 22), (0,)), lambda h, l, s: (.70, l * .80, .16)))
    m = quick + fine * .16 > 1.15; snow[m] = bare[m]; return snow


def compose():
    D.W, D.H = W, H
    keep, walls = solid(); keep |= walls; m = keep.reshape(H, 16, W, 16).mean((1, 3)) > .82; m &= walls.reshape(H, 16, W, 16).mean((1, 3)) < .1; Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; low = np.zeros((H * 16, W * 16, 4), np.uint8); low[..., 3] = 255; low[..., :3] = (8, 8, 24)
    wall = face(W * 16, H * 16); depth = np.zeros(keep.shape, int)                      # how far below the rim of the ledge above
    for y in range(1, H * 16): depth[y] = np.where(keep[y], 0, np.where((depth[y - 1] > 0) | keep[y - 1], depth[y - 1] + 1, 0))
    on = (depth > 0) & (depth < FACE * 16); k = np.clip(1.08 - depth / (FACE * 16), 0, 1); k = np.ceil(k * 6) / 6; low[on, :3] = np.maximum((wall[on, :3] * k[on][:, None]).astype(np.uint8), (8, 8, 24))
    g = ground(X, Z); low[keep] = g[keep]
    inside = distance_transform_edt(keep); south = np.zeros_like(keep); south[:-1] = keep[:-1] & ~keep[1:]
    rim = keep & (inside < 2.2); low[rim, :3] = (208, 216, 248); under = (depth > 0) & (depth < 3); low[under, :3] = (56, 48, 96)
    dim = keep & (inside >= 2.2) & (inside < 5); low[dim, :3] = (low[dim, :3] * .88).astype(np.uint8) & 248
    # nothing below: a little mist lies in it
    r = gaussian_filter(np.random.default_rng(5).standard_normal(keep.shape), (5, 18)); r /= r.std(); mist = ~keep & ~on & (r > 1.15); low[mist, :3] = (24, 24, 56); low[~keep & ~on & (r > 1.75), :3] = (40, 40, 80)
    ev = np.where(m, 0, 255)
    b, ps = bridge(), posts(bridge()); pristine = low.copy(); done = low.copy(); dev = ev.copy()
    for i, (k_, (_, _, x, z)) in enumerate(P.ROPES.items()):
        over(low, ps, x * 16, z * 16); over(pristine, ps, x * 16, z * 16); over(done, b, x * 16, z * 16)
        for q in (z, z + P.GAP + 1):
            for c in (x, x + 3): ev[q, c] = dev[q, c] = 255
        top, foot = z + 1, z + P.GAP
        ev[top - 1:foot + 2, x + 1:x + 3] = np.where(ev[top - 1:foot + 2, x + 1:x + 3] == 0, 0, 255); ev[top:foot + 1, x + 1:x + 3] = 255; dev[top - 1:foot + 2, x + 1:x + 3] = 0
        knot = z if P.LEDGES[P.ROPES[k_][0]][1] < z + 2 else z + P.GAP + 1; ev[knot, x + 3] = dev[knot, x + 3] = 60 + i                  # the post where it is knotted
    st = stone()
    for i, (_, _, (x, z), (l, t, w, h)) in enumerate(P.STONES.values()):
        over(low, st, x * 16, z * 16 - 20); ev[z, x] = 70 + i; ev[z - 1, x] = 255
        slab(done, l, t, w, h, wall, g); dev[t:t + h, l:l + w] = 0; dev[z - 1:z + 1, x] = 0
        if h > w: dev[t - 1, l:l + w] = dev[t + h, l:l + w] = 0
        else: dev[t:t + h, l - 1] = dev[t:t + h, l + w] = 0
    bo = V.boulder()
    for x, z in ((8, 46), (38, 47), (33, 45), (15, 50), (7, 35), (27, 36), (20, 22), (36, 17), (16, 4), (31, 7), (18, 7)):
        if ev[z, x] == 0:
            for q in (low, done, pristine): over(q, bo, x * 16, z * 16)
            ev[z, x] = dev[z, x] = 255
    fir = recolour(lifted(art(127, (20, 11, 23, 16))), lambda h, l, s: (.62, l * .86, .3) if l > .6 else (.60, l * .55, .34) if h > .3 else (.07, l * .55, .3)); special = np.argwhere((ev >= 60) & (ev < 200) | (dev >= 60) & (dev < 200))
    fir = fir[:np.nonzero(fir[..., 3].any(1))[0].max() + 1]                    # its foot, and nothing empty under it
    for x, z in sorted(FIRS, key=lambda q: q[1]):                            # firs, stunted, where there is ground enough for a root
        if ev[z, x] or dev[z, x] or (np.abs(special - (z, x)).max(1) < 2).any(): print('no room for a fir at', x, z); continue
        for q in (low, done, pristine): over(q, fir, x * 16 - 16, z * 16 + 12 - fir.shape[0])
        ev[z, x] = dev[z, x] = 255
    crowns, tr = (V.crown(), V.crown(True)), V.trunk();
    n = np.random.default_rng(2)
    for z in range(2, H + 3, 2):                                             # trees along the canyon's rim
        for x in (-2, -1, W - 2, W - 1):
            if n.random() < .62: continue
            for q in (low, done, pristine): over(q, tr, x * 16 + 16, z * 16); over(q, crowns[int(n.random() < .3)], x * 16, z * 16 - 48)
    for i, (_, x, z) in enumerate(P.CHESTS): ev[z, x] = dev[z, x] = 100 + i
    ev[H - 1, ev[H - 1] == 0] = 1; ev[0, ev[0] == 0] = 2; dev[H - 1], dev[0] = ev[H - 1], ev[0]
    return low, done, pristine, ev, dev


def stone():
    """a tall stone, ready to go over: the face of the cliff, a square wide and two high, with snow on its head"""
    a = face(16, 34); Z, X = np.mgrid[:34, :16]; e = ((X - 7.5) / 7.8) ** 4 + ((Z - 17) / 17.5) ** 6 < 1; a = a.copy(); a[~e] = 0; c = a[..., :3].astype(float); c *= np.where(X < 5, 1.25, np.where(X > 11, .72, 1.05))[..., None]; a[..., :3] = np.clip(c, 0, 248).astype(np.uint8) & 248
    top = e & (Z < 7 + (X % 5 == 2) * 2); a[top, :3] = (216, 224, 248); a[(Z > 30) & e, :3] = (40, 32, 72); return a


def slab(im, l, t, w, h, wall, g):
    """the stone lying across: rock to walk on, its side seen from the south"""
    x0, z0, x1, z1 = l * 16, t * 16, (l + w) * 16, (t + h) * 16
    if h > w: x0 += 2; x1 -= 2; z0 -= 8; z1 += 8
    else: x0 -= 8; x1 += 8; z0 += 2; z1 -= 6; im[z1:z1 + 10, x0:x1] = wall[z1:z1 + 10, x0:x1]; im[z1:z1 + 10, x0:x1, :3] = (im[z1:z1 + 10, x0:x1, :3] * .7).astype(np.uint8) & 248
    q = recolour(art(98, (13, 11, 16, 13)), lambda h_, l_, s_: (.69, min(.8, l_ * 1.05), .16)); q = np.tile(q, ((z1 - z0) // q.shape[0] + 1, (x1 - x0) // q.shape[1] + 1, 1))[:z1 - z0, :x1 - x0]; im[z0:z1, x0:x1] = q; n = np.random.default_rng(l * 7 + t)
    for k in range(3 if max(w, h) > 5 else 1):                                # cracks across it
        c = int(n.integers(12, max(x1 - x0, z1 - z0) - 12)); c -= c % 2
        if h > w: im[z0 + c, x0 + 4:x0 + 4 + int(n.integers(8, 20)), :3] = (64, 56, 104)
        else: im[z0 + 4:z0 + 4 + int(n.integers(5, 14)), x0 + c, :3] = (64, 56, 104)
    if h > w: im[z0:z1, x0:x0 + 2, :3] = (200, 208, 240); im[z0:z1, x1 - 2:x1, :3] = (48, 40, 88)
    else: im[z0:z0 + 2, x0:x1, :3] = (200, 208, 240); im[z1 - 1:z1, x0:x1, :3] = (48, 40, 88)


def light(im):
    out = im.copy(); out[..., :3] = np.clip(im[..., :3] * np.array([.80, .84, .96]), 0, 248).astype(np.uint8) & 248; return out


def strip(i): return 5 + i * 4, 45                                     # where, in the second picture, the i-th gap is kept without its bridge


def write():
    from tla_import import MAPS, ROOT
    from tla_pieces import Canvas, pack
    low, done, pristine, ev, dev = compose(); dev = dev.copy(); rows = P.GAP + 2
    for i, (_, _, x, z) in enumerate(P.ROPES.values()):
        a, b = strip(i); done[b * 16:(b + rows) * 16, a * 16:(a + 4) * 16] = low[z * 16:(z + rows) * 16, x * 16:(x + 4) * 16]; dev[b:b + rows, a:a + 4] = ev[z:z + rows, x:x + 4]
    low, done = light(low), light(done); c = Canvas(W, H); c.event = ev; D.W = 2 * W; both = D.fewer(np.concatenate([low, done], 1), 990, ()); D.W = W; c.tiles = D.tiles(both[:, :W * 16], both[:, W * 16:], 13)
    print(pack(c, 'fab_canyon', 'Field_FabCanyon', 'Our own canyon, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/canyon.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v)))
    g = MAPS / 'fab_canyon/map.txt'; t = g.read_text().split('\n'); top, grid = t[0], [q.split(' ') for q in t[1:] if q]; free = {}
    for z, x in np.ndindex(H, W): free[int(dev[z, x])] = None
    word = {int(ev[z, x]): grid[z][x].split(':', 1)[1] for z, x in np.ndindex(H, W)}; bare = grid[2 * H - 1][W - 1].split(':')[0]
    for z, x in np.ndindex(H, W): grid[z + H][x + W] = grid[z][x + W].split(':')[0] + ':' + word[int(dev[z, x])]; grid[z][x + W] = bare + ':' + grid[z][x + W].split(':', 1)[1]
    g.write_text(top + '\n' + '\n'.join(' '.join(q) for q in grid) + '\n'); s = MAPS / 'fab_canyon/map.s'
    s.write_text(s.read_text().replace('\ttreasure_spots_end', ''.join(f'\ttreasure_spot {x}, {z}, {100 + n}\n' for n, (_, x, z) in enumerate(P.CHESTS)) + '\ttreasure_spots_end', 1))
    out = '/* Written by tools/ashfall_devkit/map_factory/canyon.py from canyon_plan.py. */\n#define CANYON_W %d\n#define CANYON_H %d\n#define CANYON_ROWS %d\n' % (W, H, rows)
    out += 'enum { ' + ', '.join('ROPE_' + k.upper() for k in P.ROPES) + ', ROPE_COUNT };\nenum { ' + ', '.join('STONE_' + k.upper() for k in P.STONES) + ', STONE_COUNT };\n'
    out += '/* the left square and top row of each gap\'s bridge, and where the gap is kept without it */\nstatic const u8 sRopeAt[ROPE_COUNT][4] = {' + ', '.join('{%d, %d, %d, %d}' % (v[2], v[3], *strip(i)) for i, v in enumerate(P.ROPES.values())) + '};\n'
    out += '/* where each stone stands, and the way it makes: left, top, wide, high */\nstatic const u8 sStoneAt[STONE_COUNT][6] = {' + ', '.join('{%d, %d, %d, %d, %d, %d}' % (*v[2], *v[3]) for v in P.STONES.values()) + '};\n'
    (ROOT / 'games/tbs/src/scene/canyon_plan.inc').write_text(out)


if __name__ == '__main__':
    D.W, D.H = W, H
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--open', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args()
    if a.write: write(); raise SystemExit
    low, done, pristine, ev, dev = compose(); im, e = (done, dev) if a.open else (low, ev); im = light(im)
    Image.fromarray(im[..., :3]).resize((W * 24, H * 24), 0).save(a.png); D.overlay(im[..., :3], e, a.png.replace('.png', '_walk.png'), 1)
