#!/usr/bin/env python3
"""The Endless Stair drawn anew (the author, 24 December 2026: "quality control wasnt done here at all"): one road that winds down a shaft, not ledges ruled
with a straight edge. Its floor, its rim of crystal, the walls behind and the faces that hang into the dark are the Lost Age's crystal chamber (map 87), let
down column by column along a line that bends; its steps are real steps (Bilibin's), cut in the same stone. Stone at the top, violet from halfway.
    stair_road.py --png OUT.png [--write]"""
import argparse, colorsys
import numpy as np
from PIL import Image
import town_forge as T
from town_forge import D, over, recolour, view
from nereth_backdrop import view as nereth

W, H = 30, 62
ROAD = (((11.4, 4.2, 1.35), (18, 4.4, 1.35), (22.4, 6.2, 1.4), (23, 9.4, 1.35), (18.4, 11.9, 1.35), (11, 12.6, 1.4), (6, 14.6, 1.4), (5.4, 18.4, 1.35), (10, 21, 1.35), (17.4, 21.6, 1.4), (23, 23.4, 1.4), (24.4, 27, 1.35), (20, 30.2, 1.35), (12, 30.8, 1.4), (6.6, 32.8, 1.4),
         (5.6, 36.6, 1.35), (10, 39.4, 1.35), (18, 40, 1.4), (23.6, 41.8, 1.4), (24.4, 44.4, 1.35), (20, 46.8, 1.35), (12, 47.2, 1.4), (5.8, 48.8, 1.4), (4.2, 52.6, 1.35), (4.2, 58.4, 1.35), (5.4, 60, 1.2), (31, 60, 1.2)),)
STEPS = ((22, 7, 3, 3), (4, 15, 3, 3), (23, 24, 3, 3), (4, 34, 3, 3), (23, 42, 3, 3), (3, 51, 3, 7))      # column, row, wide, long
VISTA = 8, 50, 16, 9


def art(box): return D.art(87, box, (0, 1), rows=range(14))


def pieces():
    big = art((3, 3, 22, 23)); q = lambda x0, y0, x1, y1: big[y0 - 48:y1 - 48, x0 - 48:x1 - 48].copy()
    return dict(floor=q(176, 104, 208, 120), face=q(128, 140, 160, 206), wall=q(208, 59, 240, 96), left=q(122, 262, 128, 294), rail=q(160, 320, 192, 327), sprigs=[q(128, 112, 144, 128), q(144, 112, 160, 128), q(272, 112, 288, 128), q(288, 144, 304, 160), q(96, 160, 112, 176)], shard=q(192, 176, 208, 218))


def bare(a):
    """a sprig of crystal without the square of floor it was drawn on: the floor is the only grey in it"""
    h = np.array([colorsys.rgb_to_hls(*(c / 255.)) for c in a[..., :3].reshape(-1, 3)]).reshape(a.shape[:2] + (3,)); a = a.copy(); a[(h[..., 2] < .24) & (h[..., 1] < .78)] = 0; ids, _ = T.label(a[..., 3] > 0, np.ones((3, 3))); n = np.bincount(ids.ravel()); a[n[ids] < 6] = 0; return a


def stone(amount):
    def f(h, l, s):
        r = np.array(colorsys.hls_to_rgb(h, l, s)); g = float(r @ (.35, .45, .2)); q = np.clip(r * (1 - amount) + g * np.array((1.08, 1., .82)) * amount, 0, 1); return colorsys.rgb_to_hls(*q)
    return f


def plain(a): return a


def compose():
    P = pieces(); P['sprigs'] = [bare(a) for a in P['sprigs']]; t = T.Town(W, H, 41); X, Z = t.X, t.Z; h, w = H * 16, W * 16; road = t.soften(T.near(X, Z, ROAD) + (t.slow * .10 + t.quick * .10) * (Z < 56) < 0, 0)
    pts = [(X - (a[0] + b[0]) / 2) ** 2 + ((Z - (a[1] + b[1]) / 2) * 1.6) ** 2 for a, b in zip(ROAD[0], ROAD[0][1:])]; t.band = np.digitize(np.argmin(pts, 0), (10, 14)); kit = lambda z, x=0: P      # stone, then half and half, then violet: the colour is changed a tile at a time, when all is drawn
    low, high = t.low, t.high; low[..., 3] = 255
    up = road & ~np.roll(road, 1, 0); down = road & ~np.roll(road, -1, 0)
    for z, x in np.argwhere(up):
        if z > 57 * 16: continue
        t.band[max(0, z - 40):z, x] = t.band[z, x]
                                           # the wall it was cut from stands behind it
        a = kit(z, x)['wall']; a = a[:, x % a.shape[1]]; on = a[:, 3] > 0; ys = np.arange(len(a)) + z - len(a) + 1; ok = on & (ys >= 0); low[ys[ok], x] = a[ok]
    x0, z0, vw, vh = (v * 16 for v in VISTA); cover = np.zeros((h, w), bool); cover[z0:z0 + vh, x0:x0 + vw] = True
    far = P['face'][12:60].copy(); far = np.concatenate([far, np.roll(far, 16, 1)]); far[..., :3] = (far[..., :3] * .17).astype(np.uint8) // 8 * 8; back = np.tile(far, (H * 16 // 96 + 1, W // 2, 1))[:h, :w]; empty = low[..., :3].sum(2) == 0; low[empty] = back[empty]      # the far side of the shaft
    body = np.concatenate([P['face'][12:60], np.roll(P['face'][12:60], 16, 1)])                         # and rock closes the view on the right
    for x in range(x0 + vw - 20, w):
        for z in range(z0 - 50 + int(6 * np.sin(x / 9.) + 5 * np.sin(x / 4.3)), z0 + vh + 16):
            if x > x0 + vw - 8 + 5 * np.sin(z / 7.) + 4 * np.sin(z / 3.1): (high if cover[z, x] else low)[z, x] = body[(z - z0) % 96, x % 32]
    for x in range(5 * 16, x0 + 24):                                 # and on the left, beside the last stair
        for z in range(z0 - 32, z0 + vh + 16):
            if x < x0 + 10 + 5 * np.sin(z / 6. + 1) + 4 * np.sin(z / 2.9): (high if cover[z, x] else low)[z, x] = body[(z - z0) % 96, x % 32]
    for z, x in np.argwhere(down):                                   # and falls away into the dark before it
        a = kit(z, x)['face']; a = a[:, x % a.shape[1]] if z < 44 * 16 or z > 57 * 16 or x < 100 else np.concatenate([a[:16, x % a.shape[1]], a[-24:, x % a.shape[1]]]); on = a[:, 3] > 0; ys = np.arange(len(a)) + z + 1; ok = on & (ys < h); t.band[z:z + 70, x][~road[z:z + 70, x]] = t.band[z, x]
        for y, c in zip(ys[ok], a[ok]):
            if not cover[y, x]: low[y, x] = c
            elif c[:3].astype(int).sum() > 90: high[y, x] = c
    low[road] = np.tile(P['floor'], (H, W // 2, 1))[road]; high[road] = 0
    top = np.zeros((h, w), int)
    for z in range(1, h): top[z] = np.where(road[z], top[z - 1] + 1, 0)
    m = road & (top < 5) & (top > 0) & (Z > 1); low[m, :3] = (low[m, :3] * .74).astype(np.uint8) & 248
    for z in range(h):                                               # its rim, a string of crystal, on both sides
        r = road[z].astype(int)
        for x in np.nonzero(np.diff(r) == 1)[0]: a = kit(z, x)['left']; b = a[z % len(a)]; s = np.s_[max(0, x - 2):x + 4]; b = b[-(x + 4 - max(0, x - 2)):]; low[z, s][b[:, 3] > 0] = b[b[:, 3] > 0]
        for x in np.nonzero(np.diff(r) == -1)[0]:
            a = kit(z, x)['left']; b = a[z % len(a)][::-1]; s = low[z, x - 2:x + 4]; b = b[:len(s)]; s[b[:, 3] > 0] = b[b[:, 3] > 0]
    for z, x in np.argwhere(road & ~np.roll(road, 1, 0) & (Z > 57) & (X > 6)): a = P['rail'][:, x % 32]; on = a[:, 3] > 0; low[z - 3 + np.nonzero(on)[0], x] = a[on]      # the balcony's edge
    tread = view(31)[22:70, 212:228]                                  # the steps
    for x, z, n, long in STEPS:
        k = kit(z * 16 + 8, x * 16 + 8); pale = k['floor'][..., :3].astype(int).reshape(-1, 3); lit = pale.sum(1); hi, lo = pale[lit > np.percentile(lit, 70)].mean(0), pale[lit < np.percentile(lit, 20)].mean(0)
        g = tread[..., :3].astype(float) @ (.3, .59, .11); g = (g - g.min()) / (g.max() - g.min()); a = np.dstack([(lo * .35 + (hi * 1.12 - lo * .35) * g[..., None]).clip(0, 248).astype(np.uint8) & 248, np.full(g.shape, 255, np.uint8)])
        a = np.tile(a, (long * 16 // 48 + 1, n + 2, 1))[:long * 16]
        s = np.s_[z * 16:(z + long) * 16, max(0, (x - 1) * 16):(x + n + 1) * 16]; inner = T.distance_transform_edt(road)[s] > 5; b = low[s]; b[inner] = a[:, :b.shape[1]][inner]; t.steps[z:z + long, x:x + n] = True
    # crystal, a little at first and then everywhere: against the wall, never in the way
    rng = np.random.default_rng(9); clear = road.reshape(H, 16, W, 16).all((1, 3)); taken = t.steps | np.roll(t.steps, 1, 0) | np.roll(t.steps, -1, 0); solid = []
    for z, x in rng.permutation(np.argwhere(clear & ~taken)).tolist():
        if z < 20 or z > 57 or clear[z - 1, x] or not clear[z + 1, x] or rng.random() > (.2 if z < 32 else 1) or any(abs(z - a) < 2 and abs(x - b) < 2 for a, b in solid): continue
        solid.append((z, x)); a = kit(z * 16, x * 16)['sprigs'][rng.integers(5)]; over(high, a, x * 16, z * 16)
    ys = np.arange(h); jag = (13 * np.sin(ys / 5.3) + 9 * np.sin(ys / 2.3 + 1)).astype(int); t.band = np.stack([t.band[y][np.clip(np.arange(w) + jag[y], 0, w - 1)] for y in ys])      # no colour ends on a ruled line
    t.road, t.solid = road, solid
    return t


def walk(t):
    ev = np.full((H, W), 255); floor = t.road.reshape(H, 16, W, 16).mean((1, 3)); ev[floor > .6] = 0
    for z, x in t.solid: ev[z, x] = 255
    ev[:, 0] = 255; seen = {(12, 4)}; todo = [(12, 4)]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] == 0: seen.add(q); todo.append(q)
    for z, x in np.argwhere(ev == 0):
        if (x, z) not in seen: ev[z, x] = 255
    assert (28, 60) in seen, 'the road is broken'
    ev[2, 12] = 1; ev[3, 12] = 0                                     # the crack; the shore; and two scenes that lie right across the way
    for x, z in seen:
        if x == 28: ev[z, x] = 2
        if z == 35 and x < 9: ev[z, x] = 61
        if x == 9 and z > 56: ev[z, x] = 62
    t.ev = ev; return ev




def finish(t):
    """The colours changed tile by tile, so that stone and crystal are one set of tiles; and the view, in two colour rows of its own."""
    from endless_stair import Picture
    t.low = D.fewer(t.low, 820, keep=set()); c = T.Canvas(W, H); c.event = t.ev; best = min(range(6), key=lambda k: (D.tiles(t.low, t.high, 4, seed=k), D.Mixed.error)[1]); c.tiles = D.tiles(t.low, t.high, 4, seed=best); rows = D.Mixed.colours
    hue = lambda m: [[(0, 0, 0) if not any(q) else tuple(min(248, int(round(v * 31)) * 8) for v in colorsys.hls_to_rgb(*stone(m)(*colorsys.rgb_to_hls(*(v / 255 for v in q))))) for q in r] for r in rows]
    D.Mixed.colours = [list(map(list, r)) for m in (1, .55, 0) for r in hue(m)]
    for l in (0, 1):
        for z, x in np.ndindex(H * 2, W * 2):
            q = c.tiles[l][z, x]
            if q: c.tiles[l][z, x] = q[0], ('mix', q[1][1] + 4 * int(np.bincount(t.band[z * 8:z * 8 + 8, x * 8:x * 8 + 8].ravel()).argmax()))
    v = Picture(nereth(VISTA[3] * 16)); x0, z0, vw, vh = VISTA
    for j, k in np.ndindex(vh * 2, vw * 2):
        if not t.road[z0 * 16 + j * 8:z0 * 16 + j * 8 + 8, x0 * 16 + k * 8:x0 * 16 + k * 8 + 8].any():
            Z, X = z0 * 2 + j, x0 * 2 + k; rock = c.tiles[1][Z, X]; c.tiles[0][Z, X] = None      # the lower layer is all but full: the view hangs on the upper one, and lies under only where rock comes before it
            if not rock: c.tiles[1][Z, X] = v.tile(k, j)
            elif not np.frombuffer(rock[0], np.uint8).all(): c.tiles[0][Z, X] = v.tile(k, j)
    return c, [D.Mixed, v]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--write', action='store_true'); a = p.parse_args(); t = compose(); walk(t); print('tiles wanted', t.count(), 'crystals', len(t.solid)); c, sources = finish(t)
    if a.png:
        from endless_stair import preview
        preview(c, sources, a.png, 1); D.overlay(np.asarray(Image.open(a.png)), t.ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write: print(T.pack(c, 'fab_endless_stair', 'Field_FabEndlessStair', 'The way down, from Lost Age pieces: tools/ashfall_devkit/map_factory/stair_road.py', sources + [D.source(87)], split=True)); f = T.MAPS / 'fab_endless_stair/map.s'; f.write_text(f.read_text().replace('124, 2, 1, 3, 1,', '124, 3, 2, 1, 1,'))      # the upper layer, crystals and the view, lies behind people here
