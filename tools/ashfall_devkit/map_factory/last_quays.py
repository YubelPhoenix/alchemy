#!/usr/bin/env python3
"""The Last Quays of the Drowned Reach: a wooden town in a ring round a cove, the middle of it under water.

Our own place, built from pieces of the Lost Age: the long tarred roofs of map 8, planks of map 126, boats of map 88. The cove, the cliff and the
beach are bent pixel by pixel; nothing here runs in a straight line. The planks go from roof to roof over the drowned streets, and the party walks
them. `last_quays.py --png OUT.png [--write]`"""
import argparse
import colorsys
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, distance_transform_edt, gaussian_filter, label
import deepberth as D
from tla_pieces import Canvas, pack

W, H = D.W, D.H = 52, 50
D.GLOW = np.zeros((H * 16, W * 16), bool)
art, recolour, over, lone = D.art, D.recolour, D.over, D.lone
D.TEXTURE.update(reach_grass=(160, (21, 9), .42, .235, .20), reach_path=(91, (33, 35), .09, .315, .15), reach_wet=(91, (33, 35), .08, .20, .14), reach_rock=(237, (9, 31), .66, .19, .14), reach_river=(144, (24, 3), .72, .36, .34))
UPPER, CLIFF, QUAY, WET, SEA, RIVER, FALL = range(7)


def roof(h, l, s):
    """tarred canvas over ribs of wood: the canvas a weathered slate, the wood brown"""
    if h < .17 or h > .85:
        return (.07, l * .58, min(s, .5) * .46)
    return (.60, l * .50, .17) if h > .45 else (.55, l * .52, .10)


def wood(h, l, s):
    if .17 < h < .8:
        return None
    return (.075, l * .56, min(s, .5) * .42)


def leaves(h, l, s):
    if .17 < h < .32 and s > .55:
        return None
    return (.06, l * .42, .24) if h < .17 or h > .85 else (.45, l * .46, .22)


P8, P88 = 8, 88
TALL, HALL, WIDE, HUT, INN, LONG = (P8, (10, 11, 14, 17)), (P8, (18, 13, 24, 19)), (P8, (26, 8, 32, 14)), (P8, (5, 16, 9, 20)), (P8, (8, 22, 15, 28)), (P8, (22, 23, 27, 27))
SIGN_INN, SIGN_ARMS, STAND, TREE, BOAT = (P8, (12, 26, 13, 27)), (P8, (24, 26, 25, 28)), (P8, (18, 25, 21, 28)), (P8, (3, 1, 7, 6)), (P88, (33, 38, 37, 40))


def cut_out(raw):
    """Away with everything that reaches the picture's edge without crossing the building: grass, path and cast shadow."""
    c = raw[..., :3].reshape(-1, 3) / 255.; u, back = np.unique(c, axis=0, return_inverse=True); hls = np.array([colorsys.rgb_to_hls(*q) for q in u])[back.ravel()].reshape(raw.shape[:2] + (3,)); h, l, s = hls[..., 0], hls[..., 1], hls[..., 2]
    ground = (raw[..., 3] == 0) | (h > .17) & (h < .32) & (s > .3) | (h > .3) & (h < .5) & (s > .33) | (h > .5) & (h < .55) & (s > .5) | (h > .115) & (h < .19) & (l > .42) & ((s < .8) | (h > .135))
    ids, _ = label(np.pad(ground, 1, constant_values=True)); out = raw.copy(); out[(ids == ids[0, 0])[1:-1, 1:-1]] = 0; return lone(out)


def house(t, flip=False):
    a = cut_out(art(*t)); a = recolour(a, roof); return a[:, ::-1] if flip else a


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


# ---------------------------------------------------------------- the shape of the land
CX = 26.
cove = lambda z: 12.4 * np.sqrt(np.clip((z - 21.6) / 12., 0, 1)) + np.clip(z - 36, 0, 20) * .10          # half the cove's width, by row
ledge = lambda x: 11.9 + 20. * (1 - np.sqrt(np.clip(1 - ((x - CX) / 22.) ** 2, 0, 1)))                   # the row where the upper town stops, by column
DROP = 2.6
FALL_AT = 42.


def plan():
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; n = np.random.default_rng(71); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); slow, quick, fine = noise(30), noise(9), noise(2.2)
    cols = np.arange(W * 16) / 16; bend = gaussian_filter(n.standard_normal(W * 16), 22); bend = bend / bend.std() * .42 + (lambda q: q / q.std() * .13)(gaussian_filter(n.standard_normal(W * 16), 5))
    side = 21.7 + .5 * np.sin(Z * .42 + (X > CX) * 2) + .35 * np.sin(Z * 1.1 + 1) + slow * .15; edge = np.where(np.abs(cols - CX) < 21.9, ledge(cols) + bend, 99.); lipped = np.abs(cols - FALL_AT) < 1.5; edge[lipped] = np.round(edge[lipped].min() * 16 + 6) / 16; k = np.where((Z < edge[None]) | (np.abs(X - CX) > side), UPPER, QUAY); k[(Z >= edge[None]) & (Z < edge[None] + DROP) & (k == QUAY)] = CLIFF
    out = np.abs(X - CX) - cove(Z) + slow * .22 + quick * .12; k[(out < 0) & (Z > 21.6) & (k == QUAY)] = SEA; k[(out >= 0) & (out < 1.0 + quick * .22 + fine * .06) & (Z > 20.7) & (k == QUAY)] = WET
    course = FALL_AT + (.5 * np.sin(Z * .5) + slow * .1) * np.clip((15. - Z) / 6, 0, 1); low = np.interp(Z, (0, 18, 20, 23, 27.5), (FALL_AT, FALL_AT, 41.4, 38.8, 33.8)) + slow * .12 * np.clip((Z - 21) / 3, 0, 1)
    k[(np.abs(X - course) < 1.25) & (k == UPPER)] = RIVER; k[(np.abs(X - FALL_AT) < 1.25) & (k == CLIFF)] = FALL; k[(np.abs(X - low) < 1.2 + fine * .04) & np.isin(k, (QUAY, WET)) & (X > 30)] = RIVER
    return k, edge, dict(slow=slow, quick=quick, fine=fine)


STREETS = (((22, -1, 1.2), (21.6, 5, 1.1), (22.4, 10, 1.3), (26, 11.6, 1.9)), ((5, 15.5, .8), (10, 12.4, .9), (17, 10.9, 1.), (26, 10.8, 1.3), (33, 10.6, 1.), (38, 11.4, .9), (43, 12.6, .9), (47, 13, .9)))


def ground(k, edge, N):
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; im = np.zeros((H * 16, W * 16, 4), np.uint8)
    def fill(name, m, w=1, h=1): im[m] = np.dstack([np.tile(D.texture(name, w, h), (H // h + 1, W // w + 1, 1))[:H * 16, :W * 16], np.full(m.shape, 255, np.uint8)])[m]
    far = np.full(X.shape, 99.)
    for line in STREETS:
        for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.minimum(far, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    path = (k == UPPER) & (far + N['slow'] * .2 + N['quick'] * .18 + N['fine'] * .05 < 0); tuft = (k == QUAY) & (Z - edge[None] - DROP < 1.1 + N['slow'] * .5 + N['quick'] * .4)
    fill('reach_grass', (k == UPPER) & ~path | tuft); fill('reach_path', path | (k == QUAY) & ~tuft); fill('reach_wet', k == WET); fill('reach_river', k == RIVER)
    lip = lambda m, q, c: im.__setitem__(m & (distance_transform_edt(~q) < 1.6), c)
    lip(k == SEA, np.isin(k, (WET, QUAY)), (168, 160, 200, 255)); lip(k == RIVER, np.isin(k, (UPPER, QUAY, WET)), (152, 144, 192, 255)); lip(k == WET, k == QUAY, (56, 48, 48, 255)); grass = (k == UPPER) & ~path | tuft; lip(grass & (np.roll(grass, -1, 0) == 0), ~grass, (40, 56, 48, 255))
    # the cliff: rock under a pale lip, darker towards its foot, and its shadow on the quay
    rock = np.tile(D.texture('reach_rock', 3, 4), (H // 4 + 1, W // 3 + 1, 1))[:H * 16, :W * 16].astype(float); down = Z - edge[None]; shade = np.array((1.25, 1., .78))[np.digitize(down + N['fine'] * .07, (.95, 1.85))];              # three shades and no more, or its tiles take colours from different palettes
    im[k == CLIFF] = np.dstack([np.minimum(248, rock * shade[..., None]).astype(np.uint8) & 248, np.full(k.shape, 255, np.uint8)])[k == CLIFF]
    m = (k == CLIFF) & (down < .16); im[m] = (104, 104, 120, 255); m = np.isin(k, (QUAY, WET)) & (down > DROP) & (down < DROP + .42); im[m, :3] = (im[m, :3] * .7).astype(np.uint8) & 248
    water = np.tile(D.texture('fall', 3, 2), (H // 2 + 1, W // 3 + 1, 1))[:H * 16, :W * 16]; m = k == FALL; streak = gaussian_filter(np.random.default_rng(3).standard_normal(k.shape), (9, .8)); streak /= streak.std(); im[m] = np.array(((104, 80, 176, 255), (136, 112, 200, 255), (184, 168, 224, 255)), np.uint8)[np.digitize(streak, (-.3, .9))][m]; im[(k == RIVER) & (np.abs(down) < .3) & (Z < 24)] = (184, 176, 216, 255); m = np.isin(k, (RIVER, QUAY)) & (np.hypot(X - FALL_AT, (Z - edge[None] - DROP) * 2) < 1.7) & (N['fine'] > -.4); im[m & (k == RIVER)] = (184, 176, 216, 255)
    return im


# ---------------------------------------------------------------- what stands on it: (piece, column, row[, turned round])
UP = ((INN, 13, 4), (WIDE, 24, 3), (LONG, 31, 5), (TALL, 36, 4, True), (TALL, 8, 5), (HUT, 45, 7), (HUT, 3, 9))
DOWN_ = ((TALL, 9, 25), (LONG, 6, 32, True), (HUT, 7, 37), (TALL, 6, 42, True), (WIDE, 41, 26, True), (TALL, 42, 33), (LONG, 41, 40), (HUT, 14, 18), (HUT, 32, 17, True))
DROWNED = ((WIDE, 18, 25), (TALL, 29, 25, True), (HALL, 20, 34), (LONG, 31, 35), (TALL, 14, 41), (HUT, 19, 43, True), (HALL, 31, 42, True))
STAIRS = (24, 28)
DECKS = ((25, 20, 27, 32), (17, 31, 35, 33), (17, 31, 19, 39), (11, 37, 19, 39), (27, 31, 29, 42), (27, 40, 41, 42), (23, 40, 29, 42), (24, 42, 26, 46), (40, 12, 45, 14), (36, 22, 42, 24))
LENGTH = (0, 2, 4, 7)
BOATS = ((26, 44), (15, 47), (35, 48))
TREES = ((0, 0), (5, 0), (11, -1), (17, -1), (29, -1), (34, 0), (45, 0), (49, 3), (0, 5), (49, 10), (0, 15), (49, 19), (1, 24), (49, 30), (0, 34), (49, 41), (0, 44))
BARREL, WOODPILE, RAIL = (50, (16, 30, 17, 31)), (50, (15, 28, 16, 29)), (P8, (17, 31, 18, 35))
THINGS = ((STAND, 20, 16), (STAND, 29, 16), (D.CRATES, 18, 17), (D.CRATE, 23, 18), (D.CRATE2, 28, 18), (BARREL, 13, 21), (BARREL, 12, 21), (BARREL, 36, 20), (D.CRATES, 13, 27), (BARREL, 11, 34), (BARREL, 11, 35), (D.CRATE, 11, 40), (D.CRATES, 40, 32), (BARREL, 41, 38), (BARREL, 41, 37),
          (D.CRATE, 40, 43), (BARREL, 40, 44), (WOODPILE, 12, 9), (WOODPILE, 46, 11), (BARREL, 20, 8), (BARREL, 30, 8), (D.CRATE, 18, 32), (BARREL, 34, 31), (D.CRATE, 23, 41))
POSTS = ((D.POST, 24, 27), (D.POST2, 27, 28), (D.POST, 16, 35), (D.POST2, 35, 30), (D.POST, 29, 37), (D.POST2, 22, 40))
LAMPS = ((22, 11), (30, 10), (16, 11), (37, 12), (22, 19), (31, 19), (16, 23), (13, 32), (39, 31), (12, 36), (41, 44), (25, 25), (22, 32), (32, 32), (28, 37), (36, 41), (10, 47), (43, 25))


def item(t):
    if t == STAND: return lone(recolour(cut_out(art(*t)), roof))
    if t in (BARREL, WOODPILE): return lone(recolour(art(*t), lambda h, l, s: None if .17 < h < .45 and s > .4 else (.62, l * .5, .2) if h > .5 and h < .7 else (.07, l * .52, .24)))
    return recolour(D.thing(t), lambda h, l, s: (.07, min(.6, l * 1.15), min(s, .24)))


def compose():
    k, edge, N = plan(); low = ground(k, edge, N); high = np.zeros_like(low); im = np.zeros_like(low)
    # drowned houses: their roofs are dry, the rest is seen through the water
    under = np.zeros_like(low)
    for t in DROWNED:
        a = house(t[0], len(t) > 3).copy(); r, q = np.mgrid[:a.shape[0], :a.shape[1]]; top = np.nonzero(a[..., 3].any(1))[0][0]; line = top + (a.shape[0] - top) * .52 + 1.5 * np.sin(q / 6.); sunk = r > line; c = a[..., :3].astype(float); a[sunk, :3] = ((c * .34 + np.array((56, 34, 104)) * .66)[sunk]).astype(np.uint8) & 248
        a[(np.abs(r - line) < 1.1) & (a[..., 3] > 0)] = (160, 152, 200, 255); a[(r > a.shape[0] - 5 - 2 * np.sin(q / 4.))] = 0; over(low, a, t[1] * 16, t[2] * 16)
    D.DOCK, D.DOWN = DECKS, LENGTH; deck = D.docks(low)
    x0, x1 = STAIRS; z0 = int(edge[x0 * 16:x1 * 16].min()); z1 = int(np.ceil(edge[x0 * 16:x1 * 16].max() + DROP)) + 1; step = recolour(art(126, (13, 57, 17, 58), (0, 1)), D.timber)
    for z in range(z0, z1):                                          # wooden steps: a board, and the dark under it
        for u in (0, 8):
            b = step[2:9, :(x1 - x0) * 16].copy(); over(low, b, x0 * 16, z * 16 + u); low[z * 16 + u + 7, x0 * 16:x1 * 16] = (24, 20, 24, 255)
    steps = np.zeros((H, W), bool); steps[z0:z1, x0:x1] = True
    for t, x, z in POSTS: over(low, item(t), x * 16, z * 16)
    for x, z in BOATS: over(low, boat(), x * 16, z * 16)
    tree = D.thing(D.TREE); c = tree.astype(int); tree[42:][c[42:, :, 1] > c[42:, :, 0] + 6] = 0
    stand = [('tree', tree, x, z) for x, z in TREES] + [('house', house(t[0], len(t) > 3), t[1], t[2]) for t in UP + DOWN_] + [('thing', item(t), x, z) for t, x, z in THINGS]
    drawn = apart(stand + [('lamp', np.full((14, 10, 4), 255, np.uint8), x, z) for x, z in LAMPS]); apart([('drowned', house(t[0], len(t) > 3), t[1], t[2]) for t in DROWNED] + [('boat', boat(), x, z) for x, z in BOATS])
    bad = [(int(x), int(z)) for z, x in np.ndindex(H, W) if (drawn[z * 16:z * 16 + 16, x * 16:x * 16 + 16] > 0).sum() > 60 and (np.isin(k[z * 16:z * 16 + 16, x * 16:x * 16 + 16], (SEA, RIVER, FALL)).mean() > .3 and not deck[z, x] or steps[z, x])]
    assert not bad, ('stands in water or on the stairs', bad)
    for _, t, x, z in sorted(stand, key=lambda q: q[3] * 16 + q[1].shape[0]): over(high, t, x * 16, z * 16)
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS: D.lit(low, x * 16 + 8, z * 16 + 8); cold = high[..., 2] > high[..., 0]; keep = high.copy(); D.lit(high, x * 16 + 8, z * 16 + 8); high[cold] = keep[cold]; over(high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return k, low, high, deck, steps


# ---------------------------------------------------------------- where the party can walk
DOORS = {2: (27, 8), 3: (15, 9), 4: (33, 8), 5: (10, 10), 6: (11, 30), 7: (43, 31)}      # the hall, the inn, the shop and three homes; the other doors are shut
ROAD, LANDING, START = range(20, 23), (25, 45), (21, 1)


def walkable(k, high, deck, steps):
    """255 is solid. Nothing is solid without a picture on it, nothing drawn is walked through, no door opens from the side."""
    ev = np.full((H, W), 255)
    for z, x in np.ndindex(H, W):
        g = k[z * 16:z * 16 + 16, x * 16:x * 16 + 16]; clear = (high[z * 16:z * 16 + 16, x * 16:x * 16 + 16, 3] > 0).mean() < .1; dry = np.isin(g, (UPPER, QUAY, WET)).mean()
        if clear and (deck[z, x] or steps[z, x] or dry > .8): ev[z, x] = 0
    ev[[0, H - 1]] = 255; ev[:, [0, W - 1]] = 255
    for x, z in LAMPS: ev[z, x] = 255
    for n, (x, z) in DOORS.items():
        ev[z, x] = n; ev[z, x - 1] = ev[z, x + 1] = 255; ev[z + 1, x] = 0
    for x in ROAD: ev[0, x] = 1; ev[1, x] = 0
    ev[LANDING[1], LANDING[0] - 1:LANDING[0] + 1] = 8
    seen = {START}; todo = [START]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255:
                seen.add(q)
                if ev[q[1], q[0]] == 0: todo.append(q)
    lost = [(int(ev[z, x]), int(x), int(z)) for z, x in np.argwhere((ev != 255) & (ev != 0)) if (x, z) not in seen]; assert not lost, ('shut out', lost)
    shut = [(int(x), int(z)) for z, x in np.argwhere(ev == 0) if (x, z) not in seen]; print('ground nobody can reach', len(shut), shut[:12])
    for x, z in shut: ev[z, x] = 255
    return ev


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); p.add_argument('--lift', type=int, default=420); a = p.parse_args(); k, low, high, deck, steps = compose(); ev = walkable(k, high, deck, steps); print('squares to walk', int((ev == 0).sum()))
    if a.draft: im = D.show((low, high), '/tmp/lq_sea.png', 1); Image.fromarray(im).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); raise SystemExit
    for x, z in DOORS.values():                                      # a door is behind whoever stands in it
        q = np.s_[z * 16 - 16:z * 16 + 16, x * 16:x * 16 + 16]; m = high[q][..., 3] > 0; low[q][m] = high[q][m]; high[q] = 0
    before = low.copy(); D.sink(low, high, ev); D.GLOW |= (low != before).any(-1)
    # the ground has room for a thousand tiles and the layer above has room to spare: what nobody can stand under or before goes up there
    solid = ev != 0; grown = np.pad(solid, ((0, 3), (1, 1)), constant_values=True); moved = 0; pool = {low[z * 16 + j:z * 16 + j + 8, x * 16 + i:x * 16 + i + 8].tobytes() for z, x in np.argwhere(~solid) for j in (0, 8) for i in (0, 8)}
    for z, x in np.ndindex(H, W):
        c = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + 16]
        if grown[z:z + 3, x:x + 3].all() and not high[c][..., 3].any() and low[c][..., 3].any() and not {low[c][j:j + 8, i:i + 8].tobytes() for j in (0, 8) for i in (0, 8)} <= pool and moved < a.lift:
            high[c] = low[c]; low[c] = 0; moved += 1
    print('squares lifted', moved)
    t = lambda a: a.reshape(H * 2, 8, W * 2, 8, -1).swapaxes(1, 2).reshape(H * W * 4, 8, 8, -1); q = low.copy(); q[q[..., 3] == 0] = 0
    low = D.fewer(low, 1004, keep={v.tobytes() for v, g in zip(t(q), t(D.GLOW)) if g.any()})
    c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 13)
    if a.png:
        im = D.picture(c, D.show((np.zeros_like(low),), a.png)); Image.fromarray(im).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write:
        sea = D.source(91); night = lambda h, l, s: colorsys.hls_to_rgb(.725, l * .74, min(.5, s * .46))
        print(pack(c, 'fab_last_quays', 'Field_FabLastQuays', 'Our own harbour town round a drowned cove, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/last_quays.py', (D.Mixed, sea), sea=(sea, 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else [min(248, int(q * 255 / 8 + .5) * 8) for q in night(*colorsys.rgb_to_hls(*(int(u) / 255 for u in v)))],
                   anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
