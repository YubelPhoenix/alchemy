#!/usr/bin/env python3
"""High-Roost of the Drowned Reach: straw huts on three ledges of a bare rock, the highest dry ground there is, where places are bought and sold.

Our own place, built from pieces of the Lost Age: the huts of map 102, the gateway of map 100, rock of map 237, stairs of map 126. The ledges and the
rock's own outline are bent pixel by pixel, and the sea lies far below all round it. `high_roost.py --png OUT.png [--draft] [--write]`"""
import argparse
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label
import deepberth as D
import flora
import last_quays as L
from tla_pieces import Canvas, pack

W, H = L.W, L.H = D.W, D.H = 36, 44
D.GLOW = np.zeros((H * 16, W * 16), bool)
art, recolour, over, lone = D.art, D.recolour, D.over, D.lone
D.TEXTURE.update(roost_grass=(160, (21, 9), .17, .235, .13), roost_path=(91, (33, 35), .09, .33, .13), roost_rock=(237, (9, 31), .69, .20, .11))
LAND, CLIFF, SEA = range(3)
CX, DROP, FALL = 18., 2.6, 3.4
ledges = (lambda x: 13.6 - 1.5 * np.cos((x - 17) / 5.2), lambda x: 25.2 + 1.3 * np.cos((x - 11) / 5.6))       # where the top and the middle ledge stop, by column
half = lambda z: np.interp(z, (0, 2, 6, 14, 24, 33, 35.4, 36.8, 37.6, 38), (0, 7, 11, 13, 14.8, 14.8, 13.2, 10, 5.5, -9))           # half the rock's width, by row
WAY = ((9.5, 34, 1.7), (9.2, 39, 1.5), (8.6, 45, 1.5))                                                       # the neck of land it hangs on by
STAIRS = ((22, 25, 0), (8, 11, 1))                                                                         # columns, and which ledge


def line_far(X, Z, line):
    far = np.full(X.shape, 99.)
    for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
        t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.minimum(far, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    return far


def plan():
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; n = np.random.default_rng(48); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); N = dict(slow=noise(30), quick=noise(9), fine=noise(2.2))
    out = np.abs(X - CX) - half(Z) + N['slow'] * .5 + N['quick'] * .22 + N['fine'] * .05; rock = (out < 0) & (Z > 2.2 + N['slow'] * .3); neck = line_far(X, Z, WAY) + N['slow'] * .15 + N['quick'] * .14 < 0; land = rock | neck
    cols = np.arange(W * 16) / 16; bend = lambda s: (lambda r: (lambda q: q / q.std() * .3)(gaussian_filter(r.standard_normal(W * 16), 20)) + (lambda q: q / q.std() * .11)(gaussian_filter(r.standard_normal(W * 16), 5)))(np.random.default_rng(s))
    edges = [f(cols) + bend(i + 5) for i, f in enumerate(ledges)]; k = np.where(land, LAND, SEA); down = np.full(X.shape, 99.)
    for e in edges:
        m = land & (Z >= e[None]) & (Z < e[None] + DROP); k[m] = CLIFF; down[m] = (Z - e[None])[m]
    high = np.zeros_like(X)                                          # under every edge that looks south, the rock goes down to the water
    for d in range(1, int(FALL * 16)):
        s = np.zeros_like(land); s[d:] = land[:-d]; m = s & (k == SEA) & (high == 0); high[m] = d / 16
    m = high > 0; k[m] = CLIFF; down[m] = high[m]
    return k, edges, dict(N, down=down)


STREETS = (WAY, ((9.5, 35, 1.7), (9.6, 29, 1.2)), ((9.6, 32.5, 1.), (18, 33.2, 1.3), (26, 32.6, 1.)), ((9.6, 24, 1.1), (10, 20.6, 1.2), (17, 20.4, 1.2), (23.4, 19.6, 1.2), (23.4, 16.5, 1.2)), ((23.4, 13, 1.1), (22.6, 10.4, 1.2), (17, 9.6, 1.2), (12, 9.4, 1.)))


def ground(k, N):
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; im = np.zeros((H * 16, W * 16, 4), np.uint8)
    def fill(name, m): im[m] = np.dstack([np.tile(D.texture(name), (H, W, 1)), np.full(m.shape, 255, np.uint8)])[m]
    far = np.minimum.reduce([line_far(X, Z, s) for s in STREETS]); path = (k == LAND) & (far + N['slow'] * .25 + N['quick'] * .2 + N['fine'] * .05 < 0)
    fill('roost_grass', (k == LAND) & ~path); fill('roost_path', path)
    lip = lambda m, q, c: im.__setitem__(m & (distance_transform_edt(~q) < 1.6), c)
    rock = np.tile(D.texture('roost_rock', 3, 4), (H // 4 + 1, W // 3 + 1, 1))[:H * 16, :W * 16].astype(float); down = N['down']; shade = np.array((1.3, 1., .74, .52))[np.digitize(down + N['fine'] * .07, (.95, 1.85, 2.7))]
    m = k == CLIFF; im[m] = np.dstack([np.minimum(248, rock * shade[..., None]).astype(np.uint8) & 248, np.full(k.shape, 255, np.uint8)])[m]; im[m & (down < .16)] = (112, 112, 128, 255)
    lip(k == LAND, k == SEA, (112, 112, 128, 255)); lip(k == CLIFF, k == SEA, (32, 28, 44, 255))
    foot = np.zeros(k.shape, bool); foot[6:] = (k[:-6] == CLIFF) & (N['down'][:-6] > DROP - .4) & (N['down'][:-6] < DROP); m = foot & (k == LAND); im[m, :3] = (im[m, :3] * .7).astype(np.uint8) & 248
    return im


# ---------------------------------------------------------------- what stands on it: (piece, column, row[, turned round])
HUT, TALL, TALLB, TWIN, PAIR = (102, (4, 12, 9, 17)), (102, (20, 5, 25, 12)), (102, (9, 14, 14, 21)), (102, (18, 15, 26, 23)), (102, (5, 5, 13, 11))
GATE, FIRE, NEST = (100, (14, 22, 18, 25)), (102, (4, 18, 7, 21)), (50, (13, 28, 15, 30))
SACK = 'frozen/old_mournhollow.png', (127, 127, 145, 145)                                                   # one of our own first Mournhollow's
HUTS = ((TALL, 10, 3), (HUT, 15, 4), (TWIN, 4, 14), (HUT, 13, 15), (PAIR, 24, 17), (HUT, 13, 28), (TALLB, 24, 27))
THINGS = ((GATE, 7, 34), (FIRE, 19, 30), (NEST, 28, 11), (NEST, 21, 28), (NEST, 19, 15), (D.POST, 27, 5), (D.POST2, 24, 4), (D.CRATE, 20, 7), (L.BARREL, 9, 9), (L.BARREL, 17, 19), (D.CRATES, 21, 22), (L.WOODPILE, 18, 31), (L.BARREL, 29, 33), (D.CRATE, 23, 33), (L.BARREL, 12, 19))
SACKS = ((24, 9), (25, 9), (24, 10), (25, 10), (26, 10), (26, 9))
LAMPS = ((15, 9), (20, 9), (12, 22), (20, 21), (12, 33), (22, 31), (7, 31))
BARE = {}


def straw(h, l, s):
    """old straw with the colour gone out of it, grey posts, dark doors"""
    if .2 < h < .5: return (.42, l * .40, .16)
    if h > .5: return (.62, l * .45, .2)
    if h > .1 and s > .45: return (.115, l * .62, .26)
    return (.075, l * .56, .2)


def cut(t):
    """a piece without the ground it stood on: whatever has the ground's own colours and reaches the picture's edge"""
    raw = art(*t); n = t[0]
    if n not in BARE:
        spots = {102: ((14, 9, 16, 11), (15, 16, 18, 24), (24, 26, 27, 27), (10, 22, 12, 24), (8, 11, 10, 13), (18, 0, 20, 2))}[n]
        BARE[n] = {tuple(c) for b in spots for c in art(n, b, (0,))[..., :3].reshape(-1, 3)}
    g = np.array([tuple(c) in BARE[n] for c in raw[..., :3].reshape(-1, 3)]).reshape(raw.shape[:2]) | (raw[..., 3] == 0); ids, _ = label(np.pad(g, 1, constant_values=True)); raw = raw.copy(); raw[(ids == ids[0, 0])[1:-1, 1:-1]] = 0; return lone(raw)


def item(t):
    if t == SACK:
        a = np.array(Image.open(Path(__file__).with_name('frozen') / 'old_mournhollow.png').convert('RGBA').crop(t[1])); a[a[..., 3] < 128] = 0; return lone(recolour(a, lambda h, l, s: (.10, min(.7, l * 1.25), .24)))
    if t == GATE:                                                    # two trunks and the beam across them, off the earth they stand in
        a = art(*t); z, x = np.mgrid[:a.shape[0], :a.shape[1]]; l = a[..., :3].astype(int).max(-1); keep = (z >= 1) & (z < 15) & (x > 1) & (x < 63) | (z < 45) & ((x > 1) & (x < 17) | (x > 46)); a[~keep | (z > 14) & (l > 176) | (l > 225)] = 0; return lone(recolour(a, straw))
    if t == NEST: return lone(recolour(art(*t), lambda h, l, s: None if h > .17 and h < .5 or h > .11 and l > .7 and s < .75 else (.115, l * .55, .26)))
    if t[0] == 102: return recolour(cut(t), straw)
    return L.item(t)


def compose():
    k, edges, N = plan(); low = ground(k, N); high = np.zeros_like(low); steps = np.zeros((H, W), bool); step = recolour(art(126, (13, 57, 17, 58), (0, 1)), D.timber)
    for x0, x1, i in STAIRS:
        e = edges[i][x0 * 16:x1 * 16]; z0 = int(e.min()); z1 = int(np.ceil(e.max() + DROP)) + 1; steps[z0:z1, x0:x1] = True
        for z in range(z0, z1):
            for u in (0, 8): over(low, step[2:9, :(x1 - x0) * 16].copy(), x0 * 16, z * 16 + u); low[z * 16 + u + 7, x0 * 16:x1 * 16] = (24, 20, 24, 255)
    stand = [('hut', item(t[0])[:, ::-1] if len(t) > 3 else item(t[0]), t[1], t[2]) for t in HUTS] + [('thing', item(t), x, z) for t, x, z in THINGS] + [('sack', item(SACK), x, z) for x, z in SACKS]
    drawn = L.apart(stand + [('lamp', np.full((14, 10, 4), 255, np.uint8), x, z) for x, z in LAMPS])
    cell = lambda q: (k == q).reshape(H, 16, W, 16).mean((1, 3)); bad = [(int(x), int(z)) for kind, a, x, z in stand for j in range(max(0, a.shape[0] // 16 - 1), a.shape[0] // 16) for z, x in [(z + j, x + i) for i in range(a.shape[1] // 16)] if cell(LAND)[z, x] < .8 or steps[z, x]]
    if bad: print('NOT ON THE GROUND', bad)
    for kind, t, x, z in stand:
        if kind != 'hut': continue
        m = np.zeros((H * 16, W * 16, 4), np.uint8); q = t.copy(); q[:t.shape[0] // 3] = 0
        for u in range(0, 13, 2): over(m, q, x * 16 + u, z * 16 + u // 3)
        m = (m[..., 3] > 0) & (k == LAND); low[m, :3] = (low[m, :3] * .68).astype(np.uint8) & 248
    for _, t, x, z in sorted(stand, key=lambda q: q[3] * 16 + q[1].shape[0]): over(high, t, x * 16, z * 16)
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS: D.lit(low, x * 16 + 8, z * 16 + 8); D.lit(high, x * 16 + 8, z * 16 + 8); over(high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return k, low, high, steps, edges


DOORS = {2: (12, 9), 3: (17, 8), 4: (15, 19), 5: (6, 21), 6: (26, 22), 7: (15, 32), 8: (26, 33)}      # every hut that stands here can be gone into
START = (9, 41)


def plants(k, high, steps):
    cell = lambda v: (k == v).reshape(H, 16, W, 16).mean((1, 3)); taken = (high[..., 3] > 0).reshape(H, 16, W, 16).any((1, 3)) | binary_dilation(steps, np.ones((3, 3))); Z, X = np.mgrid[:H, :W]
    way = np.minimum.reduce([line_far(X + .5, Z + .5, s) for s in STREETS]) < .4; grass = (cell(LAND) > .97) & ~way
    for x, z in DOORS.values(): taken[z:z + 3, x - 1:x + 2] = True
    return flora.dress({'open': grass}, taken, 41, (('stone', 9), ('stones', 5), ('shrub', 7), ('grass', 40), ('grass_b', 30), ('flowers', 6)))


def walkable(k, high, steps):
    ev = np.full((H, W), 255)
    for z, x in np.ndindex(H, W):
        c = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + 16]
        if (high[c][..., 3] > 0).mean() < .1 and (steps[z, x] or (k[c] == LAND).mean() > .8): ev[z, x] = 0
    ev[[0, H - 1]] = 255; ev[:, [0, W - 1]] = 255
    for x, z in LAMPS: ev[z, x] = 255
    for z in range(34, 37):
        for x in (8, 9): ev[z, x] = 0                                # through the gateway
    for n, (x, z) in DOORS.items(): ev[z, x] = n; ev[z, x - 1] = ev[z, x + 1] = 255; ev[z + 1, x] = 0
    for x in np.nonzero(ev[H - 2] == 0)[0]: ev[H - 1, x] = 1
    seen, todo = {START}, [START]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255:
                seen.add(q); todo += [q] if ev[q[1], q[0]] == 0 else []
    lost = [(int(ev[z, x]), int(x), int(z)) for z, x in np.argwhere((ev != 255) & (ev != 0)) if (x, z) not in seen]; print('shut out', lost)
    shut = [(int(x), int(z)) for z, x in np.argwhere(ev == 0) if (x, z) not in seen]; print('ground nobody can reach', len(shut), shut[:12])
    for x, z in shut: ev[z, x] = 255
    return ev


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args(); k, low, high, steps, edges = compose()
    put = lambda q, to: over(to, q[1], q[2] * 16 + (-(-q[1].shape[1] // 16) * 16 - q[1].shape[1]) // 2 // 8 * 8, q[3] * 16 + 16 - q[1].shape[0]); small = plants(k, high, steps)
    for q in small:
        if q[0].startswith('stone'): put(q, high)
    ev = walkable(k, high, steps); soft = [q for q in small if not q[0].startswith('stone')]
    if a.draft:
        for q in soft: put(q, low)
        im = D.show((low, high), '/tmp/hr_sea.png', 1); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); raise SystemExit
    for x, z in DOORS.values():
        q = np.s_[z * 16 - 16:z * 16 + 16, x * 16:x * 16 + 16]; m = high[q][..., 3] > 0; low[q][m] = high[q][m]; high[q] = 0
    before = low.copy(); D.sink(low, high, ev); D.GLOW |= (low != before).any(-1)
    for q in soft: put(q, low)
    t = lambda a: a.reshape(H * 2, 8, W * 2, 8, -1).swapaxes(1, 2).reshape(H * W * 4, 8, 8, -1); light = np.zeros((H * 16, W * 16), bool); Z, X = np.mgrid[:H * 16, :W * 16]
    for x, z in LAMPS: light |= np.hypot(X - x * 16 - 8, (Z - z * 16 - 8) * 1.1) < 32
    q = low.copy(); q[q[..., 3] == 0] = 0; low, high = D.balance(low, high, 1498, keep={v.tobytes() for v, g in zip(t(q), t(light)) if g.any()})
    c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 12)
    if a.png:
        im = D.picture(c, D.show((np.zeros_like(low),), a.png)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write:
        sea = D.source(91); night = lambda h, l, s: colorsys.hls_to_rgb(.725, l * .74, min(.5, s * .46))
        print(pack(c, 'fab_high_roost', 'Field_FabHighRoost', 'Our own ledges of straw huts, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/high_roost.py', (D.Mixed, sea), sea=(sea, 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else [min(248, int(q * 255 / 8 + .5) * 8) for q in night(*colorsys.rgb_to_hls(*(int(u) / 255 for u in v)))], anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
