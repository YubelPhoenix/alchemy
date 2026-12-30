#!/usr/bin/env python3
"""The violet forest of Namaris, drawn over violet_plan.py: three clearings and two stretches of trees where Lethe looks for the party.

Our own place, from pieces of the Lost Age: the broad trees and turf of map 88, the ferns of map 144, the stones of map 133. `violet_forest.py --png OUT.png`"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import flora
import violet_plan as P

W, H = D.W, D.H = P.W, P.H
art, recolour, over = D.art, D.recolour, D.over
WAYS = (((34, 60), (34, 56), (30.5, 54)), ((14, 42), (14, 32)), ((32, 19), (32, 12), (32, 0)))
MOONLIT = ((34, 56.5, 8, 4), (14, 35, 8, 4), (32, 8.5, 10, 5.4))


def leaves(wine):
    """its greens go blue violet, its blossom paler: wine for one tree in three"""
    def f(h, l, s):
        if .52 < h < .72: return (.70, l * .42, .46)                                      # the shade under the leaves
        if .25 < h <= .52: return ((.80 if wine else .735), l * .60, .42)
        return ((.89 if wine else .79), min(.86, l * .92), .44)
    return f


def turf(h, l, s): return (.665, l * .56, .30)
def bark(h, l, s): return None if h > .2 and h < .5 else (.74, l * .56, .22)
def fern(h, l, s): return (.47, l * .95, .42)
def stone(h, l, s): return (.68, l * .74, .16)


def crown(wine=False): return recolour(art(88, (6, 5, 9, 8), (1,)), leaves(wine))


def trunk():
    a = art(88, (7, 8, 8, 9), (0,)).copy(); c = a[..., :3].astype(int); warm = c[..., 0] > c[..., 1] + 8; dark = (c[..., 1] < 104) & (c[..., 0] > 60); a[~(warm | dark)] = 0
    return recolour(a, lambda h, l, s: (.86, l * .56, .16))


def blossom():
    a = art(88, (8, 4, 10, 5), (0,)).copy(); c = a[..., :3].astype(int); a[~((c[..., 0] > 200) & ((c[..., 2] > 120) | (c[..., 1] < 210)))] = 0; return recolour(a, lambda h, l, s: (.86, max(.62, l * .9), .5))


def boulder():
    a = art(88, (8, 9, 9, 10), (0,)).copy(); c = a[..., :3].astype(int); a[(c[..., 1] > c[..., 0] + 10) | (c[..., 2] > c[..., 0] + 20)] = 0; return recolour(D.lone(a), stone)


def bush():
    a = art(144, (17, 4, 18, 5)).copy(); c = a[..., :3].astype(int); v = c.max(-1); a[(v > 168) & (c[..., 0] > 120)] = 0; return recolour(D.lone(a), fern)


def far(X, Z, lines):
    out = np.full(X.shape, 99.)
    for line in lines:
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); out = np.minimum(out, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)))
    return out


def compose():
    g = np.array(P.grid()); n = np.random.default_rng(4); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32
    noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); quick, fine = noise(8), noise(1.8)
    t = lambda a: np.tile(a, (H, W, 1))[:H * 16, :W * 16]
    low = t(recolour(art(88, (16, 21, 18, 22), (0,)), turf)); earth = t(recolour(art(88, (16, 21, 18, 22), (0,)), lambda h, l, s: (.80, l * .60, .16)))
    m = far(X, Z, WAYS) + quick * .3 + fine * .1 < 1.; low[m] = earth[m]
    high = np.zeros_like(low); stand = []; cover = np.zeros((H, W), bool); c = crown(), crown(True); tr = trunk(); clump = gaussian_filter(n.standard_normal((H, W)), 2.2); clump /= clump.std()
    for z in range(1, H + 4):
        for x in range(-1 - (z // 2) % 2, W, 2):
            if z % 2: continue
            cells = [(x + i, z - k) for i in range(3) for k in (0, 1, 2)]                # its top row may lean over open ground; nothing lower may
            if any(0 <= a < W and 0 <= b < H and g[b, a] != 1 for a, b in cells): continue
            if z >= H and 29 < x < 36: continue                                       # the way in stays open
            stand.append((z, x, c[int(clump[min(H - 1, z), max(0, min(W - 1, x))] > .7)], True))
            for i in range(3):
                for k in (1, 2, 3):
                    if 0 <= x + i < W and 0 <= z - k < H: cover[z - k, x + i] = True
    for x, z in P.TREES: stand.append((z, x - 1, c[int(n.random() < .3)], True))
    shade = np.zeros(X.shape)
    for z, x, a, _ in stand: shade = np.maximum(shade, np.clip(1.25 - np.hypot((X - x - 1.5) / 1.9, (Z - z - .5) / .85), 0, 1))
    low[shade > .25, :3] = (low[shade > .25, :3] * .74).astype(np.uint8) & 248
    ferns = [(z, x + i) for x, z, k in P.THICKETS for i in range(k)] + [(z, x + 1) for x, z in P.TREES] + [(int(z), int(x)) for z, x in np.argwhere((g == 1) & ~cover) if not any(q[0] == z and q[1] + 1 == x for q in stand)]
    leaf = np.zeros((H * 16, W * 16, 4), np.uint8)                                             # what looks open and is not gets a fern
    for z, x, a, _ in stand: over(leaf, a, x * 16, z * 16 - 48)
    full = (leaf[..., 3] > 0).reshape(H, 16, W, 16).mean((1, 3)); ferns += [(int(z), int(x)) for z, x in np.argwhere((g == 1) & (full < .62)) if (z, x) not in ferns and not any(q[0] == z and q[1] + 1 == x for q in stand)]
    bo = boulder(); todo = [(z + 1, 'stone', x, z, None) for x, z in P.STONES] + [(z + .9, 'crown', x, z, a) for z, x, a, _ in stand] + [(z + 1, 'fern', x, z, None) for z, x in ferns]; b = bush()
    for _, what, x, z, a in sorted(todo, key=lambda q: q[0]):
        if what == 'stone': over(high, bo, x * 16, z * 16)
        elif what == 'fern': over(high, b, x * 16, z * 16 + 1 - 1)
        else: over(high, tr, x * 16 + 16, z * 16); over(high, a, x * 16, z * 16 - 48)
    free = distance_transform_edt(g == 0); bl = blossom(); spots = [(int(x), int(z)) for z, x in np.argwhere(free > 1.5) if far(np.array([x + .5]), np.array([z + .5]), WAYS)[0] > 2]; n.shuffle(spots); moon = lambda x, z: any(((x - a) / c_) ** 2 + ((z - b_) / d) ** 2 < 1 for a, b_, c_, d in MOONLIT)
    for x, z in [q for q in spots if moon(*q)][:26] + [q for q in spots if not moon(*q)][:16]: over(low, bl, x * 16, z * 16)
    deep = np.kron(distance_transform_edt(g != 0), np.ones((16, 16))); deep = gaussian_filter(deep, 9); f = np.clip(1.08 - deep * .11, .5, 1)[..., None]; f = np.ceil(f * 8) / 8; high[..., :3] = (high[..., :3] * f).astype(np.uint8) & 248
    return low, high, g


def light(im):
    """one pale moon: the clearings lie under it, the trees keep most of it off the rest"""
    Z, X = np.mgrid[:H * 16, :W * 16] / 16; k = np.zeros(X.shape)
    for x, z, a, b in MOONLIT: k = np.maximum(k, np.clip(1.5 - np.hypot((X - x) / a, (Z - z) / b), 0, 1))
    r = np.random.default_rng(8).standard_normal(X.shape); r = gaussian_filter(r, 7) / .04 * .07 + gaussian_filter(r, 1.2) / .23 * .04; k = np.clip(k + np.where(k > 0, r, 0), 0, 1); k = np.ceil(k * 4 - .15) / 4; f = np.array([.86, .86, .96]) + (np.array([1.22, 1.22, 1.2]) - np.array([.86, .86, .96])) * k[..., None]; out = im.copy()
    out[..., :3] = np.clip(im[..., :3] * f, 0, 248).astype(np.uint8) & 248; return out


def walkable(g):
    ev = np.where(g == 0, 0, 255); ev[H - 1, ev[H - 1] == 0] = 1; ev[0, 31:33] = 2
    for n, (x, z) in enumerate(P.CHESTS): ev[z, x] = 100 + n
    return ev


if __name__ == '__main__':
    from tla_pieces import Canvas, pack
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args(); low, high, g = compose(); ev = walkable(g); low, high = light(low), light(high); high[high[..., 3] == 0] = 0
    if a.draft: im = low.copy(); over(im, high, 0, 0); im = im[..., :3]; Image.fromarray(im).resize((W * 24, H * 24), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); raise SystemExit
    D.sink(low, high, ev); low, high = D.balance(low, high, 1498); c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 13)
    if a.png: im = D.picture(c, np.zeros((H * 16, W * 16, 3), np.uint8)); Image.fromarray(im).resize((W * 24, H * 24), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write: print(pack(c, 'fab_violet_forest', 'Field_FabVioletForest', 'Our own forest, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/violet_forest.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True)); from tla_import import MAPS; s = MAPS / 'fab_violet_forest/map.s'; s.write_text(s.read_text().replace('\ttreasure_spots_end', ''.join(f'\ttreasure_spot {x}, {z}, {100 + n}\n' for n, (x, z) in enumerate(P.CHESTS)) + '\ttreasure_spots_end', 1))
