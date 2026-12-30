#!/usr/bin/env python3
"""The Crucible's own place, in Nereth (the author, 30 December 2026: "a nereth area is better", "some place not barren. i approve of you designing a new area"): an old fighting square at night. A round paved floor with a
great fire bowl in the middle, purple water round it, four plank bridges, and a town that has grown up round the fights: houses, stalls, broken colonnades, lamps.
Pieces of the Lost Age, as last_quays.py and duskwatch.py use them. In The Crucible alone (branch boss-arena).   crucible_square.py --png OUT.png [--draft] [--write]"""
import argparse, colorsys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import last_quays as L
import duskwatch as K
import flora
from tla_pieces import Canvas, pack

W, H = 62, 58
for m in (D, L, K): m.W, m.H = W, H
D.GLOW = np.zeros((H * 16, W * 16), bool)
CX, CZ, RX, RZ, MOAT = 31., 27., 17.4, 12.4, 2.7                       # the floor, and how broad the water round it is
VENT = (28, 21)                                                       # the bowl: map 190's fountain, six by eight
DECKS = ((29, 12, 33, 16), (29, 38, 33, 43), (10, 25, 15, 28), (47, 25, 52, 28)); ALONG = (0, 1)
UP = ((L.INN, 5, 2), (L.WIDE, 14, 1), (L.HALL, 22, 1), (L.HALL, 35, 1, True), (L.TALL, 43, 0), (L.INN, 50, 2, True))
SIDE = ((L.TALL, 3, 13), (L.HUT, 2, 21), (L.LONG, 2, 31, True), (L.TALL, 55, 13, True), (L.HUT, 56, 21), (L.LONG, 55, 31))
STREET = ((L.HUT, 3, 38, True), (L.HUT, 55, 38))
STALLS = ((12, 9), (17, 8.4), (42, 8.4), (47, 9), (22, 42.8), (37, 42.8))
RUINS = ((5, 48.6, 2), (52, 48.6, 2))
CRATES = ((D.CRATES, 10, 9), (D.CRATE, 15, 10), (D.CRATE2, 45, 10), (D.CRATES, 50, 9), (L.BARREL, 21, 9), (L.BARREL, 40, 9), (L.BARREL, 21, 10), (L.WOODPILE, 27, 8), (L.WOODPILE, 34, 8), (L.BARREL, 8, 19), (D.CRATE, 8, 18), (L.BARREL, 53, 19), (D.CRATE, 53, 20),
          (L.BARREL, 8, 33), (D.CRATES, 52, 33), (L.WOODPILE, 8, 37), (L.BARREL, 53, 37), (D.CRATE, 21, 44), (L.BARREL, 21, 43), (D.CRATE2, 40, 44), (L.BARREL, 40, 43), (L.BARREL, 2, 45), (L.WOODPILE, 59, 45), (D.CRATES, 2, 50), (D.CRATE, 59, 50), (L.BARREL, 59, 51))
LAMPS = ((15, 13), (24, 10), (37, 10), (46, 13), (9, 23), (52, 23), (9, 30), (52, 30), (27, 43), (34, 43), (13, 42), (48, 42), (25, 53), (36, 53), (12, 52), (49, 52), (19, 18), (42, 18), (19, 36), (42, 36))
START = (31, 48)
RING = tuple((CX + 23. * np.cos(t) * (1 + .018 * np.sin(5 * t)), CZ + 17.9 * np.sin(t) * (1 + .03 * np.cos(4 * t + 1))) for t in np.linspace(0, 2 * np.pi, 73))
WAYS = (RING, ((31, 9), (31, 13)), ((31, 42), (30.4, 47), (31.6, 52), (31, 59)), ((31, 46), (22, 47.6), (14, 45.6)), ((31, 46), (41, 47.8), (48, 45.4)), ((8, 5.8), (12, 11)), ((17, 5), (19, 10.6)), ((25, 5.4), (27, 9)), ((37, 5.4), (35, 9)), ((45.4, 5), (43.4, 10.4)), ((55, 5.8), (50, 11)), ((5, 18.4), (10, 18)), ((57, 18.4), (52, 18)), ((4, 24.6), (8, 25)), ((58, 24.6), (54, 25)), ((4.6, 35), (10, 33)), ((57.4, 35), (52, 33)), ((5, 42), (12, 40)), ((57, 42), (50, 40)), ((8.6, 26.5), (12, 26.5)), ((50, 26.5), (53.4, 26.5)))
GRASS, PATH, SEA, FLOOR = range(4)


def ground():
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; n = np.random.default_rng(46); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); slow, quick, fine = noise(26), noise(8), noise(2)
    im = np.zeros((H * 16, W * 16, 4), np.uint8); fill = lambda a, m: im.__setitem__(m, np.tile(a, (H, W, 1))[:H * 16, :W * 16][m]); solid = lambda t: np.dstack([t, np.full(t.shape[:2], 255, np.uint8)])
    d = np.hypot((X - CX) / RX, (Z - CZ) / RZ); e = (d - 1) * min(RX, RZ)                # cells from the floor's rim, near enough
    k = np.full(X.shape, GRASS); k[K.far(X, Z, WAYS) + quick * .22 + fine * .08 < 1.75] = PATH; k[e < MOAT + slow * .12 + quick * .1 + fine * .03] = SEA; k[e < 0] = FLOOR
    fill(solid(D.texture('reach_grass')), k == GRASS); fill(solid(D.texture('reach_path')), k == PATH)
    lip = lambda m, q, c: im.__setitem__(m & (distance_transform_edt(~q) < 1.6), c); lip(k == SEA, np.isin(k, (GRASS, PATH)), (152, 144, 192, 255)); g = k == GRASS; lip(k == PATH, g, (56, 48, 48, 255))
    paving = K.piece((18, 9, 20, 11), lambda h, l, s: (.70, l * .50, .13)); dark = D.recolour(paving, lambda h, l, s: (.72, l * .72, .20)); fill(paving, k == FLOOR)
    for a, b in ((-1.5, -.62), (-6.2, -5.5)): fill(dark, (e > a) & (e < b))                # two worn bands let into it
    t = np.arctan2((Z - CZ) / RZ, (X - CX) / RX); spoke = (np.abs((t / (np.pi / 6) + .5) % 1 - .5) < .055 / np.maximum(d, .2)) & (e > -5.5) & (e < -1.5); fill(dark, spoke)
    im[(e < 0) & (e > -.14)] = (136, 128, 168, 255); im[(e <= -.14) & (e > -.5)] = (72, 64, 104, 255)
    face = (k == SEA) & (np.roll(k, 9, 0) == FLOOR); im[face] = (40, 32, 64, 255)              # the floor stands out of the water
    return im, k, dict(quick=quick, fine=fine)


def compose():
    low, k, N = ground(); high = np.zeros_like(low); D.DOCK, D.DOWN = DECKS, ALONG; deck = D.docks(low); stand = []
    put = lambda kind, a, x, z: stand.append((kind, a, int(x * 16), int(z * 16)))
    for t in UP + SIDE + STREET: put('house', L.house(t[0], len(t) > 3), t[1], t[2])
    for x, z in STALLS: put('thing', L.item(L.STAND), x, z)
    for t, x, z in CRATES: put('thing', L.item(t), x, z)
    stone = lambda h, l, s: None if K.marble(h, l, s) is None else (.70, l * .60, .16)
    c = K.piece((16, 34, 28, 39), stone, 8, 69)
    for x, z, n in RUINS: put('ruin', np.concatenate([c[:, :n * 32 + 16]], 1), x, z - 3.9)
    put('vent', K.piece((16, 13, 22, 21), lambda h, l, s: None if K.marble(h, l, s) is None else (.97, l * .44 + .03, .34) if .5 <= h < .8 else (.70, l * .66, .14)), *VENT)
    # what grows: trees behind the houses and down both edges, tufts and stones in the open grass
    cell = lambda v: (k == v).reshape(H, 16, W, 16).mean((1, 3)); zz, xx = np.mgrid[:H, :W]; taken = np.zeros((H, W), bool); pic = np.zeros_like(low)
    for _, a, x, z in stand: D.over(pic, a, x, z)
    taken |= (pic[..., 3] > 0).reshape(H, 16, W, 16).any((1, 3)) | deck
    for x, z in LAMPS: taken[z - 1:z + 2, x - 1:x + 2] = True
    taken[52:, 28:35] = True; grass = cell(GRASS) > .97; rim = (zz > 52) | (xx < 3) | (xx > W - 4) | (zz < 4)
    wood = flora.dress({'wood': grass & rim}, taken, 11, (('round_tree', 40), ('round_tree_b', 26)))
    for n, a, x, z in wood: taken[z:z + 3, x:x + 3] = True
    small = flora.dress({'open': grass}, taken, 23, (('stone', 6), ('stones', 4), ('shrub', 26), ('shrub_b', 16), ('grass', 60), ('grass_b', 40), ('flowers', 40)))
    hard = [q for q in wood + small if 'tree' in q[0] or q[0].startswith('stone')]; soft = [q for q in small if not q[0].startswith('stone')]; at = lambda q: (q[2] * 16 + (-(-q[1].shape[1] // 16) * 16 - q[1].shape[1]) // 2 // 8 * 8, q[3] * 16 + (48 if 'tree' in q[0] else 16) - q[1].shape[0])
    for q in hard: stand.append(('flora', q[1], *at(q)))
    dry = k != SEA
    for kind, a, x, z in stand:                                      # the moon is in the north west
        if kind == 'flora': continue
        m = np.zeros_like(low); q = a.copy(); q[:a.shape[0] // (3 if kind == 'house' else 2)] = 0
        for u in range(0, 13 if kind == 'house' else 7, 2): D.over(m, q, x + u, z + u // 3)
        m = (m[..., 3] > 0) & dry; low[m, :3] = (low[m, :3] * .68).astype(np.uint8) & 248
    for _, a, x, z in sorted(stand, key=lambda q: q[3] + q[1].shape[0]): D.over(high, a, x, z)
    # the great fire's light on the floor, in three steps; then the lamps
    Z, X = np.mgrid[:H * 16, :W * 16] / 16; d = np.hypot((X - CX) / 1.3, Z - 25.6) + N['quick'] * .1
    for im in (low,):
        for r, f in ((9.4, (1.16, 1.02, .92)), (6.6, (1.20, 1.04, .86)), (4.2, (1.22, 1.06, .84))): m = (d < r) & (k == FLOOR) & (im[..., 3] > 0); im[m, :3] = np.minimum(248, im[m, :3] * np.array(f)).astype(np.uint8) & 248
    D.GLOW |= (d < 9.4) & (k == FLOOR)
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS: D.lit(low, x * 16 + 8, z * 16 + 8); cold = high[..., 2] > high[..., 0]; keep = high.copy(); D.lit(high, x * 16 + 8, z * 16 + 8); high[cold] = keep[cold]; D.over(high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return k, low, high, deck, [(q[1], *at(q)) for q in soft]


def walkable(k, high, deck):
    ev = np.full((H, W), 255)
    for z, x in np.ndindex(H, W):
        s = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + 16]
        if (high[s][..., 3] > 0).mean() < .1 and (deck[z, x] or (k[s] != SEA).mean() > .8): ev[z, x] = 0
    ev[:2] = 255; ev[H - 3:] = 255; ev[:, [0, W - 1]] = 255
    for x, z in LAMPS: ev[z, x] = 255
    seen, todo = {START}, [START]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] == 0: seen.add(q); todo.append(q)
    shut = [(int(x), int(z)) for z, x in np.argwhere(ev == 0) if (x, z) not in seen]; print('to walk', len(seen), 'shut off', len(shut), shut[:10])
    for x, z in shut: ev[z, x] = 255
    return ev


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args(); k, low, high, deck, soft = compose(); ev = walkable(k, high, deck)
    if a.draft:
        for q in soft: D.over(low, *q)
        im = D.show((low, high), '/tmp/cs_sea.png', 1); Image.fromarray(im).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); raise SystemExit
    before = low.copy(); D.sink(low, high, ev); D.GLOW |= (low != before).any(-1)
    for q in soft: D.over(low, *q)
    low, high = D.balance(low, high, 1498); c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 12)
    if a.png: im = D.picture(c, D.show((np.zeros_like(low),), a.png)); Image.fromarray(im).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write:
        sea = D.source(91); night = lambda h, l, s: colorsys.hls_to_rgb(.725, l * .74, min(.5, s * .46))
        print(pack(c, 'fab_crucible', 'Field_FabCrucible', "The Crucible's own square, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/crucible_square.py", (D.Mixed, sea), sea=(sea, 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else [min(248, int(q * 255 / 8 + .5) * 8) for q in night(*colorsys.rgb_to_hls(*(int(u) / 255 for u in v)))], anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
