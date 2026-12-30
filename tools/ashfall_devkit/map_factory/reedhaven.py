#!/usr/bin/env python3
"""Reedhaven of the Drowned Reach: a camp on the long western beach, where the families who would not put their names in the bowl are building a boat.

Our own place, from pieces of the Lost Age: the boat, the tent, the table and the hut of map 126, the spit of map 102. The boat is made of their own houses:
painted boards, a door. `reedhaven.py --png OUT.png [--draft] [--write]`"""
import argparse
import colorsys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, label
import deepberth as D
import flora
import last_quays as L
import high_roost as R
from tla_pieces import Canvas, pack

W, H = L.W, L.H = D.W, D.H = R.W, R.H = 38, 36
D.GLOW = np.zeros((H * 16, W * 16), bool)
art, recolour, over, lone = D.art, D.recolour, D.over, D.lone
D.TEXTURE.update(reed_grass=(160, (21, 9), .22, .24, .15), reed_sand=(91, (33, 35), .115, .40, .15), reed_wet=(91, (33, 35), .10, .27, .13), reed_path=(91, (33, 35), .105, .345, .15))
SAND, WET, GRASS, SEA = range(4)
shore = lambda x: 7.6 + 1.5 * np.sin(x / 5.1 + .6) + .7 * np.sin(x / 2.3) + 2.2 * np.exp(-((x - 25.5) / 3.4) ** 2)        # the row where the sea stops, by column: the boat has a cut to go out by
dune = lambda x: 27.5 + 1.3 * np.sin(x / 4.3) - 5.5 * np.exp(-((x - 1) / 4.) ** 2) - 6. * np.exp(-((x - 37) / 4.) ** 2) + 9 * np.exp(-((x - 18) / 3.) ** 2)      # and where the dune's grass begins
POOLS = ((8.5, 13.2, 1.9), (33.5, 24.5, 1.7), (12.5, 28.6, 1.5))
STREETS = (((18, 37, 1.6), (18, 29, 1.5), (17.4, 23, 1.7), (20.4, 18, 1.5)), ((17.4, 22, 1.2), (9.5, 20.4, 1.2)), ((18, 23.5, 1.1), (29, 23, 1.1)))


def plan():
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; n = np.random.default_rng(77); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); N = dict(slow=noise(30), quick=noise(9), fine=noise(2.2))
    far = np.full(X.shape, 99.); sea = Z - shore(X) + N['slow'] * .3 + N['quick'] * .13 + N['fine'] * .03
    for x, z, r in POOLS: sea = np.minimum(sea, np.hypot((X - x) / 1.35, Z - z) - r + N['quick'] * .12 + N['fine'] * .03)
    k = np.full(X.shape, SAND); k[Z > dune(X) + N['slow'] * .5 + N['quick'] * .3 + N['fine'] * .08] = GRASS; k[sea < 1.05 + N['quick'] * .16] = WET; k[sea < 0] = SEA
    return k, N


def ground(k, N):
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; im = np.zeros((H * 16, W * 16, 4), np.uint8)
    def fill(name, m): im[m] = np.dstack([np.tile(D.texture(name), (H, W, 1)), np.full(m.shape, 255, np.uint8)])[m]
    far = np.minimum.reduce([R.line_far(X, Z, s) for s in STREETS]); path = np.isin(k, (SAND, GRASS)) & (far + N['slow'] * .25 + N['quick'] * .22 + N['fine'] * .06 < 0)
    fill('reed_sand', k == SAND); fill('reed_grass', k == GRASS); fill('reed_wet', k == WET); fill('reed_path', path)
    lip = lambda m, q, c: im.__setitem__(m & (distance_transform_edt(~q) < 1.6), c)
    lip(k == WET, k == SEA, (184, 176, 216, 255)); lip(k == WET, k == SAND, (88, 80, 72, 255)); lip((k == GRASS) & ~path, k == SAND, (48, 60, 44, 255))
    return im


# ---------------------------------------------------------------- what stands on it: (piece, column, row[, turned round])
TENT, TABLE, HUT, BOAT, TUB = (126, (10, 10, 13, 13)), (126, (13, 10, 15, 12)), (126, (11, 42, 16, 47)), (126, (16, 24, 21, 35)), (126, (15, 11, 16, 12))
BOARDS, FIRE, POST, POST2 = (126, (13, 57, 17, 58)), R.FIRE, D.POST, D.POST2
STAND = ((HUT, 11, 15), (TENT, 4, 17), (TENT, 5, 24), (TENT, 31, 14), (TENT, 32, 19, True), (TENT, 27, 26), (TABLE, 28, 20), (TUB, 30, 17), (TUB, 9, 24), (FIRE, 21, 24), (L.WOODPILE, 24, 25), (L.BARREL, 16, 18), (L.BARREL, 16, 19), (D.CRATE, 8, 22), (D.CRATES, 13, 24),
         (D.CRATE, 34, 17), (L.BARREL, 30, 28), (POST, 15, 9), (POST2, 18, 8), (POST, 30, 8), (POST2, 6, 10), (POST2, 34, 9))
LAMPS = ((10, 19), (17, 20), (29, 24), (21, 14), (20, 27))
BOAT_AT = (23, 8)


def item(t):
    if t == R.FIRE: return R.item(t)
    if t in (TENT, TABLE, TUB, HUT, BOAT):
        a = art(*t); c = a[..., :3].astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]; z, x = np.mgrid[:a.shape[0], :a.shape[1]]
        if t == TENT:                                                # canvas is pale; the grass, the rock and the path behind it go. Its flap is let down: nobody is asked in
            a[~((np.minimum(np.minimum(r, g), b) > 88) | (z > 24) & (b > r + 8) & (g < 150))] = 0; a[(g > 200) & (b < 60)] = 0; a = lone(a); m = (a[..., 3] > 0) & (a[..., :3].astype(int).max(-1) < 170) & (z > 30); a[m, :3] = (120, 144, 152)
            return recolour(a, lambda h, l, s: (.10, .06 + l * .58, .12))
        if t == TABLE: a[(g > r + 20) | (b > r + 30) & (z > 8) & (z < 26) & False] = 0; a[(b > 110) & (r < 70)] = 0; return lone(recolour(a, D.timber))
        if t == TUB: a[(g > b + 40)] = 0; return lone(recolour(a, lambda h, l, s: (.62, l * .5, .16)))
        a[(b > r + 40)] = 0; a = lone(a)
        if t == HUT: a = a[:72]; return recolour(a, lambda h, l, s: R.straw(h, l * .96, s))
        hull = a[..., 3] > 0; ids, _ = label(np.pad(~hull, 1, constant_values=True)); inside = (ids != ids[0, 0])[1:-1, 1:-1]; a[inside & ~hull] = (56, 40, 24, 255); a = recolour(a, lambda h, l, s: (.075, l * .62, min(s, .6) * .42))
        q = a.astype(int); zz = z
        for n, (x0, x1, z0, z1) in enumerate(((22, 30, 30, 52), (34, 50, 62, 82), (24, 40, 94, 116))):       # where boards are still wanting the ribs show
            for u in range(z0, z1):
                m = np.s_[u, x0 + (u * 7 + n) % 3:x1 - (u * 5) % 4]; a[m] = (88, 64, 40, 255) if (u - z0) % 7 < 2 else (32, 24, 24, 255)
        for (x0, x1, z0, z1), tone in (((22, 26, 56, 92), (.98, .24, .34)), ((44, 48, 90, 124), (.55, .27, .22)), ((40, 44, 28, 58), (.36, .25, .18))):       # boards from somebody's red door, blue shutter, green gate
            w = np.s_[z0:z1, x0:x1]; v = a[w][..., :3].astype(float).mean(-1) / 255; col = np.array([[colorsys.hls_to_rgb(tone[0], tone[1] * (.6 + q_), tone[2]) for q_ in row] for row in v]); a[w][..., :3] = (col * 255).astype(int) // 8 * 8
        return a
    if t in (POST, POST2): return stake(L.item(t))
    return L.item(t)


def stake(a):
    """wood dark enough to be seen on sand, with an edge round it: the posts here were once so near the sand's own colour that they were not seen, only walked into"""
    a = np.pad(a, ((0, 1), (1, 1), (0, 0))); on = a[..., 3] > 0; a[on, :3] = (a[on, :3] * [.62, .52, .44]).astype(np.uint8) & 248
    e = ~on & (np.pad(on, 1)[2:, 1:-1] | np.pad(on, 1)[:-2, 1:-1] | np.pad(on, 1)[1:-1, 2:] | np.pad(on, 1)[1:-1, :-2]); a[e] = (32, 24, 24, 255); return a[:, 1:-1] if a.shape[1] > 18 else a


def compose():
    k, N = plan(); low = ground(k, N); high = np.zeros_like(low); boat = item(BOAT); bx, bz = BOAT_AT
    roll = recolour(art(126, (13, 57, 17, 58)), D.timber)[2:7]; roll[..., :3] = (roll[..., :3] * .55).astype(np.uint8) & 248       # she lies on rollers
    for z in range(bz + 3, bz + 11, 2): over(low, np.concatenate([roll, roll[:, :32]], 1), bx * 16 - 6, z * 16 + 6)
    stand = [('hut' if t[0] in (HUT, TENT) else 'thing', item(t[0])[:, ::-1] if len(t) > 3 else item(t[0]), t[1], t[2]) for t in STAND] + [('boat', boat, bx, bz)]
    drawn = L.apart(stand + [('lamp', np.full((14, 10, 4), 255, np.uint8), x, z) for x, z in LAMPS])
    for kind, t, x, z in stand:
        if kind == 'thing': continue
        m = np.zeros((H * 16, W * 16, 4), np.uint8); q = t.copy(); q[:t.shape[0] // 3] = 0
        for u in range(0, 9, 2): over(m, q, x * 16 + u, z * 16 + u // 3)
        m = (m[..., 3] > 0) & np.isin(k, (SAND, GRASS, WET)); low[m, :3] = (low[m, :3] * .7).astype(np.uint8) & 248
    for _, t, x, z in sorted(stand, key=lambda q: q[3] * 16 + q[1].shape[0]): over(high, t, x * 16, z * 16)
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS: D.lit(low, x * 16 + 8, z * 16 + 8); D.lit(high, x * 16 + 8, z * 16 + 8); over(high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    note = np.zeros((9, 7, 4), np.uint8); note[:] = (216, 208, 184, 255); note[-1] = note[:, -1] = (136, 128, 120, 255); note[2, 1:5] = note[4, 1:6] = note[6, 1:4] = (88, 80, 96, 255); note[0, 3] = (176, 48, 48, 255)
    over(high, note, 14 * 16 + 4, 18 * 16 + 14)      # nailed up beside the hut's door
    return k, low, high


DOOR = {2: (13, 19)}
START = (18, 34)


def plants(k, high):
    cell = lambda *v: np.isin(k, v).reshape(H, 16, W, 16).mean((1, 3)); taken = (high[..., 3] > 0).reshape(H, 16, W, 16).any((1, 3)); Z, X = np.mgrid[:H, :W]; way = np.minimum.reduce([R.line_far(X + .5, Z + .5, s) for s in STREETS]) < .5
    for x, z in DOOR.values(): taken[z:z + 3, x - 1:x + 2] = True
    taken[:14, 22:29] = True; wet = (cell(WET) > .3) & (cell(SEA) < .45); a = flora.dress({'shore': wet & ~way, 'open': (cell(GRASS) > .95) & ~way}, taken, 19, (('reeds', 64), ('reeds_low', 30), ('grass', 46), ('grass_b', 30), ('shrub', 14), ('shrub_b', 8), ('flowers', 8), ('stone', 4)))
    for _, q, x, z in a: taken[z, x:x + -(-q.shape[1] // 16)] = True
    return a + flora.dress({'open': (cell(SAND) > .97) & ~way}, taken, 5, (('stone', 4), ('stones', 2), ('grass_b', 9)))


def walkable(k, high):
    ev = np.full((H, W), 255); bx, bz = BOAT_AT
    for z, x in np.ndindex(H, W):
        c = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + 16]
        if (high[c][..., 3] > 0).mean() < .1 and np.isin(k[c], (SAND, GRASS, WET)).mean() > .8: ev[z, x] = 0
    ev[[0, H - 1]] = 255; ev[:, [0, W - 1]] = 255
    for x, z in LAMPS: ev[z, x] = 255
    for n, (x, z) in DOOR.items(): ev[z, x] = n; ev[z, x - 1] = ev[z, x + 1] = 255; ev[z + 1, x] = 0
    ev[DOOR[2][1], DOOR[2][0] + 1] = 40                              # the letter
    for x in range(16, 20): ev[H - 1, x] = 1; ev[H - 2, x] = 0
    seen, todo = {START}, [START]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255: seen.add(q); todo += [q] if ev[q[1], q[0]] == 0 else []
    print('shut out', [(int(ev[z, x]), int(x), int(z)) for z, x in np.argwhere((ev != 255) & (ev != 0)) if (x, z) not in seen]); shut = [(int(x), int(z)) for z, x in np.argwhere(ev == 0) if (x, z) not in seen]; print('ground nobody can reach', len(shut), shut[:12])
    for x, z in shut: ev[z, x] = 255
    return ev


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args(); k, low, high = compose()
    put = lambda q, to: over(to, q[1], q[2] * 16 + (-(-q[1].shape[1] // 16) * 16 - q[1].shape[1]) // 2 // 8 * 8, q[3] * 16 + 16 - q[1].shape[0]); small = plants(k, high)
    for q in small:
        if q[0].startswith('stone'): put(q, high)
    ev = walkable(k, high); soft = [q for q in small if not q[0].startswith('stone')]
    if a.draft:
        for q in soft: put(q, low)
        im = D.show((low, high), '/tmp/rh_sea.png', 1); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); raise SystemExit
    for x, z in DOOR.values(): q = np.s_[z * 16 - 16:z * 16 + 16, x * 16:x * 16 + 16]; m = high[q][..., 3] > 0; low[q][m] = high[q][m]; high[q] = 0
    before = low.copy(); D.sink(low, high, ev); D.GLOW |= (low != before).any(-1)
    for q in soft: put(q, low)
    t = lambda a: a.reshape(H * 2, 8, W * 2, 8, -1).swapaxes(1, 2).reshape(H * W * 4, 8, 8, -1); light = np.zeros((H * 16, W * 16), bool); Z, X = np.mgrid[:H * 16, :W * 16]
    for x, z in LAMPS: light |= np.hypot(X - x * 16 - 8, (Z - z * 16 - 8) * 1.1) < 32
    for t_, x, z, *_ in STAND:
        if t_ in (POST, POST2): light[z * 16 - 16:z * 16 + 48, x * 16 - 4:x * 16 + 20] = True
    q = low.copy(); q[q[..., 3] == 0] = 0; low, high = D.balance(low, high, 1498, keep={v.tobytes() for v, g in zip(t(q), t(light)) if g.any()})
    c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 12)
    if a.png: im = D.picture(c, D.show((np.zeros_like(low),), a.png)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write:
        sea = D.source(91); night = lambda h, l, s: colorsys.hls_to_rgb(.725, l * .74, min(.5, s * .46))
        print(pack(c, 'fab_reedhaven', 'Field_FabReedhaven', 'Our own camp on a beach, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/reedhaven.py', (D.Mixed, sea), sea=(sea, 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else [min(248, int(q * 255 / 8 + .5) * 8) for q in night(*colorsys.rgb_to_hls(*(int(u) / 255 for u in v)))], anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
