#!/usr/bin/env python3
"""Bleakwatch, the salt town of the Hollow Lands: a street under the cave wall, and a wall of packed salt between it and the sea.

Our own town, built from pieces of the Lost Age's snow village (map 255), whose snow is salt here, and its harbour's sea (map 91).
The road comes in from the south-west past the pans; the Weighhouse is behind the barred gate in the cave wall.
"""
import argparse
import colorsys
import sys
import numpy as np
from PIL import Image
from tla_import import HERE, ROOT
from tla_pieces import Canvas, Source, lay_ground, pack, pixels, MAPS
from whole_pieces import one_tile, whole

W, H = 46, 42
ROUGH, PAN = 0, 1
# the salt wall, from the north: each piece runs down at a column (8-pixel tiles) and turns west at a row
WALL = ((76, 13, 50), (58, 50, 66), (40, 66, 90))


class Snow(Source):
    """The village's flags, chimneys and boats wear rows 14 and 15, which the game loads over 0 and 1."""

    def tile(self, l, x, z):
        t = super().tile(l, x, z)
        return t and (t[0], (t[1][0], t[1][1] % 14))


def tint(colour, h=None, l=1., s=1., cap=1.):
    h0, l0, s0 = colorsys.rgb_to_hls(*(int(v) / 255 for v in colour))
    return [min(248, int(round(v * 255 / 8)) * 8) for v in colorsys.hls_to_rgb(h0 if h is None else h, min(1, l0 * l), min(cap, s0 * s))]


def salt(key, k, c):
    """No sun: the salt is grey with a little violet, the wood old and dry, and only doors and lamps are warm."""
    n, row = key
    h, l, s = colorsys.rgb_to_hls(*(int(v) / 255 for v in c))
    if n == 91:
        return tint(c, .725, .74, .46, .5) if row == 0 else tint(c)
    if .46 < h < .78 and (l > .55 or h > .52) or s < .12:                                     # snow, and the shade on it
        v = .10 + .52 * l ** 1.15
        return [int(round(255 * k / 8)) * 8 for k in colorsys.hls_to_rgb(.70 if l < .86 else .78, v, .16 if l < .8 else .07)]
    if .1 < h < .34:                                                # logs, straw
        return tint(c, .085, .56, .40, .42)
    if .34 <= h <= .5:                                              # the green doors
        return tint(c, .5, .8, .5)
    if s > .55 and l > .3:                                          # the red doors, lamps
        return tint(c, None, .86, .8)
    return tint(c, .03 if h < .2 else None, .46, .34)                                  # bark, rock


def kind(t):
    p, (n, row) = pixels(t), t[1]
    if row == 1:
        return np.where(np.isin(p, (6, 14, 15)), PAN, np.where(np.isin(p, (9, 10, 11, 12, 13)), ROUGH, -1))
    if row == 0:
        return np.where(np.isin(p, (8, 9, 10, 12)), ROUGH, -1)
    return np.full((8, 8), -1)


def plan():
    """The streets and the square, in pixels: smooth ground is what feet have worn, so nothing in it is straight. The pans were raked, and are nearly."""
    from scipy.ndimage import gaussian_filter
    Y, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32
    n = np.random.default_rng(11)
    slow, quick = (gaussian_filter(n.standard_normal((H * 16, W * 16)), q) for q in (34, 11))
    ragged = slow / slow.std() * .42 + quick / quick.std() * .2
    far = np.full((H * 16, W * 16), 99.)
    for line in STREETS:                                            # points along the middle, and how wide it is trodden there
        for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((X - x0) * (x1 - x0) + (Y - z0) * (z1 - z0)) / max(1e-6, (x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1)
            far = np.minimum(far, np.hypot(X - x0 - t * (x1 - x0), Y - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    g = np.where(far + ragged < 0, PAN, ROUGH)
    for x0, z0, x1, z1 in PANS:
        d = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(z0 - Y, Y - z1))
        g[d + ragged * .25 < 0] = PAN
    return g


# up from the road, over the square and out to the landing stage; then the ways to each door
STREETS = (((12.6, 43, 1.7), (12.9, 36, 1.7), (12.2, 30, 1.9), (13.4, 25, 2.2), (17, 22.8, 2.6), (22, 22.6, 2.7), (27, 22.8, 2.3), (32, 22.2, 1.6), (37.5, 22.5, 1.1)),
           ((18, 7, 1.2), (18.3, 11, 1.1), (17.6, 15, 1.2), (18.6, 20, 1.8)), ((26.6, 15.4, 1.1), (27.4, 18, 1.2), (25.4, 21.5, 1.8)), ((33.6, 21, 1.), (32.5, 22.4, 1.2)),
           ((7.6, 17.4, 1.), (9.6, 19.2, 1.2), (12.6, 21.4, 1.6), (15, 23, 2)), ((7.7, 23.4, .9), (10.5, 24, 1.3), (14, 23.8, 1.6)),
           ((21.4, 24, 1.3), (20.8, 28, 1.1), (20.6, 31, 1.), (22.6, 32.6, 1.), (25.6, 32.6, .9)), ((17.4, 32.6, .9), (20.6, 32, 1.)))
PANS = ((1, 28, 4.5, 30.5), (5.5, 28, 9, 30.5), (1, 31.5, 4.5, 34), (5.5, 31.5, 9, 34), (1, 35, 4.5, 38), (5.5, 35, 9, 38))


def put(c, s, l, X, Z, x, z):
    t = s.tile(l, x, z)
    if t and 0 <= X < W * 2 and 0 <= Z < H * 2:
        c.tiles[l][Z, X] = t


def salt_wall(c, s):
    """The ridge, joined as the village joins it; returns where the sea is."""
    sea = np.zeros((H * 2, W * 2), bool)
    for n, (X, top, end) in enumerate(WALL):
        for Z in range(top, min(end, H * 2)):                       # down
            for i in (0, 1):
                put(c, s, 1, X + i, Z, 6 + i, 24 + Z % 2)
        sea[max(top, 13):end + 2, X + 2:] = True
        if n + 1 == len(WALL):
            break
        X2 = WALL[n + 1][0]
        for j in range(-2, 4):                                      # the corner
            for i in range(4):
                put(c, s, 1, X - 2 + i, end + j, 28 + i, 10 + j)
        for x in range(X2 + 4, X - 2):                              # west
            for j in range(4):
                put(c, s, 1, x, end + j, (24 if x < X2 + 6 else 26) + x % 2, 10 + j)
        for j in range(6):                                          # and the inside corner
            for i in range(4):
                put(c, s, 1, X2 + i, end + j, 20 + i, 10 + j)
        sea[end + 3:, X2 + 2:] = True
        sea[end:end + 3, X + 1:] = True
        WALL_NEXT = WALL[n + 1]
    return sea


def tidy(c, s):
    """Away from every edge the ground is the village's plain square, repeated."""
    p = plan()
    for z in range(H * 2):
        for x in range(W * 2):
            q = p[max(0, z * 8 - 12):z * 8 + 20, max(0, x * 8 - 12):x * 8 + 20]
            if (q == ROUGH).all():
                c.tiles[0][z, x] = s.tile(0, 20 + x % 2, 36 + z % 2)
            elif (q == PAN).all():
                c.tiles[0][z, x] = s.tile(0, 22 + x % 2, 42 + z % 2)


def cave_wall(c, s):
    """Two shelves of rock, the upper one in the dark, with salt drifted along the ledge between."""
    rows = [45, 46, 47, 48, 49, 50, 42, 43, 44, 45, 46, 47, 48, 49, 50]
    for Z, z in enumerate(rows):
        for X in range(W * 2):
            c.tiles[0][Z, X], c.tiles[1][Z, X] = s.tile(0, 5 + X % 2, z), None


GATE = (17, 5)
FAR = 4096
# Each thing: the box it is found in (village squares), a pixel of it, pixel boxes of whatever else touches it there.
# Then its shadow: boxes of the lowest layer in 8-pixel tiles, and how far off they are put (the store's own lies under a cliff there).
HALL = (11, 7, 23, 16), (274, 144), (), ((41, 22, 44, 27, 0, 0), (37, 25, 39, 30, 0, 0))
GABLE = (17, 18, 25, 27), (336, 368), (), ((45, 44, 46, 45, 0, 0), (45, 45, 47, 52, 0, 0))
INN = (6, 21, 16, 31), (144, 400), (), ((27, 50, 29, 56, 0, 0), (21, 54, 23, 59, 0, 0))
STORE = (31, 9, 39, 19), (576, 192), ((608, 0, FAR, FAR),), ((45, 44, 46, 45, 30, -16), (45, 45, 47, 52, 30, -16))
LOW = (7, 14, 15, 22), (176, 272), ((0, 0, 130, FAR),), ((25, 35, 28, 42, 0, 0),)
DOME = (35, 21, 40, 26), (600, 365), ((0, 400, FAR, FAR),), ((74, 46, 76, 50, 0, 0),)
LOGS, SACK, LUMP = ((18, 24, 19, 25), (296, 394), ((0, 0, FAR, 384), (304, 0, FAR, FAR)), ()), ((23, 24, 24, 25), (376, 394), (), ()), ((23, 11, 24, 12), (376, 188), (), ())
STONE, ROCK, BOAT = ((4, 13, 5, 14), (72, 216), (), ()), ((30, 6, 32, 8), (496, 112), (), ()), ((25, 14, 27, 18), (416, 256), (), ())
THINGS = (                                                          # and the square its box's corner comes to
    (HALL, 21, 7), (GABLE, 4, 9), (INN, 1, 16), (STORE, 29, 12), (LOW, 21, 25), (DOME, 15, 28),
    (LOGS, 21, 14), (SACK, 10, 15), (LOGS, 9, 25), (SACK, 10, 25), (SACK, 36, 19), (SACK, 36, 20), (LOGS, 28, 19), (LOGS, 20, 29), (SACK, 20, 30), (SACK, 20, 31), (SACK, 15, 31), (SACK, 26, 32),
    (LUMP, 3, 28), (LUMP, 7, 29), (LUMP, 2, 32), (LUMP, 6, 32), (LUMP, 8, 33), (LUMP, 3, 36), (LUMP, 7, 37), (LUMP, 21, 11), (LUMP, 28, 24), (LUMP, 14, 18),
    (STONE, 2, 10), (STONE, 4, 10), (STONE, 2, 12), (STONE, 4, 12), (STONE, 2, 14),
    (ROCK, 13, 8), (ROCK, 0, 8), (ROCK, 19, 9), (ROCK, 0, 24), (ROCK, 16, 37), (ROCK, 9, 40), (ROCK, 12, 12), (ROCK, 25, 35), (ROCK, 40, 9), (ROCK, 33, 31), (ROCK, 42, 30), (ROCK, 0, 16),
    (BOAT, 34, 8), (BOAT, 43, 17),
)
# Fences are rows of posts: whole ones, as many as wanted, along or down.
ALONG, DOWN = (19, 31, 25, 32), (27, 13, 28, 17)
FENCES = ((ALONG, 1, 27, 8), (DOWN, 10, 28, 10), (DOWN, 15, 34, 7), (ALONG, 1, 39, 8))


WORST = []


def posts(s):
    """The tiles of the village's fences, which are always drawn by themselves."""
    if not hasattr(s, 'posts'):
        s.posts = {s.tile(l, x, z) for l in (1, 2) for x0, z0, x1, z1 in ((44, 38, 46, 44), (78, 40, 80, 52), (76, 50, 80, 58), (46, 46, 50, 48), (54, 22, 56, 40), (36, 62, 54, 64))
                   for x in range(x0, x1) for z in range(z0, z1) if s.tile(l, x, z) and s.tile(l, x, z)[1][1] == 3}
    return s.posts


def set_down(c, s, thing, X, Z):
    """Put a whole thing here, with its shadow, its doorway and the ground it blocks."""
    box, seed, erase, shadows = thing
    tiles = whole(s, box, [seed], erase, other=posts(s))
    dx, dz = (X - box[0]) * 2, (Z - box[1]) * 2
    here = lambda x, z: 0 <= x < W * 2 and 0 <= z < H * 2
    for x0, z0, x1, z1, ox, oz in shadows:
        for z in range(z0, z1):
            for x in range(x0, x1):
                t = s.tile(0, x, z)
                if t and (thing is DOME or np.isin(pixels(t), (13, 14, 15)).mean() > .3) and here(x + ox + dx, z + oz + dz):
                    c.tiles[0][z + oz + dz, x + ox + dx] = t
    squares = {(x // 2, z // 2) for _, x, z in tiles}
    for x, z in squares:
        for i in (0, 1):                                            # the dark of the door
            for j in (0, 1):
                t = s.tile(0, x * 2 + i, z * 2 + j)
                if t and t[1][1] == 7 and x > box[0] + 1 and here(x * 2 + i + dx, z * 2 + j + dz):
                    c.tiles[0][z * 2 + j + dz, x * 2 + i + dx] = t
    for (l, x, z), t in sorted(tiles.items()):                      # the third layer lies over the second
        q = (z + dz, x + dx)
        if not here(q[1], q[0]):
            continue
        old = c.tiles[1][q]
        if old and l == 2:
            a, b = pixels(old), pixels(t)
            if (b > 0).all() or not (a > 0).any():
                c.tiles[1][q] = t
            elif old[1] == t[1]:                                    # one palette: one tile
                c.tiles[1][q] = (np.where(b > 0, b, a).astype(np.uint8).tobytes(), t[1])
            else:                                                   # two: painted as one, in whichever palette comes nearer
                c.tiles[1][q], e = one_tile(old, t, lambda k: [salt(k, n, v) for n, v in enumerate(s.colours[k[1]])])
                WORST.append((e, q))
        else:
            c.tiles[1][q] = t


def fence(c, s, box, X, Z, n):
    """n squares of posts, repeated from whole ones, each square blocked."""
    x0, z0, x1, z1 = box
    along = x1 - x0 > z1 - z0
    for k in range(n):
        x, z = (x0 + k % (x1 - x0), z0) if along else (x0, z0 + k % (z1 - z0))
        a, b = (X + k, Z) if along else (X, Z + k)
        for i in (0, 1):
            for j in (0, 1):
                t = s.tile(1, x * 2 + i, z * 2 + j)
                if t and b < H:
                    c.tiles[1][b * 2 + j, a * 2 + i] = t


def town():
    a, b = Snow(255), Source(91)
    a.extent = (4, 8, 86, 66)
    def bare(t):                                                    # of the lowest layer only shadows and doorways come along
        p = pixels(t)
        return not (t[1][1] == 7 or t[1][1] == 0 and np.isin(p, (13, 14, 15)).mean() > .3 and not np.isin(p, range(1, 8)).any())
    a.is_ground = bare
    c = Canvas(W, H)
    lay_ground(c, plan(), (a,), kind, cache=HERE / 'bleakwatch_ground.npy')
    tidy(c, a)
    cave_wall(c, a)
    sea = salt_wall(c, a)
    for z, x in zip(*np.nonzero(sea)):
        c.tiles[0][z, x] = None
    for thing, X, Z in THINGS:
        set_down(c, a, thing, X, Z)
    for box, X, Z, n in FENCES:
        fence(c, a, box, X, Z, n)
    for j in range(5):                                              # the barred gate in the cave wall
        for i in range(4):
            put(c, a, 0, GATE[0] * 2 + i, GATE[1] * 2 + j, 10 + i, 18 + j)
            put(c, a, 1, GATE[0] * 2 + i, GATE[1] * 2 + j, 10 + i, 18 + j)
    c.lift(a, 22, 5, 6, 3, 37, 21, 0, layers=(1,), skip=((10, 12, 2, 6),))                  # the landing stage, over the wall
    blocked(c, sea)
    sink(c, a)
    return a, b, c


def sink(c, s, look=None):
    """The foot of everything goes to the lowest layer, or it is drawn over whoever stands in front of it."""
    look = look or (lambda k: [salt(k, n, v) for n, v in enumerate(s.colours[k[1]])])
    for x in range(W * 2):
        for foot in range(12, H * 2 - 1):
            if not c.tiles[1][foot, x] or c.tiles[1][foot + 1, x] or c.event[(foot + 1) // 2, x // 2] == 255 and c.event[min(H - 1, (foot + 2) // 2), x // 2] == 255:
                continue
            for z in (foot, foot - 1, foot - 2):
                t, under = c.tiles[1][z, x], c.tiles[0][z, x]
                if not t:
                    break
                if (pixels(t) > 0).all() or not under:
                    c.tiles[0][z, x] = t
                else:
                    c.tiles[0][z, x], e = one_tile(under, t, look)
                    WORST.append((e, (z, x)))
                c.tiles[1][z, x] = None


DECK = [(x, 22) for x in range(37, 42)]


def blocked(c, sea):
    """What stops the party, read off the picture and not off the village: anything standing on a square stops them there."""
    c.shape = [[(0, 0, 0, 0)] * W for _ in range(H)]                # all on one level
    c.event[:] = 0
    c.event[:7] = 255
    for z in range(H):
        for x in range(W):
            cover = sum(float((pixels(t) > 0).mean()) for t in c.tiles[1][z * 2:z * 2 + 2, x * 2:x * 2 + 2].ravel() if t) / 4
            if cover > .22 or sea[z * 2:z * 2 + 2, x * 2:x * 2 + 2].any():
                c.event[z, x] = 255
    for x, z in DECK:                                               # the landing stage is for walking on
        c.event[z, x] = 0
    for n, squares in EVENTS.items():
        for x, z in squares:
            c.event[z, x] = n


# 1 the road out; 2 to 5 the doors, as on the rooms' map (bleakwatch_rooms.py); from 50 on, things that are looked at.
EVENTS = {1: [(x, 41) for x in range(10, 15)], 2: [(26, 14)], 3: [(7, 16)], 4: [(33, 20)], 5: [(7, 22)],
          50: [(25, 31)], 51: [(17, 6), (18, 6)], 52: [(17, 31)], 53: [(2, 10), (4, 10), (2, 12), (4, 12), (2, 14)]}


def picture(c, a, b, name, k=2):
    colour = {}
    def rgb(key):
        if key not in colour:
            s = {255: a, 91: b}[key[0]]
            colour[key] = np.array([salt(key, i, v) for i, v in enumerate(s.colours[key[1]])], np.uint8)
        return colour[key]
    im = np.zeros((H * 16, W * 16, 3), np.uint8)
    for z in range(H * 2):
        for x in range(W * 2):
            t = b.tile(2, x % 8 + 8, z % 8) if b.tile(2, x % 8 + 8, z % 8) else None
            for t in (t, c.tiles[0][z, x], c.tiles[1][z, x]):
                if t:
                    p = pixels(t)
                    im[z * 8:z * 8 + 8, x * 8:x * 8 + 8][p > 0] = rgb(t[1])[p][p > 0]
    im = Image.fromarray(im).resize((W * 16 * k, H * 16 * k), 0)
    im.save(name)
    from PIL import ImageDraw                                       # and once more with what stops the party in red
    o = im.convert('RGBA')
    red = Image.new('RGBA', im.size)
    d = ImageDraw.Draw(red)
    for z in range(H):
        for x in range(W):
            if c.event[z, x] == 255:
                d.rectangle((x * 16 * k, z * 16 * k, x * 16 * k + 16 * k - 2, z * 16 * k + 16 * k - 2), fill=(255, 0, 0, 90))
    Image.alpha_composite(o, red).convert('RGB').save(name.replace('.png', '_walk.png'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    a, b, c = town()
    print('tiles painted as one', len(WORST), 'largest colour error', max(WORST)[0])
    if args.png:
        picture(c, a, b, args.png)
    if args.write:
        print(pack(c, 'fab_bleakwatch', 'Field_FabBleakwatch', 'Our own town, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/bleakwatch.py',
                   (a, b), sea=(b, 2), recolour=salt, anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz'))
