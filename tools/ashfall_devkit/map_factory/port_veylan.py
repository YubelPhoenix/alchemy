#!/usr/bin/env python3
"""Port Veylan, the first town of Nereth: a bay in the north-west, one wharf, and the people who wait on it.

Our own town, built from pieces of the Lost Age's harbours (maps 88 and 91). The
street climbs from the south road past the well to the wharf; the pilot's tower
stands on the east point, the boats that were too small to go lie on the west beach.
"""
import colorsys
import sys
import numpy as np
from tla_import import HERE, ROOT
from whole_pieces import one_tile
from tla_pieces import Canvas, Source, lay_ground, pack, pixels, MAPS

W, H = 46, 42
WATER, GRASS, SAND = 0, 1, 2
DOORS = {1: (19, 20), 2: (32, 33), 4: (11, 29), 5: (31, 21), 6: (38, 14)}
SAIL, MEMORIAL, SMITHY = 3, 20, 21


def tint(colour, h=None, l=1., s=1., cap=1.):
    """One colour, turned: hue as given (or kept), lightness and depth scaled."""
    h0, l0, s0 = colorsys.rgb_to_hls(*(int(v) / 255 for v in colour))
    return [min(248, int(round(v * 255 / 8)) * 8) for v in colorsys.hls_to_rgb(h0 if h is None else h, min(1, l0 * l), min(cap, s0 * s))]


def nereth(key, k, c):
    """The harbour's colours as they would be where the sun has never been."""
    n, row = key
    r, g, b = (int(v) for v in c)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if n == 126:                                                    # the docks, as in deepberth.py
        return tint(c, .72, .45 if l < .42 else .8, .5, .5) if .45 < h < .75 and s > .35 else tint(c, .08, .80, .50)
    if n == 91 and row == 0:
        return tint(c, .725, .86, .50, .5)                          # the sea
    if n == 88 and (row == 1 or row in (3, 4) and k <= 7):          # stone
        return tint(c, None, .98, .45) if k >= 9 and row == 1 else tint(c, .68, 1.04, .30, .22)
    if .47 < h < .66 and s > .4:                                    # water, and the shade of leaves
        return tint(c, .725, 1.05, .62, .5)
    if .168 < h < .47 and s > .4:                                   # grass and leaves
        return tint(c, .29 + .24 * h, 1.0, .46)
    if h <= .168 and s > .4:                                        # sand, straw, blossom
        return tint(c, max(.075, h - .02), 1.02, .55)
    return tint(c, None, 1.0, .8)


def ground_of(t):
    p, (n, row) = pixels(t), t[1]
    if row != 2:
        return np.full((8, 8), -1)
    return np.where(p == 0, WATER, np.where((p >= 9) & (p <= 13), GRASS, np.where(p <= 6, SAND, -1)))


def plan():
    """The shore and the streets, in pixels."""
    from scipy.ndimage import gaussian_filter
    rs = np.random.RandomState(11)
    z, x = np.mgrid[0:H * 16, 0:W * 16] / 16.
    wave = lambda s, k: (lambda q: q / q.std() * k)(gaussian_filter(rs.randn(H * 16, W * 16), s))
    x2, z2 = x + wave(10, .22), z + wave(10, .22)
    shore = np.interp(x[0], [0, 5, 8, 11, 14, 18, 27, 33, 35, 46], [29, 29, 26, 22, 16, 13.5, 13, 11.5, 6, 6])

    def way(points, r):
        d = np.full(x.shape, 99.)
        for (a, b), (e, f) in zip(points, points[1:]):
            t = np.clip(((x2 - a) * (e - a) + (z2 - b) * (f - b)) / max(1e-6, (e - a) ** 2 + (f - b) ** 2), 0, 1)
            d = np.minimum(d, np.hypot(x2 - a - t * (e - a), z2 - b - t * (f - b)))
        return d < r
    spot = lambda a, b, rx, rz: np.hypot((x2 - a) / rx, (z2 - b) / rz) < 1
    sand = (way([(23.5, 42), (23.5, 33), (24, 25), (23.5, 15)], 1.6) | spot(24, 24.5, 4.6, 3) | way([(23, 22), (18.5, 22)], 1.1) | way([(25, 22), (31, 21.8), (36, 18), (39.5, 16)], 1.05)
            | way([(24, 35.5), (32, 35.6)], 1.1) | way([(23, 31), (18, 36.6), (11, 35.4), (10.8, 29)], 1.05) | way([(11, 29), (6, 31.5)], 1.1)
            | spot(5, 32, 4.4, 2.2) | spot(38, 27, 1.3, .8) | spot(41, 22, 1, .7) | spot(16, 40, 1.2, .7) | spot(31, 9.8, .1, .1))
    g = np.where(z < shore[None] + wave(12, .12), WATER, np.where(sand, SAND, GRASS))
    # A strip of beach where the shore runs down to the boats.
    return np.where((g != WATER) & (x < 10) & (z < shore[None] + 1.6), SAND, g)


def town():
    a, b = Source(88), Source(91)
    a.extent, b.extent = (0, 0, 100, 104), (2, 8, 78, 88)
    a.is_ground = b.is_ground = lambda t: bool((ground_of(t) >= 0).all())
    c = Canvas(W, H)
    p = plan()
    lay_ground(c, p, (a, b), ground_of, cache=HERE / 'port_veylan_ground.npy')
    laid = c.tiles[0].copy()
    wet = (p == WATER).reshape(H, 16, W, 16).mean((1, 3)) > .3
    c.event[wet] = 255
    # A piece's corner and size where it was, its corner here, and the ground it stood on.
    for x, z, w, h, to_x, to_z, base, *more in (
        (17, 34, 6, 5, 15, 16, 4),                                  # the store
        (12, 4, 8, 7, 27, 14, 12, (0, 6, 0, 2), (0, 5, 2, 4), (0, 1, 0, 5), (12, 16, 0, 2), (14, 16, 12, 14)),    # the house with the lamp,
        (23, 41, 1, 5, 34, 15, 4, (0, 2, 9, 10)),                    # its east wing closed with the pilot's own end wall (a tower stood there)
        (17, 40, 7, 6, 35, 9, 4, (0, 1, 9, 12)),                                   # the pilot's house,
        (20, 2, 3, 9, 42, 6, 12),                                   # and his tower
        (37, 42, 6, 7, 31, 27, 4),                                  # the inn
        (26, 35, 5, 11, 10, 25, 4),                                 # the netmaker's, and the smithy
        (10, 45, 2, 2, 25, 24, 4),                                  # the well
        (24, 37, 1, 3, 21, 23, 4),                                  # the memorial
        (23, 28, 3, 5, 2, 34, 4), (27, 28, 3, 5, 6, 34, 4),         # sheds for the small boats
        (33, 39, 4, 1, 1, 31, 0), (38, 38, 4, 1, 5, 32, 0),         # and the boats
        (9, 29, 5, 3, 39, 31, 8),                                   # the graves
        (23, 35, 1, 2, 21, 18, 4), (23, 35, 1, 2, 30, 32, 4), (23, 35, 1, 2, 15, 33, 4),
    ):
        c.lift(a, x, z, w, h, to_x, to_z, base, skip=more)
    # That end wall stands on sand and behind a tree in the old map: the house's other end, turned round.
    turned = lambda t: t and (pixels(t)[:, ::-1].tobytes(), t[1])
    for z in (0, 1):                                                # and the west wing's shadow under it
        for X, t in ((68, a.tile(0, 26, 20 + z)), (69, turned(a.tile(0, 24, 20 + z)))):
            c.tiles[0][38 + z, X], c.tiles[1][38 + z, X] = t, None
    for z in range(8):
        for i in (0, 1):
            for l in (0, 1):
                t = a.tile(l, 35 - i, 82 + z)
                c.tiles[l][30 + z, 68 + i] = laid[30 + z, 68 + i] if l == 0 and t and a.is_ground(t) else turned(t)
    lawn = [a.colours[2][k] for k in range(9, 14)]                   # row 2's grass

    def bare(t, whole):                                             # without the grass it was drawn on: all of it, or what lies beyond the wall
        from scipy.ndimage import label
        green = np.array([min(np.abs(np.array(v, int) - g).max() for g in lawn) < 20 for v in a.colours[t[1][1]]])[pixels(t)]
        if not whole:
            lab, _ = label(green, np.ones((3, 3)))
            green &= np.isin(lab, [k for k in set(lab[:, 7]) if k])
        return np.where(green, 0, pixels(t)).astype(np.uint8).tobytes(), t[1]
    for z in range(30, 40):
        for x in (68, 69):
            t = c.tiles[0][z, x]
            if t is not None and not a.is_ground(t) and c.tiles[1][z, x] is None and (x == 69 or z > 37):
                look = lambda k: [nereth(k, i, v) for i, v in enumerate({88: a, 91: b}[k[0]].colours[k[1]])]
                joined, e = one_tile(laid[z, x], bare(t, z > 37), look)                # behind whoever stands there, so on the ground's own layer
                if e <= 40:                                         # else the wall's palette has no such ground, and it keeps its grass
                    c.tiles[0][z, x] = joined
    for z in range(34, 42):                                         # and the town's own ground all round it
        for x in range(67, 70):
            if a.is_ground(c.tiles[0][z, x]):
                c.tiles[0][z, x] = laid[z, x]
    for l in (0, 1):
        for z in range(4, 6):                                       # a tree of the old map's stood here
            for x in range(38, 42):
                for i in range(4):
                    if l:
                        c.tiles[1][z * 2 + 18 + i // 2, x * 2 + i % 2] = None
    for x, z in ((21, 23), (21, 25)):
        c.event[z, x] = 255
    # The wharf, shorter than it was: its head, the steps down to the water, and its foot on the sand.
    for z, h, to_z in ((17, 4, 3), (24, 3, 7), (30, 4, 10)):
        c.lift(b, 7, z, 5 if z < 30 else 3, h, 22, to_z, 4)
        for i in range(5 if z < 25 else 3):
            for j in range(h):
                if c.event[to_z + j, 22 + i] == 255 and c.tiles[0][(to_z + j) * 2, (22 + i) * 2]:
                    c.event[to_z + j, 22 + i] = 0
    # It was a flat slab (30 December 2026): planks now, on posts, from the docks of map 126, the same the other harbours have. What stood on it stands where it stood.
    q = Source(126)
    def square(x, z, X, Z):
        for l in (0, 1):
            for j in (0, 1):
                for i in (0, 1): c.tiles[l][Z * 2 + j, X * 2 + i] = q.tile(l, x * 2 + i, z * 2 + j)
    for z in range(3, 14):
        for i in range(5 if z < 8 else 3): square((7, 8, 9, 8, 9)[i], 44 + z % 2, 22 + i, z); c.shape[z][22 + i] = (0, 0, 0, 0)
    # (map 91 comes last of the sources: the sea's moving pictures are on its sheet)
    for x, z, what in ((25, 3, 'crate'), (26, 3, 'crate'), (25, 4, 'barrel'), (26, 4, 'crate'), (22, 5, 'barrel'), (22, 6, 'crate'), (23, 6, 'barrel'), (22, 10, 'crate')):
        square(*{'crate': (21, 53), 'barrel': (21, 50)}[what], x, z); c.event[z, x] = 255
    for x in (25, 26):
        square(8, 48, x, 8); c.event[8, x] = c.event[9, x] = 255
        for j in (18, 19):
            for i in (0, 1): c.tiles[0][j, x * 2 + i] = laid[j, x * 2 + i]; c.tiles[1][j, x * 2 + i] = None
    # Woods: along the edges of the town, and a tree here and there inside it.
    wood = [(43, 17), (40, 18), (43, 21), (41, 24), (43, 27), (43, 36), (40, 37), (37, 36), (34, 38), (30, 38), (27, 37), (38, 23), (35, 23),
            (43, 39), (37, 39), (43, 33), (24, 39), (30, 39), (19, 38), (16, 38), (13, 38), (10, 38), (0, 38), (4, 39), (7, 40), (17, 31), (19, 27), (35, 7), (18, 12), (12, 20), (16, 25), (29, 23)]
    for k, (x, z) in enumerate(sorted(wood, key=lambda v: v[1])):
        sx, sz = (4, 29) if k * 7 % 5 < 3 else (1, 33)
        c.lift(a, sx, sz, 3, 4, x, z, 12, layers=(1,))
        c.lift(a, sx, sz + 2, 3, 2, x, z + 2, 12, layers=(0,))
    for k, (x, z) in enumerate(((26, 19), (33, 10), (26, 29), (38, 19), (14, 22), (9, 24), (37, 29), (27, 33), (18, 25), (25, 39), (8, 33), (30, 25), (12, 37))):
        c.lift(a, *((13, 21, 2, 1) if k % 3 else (7, 21, 1, 1)), x, z, 8)
    for x in (39, 42):
        for z in (30, 35):
            c.lift(a, 15, 13, 3, 1, x, z, 12)
    for n, (x, z) in DOORS.items():
        c.event[z, x], c.shape[z][x] = n, (0, 0, 0, 0)
    c.event[12:15, 42:45] = 255                                     # the tower stands on its whole foot
    c.event[27, 31] = 255
    c.event[20, 34] = 0                                             # a mark that belonged to the tower
    c.event[25, 21] = MEMORIAL
    c.event[34, 11], c.event[35, 11] = 255, SMITHY
    for x in (22, 23, 24):
        c.event[3, x] = SAIL
    return a, b, q, c, p


def out_of_sight():
    """Squares where someone would be hidden whole behind a house or in a tree's leaves."""
    sys.path.insert(0, str(ROOT / 'tools/qa'))
    import eyecheck
    project = eyecheck.viewer.Project(str(ROOT))
    d = project.load(next(i for i, r in enumerate(project.rows) if r[0] == 'Field_FabPortVeylan'))
    return [q[:2] for q in eyecheck.covered(d, eyecheck.silhouette(), eyecheck.reached(d, 'Field_FabPortVeylan'), whole=True)]


if __name__ == '__main__':
    a, b, q, c, p = town()
    while True:
        print(pack(c, 'fab_port_veylan', 'Field_FabPortVeylan', 'Our own town, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/port_veylan.py',
                   (a, q, b), sea=(b, 2), recolour=nereth, anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz'))
        hidden = out_of_sight()
        if not hidden:
            break
        print('closed', hidden)
        for x, z in hidden:
            c.event[z, x] = 255
    (MAPS / 'fab_port_veylan/tileset_anims.tsv').write_text('channel\t0x0\n' + ''.join('frame\t0x%x\t8\t0x5e0\t4\n' % (g + k * 32) for g in (0x618, 0x700, 0x708, 0x710) for k in range(8)) + 'jump\t0\nend\n')
