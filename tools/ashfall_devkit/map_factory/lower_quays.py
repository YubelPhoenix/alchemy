#!/usr/bin/env python3
"""The Lower Quays of the Drowned Reach: one street going down a hollow, where those who lost the lots live. Drawn twice from the same ground:
`flood`, the water up to the upper floors and planks from house to house, and `dry`, after the drains open, the street in its own mud.

The houses, boats and boards are the Last Quays' own (last_quays.py, from the Lost Age's map 8). `lower_quays.py flood|dry --png OUT.png [--draft] [--write]`"""
import argparse
import colorsys
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from tla_pieces import Canvas, pack
import last_quays as Q
import flora
D = Q.D
W, H = Q.W, Q.H = D.W, D.H = 40, 48
D.GLOW = np.zeros((H * 16, W * 16), bool)
UPPER, CLIFF, QUAY, WET, SEA, RIVER, FALL = range(7)
TALL, HALL, WIDE, HUT, INN, LONG = Q.TALL, Q.HALL, Q.WIDE, Q.HUT, Q.INN, Q.LONG
# (house, column, row, turned round, rows left above the water): the street goes down, so each stands deeper than the last
HOUSES = ((INN, 9, 3, False, 5), (TALL, 24, 4, True, 4), (HUT, 30, 5, False, 3), (HUT, 5, 11, False, 3), (WIDE, 11, 12, True, 4), (TALL, 25, 11, False, 4), (LONG, 30, 13, True, 3), (TALL, 6, 20, True, 3), (LONG, 14, 21, False, 3),
          (HALL, 25, 20, False, 4), (HUT, 32, 22, True, 2), (HUT, 6, 31, False, 1), (HALL, 11, 28, False, 3), (TALL, 22, 27, True, 3), (INN, 28, 29, False, 3), (LONG, 5, 38, True, 1), (WIDE, 12, 37, False, 2), (TALL, 29, 38, True, 2))
STREET = ((20, -1, 1.2), (20.5, 6, 1.2), (21, 13, 1.3), (21.8, 20, 1.2), (20, 25.5, 1.3), (19.6, 33, 1.3), (22.6, 38, 1.7), (24, 46, 3.))
DECKS = dict(flood=((19, 0, 21, 9), (11, 8, 21, 10), (19, 8, 27, 10), (17, 9, 19, 17), (12, 16, 24, 18), (22, 15, 29, 17), (22, 17, 24, 25), (14, 24, 24, 26), (22, 24, 31, 26), (18, 26, 20, 33), (14, 31, 20, 33), (18, 32, 31, 34), (24, 34, 26, 42), (22, 40, 28, 42)),
             dry=((19, 0, 21, 5),))
LENGTH = dict(flood=(0, 3, 6, 9, 12), dry=(0,))
BOATS = dict(flood=((28, 43), (18, 20), (8, 27)), dry=((26, 42), (15, 34), (7, 27)))
UPSTAIRS = {2: 1, 3: 4, 4: 9}                                      # doors cut at the water's edge: Tamsin's, Mrs. Hale's and an empty house
LAMPS = dict(flood=((20, 6), (12, 8), (26, 9), (18, 14), (13, 17), (28, 16), (23, 21), (15, 25), (30, 25), (19, 29), (15, 32), (29, 33), (25, 38), (23, 41)),
             dry=((22, 6), (18, 11), (24, 15), (19, 20), (22, 26), (17, 31), (21, 36), (26, 41), (13, 10), (10, 19), (31, 19), (30, 27)))
THINGS = dict(flood=((D.CRATE, 17, 8), (Q.BARREL, 21, 8), (D.CRATE2, 16, 16), (Q.BARREL, 24, 15), (Q.BARREL, 17, 24), (D.CRATE, 24, 24), (Q.WOODPILE, 26, 25), (D.CRATE, 18, 31), (Q.BARREL, 21, 32), (D.CRATE2, 27, 40), (Q.BARREL, 22, 41)),
              dry=((D.CRATE, 17, 8), (Q.BARREL, 23, 8), (D.CRATE2, 9, 18), (Q.BARREL, 30, 17), (Q.WOODPILE, 18, 24), (D.CRATE, 24, 25), (Q.WOODPILE, 31, 27), (D.CRATE, 17, 34), (Q.BARREL, 21, 33), (D.CRATE2, 27, 36), (Q.BARREL, 11, 35), (Q.WOODPILE, 28, 9), (Q.WOODPILE, 10, 18), (D.CRATE, 28, 26)))


def plan(state):
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; n = np.random.default_rng(83); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); N = dict(slow=noise(30), quick=noise(9), fine=noise(2.2))
    half = np.interp(Z, (0, 3, 9, 26, 40, 50), (8., 12.2, 14.6, 16.4, 16., 17.5)); out = np.abs(X - 20) - half + .6 * np.sin(Z * .45 + (X > 20) * 2.1) + N['slow'] * .45 + N['quick'] * .14 + N['fine'] * .03
    k = np.full(X.shape, WET); k[out > 1.1 + N['quick'] * .2] = UPPER
    if state == 'flood': k[out < 0] = SEA; return k, N, out
    shore = 44.6 + .5 * np.sin(X * .35) + N['quick'] * .2 + N['slow'] * .25; k[(Z > shore) & (out < .4)] = SEA
    low = np.interp(Z, (0, 10, 30, 46), (3.2, 2.5, 1.75, 1.5)); k[(N['quick'] * .8 + N['slow'] * .5 > low) & (out < -1.5)] = SEA       # what the water left behind, more of it lower down
    return k, N, out


def ground(k, N, out, state):
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; im = np.zeros((H * 16, W * 16, 4), np.uint8); far = np.full(X.shape, 99.)
    def fill(name, m): im[m] = np.dstack([np.tile(D.texture(name, 1, 1), (H, W, 1)), np.full(m.shape, 255, np.uint8)])[m]
    for (x0, z0, r0), (x1, z1, r1) in zip(STREET, STREET[1:]):
        t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.minimum(far, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    street = (k == WET) & (out < -1) & (far + N['slow'] * .2 + N['quick'] * .2 + N['fine'] * .06 < 0)
    fill('reach_grass', k == UPPER); fill('reach_wet', (k == WET) & ~street); fill('reach_path', street)
    lip = lambda m, q, c: im.__setitem__(m & (distance_transform_edt(~q) < 1.6), c)
    lip(k == SEA, k != SEA, (168, 160, 200, 255) if state == 'flood' else (112, 96, 160, 255)); lip(k == WET, k == UPPER, (56, 48, 48, 255))
    tide = (k == WET) & (np.abs(out + .25 + N['fine'] * .05) < .07) if state == 'dry' else np.zeros(k.shape, bool); im[tide] = (104, 96, 88, 255)      # how high it stood
    return im


def drowned(a, rows):
    """Dry above the line, seen through the water under it, and nothing at the very foot."""
    a = a.copy(); r, q = np.mgrid[:a.shape[0], :a.shape[1]]; line = rows * 16 - 2 + 1.2 * np.sin(q / 6.); sunk = r > line; c = a[..., :3].astype(float); a[sunk, :3] = ((c * .34 + np.array((56, 36, 120)) * .66).astype(np.uint8) & 248)[sunk]
    a[(np.abs(r - line) < 1.1) & (a[..., 3] > 0)] = (160, 152, 200, 255); a[r > min(a.shape[0] - 5, line.max() + 40) - 2 * np.sin(q / 4.)] = 0
    return a


def front(i):
    """A house with its upstairs door, if it is one that has one: the sill is where the water stands."""
    t, x, z, flip, rows = HOUSES[i]; a = Q.house(t, flip).copy()
    if i in UPSTAIRS.values():
        d = Q.door(); c = hatch(i) * 16 + 8 - x * 16; q = a[rows * 16 - 2 - d.shape[0]:rows * 16 - 2, c - d.shape[1] // 2:c - d.shape[1] // 2 + d.shape[1]]; q[d[..., 3] > 0] = d[d[..., 3] > 0]
    return a


def hatch(i):
    t, x, z, flip, rows = HOUSES[i]; m = Q.FRONT[t][0]; w = (t[1][2] - t[1][0]) * 16; return x + (w - m if flip else m) // 16


def compose(state):
    k, N, out = plan(state); low = ground(k, N, out, state); high = np.zeros_like(low); D.DOCK, D.DOWN = DECKS[state], LENGTH[state]; order = sorted(range(len(HOUSES)), key=lambda i: HOUSES[i][2])
    if state == 'flood':
        for i in order: D.over(low, drowned(front(i), HOUSES[i][4]), HOUSES[i][1] * 16, HOUSES[i][2] * 16)
    else:                                                            # the moon is in the north west
        for i in order:
            m = np.zeros_like(low); q = front(i); q[:q.shape[0] // 3] = 0
            for u in range(0, 13, 2): D.over(m, q, HOUSES[i][1] * 16 + u, HOUSES[i][2] * 16 + u // 3)
            m = m[..., 3] > 0; low[m, :3] = (low[m, :3] * .68).astype(np.uint8) & 248
    deck = D.docks(low); stand = [(Q.item(t), x, z) for t, x, z in THINGS[state]]
    if state == 'dry': stand += [(Q.boat(), x, z) for x, z in BOATS[state]]      # aground, and walked round
    else: [D.over(low, Q.boat(), x * 16, z * 16) for x, z in BOATS[state]]
    if state == 'dry': stand += [(front(i), HOUSES[i][1], HOUSES[i][2]) for i in order]
    taken = deck.copy()
    for t, x, z, *_ in HOUSES: taken[z:z + t[1][3] - t[1][1] + 1, x:x + t[1][2] - t[1][0]] = True
    for x, z in LAMPS[state]: taken[z - 1:z + 2, x - 1:x + 2] = True
    for t, x, z in THINGS[state]: taken[z, x] = True
    for x, z in BOATS[state]: taken[z:z + 2, x:x + 4] = True
    cell = lambda m: m.reshape(H, 16, W, 16).mean((1, 3)); Z, X = np.mgrid[:H, :W]; sea = cell(k == SEA); mud = (cell(k == WET) > .97) & (np.abs(X - np.interp(Z, [p[1] for p in STREET], [p[0] for p in STREET])) > 2.5)
    near = np.zeros((H, W), bool); near[1:-1, 1:-1] = (deck[2:, 1:-1] | deck[:-2, 1:-1])
    grown = flora.dress({'wood': cell(k == UPPER) > .97}, taken, 11, (('round_tree', 60), ('round_tree_b', 40)))
    for n, a, x, z in grown: taken[z:z + 3, x:x + 3] = True
    rim = (cell(k == UPPER) > .97) & ((X <= 2) | (X >= W - 3) | (Z <= 2) | (Z >= H - 3)) & ~taken       # nobody walks off the picture: the wood closes, each gap with something else, and no row of the same bush
    bits = {n: a for n, a, *_ in flora.dress({'open': np.ones((H, W), bool)}, np.zeros((H, W), bool), 3, (('shrub', 40), ('shrub_b', 40), ('stone', 20), ('stones', 20)))}; pick = np.random.default_rng(9); names = sorted(bits)
    hedge = [(names[int(pick.integers(len(names)))] + ' hedge', x, z) for x, z in np.argwhere(rim)[:, ::-1] if X[z, x] in (1, W - 2) or pick.random() < .35]; hedge = [(n, bits[n[:-6]], x, z) for n, x, z in hedge]
    for n, a, x, z in hedge: taken[z, x] = True
    grown += hedge + flora.dress({'open': cell(k == UPPER) > .97, 'shore': cell(k == WET) * (cell(k == UPPER) == 0) > .5 if state == 'flood' else (cell(k == WET) > .97) & (cell(out > -1.6) > .5), 'water': (sea > .99) & ~near}, taken, 23, (('shrub', 16), ('shrub_b', 10), ('grass', 26), ('flowers', 10), ('reeds', 16), ('reeds_low', 12), ('weed', 22), ('rock', 3)))
    if state == 'dry':
        for n, a, x, z in grown: taken[z, x:x + -(-a.shape[1] // 16)] = True
        grown += flora.dress({'open': mud, 'shore': mud, 'water': mud}, taken, 5, (('stones', 5), ('stone', 5), ('weed', 14), ('grass_b', 5)))
    stands = lambda q: 'tree' in q[0] or 'hedge' in q[0] or q[0].startswith(('stone', 'rock')); put = lambda q, to: D.over(to, q[1], q[2] * 16 + (-(-q[1].shape[1] // 16) * 16 - q[1].shape[1]) // 2 // 8 * 8, q[3] * 16 + (48 if 'tree' in q[0] else 16) - q[1].shape[0])
    for q in grown:
        if not stands(q): put(q, low)
    for kind, q in sorted([('thing', t) for t in stand] + [('grown', q) for q in grown if stands(q)], key=lambda e: e[1][2] * 16 + e[1][0].shape[0] if e[0] == 'thing' else e[1][3] * 16 + (48 if 'tree' in e[1][0] else 16)):
        put(q, high) if kind == 'grown' else D.over(high, q[0], q[1] * 16, q[2] * 16)
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS[state]:
        c = x * 16 + 8, z * 16 + 8; D.lit(low, *c); cold = high[..., 2] > high[..., 0]; keep = high.copy(); D.lit(high, *c); high[cold] = keep[cold]; D.over(high, lamp, c[0] - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return k, low, high, deck


# ---------------------------------------------------------------- where the party can walk
ROAD = (19, 20)                                                     # the boardwalk up to the Last Quays
START = (19, 1)
# the ground doors that open once it is dry: the same three houses, the shop and the storehouse. 9 is kept for the way down into the drains.
GROUND = {2: 1, 3: 4, 4: 9, 5: 5, 6: 14}


def doors(state):
    if state == 'flood': return {n: (hatch(i), HOUSES[i][2] + HOUSES[i][4] - 1) for n, i in UPSTAIRS.items()}
    return {n: (hatch(i), HOUSES[i][2] + Q.FRONT[HOUSES[i][0]][1] // 16) for n, i in GROUND.items()}


def walkable(k, high, deck, state):
    """255 is solid. Nothing is solid without a picture on it, and nothing drawn is walked through."""
    ev = np.full((H, W), 255)
    for z, x in np.ndindex(H, W):
        c = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + 16]; clear = (high[c][..., 3] > 0).mean() < .1
        if clear and (deck[z, x] or state == 'dry' and np.isin(k[c], (UPPER, WET)).mean() > .45): ev[z, x] = 0
    ev[[0, H - 1]] = 255; ev[:, [0, W - 1]] = 255
    for x, z in LAMPS[state]: ev[z, x] = 255
    for n, (x, z) in doors(state).items():
        assert ev[z + 1, x] == 0, ('nowhere to stand before the door', n, x, z); ev[z, x] = n; ev[z, x - 1] = ev[z, x + 1] = 255
    for x in ROAD: ev[0, x] = 1; ev[1, x] = 0
    seen = {START}; todo = [START]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255:
                seen.add(q)
                if ev[q[1], q[0]] == 0: todo.append(q)
    lost = [(int(ev[z, x]), int(x), int(z)) for z, x in np.argwhere((ev != 255) & (ev != 0)) if (x, z) not in seen]; assert not lost, ('shut out', lost)
    shut = [(int(x), int(z)) for z, x in np.argwhere(ev == 0) if (x, z) not in seen]; print(state, 'ground nobody can reach', len(shut), shut[:12])
    for x, z in shut: ev[z, x] = 255
    return ev


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('state', choices=('flood', 'dry')); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args()
    k, low, high, deck = compose(a.state); ev = walkable(k, high, deck, a.state)
    if a.draft:
        im = D.show((low, high), '/tmp/lq_sea.png', 1); Image.fromarray(im).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); sys.exit()
    for x, z in doors(a.state).values():                             # a door is behind whoever stands in it
        q = np.s_[z * 16 - 16:z * 16 + 16, x * 16:x * 16 + 16]; m = high[q][..., 3] > 0; low[q][m] = high[q][m]; high[q] = 0
    before = low.copy(); D.sink(low, high, ev); D.GLOW |= (low != before).any(-1)
    solid = ev != 0; grown = np.pad(solid, ((0, 3), (1, 1)), constant_values=True); moved = 0; pool = {low[z * 16 + j:z * 16 + j + 8, x * 16 + i:x * 16 + i + 8].tobytes() for z, x in np.argwhere(~solid) for j in (0, 8) for i in (0, 8)}
    for z, x in np.ndindex(H, W):                                    # what nobody can stand under or before goes to the layer above, which has room
        c = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + 16]
        if grown[z:z + 3, x:x + 3].all() and not high[c][..., 3].any() and low[c][..., 3].any() and not {low[c][j:j + 8, i:i + 8].tobytes() for j in (0, 8) for i in (0, 8)} <= pool and moved < 420:
            high[c] = low[c]; low[c] = 0; moved += 1
    t = lambda v: v.reshape(H * 2, 8, W * 2, 8, -1).swapaxes(1, 2).reshape(H * W * 4, 8, 8, -1); light = np.zeros((H * 16, W * 16), bool); Z, X = np.mgrid[:H * 16, :W * 16]
    for x, z in LAMPS[a.state]: light |= np.hypot(X - x * 16 - 8, (Z - z * 16 - 8) * 1.1) < 32
    q = low.copy(); q[q[..., 3] == 0] = 0; low, high = D.balance(low, high, 1498, keep={v.tobytes() for v, g in zip(t(q), t(light)) if g.any()})
    c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 13)
    if a.png:
        im = D.picture(c, D.show((np.zeros_like(low),), a.png)); Image.fromarray(im).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write:
        sea = D.source(91); name = {'flood': 'LowerQuays', 'dry': 'LowerQuaysDry'}[a.state]; folder = {'flood': 'fab_lower_quays', 'dry': 'fab_lower_quays_dry'}[a.state]; night = lambda h, l, s: colorsys.hls_to_rgb(.725, l * .74, min(.5, s * .46))
        print(pack(c, folder, 'Field_Fab' + name, 'Our own street below the Last Quays, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/lower_quays.py', (D.Mixed, sea), sea=(sea, 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else [min(248, int(q * 255 / 8 + .5) * 8) for q in night(*colorsys.rgb_to_hls(*(int(u) / 255 for u in v)))], anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
