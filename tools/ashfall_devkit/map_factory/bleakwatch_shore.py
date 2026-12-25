#!/usr/bin/env python3
"""Bleakwatch, its land drawn again (25 December 2026): a wall of packed salt that follows the shore, brine standing in the pans, lamps by the
doors. The houses, doors, graves, gate, landing stage and everybody's place are bleakwatch.py's; only the ground under them is new.

    bleakwatch_shore.py --png OUT.png [--write]"""
import argparse, colorsys
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt
import bleakwatch as B
import town_forge as T
from tla_pieces import Canvas, Source, pack, pixels
from whole_pieces import whole
D = T.D; W, H = B.W, B.H
LINE = T.bend(((0, 62), (17, 45), (20, 42), (22, 39.6), (25, 37.2), (28, 34.9), (30.5, 32.7), (32.5, 30.8), (34.5, 28.9), (36, 27.4), (37.4, 26.3), (39, 25.8), (46, 25.6)))      # the top of the wall, column by column
RIDGE = 38                                                           # and the square where it turns north
PONDS = ((1.3, 28.25, 4.75, 30.7), (6.3, 28.25, 8.8, 30.7), (1.3, 32.3, 4.75, 34.7), (6.3, 32.3, 8.8, 34.7), (1.3, 36.3, 4.75, 38.6), (6.3, 36.3, 8.8, 38.6))
LAMPS = ((25, 15), (6, 17), (34, 21), (5, 24), (16, 7), (20, 7), (36, 24), (24, 32))
MORE = ((B.ROCK, 17, 40), (B.ROCK, 19, 40), (B.ROCK, 11, 8), (B.ROCK, 26, 6), (B.SACK, 13, 10), (B.LUMP, 11, 29), (B.LUMP, 30, 26), (B.LUMP, 24, 33))
GONE = ((B.ROCK, 25, 35), (B.ROCK, 12, 12), (B.ROCK, 19, 9), (B.LUMP, 21, 11))      # they stood in the middle of nothing
_colour = {}


def colours(s, key):
    if key not in _colour: _colour[key] = np.array([B.salt(key, i, v) for i, v in enumerate(s.colours[key[1]])], np.uint8)
    return _colour[key]


def draw(s, tiles, w, h):
    """{(layer, x, z): tile} as a picture"""
    a = np.zeros((h * 8, w * 8, 4), np.uint8)
    for (l, x, z), t in sorted(tiles.items(), key=lambda q: q[0]):
        p = pixels(t); on = p > 0
        if 0 <= x < w and 0 <= z < h: a[z * 8:z * 8 + 8, x * 8:x * 8 + 8][on] = np.dstack([colours(s, t[1])[p], np.full((8, 8), 255, np.uint8)])[on]
    return a


def thing(s, t):
    """a whole thing with the dark of its doorway, its corner at its box's"""
    box, seed, erase, _ = t; x0, z0, x1, z1 = box; q = whole(s, box, [seed], erase, other=B.posts(s)); d = {(l, x - x0 * 2, z - z0 * 2): v for (l, x, z), v in q.items()}
    for x, z in {(x // 2, z // 2) for _, x, z in q}:
        for i in (0, 1):
            for j in (0, 1):
                v = s.tile(0, x * 2 + i, z * 2 + j)
                if v and v[1][1] == 7 and x > x0 + 1: d[0, (x - x0) * 2 + i, (z - z0) * 2 + j] = v
    a = draw(s, d, (x1 - x0) * 2, (z1 - z0) * 2)
    if t is B.GABLE: a[:64, 88:] = 0                                # a neighbour's shade came along with it
    if t not in (B.HALL, B.GABLE, B.INN, B.STORE, B.LOW): return a
    foot = int(np.nonzero(a[..., 3].any(1))[0][-1]) - 13; a[:foot] = D.recolour(a[:foot], roof); return a


def roof(h, l, s):
    """Slate, with the salt lying only where the light catches: a roof as pale as the ground was lost in it (the author, 25 December 2026)."""
    if not (.6 < h < .84 and s < .24 and l > .16): return (h, l, s)
    return (.70, l * .98, .10) if l > .575 else (.61, .09 + (l - .16) * .56, .20)




def compose():
    s = B.Snow(255); s.extent = (4, 8, 86, 66); t = T.Town(W, H, 11); X, Z = t.X, t.Z
    sq = lambda x, z, n=2, m=2: draw(s, {(0, i, j): s.tile(0, x + i, z + j) for i in range(n) for j in range(m) if s.tile(0, x + i, z + j)}, n, m)
    rough, smooth = sq(20, 36)[..., :3], sq(22, 42)[..., :3]; t.fill(np.ones(X.shape, bool), rough)
    damp = lambda a, k, v=(0, 0, 0): np.clip(a.astype(int) * k + v, 0, 248).astype(np.uint8) & 248
    far = T.near(X, Z, B.STREETS); t.fill(t.soften((t.slow * .7 + t.quick * .8 > 1.05) & (far > 1)), damp(rough, .9))
    wall = LINE(np.clip(X, 0, W)); near_sea = np.minimum(wall - Z, RIDGE - X); t.fill(t.soften(near_sea + t.quick * .5 < 1.5), damp(rough, .88))      # spray keeps it wet
    way = t.soften(far + t.slow * .3 + t.quick * .22 < 0); t.fill(way, smooth); t.edge(way, (*damp(rough.reshape(-1, 3).mean(0), .84), 255), 1.4); t.ways = way
    # the pans: a low rim, brine inside it, and a crust where the brine has dried back
    brine = np.array(D.recolour(D.art(160, (18, 14, 19, 15), (0,)), lambda h, l, q: (.72, l * .62, .30)))[..., :3]; t.pond = np.zeros(X.shape, bool)
    for n, (x0, z0, x1, z1) in enumerate(PONDS):
        d = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(z0 - Z, Z - z1)) + t.quick * .07; bank = t.soften(d < .34); t.fill(bank, damp(smooth, 1.07)); t.edge(bank, (*damp(rough.reshape(-1, 3).mean(0), .74), 255), 1.3, below=True)
        dry = (.0, .5, .2, .0, .7, .1)[n]; pool = t.soften(d + dry * .9 * np.clip((X - x0) / (x1 - x0), 0, 1) < 0); t.fill(pool, brine); t.edge(pool, (200, 192, 224, 255), 1.4); t.pond |= pool
    # the wall
    face = sq(0, 0); strip = draw(s, {(1, i, j): s.tile(1, 26 + i, 10 + j) for i in range(2) for j in range(4) if s.tile(1, 26 + i, 10 + j)}, 2, 4); t.cliff(LINE, strip)
    sea = Z * 16 > t.top[np.minimum((X * 16).astype(int), W * 16 - 1)] + 31.5; ridge = draw(s, {(1, i, j): s.tile(1, 6 + i, 24 + j) for i in range(2) for j in range(2) if s.tile(1, 6 + i, 24 + j)}, 2, 2); x0 = RIDGE * 16
    old = B.Canvas(W, H); B.cave_wall(old, s)
    for j in range(5):
        for i in range(4):
            for l in (0, 1): B.put(old, s, l, B.GATE[0] * 2 + i, B.GATE[1] * 2 + j, 10 + i, 18 + j)
    y1 = int(t.top[x0 + 8]); sea |= (X * 16 > x0 + 16) & (Z * 16 > 104); t.low[(X * 16 > x0) & (Z * 16 > 104) & (Z * 16 < y1)] = 0; t.wall[:y1, x0:] = False; t.wall[:, x0 + 16:] = False
    bow = np.round(3 * np.sin(np.arange(H * 16) / 37.) + 2 * np.sin(np.arange(H * 16) / 15.)).astype(int) // 2 * 2
    for y in range(104, y1 + 3):                                    # it leans in and out as it goes north, but not where the landing stage crosses it
        dx = int(round(bow[y] * min(1, max(0, (19.5 * 16 - y) / 70)))); r = ridge[y % 16]; on = r[:, 3] > 0; t.low[y, x0 - 8:x0] = np.where(t.low[y, x0 - 8:x0, 3:] > 0, t.low[y, x0 - 8:x0], 0)
        if dx < 0: t.low[y, x0 + dx + 16:x0 + 16] = 0; sea[y, x0 + dx + 16:x0 + 16] = True
        if dx > 0: t.low[y, x0:x0 + dx] = np.dstack([np.tile(rough, (H, W, 1)), np.full(X.shape, 255, np.uint8)])[y, x0:x0 + dx]; sea[y, x0 + 16:x0 + 16 + dx] = False
        t.low[y, x0 + dx:x0 + dx + 16][on] = r[on]; t.wall[y, x0 + dx:x0 + dx + 16] |= on
    for k in range(14):                                             # the end of the wall is rounded off where it turns
        c = x0 + 2 + k; cut = int(round(14 - np.sqrt(14 ** 2 - k ** 2))); y = int(t.top[c]) + 32; t.low[y - cut:y + 6, c] = 0; t.wall[y - cut:y + 6, c] = False; sea[y - cut:y + 6, c] = True
    sea[t.wall] = False; sea[:104] = False; t.low[sea] = 0; t.sea = sea; t.low[:15 * 8] = np.where(draw(s, {(l, x, z): old.tiles[l][z, x] for l in (0, 1) for z in range(15) for x in range(W * 2) if old.tiles[l][z, x]}, W * 2, 15)[..., 3:] > 0, draw(s, {(l, x, z): old.tiles[l][z, x] for l in (0, 1) for z in range(15) for x in range(W * 2) if old.tiles[l][z, x]}, W * 2, 15), t.low[:120])
    # what stands on it, on the squares it has always stood on
    big = (B.HALL, B.GABLE, B.INN, B.STORE, B.LOW, B.DOME); stand = [(q, thing(s, q[0]), q[1] * 16, q[2] * 16) for q in B.THINGS if q not in GONE and not (q[0] is B.LUMP and q[1] < 10)] + [(q, thing(s, q[0]), q[1] * 16, q[2] * 16) for q in MORE]
    for q, a, x, y in stand:
        m = np.zeros_like(t.low); c = a.copy(); c[:a.shape[0] * (1 if q[0] in big else 2) // 3] = 0
        for u in range(0, 11 if q[0] in big else 5, 2): D.over(m, c, x + u, y + u // 3)
        m = (m[..., 3] > 0) & (t.low[..., 3] > 0) & (Z > 7); t.low[m, :3] = (t.low[m, :3] * .74).astype(np.uint8) & 248
    for q, a, x, y in sorted(stand, key=lambda q: q[3] + q[1].shape[0]): D.over(t.high, a, x, y)
    lump = thing(s, B.LUMP)
    for q in B.THINGS:
        if q[0] is B.LUMP and q[1] < 10: D.over(t.low, lump, q[1] * 16, q[2] * 16)
    for box, x, z, n in B.FENCES:
        fc = Canvas(W, H); B.fence(fc, s, box, x, z, n); D.over(t.high, draw(s, {(1, i, j): fc.tiles[1][j, i] for j, i in np.argwhere(fc.tiles[1] != None)}, W * 2, H * 2), 0, 0)      # noqa: E711
    st = Canvas(W, H); st.lift(s, 22, 5, 6, 3, 37, 21, 0, layers=(1,), skip=((10, 12, 2, 6),)); t.stage = draw(s, {(1, i, j): st.tiles[1][j, i] for j, i in np.argwhere(st.tiles[1] != None)}, W * 2, H * 2); t.stage[23 * 16:, :38 * 16] = 0; D.over(t.high, t.stage, 0, 0)      # noqa: E711
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1)); t.lamps = []
    for x, z in LAMPS:
        D.lit(t.low, x * 16 + 8, z * 16 + 8); D.lit(t.high, x * 16 + 8, z * 16 + 8); D.over(t.high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return s, t


def walkable(t):
    cell = lambda m: m.reshape(H, 16, W, 16).mean((1, 3)); ev = np.zeros((H, W), int); ev[(cell(t.high[..., 3] > 0) > .2) | (cell(t.wall) > .34) | (cell(t.sea) > .1) | (cell(t.pond) > .25)] = 255
    ev[:7] = 255; ev[H - 1] = 255; ev[:, 0] = 255; ev[:, W - 1] = 255
    for x, z in LAMPS: ev[z, x] = 255
    for x, z in B.DECK: ev[z, x] = 0
    for n, squares in B.EVENTS.items():
        for x, z in squares: ev[z, x] = n
    for n in (2, 3, 4, 5):
        (x, z), = B.EVENTS[n]; ev[z, x - 1] = ev[z, x + 1] = 255; ev[z + 1, x] = 0
    seen = {(12, 40)}; todo = [(12, 40)]
    while todo:
        x, z = todo.pop()
        for p in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if p not in seen and 0 <= p[0] < W and 0 <= p[1] < H and ev[p[1], p[0]] != 255:
                seen.add(p)
                if ev[p[1], p[0]] < 50: todo.append(p)
    people = [(88, 480), (568, 376), (264, 312), (312, 132), (136, 376), (312, 296), (284, 292), (128, 282), (376, 312), (352, 296), (244, 350), (264, 364), (200, 632), (424, 250), (120, 282), (536, 346), (120, 378), (288, 120), (312, 344)]
    bad = [(x // 16, z // 16) for x, z in people if (x // 16, z // 16) not in seen]; assert not bad, bad
    for n, squares in B.EVENTS.items(): assert any(q in seen for q in squares), ('out of reach', n)
    lost = [(int(x), int(z)) for z, x in np.argwhere(ev == 0) if (x, z) not in seen]; print('ground nobody can reach', len(lost), lost[:12])
    for x, z in lost: ev[z, x] = 255
    return ev


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    s, t = compose(); ev = t.ev = walkable(t); low, high = t.low, t.high
    for n in (2, 3, 4, 5):                                          # a door is behind whoever stands in it
        (x, z), = B.EVENTS[n]; q = np.s_[z * 16 - 16:z * 16 + 16, x * 16:x * 16 + 16]; m = high[q][..., 3] > 0; low[q][m] = high[q][m]; high[q] = 0
    m = t.stage[..., 3] > 0; q = np.zeros(m.shape, bool); q[21 * 16 + 8:23 * 16 + 8] = True; m &= q; low[m] = t.stage[m]; high[m] = 0      # and the boards are under whoever walks on them
    D.sink(low, high, ev); print('tiles needed', t.count())
    if min(1010 - t.count()[0], 1498 - sum(t.count())) < 0: low, high = D.balance(low, high, 1470)
    c = Canvas(W, H); c.event = ev; found = []
    for seed in range(6): c.tiles = D.tiles(low, high, 13, seed=seed); found.append((D.Mixed.error, seed))
    c.tiles = D.tiles(low, high, 13, seed=min(found)[1]); c.shape = [[(0, 0, 0, 0)] * W for _ in range(H)]
    if a.png:
        im = D.picture(c, D.show((np.zeros_like(low),), a.png)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write:
        sea = D.source(91)
        print(pack(c, 'fab_bleakwatch', 'Field_FabBleakwatch', 'Our own town, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/bleakwatch_shore.py', (D.Mixed, sea), sea=(sea, 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else B.salt(key, n, v), anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
