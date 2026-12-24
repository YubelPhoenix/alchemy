#!/usr/bin/env python3
"""The Last Quays of the Drowned Reach: a marble harbour town on three terraces, its lowest street already under water.

Our own place, built from pieces of the Lost Age: colonnades, fountain, statues and pier from the old harbour (map 190); houses, stairs, stalls and
boats from map 88. The ground, the terraces and the water line are laid here. `last_quays.py --png OUT.png [--write]`"""
import argparse
import colorsys
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, gaussian_filter, label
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
        return (.64, l * .60, min(s, .5) * .26)
    if .07 < h <= .17:
        return (.67, l * .43, .15)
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
    """a statue: grey like the rest, without the grass and the flagstone behind it"""
    return None if .2 < h < .45 and s > .16 else (.62, l * .74, .10)


def awning(h, l, s):
    """a stall: the shade under it is shade, not blue"""
    if .17 < h < .5 and s > .72 and l < .58:
        return None
    return (.62, .13, .10) if .5 < h < .8 else (.62, l * .66, .10) if .17 < h < .5 or l > .62 else (.07, l * .50, .18)


def wood(h, l, s):
    if .17 < h < .8:
        return None
    return (.075, l * .56, min(s, .5) * .42)


P190, P88 = 190, 88
HALL, TOWER, BIG, SMALL, LONG, INN = (P190, (33, 9, 38, 16)), (P88, (12, 2, 23, 11)), (P88, (17, 40, 24, 46)), (P88, (17, 34, 23, 39)), (P88, (26, 35, 31, 46)), (P88, (37, 42, 43, 49))
COL, RUIN, SHORT, FOUNT, STATUE, PIER = (P190, (16, 34, 29, 38)), (P190, (24, 10, 29, 14)), (P190, (9, 10, 14, 14)), (P190, (16, 14, 22, 20)), (P190, (8, 48, 9, 52)), (P190, (9, 46, 12, 52))
STALL, STAIR, BOAT, WALLS, JARS = (P88, (23, 28, 26, 33)), (P88, (19, 13, 21, 17)), (P88, (33, 38, 37, 40)), (P88, (41, 28, 47, 35)), (P190, (30, 40, 32, 44))
HOUSES = ((TOWER, 6, 5), (HALL, 35, 7), (INN, 45, 8), (BIG, 2, 21), (SMALL, 13, 23), (BIG, 39, 23, True))
THINGS = ((RUIN, 32, 2), (SHORT, 20, 8), (RUIN, 49, 23, True), (COL, 2, 35), (STALL, 33, 35), (STALL, 38, 35), (JARS, 43, 36), (SHORT, 48, 35, True))
SMALLS = ((D.CRATES, 18, 12), (D.CRATES, 16, 33), (D.CRATE, 36, 38), (D.CRATE2, 41, 38), (D.CRATE, 41, 39), (D.CRATE, 9, 26), (D.CRATES, 53, 36))
SUNK = ((BIG, 5, 46), (SMALL, 15, 47), (COL, 29, 47), (SMALL, 45, 47))
TREES = ((0, 0), (3, 1), (1, 4), (13, 0), (16, 1), (22, 0), (40, 0), (43, 2), (46, 0), (52, 1), (50, 4), (53, 6), (0, 9), (3, 8), (52, 11), (10, 18), (33, 19), (36, 20), (0, 32))
BOATS = ((25, 43), (40, 43)); PIER_AT = (22, 42)
STAIRS = ((23, 0), (47, 0), (30, 1), (8, 1))                         # column, and which of the two walls it climbs
LAMPS = ((25, 7), (31, 13), (20, 14), (42, 14), (23, 24), (32, 24), (11, 28), (37, 30), (16, 36), (31, 38), (42, 40), (26, 40), (47, 34))
STREETS = (((29, -1, 1.7), (28.5, 8, 1.6), (27, 13, 1.7), (24, 14.6, 1.7), (24, 20, 1.5), (26, 25, 1.8), (31, 28.4, 1.6), (31, 35, 1.8)), ((9, 14.4, 1.1), (18, 14.8, 1.2), (28, 13.4, 1.4), (37, 14.6, 1.2), (48, 15.6, 1.4), (48, 21, 1.1), (44.5, 28, 1.)),
           ((5.5, 27.6, 1.), (15.5, 28.6, 1.2), (27, 26.6, 1.7), (36, 29.4, 1.2), (44.5, 28.6, 1.1)), ((28, 20, 3.4), (28, 25, 3.2)), ((9, 27, 1.2), (9, 35, 1.5)))
OPEN, WALL, SEA = range(3)
X = np.arange(W)
step = lambda *p: np.array([[v for a, v in p if x >= a][-1] for x in X])
E1 = step((0, 15), (5, 14), (10, 15), (18, 16), (27, 17), (33, 16), (41, 17), (52, 18)); E2 = step((0, 28), (6, 29), (13, 30), (24, 31), (33, 32), (39, 31), (46, 30), (52, 29)); E3 = step((0, 40), (7, 41), (19, 42), (30, 41), (43, 42), (50, 41))
EDGE = (E1, E2)


def field(name, w=1, h=1):
    return np.tile(D.texture(name, w, h), (H // h + 1, W // w + 1, 1))[:H * 16, :W * 16]


def cut_out(raw):
    """Take away everything that reaches a picture's edge without crossing its stone: grass, path, cliff and cast shadow."""
    c = raw[..., :3].reshape(-1, 3) / 255.; hls = np.array([colorsys.rgb_to_hls(*q) for q in c]).reshape(raw.shape[:2] + (3,)); h, l, q = hls[..., 0], hls[..., 1], hls[..., 2]
    ground = (raw[..., 3] == 0) | (h > .17) & (h < .5) & (q > .66) & (l < .6) | (h < .17) & (q > .25) & (l > .3) | (h > .5) & (h < .8) & (q > .3) & (l < .5)
    pad = np.pad(ground, 1, constant_values=True); ids, _ = label(pad); out = raw.copy(); out[(ids == ids[0, 0])[1:-1, 1:-1]] = 0; return lone(out)


BUILDINGS = (TOWER, BIG, SMALL, INN)


def piece(t, f=bare, flip=False):
    raw = art(*t); r, q = np.mgrid[:raw.shape[0], :raw.shape[1]]
    if t is BIG: raw[(q > 74) & (r > 60)] = 0; raw[(q > 66) & (r > 78)] = 0      # the tree beside its door
    if t is TOWER: raw[(q < 126) & (r < 28)] = 0; raw[(q < 46) & (r < 63)] = 0; raw[(q >= 98) & (q < 126) & (r < 49)] = 0; raw[(q < 47) & (r < 48)] = 0      # the cliff behind it
    if t is HALL: raw[r > 110] = 0
    if t is COL: raw[r < 7] = 0
    if t in BUILDINGS:
        a = cut_out(raw)
        if t is SMALL:                                               # its roof lies open to one side: put back what is between its walls
            for y in range(48):
                x = np.nonzero(a[y, :, 3])[0]
                if len(x): a[y, x[0]:x[-1] + 1] = raw[y, x[0]:x[-1] + 1]
        if t is TOWER: a[66:108, 8:52] = raw[66:108, 8:52]             # and the roof of its west wing
        a = recolour(a, dwelling)
    else: a = recolour(raw, awning if t is STALL else dwelling if t[0] == P88 else figure if t is STATUE else f)
    if t in (HALL, STATUE, RUIN, SHORT, STALL, COL): a = lone(a)
    return a[:, ::-1] if flip else a


def boat():
    """a whole boat: the water that was drawn in it is its floor"""
    a = lone(recolour(art(*BOAT), wood)); a[binary_fill_holes(a[..., 3] > 0) & (a[..., 3] == 0)] = (40, 32, 32, 255); return a


def apart(things):
    """No two pictures share more than a few pixels, no picture hangs over a wall it does not stand on, and nothing stands on a lamp."""
    seen = np.zeros((H * 16, W * 16), int); names = ['']; wrong = []
    for name, a, x, z in things:
        m = np.zeros(seen.shape, bool); r = a[max(0, -z * 16):, max(0, -x * 16):]; q = m[max(0, z) * 16:max(0, z) * 16 + r.shape[0], max(0, x) * 16:max(0, x) * 16 + r.shape[1]]; q[:] = r[:q.shape[0], :q.shape[1], 3] > 0
        hit = np.bincount(seen[m]); worst = [(names[k], int(v)) for k, v in enumerate(hit) if k and v > 12]
        if worst: wrong.append((name, (x, z), 'runs into', worst))
        names.append(f'{name} {x},{z}'); seen[m] = len(names) - 1
    assert not wrong, wrong
    return seen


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
            z = e[x]; lay(face[x * 5 % 12], x, z); k[z:z + 3, x] = WALL; low[z * 16:z * 16 + 2, x * 16:x * 16 + 16, :3] = rim; q = low[z * 16 + 48:z * 16 + 56, x * 16:x * 16 + 16, :3]; q[:] = q * .72 // 8 * 8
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
    for x, z in BOATS: over(low, boat(), x * 16, z * 16 + 8)
    lay(piece(FOUNT), 25, 20); k[21:26, 26:30] = WALL
    tree = D.thing(D.TREE); c = tree.astype(int); tree[42:][c[42:, :, 1] > c[42:, :, 0] + 6] = 0
    crate = lambda q: recolour(D.thing(q), lambda h, l, s: (.07, l * .85, min(s, .22)))
    stand = [('tree', tree, *p) for p in TREES] + [('house', piece(q[0], flip=len(q) > 3), q[1], q[2]) for q in HOUSES] + [('thing', piece(q[0], flip=len(q) > 3), q[1], q[2]) for q in THINGS] + [('crate', crate(q), x, z) for q, x, z in SMALLS]
    drawn = apart(stand + [('lamp', np.full((14, 10, 4), 255, np.uint8), x, z) for x, z in LAMPS]); apart([('sunk', piece(t), x, z) for t, x, z in SUNK] + [('boat', boat(), x, z + 1) for x, z in BOATS])
    wall = [(int(x), int(z)) for z, x in np.argwhere(k != OPEN) if (drawn[z * 16:z * 16 + 16, x * 16:x * 16 + 16] > 0).sum() >= 60]; assert not wall, ('over a wall or the quay\'s edge', wall)      # nothing in front of a wall it does not stand on
    for _, t, x, z in sorted(stand, key=lambda q: q[3] * 16 + q[1].shape[0]): over(high, t, x * 16, z * 16)
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS: D.lit(low, x * 16 + 8, z * 16 + 8); D.lit(high, x * 16 + 8, z * 16 + 8); over(high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return k, low, high


# ---------------------------------------------------------------- where the party can walk
DOORS = {2: (10, 13), 3: (36, 13), 4: (46, 13), 5: (5, 26), 6: (17, 26), 7: (42, 28)}      # the square under each door, found by eye on the picture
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
