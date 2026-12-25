#!/usr/bin/env python3
"""Deep Berth, the harbour of Zealandia: docks and stilt houses tied up beside the hole where a hill and a town stood.

Our own harbour, built from pieces of the Lost Age: the docks, posts and stall of map 126, the stilt houses of map 160, the ship and its cargo of
map 91, the dark cliff of map 237 and the falling water of map 148. The ground is painted pixel by pixel with their own grass, path, sand and rock."""
import argparse
import colorsys
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, distance_transform_edt, gaussian_filter, label
from tla_pieces import Canvas, Source, pack, pixels

W, H = 60, 50
S = {}
ROWS = 10


def source(n):
    if n not in S:
        S[n] = Source(n)
    return S[n]


def art(n, box, layers=(0, 1), rows=None):
    """A piece as it is drawn, before any recolouring: RGBA."""
    s = source(n); x0, z0, x1, z1 = box; a = np.zeros(((z1 - z0) * 16, (x1 - x0) * 16, 4), np.uint8)
    for l in sorted(layers, key=lambda l: -s.header[4 + l]):
        for Z in range(a.shape[0] // 8):
            for X in range(a.shape[1] // 8):
                t = s.tile(l, x0 * 2 + X, z0 * 2 + Z)
                if t and (rows is None or t[1][1] in rows):
                    p = pixels(t); a[Z * 8:Z * 8 + 8, X * 8:X * 8 + 8][p > 0] = np.dstack([np.array(s.colours[t[1][1]], np.uint8)[p], np.full((8, 8), 255, np.uint8)])[p > 0]
    return a


def recolour(a, f):
    """Every colour once through `f(h, l, s)`; None takes it away."""
    out = a.copy(); flat = a.reshape(-1, 4); lit = flat[:, 3] > 0
    cols, back = np.unique(flat[lit][:, :3], axis=0, return_inverse=True); new = np.zeros((len(cols), 4), np.uint8)
    for i, c in enumerate(cols):
        v = f(*colorsys.rgb_to_hls(*(int(q) / 255 for q in c)))
        if v is not None:
            new[i] = [min(248, int(round(q * 255 / 8)) * 8) for q in colorsys.hls_to_rgb(*v)] + [255]
    o = out.reshape(-1, 4); o[lit] = new[back.ravel()]
    return out


# ---------------------------------------------------------------- the same things with no sun on them
def timber(h, l, s):
    """docks and stalls: the water between the posts goes, its shadow under the planks stays"""
    if .45 < h < .75 and s > .35:
        return (.72, .13, .4) if l < .42 and s > .9 and h > .6 else None
    return (.075, l * .64, min(s, .5) * .4) if h < .13 else (.09, l * .66, min(s, .6) * .42)


def house(h, l, s):
    if .17 < h < .45:                                               # the grass it stood on, and the shadow on the grass
        return None
    if .45 <= h < .62 and l > .4:
        return None
    if h > .8 or h < .062 or l > .7 and h < .12:                    # thatch: old sea grass
        return (.5, l * .48, .2)
    if h > .6:
        return (.7, l * .55, .25)
    return (.08, l * .64, min(s, .5) * .42)


def ship(h, l, s):
    if .5 < h < .65 and s > .5:
        return (.72, .12, .4)
    if .3 < h < .47:
        return (.45, l * .42, .16)
    return (.05 if h < .07 else .075, l * .5, min(s, .7) * .42)


def tree(h, l, s):
    if .17 < h < .22 and l > .4 and s > .85 or .45 < h < .62 and l > .4:
        return None                                                 # grass, and its shadow on the grass
    return (.72, l * .5, .3) if h > .6 else (.44, l * .42, .24)


def stone(h, l, s):
    return (.7, l * .6, .14)


def crate(h, l, s):
    return (.075, l * .44, .24) if .19 < h < .47 else (.08, l * .55, min(s, .6) * .45)      # the green ones were taken for holes in the dock


TEXTURE = {'grass': (160, (21, 9), .40, .285, .21), 'path': (91, (33, 35), .10, .36, .16), 'sand': (91, (33, 35), .12, .42, .2), 'river': (160, (18, 14), .72, .40, .32), 'rock': (237, (9, 31), .70, .2, .22), 'fall': (148, (23, 13), .72, .46, .34)}


def texture(name, w=1, h=1):
    """a piece of the game's own ground, in as few shades, in this land's colour"""
    n, (x, z), hue, light, sat = TEXTURE[name]; a = art(n, (x, z, x + w, z + h), (0,))[..., :3].astype(float) @ (.3, .59, .11)
    a = (a - np.percentile(a, 2)) / max(1, np.ptp(np.percentile(a, (2, 98)))); level = np.clip((a * 4).astype(int), 0, 3)
    shades = np.array([[int(round(255 * v / 8)) * 8 for v in colorsys.hls_to_rgb(hue, light * k, sat)] for k in ((.55, .85, 1.1, 1.45) if name == 'rock' else (.86, .95, 1.03, 1.13))], np.uint8)
    return shades[level]


SEA, SAND, GRASS, PATH, RIVER, HOLE = range(6)
HOLE_AT = (57.5, 25.5, 9.2, 9.6)
PATHS = (((42, 24.8, 1.2), (47, 24, 1.1), (47.6, 18, 1.), (49.4, 12.2, 1.1), (53.2, 12.8, 1.), (54.4, 18.5, .9)), ((30.5, 41, 1.6), (30.5, 51, 1.7)))


def plan():
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32
    n = np.random.default_rng(31); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q))
    slow, quick, fine = noise(30), noise(9), noise(2.2)
    east = X - np.interp(Z, (0, 6, 14, 24, 34, 40, 44, 50), (45, 43.6, 43, 42.4, 43.6, 47.5, 53, 58))
    south = np.minimum(Z - np.interp(X, (16, 21, 26, 34, 40, 46), (53, 46, 43.2, 42.8, 46, 53)), 9)
    land = np.maximum(east, south) + slow * .35 + quick * .14
    k = np.where(land > 0, np.where(land < .9 + quick * .2 + fine * .06, SAND, GRASS), SEA)
    far = np.full(X.shape, 99.)
    for line in PATHS:
        for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.minimum(far, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    k[(far + slow * .2 + quick * .16 + fine * .05 < 0) & (land > 0)] = PATH
    k[(np.abs(X - np.interp(Z, (0, 8, 17), (56.4, 57.6, 57.4)) + slow * .12) < 1.15 + fine * .02) & (Z < 24)] = RIVER
    x, z, a, b = HOLE_AT; hole = (np.hypot((X - x) / a, (Z - z) / b) + slow * .035 + quick * .03 < 1) | (X > 58.5) & (np.abs(Z - z) < b * .98); k[hole] = HOLE
    return k


def ground(k):
    Xp = np.mgrid[:H * 16, :W * 16][1] / 16
    im = np.zeros((H * 16, W * 16, 4), np.uint8); fill = lambda name, m, w=1, h=1: im.__setitem__(m, np.dstack([np.tile(texture(name, w, h), (H // h + 1, W // w + 1, 1))[:H * 16, :W * 16], np.full(m.shape, 255, np.uint8)])[m])
    for name, v in (('sand', SAND), ('grass', GRASS), ('path', PATH), ('river', RIVER)):
        fill(name, k == v)
    im[k == RIVER] = 0                                               # the sea's own moving water shows through
    wet = k == SEA; d = distance_transform_edt(wet)                                         # the water breaks along the shore
    im[wet & (d < 2.2)] = (176, 168, 208, 255); dry = distance_transform_edt(~wet); im[(k == SAND) & (dry < 2.2)] = (72, 64, 64, 255)
    for v in (GRASS,):                                                                      # a lip of shade where the grass stops
        e = distance_transform_edt(k == v); im[(k == v) & (e < 1.5) & np.isin(np.roll(k, -1, 0), (SAND, RIVER, PATH))] = (40, 56, 48, 255)
    e = distance_transform_edt(k != RIVER); im[(k == RIVER) & (distance_transform_edt(k == RIVER) < 2.2)] = (176, 168, 208, 255)
    hole = k == HOLE; top = np.zeros(k.shape, int)                                          # how far below the northern rim
    for z in range(1, H * 16):
        top[z] = np.where(hole[z], top[z - 1] + 1, 0)
    top[hole & (np.cumsum(~hole, 0) == 0)] = 999
    rock = np.tile(texture('rock', 3, 4), (H // 4 + 1, W // 3 + 1, 1))[:H * 16, :W * 16].astype(float); down = np.tile(texture('fall', 3, 2), (H // 2 + 1, W // 3 + 1, 1))[:H * 16, :W * 16]; shade = np.array([1, .84, .66, .5, .34, .2, .1, 0])[np.clip(top // 16, 0, 7)]
    im[hole] = np.dstack([(rock * shade[..., None]).astype(np.uint8) & 248, np.full(k.shape, 255, np.uint8)])[hole]
    im[hole & (top <= 2)] = (112, 104, 136, 255)
    rim = (k != HOLE) & (distance_transform_edt(~hole) < 2.4); im[rim] = (96, 88, 104, 255)
    fall = hole & (np.abs(Xp - 57.4) < 1.05) & (top < 900); im[fall] = np.dstack([(down * shade[..., None]).astype(np.uint8) & 248, np.full(k.shape, 255, np.uint8)])[fall]
    return im


# ---------------------------------------------------------------- the docks
DOCK = ((30, 27, 32, 46), (22, 24, 45, 27), (26, 14, 28, 24), (19, 12, 33, 14), (32, 13, 42, 16), (17, 35, 30, 37), (12, 20, 18, 38), (32, 32, 38, 35))
DOWN = (0, 2, 6)                                                    # those laid lengthwise


def docks(im):
    deck = np.full((H, W), -1)
    for i, (x0, z0, x1, z1) in enumerate(DOCK):
        deck[z0:z1, x0:x1] = i
    along, down, leg = (recolour(art(126, b, (0, 1)), timber) for b in ((13, 57, 17, 58), (7, 51, 8, 55), (13, 58, 17, 59)))
    for z, x in np.argwhere(deck >= 0):
        t = down[(z % 4) * 16:(z % 4) * 16 + 16] if deck[z, x] in DOWN else along[:, (x + z * 2) % 4 * 16:(x + z * 2) % 4 * 16 + 16]
        over(im, t, x * 16, z * 16)
        if z + 1 < H and deck[z + 1, x] < 0:
            q = leg[:, (x % 4) * 16:(x % 4) * 16 + 16].copy(); q[im[z * 16 + 16:z * 16 + 32, x * 16:x * 16 + 16, 3] > 0] = 0; over(im, q, x * 16, z * 16 + 16)
    return deck >= 0


def over(im, a, x, z):
    """lay a picture down with its corner at this pixel"""
    x0, z0 = max(0, x), max(0, z); a = a[z0 - z:max(0, H * 16 - z), x0 - x:max(0, W * 16 - x)]; b = im[z0:z0 + a.shape[0], x0:x0 + a.shape[1]]; b[a[..., 3] > 0] = a[a[..., 3] > 0]


# ---------------------------------------------------------------- what stands on them: (map, box, recolouring, square of its corner, rows of its foot that lie on the ground)
HOME, SHOP, INN, LONG = (160, (23, 24, 28, 30), house), (160, (9, 30, 15, 36), house), (160, (7, 23, 14, 29), house), (160, (18, 32, 25, 38), house)
STALL, BOAT, POST, POST2 = (126, (11, 43, 16, 47), timber), (126, (2, 42, 7, 51), timber), (126, (22, 41, 23, 44), timber), (126, (23, 42, 24, 44), timber)
TREE, BUSH, STONE = (160, (3, 8, 6, 12), tree), (160, (18, 26, 20, 28), tree), (160, (15, 1, 16, 2), stone)
CRATES, CRATE, CRATE2 = (91, (7, 20, 9, 22), crate), (91, (10, 17, 11, 18), crate), (91, (11, 18, 12, 19), crate)
BARREL, WOODPILE = (50, (16, 30, 17, 31)), (50, (15, 28, 16, 29))
HOUSES = ((INN, 18, 6), (SHOP, 34, 7), (HOME, 21, 18), (HOME, 28, 18), (SHOP, 35, 18), (LONG, 20, 29), (HOME, 47, 5))
TREES = ((46, 1), (49, 0), (52, 2), (48, 29), (55, 38), (56, 35), (57, 41), (23, 46), (25, 44), (35, 45), (38, 47), (53, 6), (59, 5), (46, 32))
LAMPS = ((22, 24), (33, 26), (29, 35), (12, 20), (19, 13), (44, 24), (50, 14), (48, 19), (47, 28), (32, 45))
THINGS = ((STALL, 32, 28), (POST, 28, 9), (POST2, 29, 10), (POST2, 25, 39), (POST, 15, 40), (POST2, 16, 41), (POST2, 39, 36), (POST, 33, 37), (POST2, 12, 17), (POST, 19, 21), (POST, 28, 38),
          (CRATE, 40, 13), (CRATE, 41, 13), (CRATE, 40, 14), (CRATE, 41, 14), (CRATE, 33, 14), (CRATE, 27, 26), (CRATE, 23, 25), (CRATE, 24, 25), (CRATE, 23, 26), (CRATE, 24, 26), (CRATE, 37, 34), (CRATE, 17, 21), (CRATE, 17, 22), (CRATE, 13, 37), (CRATE, 54, 39), (CRATE, 36, 32), (CRATE, 37, 32), (CRATE, 36, 33), (CRATE, 37, 33),
          # a harbour at work (25 December 2026: the quays were bare): what is unloaded from the ship, what waits by each door, never in the way through
          (BARREL, 12, 28), (BARREL, 12, 29), (BARREL, 13, 28), (CRATE, 12, 32), (CRATE, 12, 33), (CRATE, 13, 33), (WOODPILE, 12, 30), (BARREL, 17, 28), (BARREL, 17, 27), (CRATE, 16, 28), (CRATE, 17, 33), (BARREL, 17, 34), (WOODPILE, 16, 21), (BARREL, 14, 20), (CRATE, 13, 20),
          (BARREL, 15, 37), (CRATE, 14, 37), (BARREL, 32, 12), (BARREL, 21, 13), (WOODPILE, 34, 15), (BARREL, 35, 15), (CRATE, 33, 15), (BARREL, 25, 26), (CRATE, 38, 26), (BARREL, 39, 26), (BARREL, 40, 26), (BARREL, 32, 32), (BARREL, 32, 34), 
          (BARREL, 47, 9), (WOODPILE, 51, 9), (CRATE, 51, 10), (POST, 20, 38), (POST2, 34, 40), (POST, 21, 40), (POST2, 15, 9))
BOATS = ((38, 29), (12, 3))


def lone(a):
    """the largest thing in a picture and nothing loose beside it"""
    n, _ = label(a[..., 3] > 0); keep = np.argmax(np.bincount(n.ravel())[1:]) + 1; a = a.copy(); a[n != keep] = 0; return a


def thing(t):
    """a piece cleaned of what it stood among, in this land's colours"""
    if t in (BARREL, WOODPILE):
        return lone(recolour(art(*t), lambda h, l, s: None if .17 < h < .45 and s > .4 else (.62, l * .5, .2) if .5 < h < .7 else (.075, l * .55, .22)))
    raw = art(*t[:2]); z, x = np.mgrid[:raw.shape[0], :raw.shape[1]]
    if t[2] is house:
        river = {tuple(c) for c in art(160, (18, 14, 19, 15), (0,))[..., :3].reshape(-1, 3)}; wet = np.array([tuple(c) in river for c in raw[..., :3].reshape(-1, 3)]).reshape(z.shape); raw[wet & (z < 44)] = 0
        c = raw.astype(int); raw[(z >= 78) & (c[..., 0] > 150) & (c[..., 2] < 90) & (c[..., 1] > 130)] = 0      # flowers in the grass
    if t is INN:
        raw[(x < 14) & (z > 30)] = 0; raw[30:, 14:32] = art(*LONG[:2])[30:, 14:32]      # the tree beside it, and the wall it hid
    if t is TREE:
        raw[:40] = art(t[0], t[1], (1,))[:40]                       # the path behind it
    if t is BOAT:
        raw[(x >= 66) & (z > 56)] = 0                               # the dock it was tied to
    a = lone(recolour(raw, t[2]))
    if t is STALL:
        a[binary_fill_holes(a[..., 3] > 0) & (a[..., 3] == 0)] = (32, 24, 40, 255)
        if RED: a[:42] = recolour(a[:42], lambda h, l, s: (.975, .05 + l * .72, .30) if l > .14 else (h, l, s))      # an old red sail: brown on brown planks was lost
    return a
RED = __name__ == '__main__'                                           # shoal.py dyes its own


GLOW = np.zeros((H * 16, W * 16), bool)                              # its rings must stay round: these tiles are never given up for others


def lit(a, x, z):
    """lamplight on whatever is drawn there: two rings, as the game draws it"""
    Z, X = np.mgrid[:H * 16, :W * 16]; d = np.hypot(X - x, (Z - z) * 1.1); on = a[..., 3] > 0
    for far, k in ((30, (1.2, 1.08, .9)), (19, (1.2, 1.1, .88))):
        m = on & (d < far); GLOW[m] = True; a[m, :3] = np.minimum(248, a[m, :3] * np.array(k)).astype(np.uint8) & 248


def compose():
    from tla_import import Place
    from weighhouse import Room, alone, piece
    k = plan(); low = ground(k); deck = docks(low); high = np.zeros_like(low)
    over(low, lone(recolour(art(91, (13, 6, 20, 35)), ship))[:, ::-1], 4 * 16, 9 * 16); over(low, recolour(art(91, (11, 20, 14, 23), (1,)), ship)[:, ::-1], 10 * 16, 23 * 16)
    low[448:464, 64:68] = 0
    for x, z in BOATS:
        over(low, thing(BOAT), x * 16, z * 16)
    put = lambda t, x, z: over(high, thing(t), x * 16, z * 16)
    for x, z in sorted(TREES, key=lambda t: t[1]):
        put(TREE, x, z)
    for t, x, z in HOUSES + THINGS:
        put(t, x, z)
    lamp = alone(piece(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS:
        lit(low, x * 16 + 8, z * 16 + 8); lit(high, x * 16 + 8, z * 16 + 8); over(high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    for z, x in np.ndindex(27, W):                                  # the far wall of the hole, where nobody's head comes before it, on the layer with room left
        for y, u in np.ndindex(2, 2):
            q = np.s_[z * 16 + y * 8:z * 16 + y * 8 + 8, x * 16 + u * 8:x * 16 + u * 8 + 8]
            if (k[q] == HOLE).all() and low[q][..., :3].any():
                high[q] = low[q]; low[q] = (0, 0, 0, 255)
    return k, low, high, deck, grow(k, low, high, deck)


PEOPLE = ((54, 14), (35, 25), (34, 34), (16, 30), (29, 26), (43, 26), (36, 26), (52, 17), (30, 47), (52, 16))
LANE = ((45, 25), (45, 30), (47, 35), (51, 38), (54, 40))             # the way round to the crate stays open
def grow(k, low, high, deck):
    """Undergrowth on the island and by the road in, stones on the beach, rocks and weed along the shore. As shoal.py's: what stands is drawn now, what is soft is given back."""
    import flora
    cell = lambda m: m.reshape(H, 16, W, 16).mean((1, 3)); share = lambda *v: cell(np.isin(k, v)); taken = cell(high[..., 3] > 0) > 0; taken |= share(PATH) > .2; taken |= np.asarray(deck[:H, :W]).astype(bool); taken[8:39, 3:12] = True
    for x, z in PEOPLE + LAMPS + ((54, 39),): taken[max(0, z - 1):z + 2, max(0, x - 1):x + 2] = True
    for (x0, z0), (x1, z1) in zip(LANE, LANE[1:]):
        for t in np.linspace(0, 1, 24): x, z = round(x0 + t * (x1 - x0)), round(z0 + t * (z1 - z0)); taken[z - 1:z + 2, x - 1:x + 2] = True
    for x, z in LADDERS: taken[z - 1:z + 4, x - 1:x + 2] = True
    Z, X = np.mgrid[:H, :W]; grass = share(GRASS) > .97; beach = share(SAND) > .8; land = share(SEA) > .5; sea = (share(SEA) > .99) & (distance_transform_edt(land) < 4.) & (Z < H - 1) & (Z > 0); out = []
    def set_out(where, seed, counts):
        for q in flora.dress(where, taken, seed, counts, 'zealandia'):
            if q[0].startswith(('stone', 'rock')) and any(p[0].startswith(('stone', 'rock')) and np.hypot(p[2] - q[2], p[3] - q[3]) < 3 for p in out): continue
            out.append(q); taken[q[3], q[2]:q[2] - (-q[1].shape[1] // 16)] = True
    set_out({'open': grass}, 23, (('shrub', 14), ('shrub_b', 10), ('grass', 44), ('grass_b', 30), ('flowers', 16), ('stone', 4))); set_out({'open': beach}, 41, (('stone', 8), ('stones', 8), ('grass', 8), ('grass_b', 6)))
    set_out({'water': sea}, 8, (('rock', 16), ('rock_b', 16), ('weed', 12))); put = lambda to, q: over(to, q[1], q[2] * 16 + (-(-q[1].shape[1] // 16) * 16 - q[1].shape[1]) // 2 // 8 * 8, q[3] * 16 + 16 - q[1].shape[0])
    stands = lambda q: q[0].startswith(('stone', 'rock'))      # the shrubs look like tufts of grass: they are walked through
    for q in sorted(out, key=lambda q: q[3]):
        if stands(q): put(high, q)
    return [(put, q) for q in out if not stands(q)]


# ---------------------------------------------------------------- where the party can walk
EVENTS = {1: [(x, 49) for x in range(29, 32)], 2: [(20, 10)], 3: [(36, 11)], 4: [(23, 22)], 5: [(30, 22)], 6: [(37, 22)], 7: [(24, 33)], 8: [(49, 9)], 9: [(7, 21)]}
LADDERS = ((20, 10), (36, 11), (23, 22), (30, 22), (37, 22), (24, 33), (49, 9))
ONBOARD = ((5, 14, 10, 31), (6, 13, 9, 14))                         # the ship's deck, less what is lashed to it
CARGO = ((6, 15, 9, 21), (5, 15, 6, 16), (8, 14, 9, 16), (5, 20, 6, 22), (9, 19, 10, 21), (7, 23, 8, 25), (7, 27, 8, 29), (5, 28, 7, 30), (8, 28, 10, 30), (4, 23, 6, 26))


def walkable(k, high, deck):
    ev = np.full((H, W), 255)
    for z, x in np.ndindex(H, W):
        g = k[z * 16:z * 16 + 16, x * 16:x * 16 + 16]; cover = (high[z * 16:z * 16 + 16, x * 16:x * 16 + 16, 3] > 0).mean()
        if cover < .22 and (deck[z, x] or np.isin(g, (SAND, GRASS, PATH)).mean() > .72 and 2 <= z < H - 1 and x < W - 1):
            ev[z, x] = 0
    for x0, z0, x1, z1 in ONBOARD:
        ev[z0:z1, x0:x1] = 0
    for x0, z0, x1, z1 in CARGO:
        ev[z0:z1, x0:x1] = 255
    ev[24, 10:12] = 0                                  # the gangplank
    for x, z in LADDERS:
        ev[z + 1, x] = 0
    for n, squares in EVENTS.items():
        for x, z in squares:
            ev[z, x] = n
    ev[39, 54] = 40                                                 # a crate the hole gave back
    seen = {(30, 47)}; todo = [(30, 47)]                            # what can't be walked to is not ground
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255:
                seen.add(q)
                if ev[q[1], q[0]] == 0:
                    todo.append(q)
    for z, x in np.argwhere(ev != 255):
        if (x, z) not in seen:
            assert ev[z, x] == 0, ('shut out', ev[z, x]); ev[z, x] = 255
    return ev


def sink(low, high, ev):
    """The foot of everything goes to the ground's own layer, or it would be drawn over whoever stands in front of it."""
    for z in range(H - 1):
        for x in range(W):
            if ev[z, x] == 255 and ev[z + 1, x] != 255:
                for y in range(max(0, z * 16 - 8), z * 16 + 16, 8):
                    b, c = high[y:y + 8, x * 16:x * 16 + 16], low[y:y + 8, x * 16:x * 16 + 16]; c[b[..., 3] > 0] = b[b[..., 3] > 0]; b[:] = 0
            if ev[z, x] != 255:                                      # and whatever hangs over ground the party stands on stays above them
                pass


class Mixed:
    n, colours, error = 'mix', [], 0.


def tiles(low, high, rows=11, keep=1430, seed=5):
    """Both pictures as 8 by 8 tiles in so many palettes made for them, the rarest tiles giving way to near ones if there are too many."""
    from scipy.cluster.vq import kmeans2
    cut = lambda a: a.reshape(H * 2, 8, W * 2, 8, 4).swapaxes(1, 2).reshape(-1, 8, 8, 4)
    A = np.concatenate([cut(low), cut(high)]); A[A[..., 3] == 0] = 0
    def least(t):
        return min((q.tobytes(), i) for i, q in enumerate((t, t[:, ::-1], t[::-1], t[::-1, ::-1])))[0]
    names = [least(t) for t in A]; count = Counter(names); empty = np.zeros((8, 8, 4), np.uint8).tobytes(); kinds = [n for n, _ in count.most_common() if n != empty]
    K = np.array([np.frombuffer(n, np.uint8).reshape(8, 8, 4) for n in kinds]).astype(float); solid = K[..., 3] > 0; print('different tiles', len(K))
    feature = np.array([np.concatenate([k[s, :3].mean(0) * 2, k[s, :3].std(0)]) for k, s in zip(K, solid)]); group = kmeans2(feature, rows, minit='++', seed=seed)[1]
    weight = np.sqrt([count[n] for n in kinds]).astype(int) + 1
    for _ in range(10):
        pals = []
        for g in range(rows):
            px = [np.repeat(k[s, :3], min(6, w), 0) for k, s, j, w in zip(K, solid, group, weight) if j == g] or [np.zeros((1, 3))]
            im = Image.fromarray(np.concatenate(px)[None].astype(np.uint8)).quantize(15, Image.Quantize.MEDIANCUT, kmeans=4, dither=0); pals.append(np.array((im.getpalette() + [0] * 45)[:45]).reshape(15, 3) // 8 * 8.)
        D = [np.abs(K[:, :, :, None, :3] - p[None, None, None]).sum(-1) for p in pals]; err = np.stack([(d.min(-1) * solid).sum((1, 2)) / solid.sum((1, 2)) for d in D], 1); new = err.argmin(1)
        if (new == group).all():
            break
        group = new
    best = np.sort(err.min(1)); Mixed.error = float(best.mean() + best[-len(best) // 25:].mean())      # the worst twenty-fifth counts as much as all of them
    print('colour error', round(float(err.min(1).mean()), 1), 'worst', round(float(err.min(1).max()), 1))
    done = {n: (np.where(solid[i], D[group[i]][i].argmin(-1) + 1, 0).astype(np.uint8), int(group[i])) for i, n in enumerate(kinds)}
    Mixed.colours = [[[0, 0, 0]] + [[int(v) for v in q] for q in p] for p in pals]
    grid = [np.full((H * 2, W * 2), None, object) for _ in range(2)]
    for i, (t, n) in enumerate(zip(A, names)):
        if n == empty:
            continue
        p, g = done[n]
        for f in (lambda q: q, lambda q: q[:, ::-1], lambda q: q[::-1], lambda q: q[::-1, ::-1]):
            if f(np.frombuffer(n, np.uint8).reshape(8, 8, 4)).tobytes() == t.tobytes():
                grid[i // (H * W * 4)][i % (H * W * 4) // (W * 2), i % (W * 2)] = (np.ascontiguousarray(f(p)).tobytes(), ('mix', g)); break
    return grid


def fewer(a, most=1005, keep=None):
    """The ground with no more than so many different tiles: the least like its neighbours stay, those nearly alike become one."""
    t = a.reshape(H * 2, 8, W * 2, 8, 4).swapaxes(1, 2).reshape(-1, 8, 8, 4).copy(); t[t[..., 3] == 0] = 0; count = Counter(q.tobytes() for q in t); kinds = [n for n, _ in count.most_common()]
    K = np.array([np.frombuffer(n, np.uint8).reshape(8, 8, 4) for n in kinds]).astype(np.float32); K[..., 3] *= 1.5; frame = np.ones((8, 8, 1), np.float32); frame[[0, 7]] = frame[:, [0, 7]] = 2.5; F = (K * frame).reshape(len(K), -1)
    forms = np.stack([(K[:, ::a_, ::b_] * frame).reshape(len(K), -1) for a_ in (1, -1) for b_ in (1, -1)]); glow = np.array([n in keep for n in kinds]); far = np.stack([np.abs(forms - f).mean(2) for f in F])      # [i, form, j]: tile j turned so, against tile i
    lo, hi, best = 0., 40., None
    for _ in range(12):
        mid = (lo + hi) / 2; kept, to = [], {}
        for i in range(len(kinds)):
            if kept and not glow[i]:
                d = far[i][:, kept]; f, j = np.unravel_index(d.argmin(), d.shape)
                if d[f, j] <= mid:
                    to[kinds[i]] = np.frombuffer(kinds[kept[j]], np.uint8).reshape(8, 8, 4)[::(1, 1, -1, -1)[f], ::(1, -1, 1, -1)[f]]; continue
            kept.append(i); to[kinds[i]] = np.frombuffer(kinds[i], np.uint8).reshape(8, 8, 4)
        if len(kept) > most:
            lo = mid
        else:
            hi, best = mid, (to, len(kept))
    print('ground tiles', len(kinds), 'to', best[1], 'difference allowed', round(hi, 1))
    return np.stack([best[0][q.tobytes()] for q in t]).reshape(H * 2, W * 2, 8, 8, 4).swapaxes(1, 2).reshape(H * 16, W * 16, 4)


def balance(low, high, total, keep=()):
    """Both layers within one count of tiles, each giving up the same amount of likeness: the ground alone need not pay for what stands on it."""
    import contextlib, io, re
    count = lambda a: len({min(q[::u, ::v].tobytes() for u in (1, -1) for v in (1, -1)) for q in a.reshape(H * 2, 8, W * 2, 8, 4).swapaxes(1, 2).reshape(-1, 8, 8, 4)}); best = None; lo, hi = max(300, total - 1000), min(1004, total - 200)
    for _ in range(5):
        g = (lo + hi) // 2; said = io.StringIO()
        with contextlib.redirect_stdout(said):
            a = fewer(low, g, keep=set(keep)); b = fewer(high, total - count(a), keep=set())
        d = [float(v) for v in re.findall(r'allowed ([0-9.]+)', said.getvalue())]
        if best is None or max(d) < best[0]: best = (max(d), a, b, g, d)
        if d[0] > d[1]: lo = g
        else: hi = g
    print('tiles: ground', count(best[1]), 'above', count(best[2]), 'difference allowed', best[4]); return best[1], best[2]


def picture(c, sea):
    im = sea.copy()
    for l in (0, 1):
        for z, x in np.ndindex(H * 2, W * 2):
            t = c.tiles[l][z, x]
            if t:
                p = pixels(t); im[z * 8:z * 8 + 8, x * 8:x * 8 + 8][p > 0] = np.array(Mixed.colours[t[1][1]], np.uint8)[p][p > 0]
    return im


def show(layers, name, z=2):
    sea = recolour(art(91, (4, 0, 8, 4), (2,)), lambda h, l, s: (.725, l * .74, min(.5, s * .46))); im = np.tile(sea, (H // 4 + 1, W // 4 + 1, 1))[:H * 16, :W * 16, :3].copy()
    for a in layers:
        im[a[..., 3] > 0] = a[..., :3][a[..., 3] > 0]
    Image.fromarray(im).resize((W * 16 * z, H * 16 * z), 0).save(name); return im


def overlay(im, ev, name, z=2):
    a = np.array(Image.fromarray(im).resize((W * 16 * z, H * 16 * z), 0)).astype(int); q = 16 * z
    for y, x in np.ndindex(H, W):
        b = a[y * q:y * q + q, x * q:x * q + q]
        if ev[y, x] != 255:
            b[:] = b * .6 + np.array((0, 160, 0) if ev[y, x] == 0 else (200, 200, 0)) * .4; b[0] = b[:, 0] = (0, 220, 0)
    Image.fromarray(a.astype(np.uint8)).save(name)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    k, low, high, deck, soft = compose(); ev = walkable(k, high, deck)
    for put, q in soft: put(low, q)
    bad = [p for p in PEOPLE if ev[p[1], p[0]] == 255]; assert not bad, ('nobody can stand at', bad)
    sink(low, high, ev); t = lambda a: a.reshape(H * 2, 8, W * 2, 8, -1).swapaxes(1, 2).reshape(H * W * 4, 8, 8, -1); q = low.copy(); q[q[..., 3] == 0] = 0
    low = fewer(low, keep={v.tobytes() for v, g in zip(t(q), t(GLOW)) if g.any() and not g.all() or g.any()})
    c = Canvas(W, H); c.event = ev; c.shape[39][54] = (0, 16, 0, 0); c.tiles = tiles(low, high)
    if args.png:
        blank = np.zeros_like(low); im = picture(c, show((blank,), args.png)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(args.png); overlay(im, ev, args.png.replace('.png', '_walk.png'))
    if args.write:
        print(pack(c, 'fab_deepberth', 'Field_FabDeepberth', 'Our own harbour, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/deepberth.py', (Mixed, source(91)), sea=(source(91), 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else [min(248, int(q * 255 / 8 + .5) * 8) for q in (lambda h, l, s: colorsys.hls_to_rgb(.725, l * .74, min(.5, s * .46)))(*colorsys.rgb_to_hls(*(int(u) / 255 for u in v)))],
                   anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
