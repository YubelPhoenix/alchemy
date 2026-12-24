#!/usr/bin/env python3
"""The Sunken Lockworks (Zealandia): four floors going down between three locks. The plan is ours; only the pieces are the Lost Age's (maps 259 to 272: wall,
ledge, floor, arch, ladder, pipes, posts, the great disc), in green bronze and wet dark stone. A lock is a lift: its water stands high or low, the barge with it.

LOCKS holds each chamber; `compose(states)` draws the works with every lock at 1 (high, level with the floor above) or 0 (low, level with the floor below)."""
import argparse
import colorsys
import numpy as np
from PIL import Image, ImageDraw
import deepberth as D
from deepberth import art, recolour, lone
from tla_pieces import Canvas, pack

W, H = 64, 64                                                        # the works are fifty wide; the rest holds the six stages of a lock, for either side (stage())
# floors: the rows and columns of each, and what is cut out of its corners
FLOORS = [((15, 5, 39, 13), (31, 5, 39, 7), (33, 9, 34, 13)), ((5, 15, 44, 27), (5, 15, 9, 18), (5, 24, 9, 27), (21, 20, 33, 24), (34, 15, 36, 21), (39, 24, 44, 27)),
          ((9, 29, 47, 41), (43, 29, 47, 32), (9, 38, 12, 41), (18, 33, 28, 37)), ((7, 43, 43, 60), (7, 43, 11, 46), (36, 56, 43, 60), (7, 56, 10, 60), (11, 48, 13, 52))]
# x, z of the chamber's first square: seven wide, ten deep, five rows on either side of the ledge it passes
LOCKS = [(26, 9), (10, 23), (35, 37)]
D.W, D.H = W, H; D.GLOW = np.zeros((H * 16, W * 16), bool)
SIDE = ('W', 'E', 'W')                                                # which side of each lock its landings and wheels are on
LW, LD = 7, 10
WHEELS = [((21, 9), (21, 15)), ((18, 23), (22, 30)), ((30, 37), (30, 43))]       # one above and one below: a lock can always be called back
DOORS = [(18, 5)]


def bronze(h, l, s):
    if l < .02:
        return None
    if h > .70 or h < .035:                                          # pink and purple: the stone
        return (.60, max(0, l * .70 - .03), .15) if l > .16 else (.62, l * .5, .25)
    if h < .15:
        return (.115, l * .56, min(.34, s * .5))                     # the pale trim: old bronze
    if h < .42:
        return (.45, l * .58, .26)                                   # its moss: verdigris
    return (.555, l * .66 - .02, .15)                                      # floors: slate under a film of water


D.TEXTURE.update(pool=(160, (18, 14), .70, .37, .26))              # the market's still water
def plank(h, l, s):
    """The barge in five of the actors' own colours, so that it is the same wood lying still and under way."""
    if .45 < h < .75 and s > .35: return None
    c = (24, 24, 24) if l < .16 else (112, 56, 0) if l < .47 else (176, 112, 56) if l < .66 else (224, 176, 112)
    return colorsys.rgb_to_hls(*(v / 255 for v in c))


K = {}
def cell(n, x, z, w=1, h=1, f=bronze):
    k = (n, x, z, w, h, f.__name__)
    if k not in K:
        K[k] = recolour(art(n, (x, z, x + w, z + h)), f)
    return K[k]


def over(im, a, x, z):
    h, w = a.shape[:2]; m = a[..., 3] > 0; im[z:z + h, x:x + w][m] = a[m]


def disc():
    a = cell(270, 11, 44, 4, 3).copy(); z, x = np.mgrid[:48, :64]; a[((x - 29.5) / 29.) ** 2 + ((z - 23.5) / 24.) ** 2 > 1] = 0; return a


def floors():
    m = np.zeros((H, W), int)
    for n, (r, *cuts) in enumerate(FLOORS, 1):
        m[r[1]:r[3], r[0]:r[2]] = n
        for c in cuts:
            m[c[1]:c[3], c[0]:c[2]] = 0
    return m


SOLID = set()                                                         # squares that something standing on the floor is drawn on
def compose(states=(1, 0, 1), barges=True, bars=True, shut=True):
    m = floors(); im = np.zeros((H * 16, W * 16, 4), np.uint8); im[..., 3] = 255; face = np.zeros((H, W), bool)
    for a in range(1, len(FLOORS)):                                   # a ledge two rows high wherever one floor stands above the next
        z = FLOORS[a - 1][0][3]
        for x in range(W):
            if m[z - 1, x] and m[z + 2, x]:
                face[z:z + 2, x] = True
    solid = (m > 0) | face; put = lambda c, x, z: over(im, c, x * 16, z * 16)
    for z, x in np.argwhere(m > 0):
        put(cell(272, 8 + x % 4, 12 + z % 4) if m[z, x] % 2 else cell(261, 10 + x % 2, 14 + z % 2), x, z)
    for z, x in np.argwhere(face):
        put(cell(260, 5 + x % 2, 45 if not face[z - 1, x] else 46), x, z)
    s = lambda x, z: 0 <= x < W and 0 <= z < H and solid[z, x]
    wall = {}
    for z, x in np.argwhere(~solid):
        for d in (1, 2, 3):                                           # wall, wall, and the dark above it
            if s(x, z + d) and not any(s(x, z + e) for e in range(1, d)):
                wall[x, z] = 3 - d
    for (x, z), r in wall.items():
        put(cell(272, 8 + x % 2, 5 + r), x, z)
    full = lambda x, z: s(x, z) or wall.get((x, z), 0) > 0
    for z, x in np.argwhere(~solid):
        if (x, z) in wall and wall[x, z] > 0:
            continue
        for ok, sx, sz in ((full(x + 1, z), 3, 12), (full(x - 1, z), 17, 12), (s(x, z - 1), 8, 22)):
            if ok:
                put(cell(272, sx, sz), x, z)
    for x, z in DOORS:
        put(cell(272, 4, 5, 3, 2), x, z - 2)
    for (x, z), high, wheel, side in zip(LOCKS, states, WHEELS, SIDE):
        lock(im, x, z, high, barges, side); [(put(disc(), *w), put(cell(261, 11, 17), w[0] + 1, w[1] + 1)) for w in wheel]
    fittings(im, put, bars, shut)
    return im, m, face


def stage(k, side=None):
    """A lock's water, seven squares by nine: k from 0 (full, barge above) to 5 (empty, barge below). The gate below opens as the water comes level with it."""
    water = np.tile(D.texture('pool', 1, 1), (9, LW, 1)); a = np.dstack([water, np.full(water.shape[:2], 255, np.uint8)]); dark = (24, 16, 40, 255)
    ledge = np.concatenate([cell(260, 5 + i % 2, 45, 1, 2) for i in range(LW)], 1); wall = np.concatenate([ledge, ledge], 0)
    top, foot = min(k, 4), 7 if k < 4 else 8 if k == 4 else 9
    a[:top * 16] = wall[:top * 16]
    if foot < 9: a[foot * 16:] = ledge[:(9 - foot) * 16]
    e = a[top * 16:foot * 16]; e[:2] = e[:, :2] = e[:, -2:] = dark; e[-2:] = (152, 144, 184, 255) if k == 5 else dark
    if side: over(a, BARGE(), (0 if side == 'W' else LW - 3) * 16, k * 16)
    return a


def lock(im, x, z, high, barge, side='W'):
    X, Z = x * 16, z * 16; over(im, stage(0 if high else 5, side), X, Z)
    post = cell(261, 11, 17)
    for i in range(9):                                               # posts down both sides, open where the barge comes in
        for px, k in ((X - 16, 'W'), (X + LW * 16, 'E')):
            if k != side or i not in LANDING[0] + LANDING[1]:
                over(im, post, px, Z + i * 16)


def barge_sprite():
    """The barge by itself, for the ride (spr_317): three squares by four in a frame of 64 by 64, in the actors' own colours."""
    from tla_import import ROOT
    S = ROOT / 'games/tbs/src/graphics/sprite'; pal = Image.open(S / 'spr_267.png').getpalette(); P = np.array(pal[:672]).reshape(-1, 3).astype(float); a = BARGE(); out = np.zeros((64, 64), np.uint8)
    for z, x in np.argwhere(a[..., 3] > 0): out[z, x + 8] = 1 + int(((P[1:224] - a[z, x, :3]) ** 2 @ np.array([.3, .59, .11])).argmin())
    im = Image.new('P', (64, 64)); im.putpalette(pal); im.putdata(out.ravel().tolist()); im.save(S / 'spr_317.png', transparency=0); (S / 'spr_317.tsv').write_text('anim\tframe 0 6, hold\n' * 3)


LANDING = {1: (1, 2), 0: (6, 7)}                                      # the rows of a chamber where one steps on and off
def berth(x, z, high, side): return (x if side == 'W' else x + LW - 3, z + (0 if high else 5))
def BARGE():
    """three squares by four, every one of them deck"""
    return np.concatenate([recolour(art(D.BOAT[0], (3, z, 6, z + 1)), plank) for z in (42, 43, 44, 50)])


def pipe(put, *path):
    """Lays the Lost Age's pipe through the squares of a path."""
    P = {'NS': (11, 6), 'EW': (6, 10), 'ES': (5, 10), 'NW': (9, 10), 'EN': (16, 11), 'SW': (13, 13)}
    pts = [path[0]]
    for x, z in path[1:]:
        while pts[-1] != (x, z):
            a, b = pts[-1]; pts.append((a + (x > a) - (x < a), b if x != a else b + (z > b) - (z < b)))
    way = lambda p, q: 'E' if q[0] > p[0] else 'W' if q[0] < p[0] else 'S' if q[1] > p[1] else 'N'
    for i, p in enumerate(pts):
        d = {way(p, pts[j]) for j in (i - 1, i + 1) if 0 <= j < len(pts)}
        if len(d) == 1:
            d |= {{'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[next(iter(d))]}
        put(cell(259, *P[''.join(sorted(d))], 1, 1, only_pipe), *p)


def only_pipe(h, l, s):
    return bronze(h, l, s) if .08 < h < .34 or s < .12 or (l < .5 and s < .45 and h > .5) else None


STORE_BARS, CAGE_BARS = [(31, 7), (31, 8)], [(37, 33), (38, 33), (39, 33)]    # Dresk's own store, and the gate he shut on nine people
DRESK_BARS = STORE_BARS + CAGE_BARS
DRILL_WHEEL = (21, 56)                                                # the last wheel: it floods the drill and sinks every bar of his
SHAFT = (18, 49, 28, 55)
def fittings(im, put, bars=True, shut=True):
    draw, SOLID_ = put, SOLID.clear()
    def put(c, x, z, flat=False):
        draw(c, x, z)
        for i in range(-(-c.shape[0] // 16)):
            for j in range(-(-c.shape[1] // 16)):
                if not flat and (c[i * 16:i * 16 + 16, j * 16:j * 16 + 16, 3] > 0).mean() > .12: SOLID.add((x + j, z + i))
    post = lambda *q: [put(cell(261, 11, 17), x, z) for x, z in q]
    def grate(x0, z0, x1, z1):                                        # iron grating let into the floor, water under it
        for z in range(z0, z1):
            for x in range(x0, x1): put(cell(259, 17 + x % 4, 6 + z % 2, 1, 1, iron), x, z, True)
    grate(20, 6, 26, 8); grate(22, 24, 30, 26); grate(11, 18, 16, 20); grate(37, 17, 41, 20); grate(20, 38, 26, 40); grate(38, 47, 41, 52); grate(13, 54, 16, 57)
    # every pipe runs from a wall to a lock, a pump or the drill
    pipe(put, (15, 5), (15, 11), (20, 11)); pipe(put, (5, 18), (5, 23)); pipe(put, (43, 15), (43, 21), (40, 21)); pipe(put, (38, 15), (38, 16)); pipe(put, (41, 15), (41, 16))
    pipe(put, (31, 29), (31, 36)); [pipe(put, (x, 43), (x, 48)) for x in (21, 22, 23, 24)]; pipe(put, (7, 46), (7, 51)); pipe(put, (42, 46), (42, 55))
    crate = D.thing(D.CRATE)
    for x, z in CRATES:
        put(crate, x, z)
    draw(cell(270, 52, 8), *PLATE); post(*[(27, z) for z in range(37, 41)], *(BARS if bars else ()))
    put(disc(), 37, 21, True); put(cell(261, 11, 17), 38, 22)                                               # the pump room's wheel
    from weighhouse import Room, alone, piece as bit
    for x, z in ((9, 34), (13, 36)):                                  # two beds for nine men
        put(recolour(alone(bit(Room(131, 0, 0, 40, 32, None), 8, 5, 3, 3)), lambda h, l, s: (.6, l * .62, .12) if s < .2 else (.08, l * .55, .3)), x, z)
    post(*[(x, 33) for x in range(33, 47)], *[(33, z) for z in range(29, 33)])                                   # the workers' side of the bars
    post(*(DRESK_BARS if shut else ())); put(disc(), DRILL_WHEEL[0], DRILL_WHEEL[1], True); put(cell(261, 11, 17), DRILL_WHEEL[0] + 1, DRILL_WHEEL[1] + 1)
    x0, z0, x1, z1 = 18, 49, 28, 55                                   # the drill's shaft, and the head standing in it
    for z in range(z0, z1):
        for x in range(x0, x1): put(cell(270, 54 + x % 2, 8 if z == z0 else 9 + z % 2, 1, 1, pit), x, z)
    put(disc(), 21, 50)
    for x in (19, 21, 23, 25): put(cell(261, 12, 12, 2, 1, steel), x, 53)
    post(*[(x, 48) for x in range(x0, x1) if x not in (21, 22, 23, 24)], *[(17, z) for z in range(z0, z1)], *[(28, z) for z in range(z0, z1)], *[(x, z1) for x in range(x0, x1)])
    lamps(im)


def iron(h, l, s):
    if .45 < h < .62: return (.70, l * .42, .28)                      # the water seen through it
    return (.115, l * .5, .2) if h < .42 else (.60, l * .52, .14)


def steel(h, l, s): return (.6, l * .8, .1) if s < .2 or l > .6 else (.60, l * .4, .16)


PRIZE = (36, 10)                                                      # the Ferryman's Mace, in Dresk's store: seen from the first room, through the bars, and open once the drill is drowned
LAMPS = ((20, 10), (30, 6), (36, 12), (9, 17), (18, 21), (42, 23), (26, 19), (35, 25), (11, 33), (26, 31), (36, 31), (41, 30), (17, 39), (29, 40), (45, 39), (9, 47), (31, 47), (31, 57), (17, 58), (34, 48))
def lamps(im):
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS:
        SOLID.add((x, z)); D.lit(im, x * 16 + 8, z * 16 + 8); over(im, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])


# ---------------------------------------------------------------- where the party can walk
CRATES = ((31, 25), (32, 25), (32, 26), (14, 34), (29, 38), (29, 39), (44, 34), (45, 34), (45, 35), (8, 52), (8, 53), (9, 53), (33, 58), (34, 58), (34, 57))
CRATE, PLATE = (22, 25), (20, 30)                                     # the one that rides, and what it is wanted on
BARS = [(27, z) for z in range(29, 33)]                               # sunk into the floor for good once it stands there


def drowned(im, k):
    """The shaft with the sea in it: k of 3, and at 3 nothing of the drill is seen."""
    x0, z0, x1, z1 = SHAFT; a = im[z0 * 16:z1 * 16, x0 * 16:x1 * 16].copy(); w = np.tile(D.texture('pool', 1, 1), (z1 - z0, x1 - x0, 1)).astype(float); part = (0, .4, .72, 1)[k]
    a[..., :3] = np.clip(a[..., :3] * (1 - part) + w * part, 0, 255); a[:2, :, :3] = a[:, :2, :3] = a[:, -2:, :3] = (24, 16, 40)
    return a


def layers(states, opened=False):
    """The picture without its floor tells what is solid: whatever is drawn on the bare floors stops a foot, and nothing else does."""
    m = floors(); ev = np.where(m > 0, 0, 255)
    for (x, z), high, side, wheel in zip(LOCKS, states, SIDE, WHEELS):
        ev[z:z + 9, x - 1:x + LW + 1] = 255
        bx, bz = berth(x, z, high, side); ev[bz:bz + 4, bx:bx + 3] = 0
        lx = x - 1 if side == 'W' else x + LW
        for i in LANDING[0] + LANDING[1]: ev[z + i, lx] = 0
        ev[bz + 1, bx + 1] = 46    # the chain by the box on the deck
    for q in SOLID:
        if not opened or q not in DRESK_BARS: ev[q[1], q[0]] = 255
    for n, w in enumerate([w for pair in WHEELS for w in pair]): ev[w[1] + 1, w[0] + 1] = 40 + n
    ev[5, 19] = 0; ev[33, 38], ev[33, 35], ev[33, 40] = 47, 48, 49                                      # what Elin is spoken to through
    if opened: ev[33, 37:40] = 0
    ev[DRILL_WHEEL[1] + 1, DRILL_WHEEL[0] + 1] = 50; ev[PRIZE[1], PRIZE[0]] = 100    # the chest
    return ev


def solve():
    """Everything the party can bring about: where it stands, how the locks are, where the crate is and whether the bars are down. Returns the settings and
    those from which the door is out of reach (leaving puts the locks and the crate back)."""
    from collections import deque
    start = (19, 6); near = ((1, 0), (-1, 0), (0, 1), (0, -1)); wheels = [w for pair in WHEELS for w in pair]; memo, grids = {}, {}
    for st in np.ndindex(2, 2, 2):
        for down in (0, 1):
            g = layers(st) == 0
            if down:
                for x, z in BARS: g[z, x] = True
            grids[st, down] = g
    class Region:                                                      # the floor joined to a square, by its label: thousands of these are asked for
        def __init__(r, lab, n): r.lab, r.n = lab, n
        def __contains__(r, q): return 0 <= q[0] < W and 0 <= q[1] < H and r.lab[q[1], q[0]] == r.n
        def __iter__(r): return ((int(x), int(z)) for z, x in np.argwhere(r.lab == r.n))
    from scipy.ndimage import label
    def region(p, st, crate, down):
        if (st, crate, down) not in memo:
            g = grids[st, down].copy(); g[crate[1], crate[0]] = False; memo[st, crate, down] = label(g)[0]
        lab = memo[st, crate, down]; return Region(lab, lab[p[1], p[0]])
    def lift(q, k, st):
        bx, bz = berth(*LOCKS[k], st[k], SIDE[k]); return (q[0], q[1] + (5 if st[k] else -5)) if bx <= q[0] < bx + 3 and bz <= q[1] < bz + 4 else None
    def moves(reg, st, crate, down):
        out, g = [], grids[st, down]
        for n in range(len(wheels) + 3):
            k = n // 2 if n < 6 else n - 6
            if n < 6: x, z = wheels[n][0] + 1, wheels[n][1] + 1
            else: bx, bz = berth(*LOCKS[k], st[k], SIDE[k]); x, z = bx + 1, bz + 1
            stand = [(x + a, z + b) for a, b in near if (x + a, z + b) in reg]
            if not stand or k == 2 and not (st[0] and st[1]): continue
            new = tuple(1 - v if i == k else v for i, v in enumerate(st)); out += [(lift(p, k, st) or p, new, lift(crate, k, st) or crate, down) for p in stand]
        for a, b in near:                                             # Move, or a shove: one square straight on
            to = (crate[0] + a, crate[1] + b)
            if (crate[0] - a, crate[1] - b) in reg and g[to[1], to[0]]: out.append(((crate[0] - a, crate[1] - b), st, to, int(down or to == PLATE)))
        return out
    key = lambda p, st, c, d: (int(region(p, st, c, d).n), st, c, d)
    seen, edges, todo = {}, {}, deque([(start, (1, 1, 1), CRATE, 0)])
    while todo:
        s = todo.popleft(); reg = region(*s); k = (int(reg.n), *s[1:])
        if k in seen: continue
        seen[k] = reg; out = moves(reg, *s[1:]); edges[k] = [key(*o) for o in out]; todo.extend(out)
    back = {}
    for k, es in edges.items():
        for e in es: back.setdefault(e, []).append(k)
    home = {k for k, reg in seen.items() if start in reg}; q = deque(home)
    while q:
        for k in back.get(q.popleft(), ()):
            if k not in home: home.add(k); q.append(k)
    return seen, [k for k in seen if k not in home]


SPARE = (50, 0)


def pit(h, l, s): return (.70, l * .28, .5)


def walls_for_crates():
    """A pushed thing reads its ground from the overhead layer's part of the grid: the same walls again in every part."""
    from tla_import import MAPS
    f = MAPS / 'fab_lockworks/map.txt'; head, *rows = f.read_text().rstrip('\n').split('\n'); g = [[c.split(':') for c in r.split()] for r in rows]
    for z in range(128):
        for x in range(128): g[z][x][1:] = g[z % 64][x % 64][1:]
    f.write_text(head + '\n' + ''.join(' '.join(':'.join(c) for c in r) + '\n' for r in g))


def chest():
    """The game's own chest, where the mace is."""
    from tla_import import ROOT
    f = ROOT / 'games/tbs/src/map/fab_lockworks/map.s'; f.write_text(f.read_text().replace('\ttreasure_spots_end', f'\ttreasure_spot {PRIZE[0]}, {PRIZE[1]}, 100\n\ttreasure_spots_end', 1))


def crate_sprite():
    """The game's own crate at half its size, in the colours of the crates that stand about here (spr_318)."""
    from tla_import import ROOT
    S = ROOT / 'games/tbs/src/graphics/sprite'; pal = Image.open(S / 'spr_267.png').getpalette(); P = np.array(pal[:672]).reshape(-1, 3).astype(float); a = D.thing(D.CRATE); out = np.zeros((32, 32), np.uint8)
    wood = [(24, 24, 24), (56, 0, 0), (112, 56, 0), (176, 112, 56), (224, 176, 112)]; l = a[..., :3] @ np.array([.3, .59, .11]); lit = np.quantile(l[a[..., 3] > 0], (.06, .2, .36, .86))
    for z, x in np.argwhere(a[..., 3] > 0): out[z + 14, x + 8] = 1 + int((((P[1:224] - wood[int(np.searchsorted(lit, l[z, x]))]) ** 2).sum(1)).argmin())
    im = Image.new('P', (32, 32)); im.putpalette(pal); im.putdata(out.ravel().tolist()); im.save(S / 'spr_318.png', transparency=0); (S / 'spr_318.tsv').write_text('anim\tframe 0 6, hold\n' * 3)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); ap.add_argument('--most', action='store_true'); args = ap.parse_args()
    for n, st in enumerate(((1, 1, 1), (0, 0, 0))):
        im, m, face = compose(st); pic = Image.fromarray(im[..., :3]).resize((W * 32, H * 32), 0); pic.save(args.png.replace('.png', f'_{n}.png'))
        ev = layers(st); d = ImageDraw.Draw(pic, 'RGBA')
        for z, x in np.ndindex(H, W):
            if ev[z, x] != 255: d.rectangle((x * 32, z * 32, x * 32 + 31, z * 32 + 31), fill=(0, 255, 0, 70) if ev[z, x] == 0 else (255, 210, 0, 130), outline=(0, 255, 0, 160))
        pic.save(args.png.replace('.png', f'_walk{n}.png'))
    seen, stuck = solve(); trod = set().union(*({q for q in r} for k, r in {(k[0], k[1], k[3]): r for k, r in seen.items()}.items())); left = sorted({(int(x), int(z)) for st in np.ndindex(2, 2, 2) for z, x in np.argwhere(layers(st) == 0)} - trod)
    print('floor nobody can reach, but for the prize and the cage:', [q for q in left if not (q[0] > 31 and q[1] < 13 or q[0] > 33 and 28 < q[1] < 33)]); print(len(seen), 'places and settings;', len(stuck), 'from which the door cannot be reached')
    if args.write:
        im, m, face = compose((1, 1, 1)); ev = layers((1, 1, 1)); ev[4, 19] = 1; ev[3, 18:20] = 255; ev[SPARE[1]:, SPARE[0]:] = 255
        for s, side in enumerate('WE'):                                 # both ends with the barge in them, for either side; then the six stages of the water alone
            for n, k in enumerate((0, 5)):
                x, z = SPARE[0] + LW * s, SPARE[1] + 9 * n; over(im, stage(k, side), x * 16, z * 16); bx = x + (0 if side == 'W' else LW - 3)
                ev[z + k:z + k + 4, bx:bx + 3] = 0; ev[z + k + 1, bx + 1] = 46
        for k in range(6): over(im, stage(k), (SPARE[0] + LW * (k % 2)) * 16, (SPARE[1] + 18 + 9 * (k // 2)) * 16)
        bare = compose((1, 1, 1), bars=False)[0]; X, Z = SPARE[0], SPARE[1] + 45; im[Z * 16:Z * 16 + 64, X * 16:X * 16 + 16] = bare[29 * 16:33 * 16, 27 * 16:28 * 16]; ev[Z:Z + 4, X] = 0
        bare = compose((1, 1, 1), shut=False)[0]                        # beside it the floor under Dresk's bars, then the shaft filling (two stages: half, whole)
        for n, (x, z, w, h) in enumerate(((31, 7, 1, 2), (37, 33, 3, 1))): im[Z * 16:(Z + h) * 16, (X + 2 + 2 * n) * 16:(X + 2 + 2 * n + w) * 16] = bare[z * 16:(z + h) * 16, x * 16:(x + w) * 16]; ev[Z:Z + h, X + 2 + 2 * n:X + 2 + 2 * n + w] = 0
        for n, k in enumerate((2, 3)): a = drowned(im, k); im[(Z + 5 + 6 * n) * 16:(Z + 11 + 6 * n) * 16, X * 16:(X + 10) * 16] = a
        compose((1, 1, 1)); barge_sprite()
        im[(im[..., :3] == 0).all(-1)] = 0; low = D.fewer(im, 1015, keep=set()) if args.most else im
        c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, np.zeros_like(low))
        for z, x in np.argwhere((ev >= 40) & (ev < 100)): c.shape[z][x] = (0, 16, 0, 0)
        print(pack(c, 'fab_lockworks', 'Field_FabLockworks', 'Our own locks, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/lockworks.py', (D.Mixed, D.source(91)), anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True)); walls_for_crates(); crate_sprite(); chest()
