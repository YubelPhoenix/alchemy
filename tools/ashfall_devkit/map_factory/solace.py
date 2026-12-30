#!/usr/bin/env python3
"""Solace-Terrace, in Namaris: where Makaria sent the people of the outer streets. Round huts put up in a hurry inside a fence of stakes, at the forest's far edge; the fires are out.

Our own place, from pieces of the Lost Age: the huts, stakes, jars and fuel of map 130, the snow of map 199, the trees of violet_forest.py. `solace.py --png OUT.png`"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import violet_forest as V

W, H = 40, 36
art, recolour, over = D.art, D.recolour, D.over
KIND = {'pipe': (26, 18, 30, 22, 2, 3), 'plain': (33, 17, 37, 21, 1, 3), 'double': (31, 5, 37, 10, 4, 4)}           # box on map 130; which square of it is the door
HUTS = (('double', 5, 8), ('plain', 13, 8), ('pipe', 26, 7), ('plain', 31, 13), ('pipe', 6, 17), ('double', 24, 19), ('plain', 12, 22))
OPEN = 5                                                              # the hut that stands open, in the row above: the son's
FIRE = (18.5, 16.5)
FENCE = (4, 6, 36, 28)                                               # left, top, right, bottom
GATES = (17, 23)
WAYS = (((20, 36), (20, 29), (19.6, 23), (19.6, 18)), ((19.6, 16), (20.4, 11), (20, 6), (20, 0)), ((19.6, 17), (28, 11.6)), ((19.4, 17.4), (10, 13.6)), ((19.4, 17.8), (9, 21.4)), ((20, 17), (32, 17.4)), ((20, 18), (27.6, 24.4)), ((19.6, 23), (13.6, 26.4)))
CLEAR = ((20, 17.6, 17.4, 12.6), (20, 33, 3.4, 5), (20, 2, 3.4, 5))
THINGS = (('jar', 10, 21), ('jar', 30, 11), ('wood', 25, 10), ('wood', 11, 13), ('box', 17, 25), ('wood', 29, 24), ('jar', 30, 24), ('box', 34, 18), ('empty', 12, 12), ('wood', 12, 26))
CELL = {'jar': (18, 8), 'wood': (20, 8), 'box': (36, 22), 'empty': (32, 9)}                                            # one square each on map 130


def felt(h, l, s):
    if .16 < h < .45 and s > .5: return None
    if .5 <= h < .75: return (.60, l * .72, .34)
    if h < .12 or h > .9: return (.70, l * .56, .22)
    return (.63, min(.88, l * .92), .20)


def wood(h, l, s): return None if .16 < h < .45 and s > .5 else (.74, l * .60, .20)
def ember(h, l, s): return None if .16 < h < .45 and s > .5 else (.05, l * .55, .22)


def off_grass(a):
    """a thing without the meadow and the shadow it stood on"""
    a = a.copy(); c = a[..., :3].astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]; a[((g > r) & (g > b + 40)) | ((r > 200) & (g > 210) & (b < 150)) | ((abs(r - g) < 14) & (b > r) & (b - r < 40) & (r < 120))] = 0; return a


def hut(kind, seed, open_=False):
    x0, z0, x1, z1, dx, dz = KIND[kind]; a = D.lone(art(130, (x0, z0, x1, z1), (1,))); a = recolour(a, felt)
    on = a[..., 3] > 0; n = np.random.default_rng(seed); wave = (gaussian_filter(n.standard_normal(a.shape[1]), 3, mode='wrap') * 9).round().astype(int)
    for x in range(a.shape[1]):                                        # snow on the felt
        z = np.nonzero(on[:, x])[0]
        if len(z) < 12: continue
        for k in range(max(3, 13 + wave[x])):
            if z[0] + k < a.shape[0] and on[z[0] + k, x]: a[z[0] + k, x, :3] = (232, 240, 248) if k < 11 + wave[x] else (168, 184, 232)
    if open_:
        q = a[dz * 16 - 10:dz * 16 + 15, dx * 16:dx * 16 + 16]; c = q[..., :3].astype(int); m = (c[..., 2] > c[..., 0] + 12) & (q[..., 3] > 0); q[m, :3] = (24, 16, 40)
    return a


def compose():
    n = np.random.default_rng(12); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); quick, fine = noise(8), noise(1.8)
    t = lambda a: np.tile(a, (H, W, 1))[:H * 16, :W * 16]; low = t(recolour(art(199, (15, 10, 17, 11)), lambda h, l, s: (.66, l * .84, .40))); trod = t(recolour(art(88, (16, 21, 18, 22), (0,)), lambda h, l, s: (.70, l * .84, .16)))
    m = V.far(X, Z, WAYS) + quick * .3 + fine * .12 < .95; m |= np.hypot(X - 19.6, Z - 17.4) + quick * .3 + fine * .1 < 3.4; edge = m & (distance_transform_edt(m) < 2.5); low[m] = trod[m]; low[edge, :3] = (low[edge, :3] * .84).astype(np.uint8) & 248
    g = np.ones((H, W), int)
    for z in range(H):
        for x in range(W):
            if any(((x + .5 - a) / c) ** 4 + ((z + .5 - b) / d) ** 4 < 1 for a, b, c, d in CLEAR): g[z, x] = 0
    high = np.zeros_like(low); todo = []; ev = np.where(g == 0, 0, 255); cover = np.zeros((H, W), bool); crowns = V.crown(), V.crown(True); tr = V.trunk(); b = V.bush()
    white = recolour(b, lambda h, l, s: (.62, min(.9, l * 1.9), .3)); caps = []
    for a in crowns:
        a = a.copy(); c = a[..., :3].astype(int); q = (c.sum(-1) > np.percentile(c[a[..., 3] > 0].sum(-1), 72)) & (a[..., 3] > 0); q &= np.mgrid[:48, :48][0] < 30; a[q, :3] = (208, 216, 248); caps.append(a)
    clump = gaussian_filter(n.standard_normal((H, W)), 2.2); clump /= clump.std()
    for z in range(0, H + 4, 2):
        for x in range(-1 - (z // 2) % 2, W, 2):
            cells = [(x + i, z - k) for i in range(3) for k in (0, 1, 2)]
            if any(0 <= a < W and 0 <= c < H and g[c, a] != 1 for a, c in cells) or z >= H and 16 < x + 1 < 23: continue
            todo.append((z + .9, 'crown', x, z, caps[int(clump[min(H - 1, z), max(0, min(W - 1, x))] > .8)]))
            for i in range(3):
                for k in (1, 2, 3):
                    if 0 <= x + i < W and 0 <= z - k < H: cover[z - k, x + i] = True
    leaf = np.zeros_like(low)
    for _, _, x, z, a in todo: over(leaf, a, x * 16, z * 16 - 48)
    full = (leaf[..., 3] > 0).reshape(H, 16, W, 16).mean((1, 3)); trunks = {(x + 1, z) for _, _, x, z, _ in todo}
    todo += [(z + 1, 'thing', int(x), int(z), white) for z, x in np.argwhere((g == 1) & (full < .62)) if (x, z) not in trunks]
    # the fence: stakes along the top and bottom, plaited poles down the sides, open at the two gates
    l, up, r, dn = FENCE; stake = recolour(off_grass(art(130, (34, 15, 38, 17), (1,))), wood); pole = recolour(off_grass(art(130, (38, 17, 39, 19), (1,))), wood)
    for z in (up, dn):
        for x in (*range(l, GATES[0] - 3, 4), *range(GATES[1], r - 3, 4)): todo.append((z + 1, 'thing', x, z - 1, stake)); ev[z, x:x + 4] = 255
    for x in (l, r - 1):
        for z in range(up + 1, dn, 2): todo.append((z + 2, 'thing', x, z, pole)); ev[z:z + 2, x] = 255
    doors = []
    for i, (k, x, z) in enumerate(HUTS):
        x0, z0, x1, z1, dx, dz = KIND[k]; a = hut(k, i, i == OPEN); todo.append((z + z1 - z0, 'thing', x, z, a)); f = (a[..., 3] > 0).reshape(z1 - z0, 16, x1 - x0, 16).mean((1, 3)); ev[z:z + z1 - z0, x:x + x1 - x0][f > .12] = 255; doors.append((x + dx, z + dz)); ev[z + dz + 1, x + dx] = 0
    stuff = {k: recolour(off_grass(art(130, (x, z, x + 1, z + 1))), wood if k != 'jar' else felt) for k, (x, z) in CELL.items()}
    for k, x, z in THINGS:
        if ev[z, x] == 0: todo.append((z + 1, 'thing', x, z, stuff[k])); ev[z, x] = 255
        else: print('no room for', k, x, z)
    q = np.hypot((X - 20) / 1.25, (Z - 18) / .78); ash = q < 1; low[ash, :3] = (88, 80, 104); low[(q < .72) & ash, :3] = (56, 48, 72); low[ash & (fine > 1.2), :3] = (136, 128, 152)
    rock = V.boulder(); rock = recolour(rock, lambda h, l, s: (h, min(.8, l * 1.35), s))                                              # stones round it, and what did not burn
    for x, z in ((18.55, 16.7), (19.5, 16.35), (20.45, 16.7), (18.3, 17.45), (20.75, 17.45), (18.6, 18.1), (19.5, 18.35), (20.4, 18.1)): todo.append((z + 1, 'thing', x, z, rock))
    log = np.zeros((9, 22, 4), np.uint8); log[3:7, 1:21] = (56, 36, 44, 255); log[3, 2:20] = (104, 72, 72, 255); log[4:6, 20] = (152, 120, 104, 255); log[2:8, 5:8] = (32, 24, 36, 255); todo.append((18.3, 'thing', 19.35, 17.55, log))
    ev[17:19, 19:21] = 255; ev[18, 18:22] = 255; ev[17, 18:22] = 255
    shade = np.zeros(X.shape)
    for _, what, x, z, a in todo:
        if what == 'crown': shade = np.maximum(shade, np.clip(1.25 - np.hypot((X - x - 1.5) / 1.9, (Z - z - .5) / .85), 0, 1))
    low[shade > .25, :3] = (low[shade > .25, :3] * .74).astype(np.uint8) & 248
    for _, what, x, z, a in sorted(todo, key=lambda q: q[0]):
        if what == 'thing':
            s = np.zeros_like(low); q = a.copy(); q[:a.shape[0] // 2] = 0; over(s, q, int(x * 16) + 4, int(z * 16) + 2); m = s[..., 3] > 0; low[m, :3] = (low[m, :3] * .72).astype(np.uint8) & 248
    for _, what, x, z, a in sorted(todo, key=lambda q: q[0]):
        if what == 'crown': over(high, tr, x * 16 + 16, z * 16); over(high, a, x * 16, z * 16 - 48)
        else: over(high, a, int(x * 16), int(z * 16))
    ev[H - 1, ev[H - 1] == 0] = 1; ev[0, ev[0] == 0] = 4; x, z = doors[OPEN]; ev[z, x] = 2
    for i, (x, z) in enumerate(doors):
        if i != OPEN: ev[z, x] = 41                                     # shut; the name of a street on it
    deep = gaussian_filter(np.kron(distance_transform_edt(g != 0), np.ones((16, 16))), 9); f = np.ceil(np.clip(1.08 - deep * .11, .5, 1)[..., None] * 8) / 8; high[..., :3] = (high[..., :3] * f).astype(np.uint8) & 248
    seen, st = {(20, 33)}, [(20, 33)]
    while st:
        x, z = st.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255: seen.add(q); st += [q] if ev[q[1], q[0]] == 0 else []
    lost = [(int(x), int(z)) for z, x in np.argwhere(ev != 255) if (x, z) not in seen]; print('doors', doors, 'cut off', len(lost), [q for q in lost if ev[q[1], q[0]]])
    for x, z in lost: ev[z, x] = 255
    return low, high, ev


def light(im):
    """the moon, and nothing else: no window is lit"""
    Z, X = np.mgrid[:H * 16, :W * 16] / 16; r = np.random.default_rng(8).standard_normal(X.shape); r = gaussian_filter(r, 9) / .031 * .06
    k = np.clip(1.5 - np.hypot((X - 20) / 15, (Z - 17) / 11), 0, 1); k = np.clip(k + np.where(k > 0, r, 0), 0, 1); k = np.ceil(k * 2 - .3) / 2; f = np.array([.66, .70, .86]) + np.array([.16, .16, .10]) * k[..., None]; out = im.copy(); out[..., :3] = np.clip(im[..., :3] * f, 0, 248).astype(np.uint8) & 248; return out


if __name__ == '__main__':
    from tla_pieces import Canvas, pack
    D.W, D.H = W, H
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args(); low, high, ev = compose(); low, high = light(low), light(high); high[high[..., 3] == 0] = 0
    if a.draft: im = low.copy(); over(im, high, 0, 0); im = im[..., :3]; Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); raise SystemExit
    D.sink(low, high, ev); low, high = D.balance(low, high, 1498); c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 13)
    if a.png: im = D.picture(c, np.zeros((H * 16, W * 16, 3), np.uint8)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write: print(pack(c, 'fab_solace', 'Field_FabSolace', 'Our own town, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/solace.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True))
