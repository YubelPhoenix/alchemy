#!/usr/bin/env python3
"""The ground before the Observatory, drawn again (25 December 2026): the gate country's own brown rock and soft grass, and what is left of a court.

The tower, its paving, the broken court wall and the fallen blocks are all the stonework of a Lost Age ruin (map 187); only the round lens is ours. Doors, ways in and out and the scene's tables keep their places.
    observatory_front.py --png OUT.png [--write]"""
import argparse, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import town_forge as T
from town_forge import over, whole, recolour
import observatory_land as L, observatory_exterior as X
HERE = Path(__file__).resolve().parent
W, H, DOOR, ENTRY = 32, 36, (18, 15), (20, 34)


DROP = (5, 0)      # how far east the eastern slope is moved out
SAND = lambda c: c[..., 0].astype(int) >= 192
rng = np.random.default_rng(25)


def drawn(size, words, art, header, pal, skip=()):
    im = np.zeros((size[1] * 16, size[0] * 16, 4), np.uint8); pal = np.array(pal, np.uint8).reshape(-1, 3)
    for l in range(3):
        for z, x in np.ndindex(size[1], size[0]):
            for i, e in enumerate(words(x, z, l)):
                if not e & 1023: continue
                v = np.array(X.t.viewer.tile_pixels(art, header[7 + l] * 512 + (e & 1023), e)).reshape(8, 8); q = im[z * 16 + i // 2 * 8:z * 16 + i // 2 * 8 + 8, x * 16 + i % 2 * 8:x * 16 + i % 2 * 8 + 8]; on = v > 0; q[on, :3] = pal[np.minimum((e >> 12) * 16 + v, len(pal) - 1)][on]; q[on, 3] = 255
    return im


def ruin():
    f = X.load_facade(); return drawn((28, 35), lambda x, z, l: X.t.metatile(f, l, x, z), f['art'], f['header'], f['palette'])


def land():
    """the mountain behind, the slope in the west, and the same slope the other way round in the east"""
    s = L.Land(); s.patch(21, 2, 31, 9, 0, 0, skip=[(31, 8), (31, 9)])
    for x in range(11, W):
        for z in range(6): s.at[z][x] = (13 + x % 4, z + 2) if z > 1 else (27 + (x - 11) % 4, 2) if z == 0 else (29 + x % 2, 3)
    s.patch(32, 3, 45, 24, 0, 7, skip=[(45, z) for z in range(21, 25)]); s.patch(32, 3, 45, 24, 18 + DROP[0], 7 + DROP[1], skip=[(45, z) for z in range(21, 25)], mirror=True)
    for x in range(7):
        for z in range(20, 24): s.at[z + 4][x] = ((36 if z == 20 else 38) + x % 4, z)
        s.at[28][x] = (41 + x % 4, 5)
    for x in range(30, W):
        for z in range(20, 24): s.at[z + 4][x] = ((36 if z == 20 else 38) + x % 4, z)
        s.at[28][x] = (41 + x % 4, 5)
    s.shut |= {(x, z) for z in range(6) for x in range(W)}
    return s, drawn((W, H), lambda x, z, l: s.cell(x, z, l), s.d['art'], s.d['header'], s.d['palette'])


def green(a): r, g, b = (a[..., k].astype(int) for k in range(3)); return (a[..., 3] > 0) & (g > r + 6)
def earth(a): r, g, b = (a[..., k].astype(int) for k in range(3)); return (a[..., 3] > 0) & (r > g + 40) & (g > 100) & (r - b > 110)
def lone(a, least=12):
    """without crumbs"""
    from scipy.ndimage import label
    n, k = label(a[..., 3] > 0, np.ones((3, 3))); small = np.bincount(n.ravel()) < least; a = a.copy(); a[small[n]] = 0; return a


def bare(r, x0, y0, x1, y1, least=12, through=False):
    """stone out of the ruin, without the grass and earth it lies in (`through`: nor what grows in its joints)"""
    from scipy.ndimage import label
    a = r[y0:y1, x0:x1].copy(); m = green(a) | earth(a) | (a[..., 3] == 0)
    if not through: n, _ = label(np.pad(m, 1, constant_values=True)); m = (n == n[0, 0])[1:-1, 1:-1]
    a[m] = 0; return lone(a, least)


def stone(a):
    """The tower must not be the colour of the sand it stands on: old grey stone, the ivy dry."""
    return recolour(a, lambda h, l, s: (.22, l * .62, s * .34) if h > .19 else (.10, min(.92, l * .97), min(s, .6) * .34))


def tower(r):
    """Two storeys of the ruin's wall. The doorway is its own; the bays beside it are its one clear bay, set in a row."""
    a = np.zeros((272, 288, 4), np.uint8); half = lambda q: np.hstack([q, q[:, ::-1]]); cells = {k: [x for x in range(9, 20) if not green(r[(2 + k) * 16:(3 + k) * 16, x * 16:x * 16 + 16]).any()] for k in range(3)}
    def wall(x0, x1, y0, rows):
        for j in range(rows):
            for i in range((x1 - x0) // 16): c = cells[j % 3]; q = 14 if 14 in c else c[0]; q = c[(i * 3 + j) % len(c)]; a[y0 + j * 16:y0 + j * 16 + 16, x0 + i * 16:x0 + i * 16 + 16] = r[(2 + j % 3) * 16:(3 + j % 3) * 16, q * 16:q * 16 + 16]
    def top(x0, x1, y): a[y:y + 24, x0:x1] = np.tile(r[352:376, 32:96], (1, 6, 1))[:, :x1 - x0]
    foot = r[136:144, 176:208]; wall(56, 232, 40, 5); top(56, 232, 16); wall(8, 280, 128, 7); top(8, 280, 104); a[232:240, 8:280] = np.tile(foot, (1, 9, 1))[:, :272]
    bay = r[96:144, 176:208]; a[192:240, 56:232] = half(np.hstack([bay, bay, r[96:144, 208:232]])); a[192:240, 8:56] = np.hstack([bay, bay[:, :16]]); a[192:240, 232:280] = a[192:240, 8:56][:, ::-1]
    over(a, half(bare(r, 200, 144, 232, 169)), 112, 240); over(a, half(r[84:96, 208:232]), 120, 180)
    for x, y, q in ((22, 134, (152, 80, 180, 96)), (214, 150, (152, 80, 180, 96)), (190, 60, (152, 80, 180, 96)), (84, 44, (188, 32, 214, 48))): b = r[q[1]:q[3], q[0]:q[2]].copy(); b[~green(b)] = 0; over(a, b, x, y)
    a = stone(a)
    lens = np.array(Image.open(HERE / 'frozen/observatory_lens.png').convert('RGBA')); y, x = np.mgrid[:len(lens), :len(lens)]; glass = np.hypot(y - 22.5, x - 22.5) < 14; ring = stone(lens); ring[glass] = lens[glass]; over(a, ring, 144 - 23, 73 - 23)
    return a


def grass(im, open_):
    """Grass at the foot of the rocks and round the walls, its edge as soft as the gate's own: three shades between the green and the sand."""
    Z, X_ = np.mgrid[:H * 16, :W * 16]; noise = lambda q: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((H * 16, W * 16)), q)); road = np.where(Z < 330, 296, 296 + 30 * np.clip((Z - 330) / 190, 0, 1) ** 1.4)
    near = distance_transform_edt(open_); g = 1.10 - near / 40 - np.clip((66 - np.abs(X_ - road)) / 40, 0, 1) * 1.3; g = np.maximum(g, 1 - np.hypot((X_ - 96) / 80, (Z - 512) / 40)); g = np.maximum(g, 1 - np.hypot((X_ - 440) / 88, (Z - 500) / 48)); g += .22 * noise(16) + .08 * noise(5)
    a = T.view(152)[416:432, 576:608, :3]; turf = np.tile(np.vstack([a, a[:, ::-1]]), (H // 2 + 1, W // 2 + 1, 1))[:H * 16, :W * 16]
    from scipy.ndimage import binary_dilation
    pale = im[..., :3].astype(int).sum(-1) > 500; sandy = binary_dilation(open_, iterations=15, mask=pale | open_) & pale      # up to the rocks themselves, not to the squares they stand in
    for level, c in ((.34, (208, 200, 112)), (.39, (184, 184, 88)), (.44, (160, 168, 64))): im[sandy & (g > level), :3] = c
    m = sandy & (g > .49); im[m, :3] = turf[m]


def build():
    s, im = land(); r = ruin(); t = T.Town(W, H, 25); sand = im[34 * 16:35 * 16, 8 * 16:14 * 16].copy()
    for x, z in ((12, 18), (23, 18), (12, 23), (23, 23)): im[z * 16:z * 16 + 32, x * 16:x * 16 + 32] = np.vstack([sand[:, :32]] * 2)
    dark = im[..., :3].astype(int).sum(-1) < 330; shut = dark.reshape(H, 16, W, 16).sum((1, 3)) >= 14; seen, q = {ENTRY}, [ENTRY]
    while q:
        x, z = q.pop()
        for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if c not in seen and 0 <= c[0] < W and 0 <= c[1] < H and not shut[c[1], c[0]]: seen.add(c); q.append(c)
    closed = np.ones((H, W), bool)
    for x, z in seen: closed[z, x] = False
    t.wall = np.kron(closed, np.ones((16, 16), bool)); open_ = ~t.wall; open_[:240, 152:440] = False; grass(im, open_); t.low[:] = im
    pave = stone(bare(r, 214, 168, 250, 232, through=True)); over(t.low, pave, 280, 264); over(t.low, pave[:44, ::-1], 280, 330); over(t.low, pave[10:30], 292, 392)
    a = tower(r); t.stood.append(('house', a, 152, 0, True))
    w = stone(bare(r, 76, 352, 150, 400)); t.stood += [('wall', w, 178, 336, True), ('wall', w[:, ::-1].copy(), 414 - w.shape[1], 336, True)]
    b, d = (stone(bare(r, *q)) for q in ((184, 172, 216, 192), (316, 401, 338, 418)))
    for k, (a, x, y) in enumerate(((d, 256, 372), (b[:, ::-1].copy(), 312, 388), (b, 218, 268), (d, 366, 280), (b, 240, 440), (d, 356, 452))): t.stood.append((f'block{k}', a, x, y, True))
    exits = [(x, H - 1) for x in range(1, W - 1) if (x, H - 2) in seen] + [(x, z) for x, n in ((0, 1), (W - 1, W - 2)) for z in range(29, H - 1) if (n, z) in seen]
    t.lay(); q = np.s_[256:272, 264:328]; m = t.high[q][..., 3] > 0; t.low[q][m] = t.high[q][m]; t.high[q] = 0      # the front step is stood on, not behind
    t.settle({2: DOOR}, {1: exits}, {}, ENTRY); return t


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); t = build(); print('tiles', t.count())
    if a.png: t.picture(a.png)
    if a.write:
        open_ = {(int(x), int(z)) for z, x in np.argwhere(t.ev == 0)}; c = t.low[..., :3].astype(int); soft = ((c.sum(-1) > 560) & (c[..., 0] - c[..., 2] > 50)).reshape(H, 16, W, 16).mean((1, 3))
        for name, text in zip(('exterior_floor', 'footprint_sand'), X.floor_inc(dict(walk=open_ | {DOOR}, sand={(x, z) for x, z in open_ if soft[z, x] > .8}))): (X.t.ROOT / f'games/tbs/src/scene/observatory_{name}.inc').write_text(text.replace('observatory_exterior.py --install', 'observatory_front.py --write'))
        t.write('fab_observatory_exterior', 'Field_FabObservatoryExterior', 'The Observatory seen from the south: tools/ashfall_devkit/map_factory/observatory_front.py', {2: DOOR})
