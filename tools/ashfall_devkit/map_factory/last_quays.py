#!/usr/bin/env python3
"""The Last Quays of the Drowned Reach: a marble harbour town on three terraces, its lowest street already under water.

Our own place, built from pieces of the Lost Age: colonnades, fountain, statues and pier from the old harbour (map 190); houses, stairs, stalls and
boats from map 88. The ground, the terraces and the water line are laid here. `last_quays.py --png OUT.png [--write]`"""
import argparse
import colorsys
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
from tla_pieces import Canvas, pack

W, H = D.W, D.H = 56, 52
D.GLOW = np.zeros((H * 16, W * 16), bool)
art, recolour, over, lone = D.art, D.recolour, D.over, D.lone
D.TEXTURE.update(quay_grass=(160, (21, 9), .43, .235, .20))


def marble(h, l, s):
    """no sun: white stone goes to a cool grey, its violet shade stays, straw and tile to a dull slate"""
    if .17 < h < .42 and s > .66:
        return (.40, l * .42, .30)
    if .50 < h < .80:
        return (.70, l * .62, min(s, .5) * .62)
    if .07 < h <= .17:
        return (.76, l * .46, .17)
    return (.62, l * .66, .13)


def bare(h, l, s):
    """the same without the grass it stood on"""
    return None if .17 < h < .5 and s > .66 and l < .66 else marble(h, l, s)


def paving(h, l, s):
    """worn grey flagstones, close to one shade, with dark joints: moss only as a breath of colour in them"""
    if .17 < h < .42 and s > .72:
        return (.45, .165 + l * .06, .10)
    return (.62, .215 + l * .20, .09)


def rampart(h, l, s):
    """the terrace walls: the same grey, darker, its stones a little paler than the shade between them"""
    return (.66, .125 + max(0, l - .34) * .62, .14)


def dwelling(h, l, s):
    """map 88's houses: pale green stone is stone; only the bright green round them is grass"""
    if .17 < h < .5 and s > .72 and l < .58:
        return None
    return (.62, l * .68, .12) if .17 < h < .5 else marble(h, l, s)


def figure(h, l, s):
    """a statue without the grass and the flagstone behind it"""
    return None if .2 < h < .45 and s > .16 else marble(h, l, s)


def wood(h, l, s):
    if .17 < h < .8:
        return None
    return (.075, l * .56, min(s, .5) * .42)


P190, P88 = 190, 88
HALL, TOWER, BIG, SMALL, LONG, INN = (P190, (33, 9, 38, 16)), (P88, (12, 2, 23, 11)), (P88, (17, 40, 24, 46)), (P88, (17, 34, 23, 39)), (P88, (26, 35, 31, 46)), (P88, (37, 42, 43, 49))
COL, RUIN, SHORT, FOUNT, STATUE, PIER = (P190, (16, 34, 29, 38)), (P190, (24, 10, 29, 14)), (P190, (9, 10, 14, 14)), (P190, (16, 14, 22, 20)), (P190, (8, 48, 9, 52)), (P190, (9, 46, 12, 52))
STALL, STAIR, BOAT, WALLS, JARS = (P88, (23, 28, 26, 33)), (P88, (19, 13, 21, 17)), (P88, (33, 38, 37, 40)), (P88, (41, 28, 47, 35)), (P190, (30, 40, 32, 44))
HOUSES = ((TOWER, 6, 5), (HALL, 34, 7), (INN, 45, 8), (BIG, 2, 21), (SMALL, 13, 23), (LONG, 39, 19))
THINGS = ((RUIN, 31, 3), (SHORT, 20, 9), (RUIN, 48, 22), (COL, 2, 35), (STATUE, 18, 38), (STATUE, 28, 38), (STALL, 32, 35), (STALL, 38, 35), (JARS, 44, 36), (RUIN, 48, 36))
SMALLS = ((D.CRATES, 17, 12), (D.CRATE, 43, 14), (D.CRATES, 30, 39), (D.CRATE, 36, 38), (D.CRATE2, 41, 38), (D.CRATES, 16, 34), (D.CRATE, 9, 26), (D.CRATES, 52, 39), (D.POST, 20, 41))
SUNK = ((BIG, 5, 46), (SMALL, 15, 47), (COL, 29, 46), (LONG, 47, 46))
TREES = ((23, 0), (37, 0), (46, 1), (49, 4), (15, 0), (8, 0), (0, 5), (24, 10), (32, 20), (8, 18), (50, 26), (1, 1), (4, 0), (19, 1), (41, 3), (52, 3), (53, 9), (1, 10), (11, 19), (20, 24), (45, 22), (53, 22), (0, 30), (35, 21))
BOATS = ((25, 43), (39, 44)); PIER_AT = (22, 42)
STAIRS = ((23, 0), (47, 0), (30, 1), (8, 1))                         # column, and which of the two walls it climbs
LAMPS = ((25, 7), (31, 14), (20, 15), (43, 14), (24, 22), (32, 23), (10, 28), (37, 30), (17, 36), (31, 38), (43, 39), (26, 40), (50, 33))
STREETS = (((29, -1, 1.7), (28.5, 8, 1.6), (27, 13, 1.7), (24, 14.6, 1.7), (24, 20, 1.5), (26, 25, 1.8), (31, 28.4, 1.6), (31, 35, 1.8)), ((9, 14.4, 1.1), (18, 14.8, 1.2), (28, 13.4, 1.4), (37, 14.6, 1.2), (48, 15.6, 1.4), (48, 21, 1.1), (44.5, 28, 1.)),
           ((5.5, 27.6, 1.), (15.5, 28.6, 1.2), (27, 26.6, 1.7), (36, 29.4, 1.2), (44.5, 28.6, 1.1)), ((28, 20, 3.4), (28, 25, 3.2)), ((9, 27, 1.2), (9, 35, 1.5)))
OPEN, WALL, SEA = range(3)
X = np.arange(W)
step = lambda *p: np.array([[v for a, v in p if x >= a][-1] for x in X])
E1 = step((0, 15), (5, 14), (10, 15), (18, 16), (27, 17), (33, 16), (41, 17), (52, 18)); E2 = step((0, 28), (6, 29), (13, 30), (24, 31), (33, 32), (39, 31), (46, 30), (52, 29)); E3 = step((0, 40), (7, 41), (19, 42), (30, 41), (43, 42), (50, 41))
EDGE = (E1, E2)


def field(name, w=1, h=1):
    return np.tile(D.texture(name, w, h), (H // h + 1, W // w + 1, 1))[:H * 16, :W * 16]


def piece(t, f=bare):
    raw = art(*t); r, q = np.mgrid[:raw.shape[0], :raw.shape[1]]
    if t is BIG: raw[(q > 74) & (r > 60)] = 0; raw[(q > 66) & (r > 78)] = 0      # the tree beside its door
    if t in (HALL,): raw[r > 110] = 0
    a = recolour(raw, dwelling if t[0] == P88 else figure if t is STATUE else f)
    if t in (HALL, TOWER, BIG, SMALL, LONG, INN, WALLS, STATUE): a = lone(a)
    return a


def compose():
    n = np.random.default_rng(31); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal((H * 16, W * 16)), q)); slow, quick, fine = noise(26), noise(8), noise(1.6); Zp, Xp = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; wide = lambda e: np.repeat(e, 16)[None, :]
    k = np.full((H, W), OPEN); low = np.zeros((H * 16, W * 16, 4), np.uint8); low[..., 3] = 255; low[..., :3] = field('quay_grass'); high = np.zeros_like(low)
    flags = [recolour(art(190, (x, 15, x + 1, 16)), paving) for x in range(4)]; stone = np.zeros_like(low); grass = low.copy()
    for z, x in np.ndindex(H, W): stone[z * 16:z * 16 + 16, x * 16:x * 16 + 16] = flags[(x + z % 2 * 2) % 4]
    far = np.full(Xp.shape, 99.)
    for line in STREETS:
        for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((Xp - x0) * (x1 - x0) + (Zp - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.minimum(far, np.hypot(Xp - x0 - t * (x1 - x0), Zp - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    m = (far + slow * .14 + quick * .2 + fine * .05 < 0) | (Zp - wide(E2) - 3.7 + slow * .4 + quick * .25 > 0); low[m] = stone[m]
    face = [recolour(art(190, (x, 38, x + 1, 41)), rampart) for x in range(16, 28)]; rim, foam = (112, 112, 128), (152, 144, 184)
    def lay(a, x, z): over(low, a, x * 16, z * 16)
    for x in range(W):
        for e in EDGE:
            z = e[x]; lay(face[x * 5 % 12], x, z); k[z:z + 3, x] = WALL; low[z * 16:z * 16 + 2, x * 16:x * 16 + 16, :3] = rim; q = low[z * 16 + 48:z * 16 + 53, x * 16:x * 16 + 16, :3]; q[:] = q * .6 // 8 * 8
        z = E3[x]; k[z:, x] = SEA; lay(face[x * 5 % 12][:16], x, z); low[z * 16:z * 16 + 2, x * 16:x * 16 + 16, :3] = rim; low[z * 16 + 16:, x * 16:x * 16 + 16] = 0; low[z * 16 + 14:z * 16 + 16, x * 16:x * 16 + 16, :3] = foam
    for x in range(1, W):                                            # where the wall steps, its end is seen
        for e, d in ((E1, 3), (E2, 3), (E3, 1)):
            if e[x] != e[x - 1]: z = min(e[x], e[x - 1]); u = x * 16 - (1 if e[x] < e[x - 1] else 0) * 2 + (0 if e[x] < e[x - 1] else 0); low[z * 16:(z + 1) * 16, x * 16 - 1:x * 16 + 1, :3] = rim
    # what the water has taken, seen through it: only roofs and the tops of walls, on the sea's own layer of tiles
    for t, x, z in SUNK:
        a = piece(t).copy(); c = a[..., :3].astype(float); a[..., :3] = (c * .38 + np.array((44, 26, 84)) * .62).astype(np.uint8) & 248; r, q = np.mgrid[:a.shape[0], :a.shape[1]]; a[(r + 2 * np.sin(q / 5) > a.shape[0] - 6)] = 0; over(low, a, x * 16, z * 16)
    st = recolour(art(*STAIR), lambda h, l, s: (.62, .16 + l * .30, .09))
    for x, w in STAIRS:
        z = EDGE[w][x]; assert EDGE[w][x + 1] == z, (x, w); lay(st, x, z); k[z:z + 4, x:x + 2] = OPEN; 
    lay(recolour(art(*PIER), wood), *PIER_AT); k[PIER_AT[1]:PIER_AT[1] + 4, PIER_AT[0] + 1] = OPEN
    for x, z in BOATS: over(low, lone(recolour(art(*BOAT), wood)), x * 16, z * 16 + 8)
    lay(piece(FOUNT), 25, 20); k[21:26, 26:30] = WALL
    tree = D.thing(D.TREE); c = tree.astype(int); tree[42:][c[42:, :, 1] > c[42:, :, 0] + 6] = 0
    for t, x, z in sorted([(tree, *p) for p in TREES] + [(piece(q), x, z) for q, x, z in HOUSES + THINGS] + [(recolour(D.thing(q), lambda h, l, s: (.07, l * .85, min(s, .22))), x, z) for q, x, z in SMALLS], key=lambda q: q[2] * 16 + q[0].shape[0]): over(high, t, x * 16, z * 16)
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS: D.lit(low, x * 16 + 8, z * 16 + 8); D.lit(high, x * 16 + 8, z * 16 + 8); over(high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return k, low, high


# ---------------------------------------------------------------- where the party can walk
DOORS = {2: (10, 13), 3: (36, 13), 4: (46, 13), 5: (5, 26), 6: (17, 26), 7: (40, 28)}      # the square under each door, found by eye on the picture
START = (28, 1)


def walkable(k, high):
    """255 is solid. Nothing is solid without a picture on it, nothing drawn is walked through, no door opens from the side."""
    ev = np.full((H, W), 255)
    for z, x in np.ndindex(H, W):
        ev[z, x] = 0 if k[z, x] == OPEN and (high[z * 16:z * 16 + 16, x * 16:x * 16 + 16, 3] > 0).mean() < .1 else 255
    ev[[0, H - 1]] = 255; ev[:, [0, W - 1]] = 255
    for n, (x, z) in DOORS.items():
        ev[z, x] = n; ev[z, x - 1] = ev[z, x + 1] = 255; ev[z + 1, x] = 0
    ev[0, 27:31] = 1; ev[1, 27:31] = 0; ev[PIER_AT[1] + 4, PIER_AT[0] + 1] = 8          # the way in, and the boat at the end of the pier
    for x, z in LAMPS: ev[z, x] = 255
    seen = {START}; todo = [START]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255:
                seen.add(q)
                if ev[q[1], q[0]] == 0: todo.append(q)
    for z, x in np.argwhere(ev != 255):
        if (x, z) not in seen:
            if ev[z, x]: print('SHUT OUT', ev[z, x], x, z)
            ev[z, x] = 255
    return ev


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--write', action='store_true'); a = p.parse_args()
    k, low, high = compose(); ev = walkable(k, high); before = low.copy()
    for x, z in DOORS.values():                                      # a door is behind whoever stands in it
        q = np.s_[z * 16 - 16:z * 16 + 16, x * 16:x * 16 + 16]; m = high[q][..., 3] > 0; low[q][m] = high[q][m]; high[q] = 0
    D.sink(low, high, ev); D.GLOW |= (low != before).any(-1); print('squares to walk', int((ev == 0).sum()))
    t = lambda a: a.reshape(H * 2, 8, W * 2, 8, -1).swapaxes(1, 2).reshape(H * W * 4, 8, 8, -1); q = low.copy(); q[q[..., 3] == 0] = 0
    low = D.fewer(low, 962, keep={v.tobytes() for v, g in zip(t(q), t(D.GLOW)) if g.any()} if a.write else {v for v, n in Counter(v.tobytes() for v in t(q)).most_common(120)})
    c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 13)
    if a.png:
        im = D.picture(c, D.show((np.zeros_like(low),), a.png)); Image.fromarray(im).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write:
        sea = D.source(91); night = lambda h, l, s: colorsys.hls_to_rgb(.725, l * .74, min(.5, s * .46))
        print(pack(c, 'fab_last_quays', 'Field_FabLastQuays', 'Our own terraced harbour, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/last_quays.py', (D.Mixed, sea), sea=(sea, 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else [min(248, int(q * 255 / 8 + .5) * 8) for q in night(*colorsys.rgb_to_hls(*(int(u) / 255 for u in v)))],
                   anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
