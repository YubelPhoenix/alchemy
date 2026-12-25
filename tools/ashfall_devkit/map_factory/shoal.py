#!/usr/bin/env python3
"""The Shoal-Market of Zealandia: the people Deep Berth put out, living on the tidal flats round a wreck and selling what the hole gives back.

Our own place, built from pieces of the Lost Age with deepberth.py's tools: the wreck is the ship of map 123, its figurehead gone and its keel in the
sand; the huts and the driftwood fences are map 130's; stall, posts and boats map 126's; crates map 91's. Sand, wet sand and pools are painted pixel by
pixel with the game's own ground. `shoal.py --png OUT.png [--write]`"""
import argparse
from collections import Counter
import colorsys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import flora
from tla_pieces import Canvas, pack

W, H = D.W, D.H = 54, 44
D.GLOW = np.zeros((H * 16, W * 16), bool)
art, recolour, lone, over = D.art, D.recolour, D.lone, D.over
D.TEXTURE.update(sand=(91, (33, 35), .115, .44, .16), trod=(91, (33, 35), .105, .375, .17), wet=(91, (33, 35), .10, .30, .13), pool=(160, (18, 14), .70, .37, .26), grass=(160, (21, 9), .38, .285, .17))
SEA, SAND, GRASS, PATH, POOL, WET, TROD = range(7)
# the ways feet have worn across the flats: from the road to every door, stall and plank
WAYS = (((27.4, 9, 1.1), (24, 10.4, .8), (18, 10.9, .7), (11, 12.4, .7), (7.6, 12, .8)), ((27.4, 9, 1.1), (33, 11.2, .8), (40, 11.4, .7), (44.4, 10.2, .8)), ((11.6, 12.6, .7), (11.4, 19, .6), (11.8, 25, .6), (13.6, 30, .7), (14.6, 32.7, .8)),
        ((40, 11.6, .7), (41.6, 17, .7), (42, 23, .8), (40.4, 29, .7), (38.6, 31.8, .8)), ((42, 23, .8), (44.6, 23, .7)), ((14.6, 32.8, .8), (20, 32, .9), (26, 32.8, .9), (32, 32.7, 1.), (38.4, 31.9, .8)))


def hut(h, l, s):
    if .17 < h < .45 and s > .5:                                    # the grass about it
        return None
    if .45 < h < .72:                                               # blue patches and the door: old sailcloth
        return (.60, l * .55, .16)
    return (.43, .07 + l * .36, .24) if l > .3 else (.72, l * .5, .16)      # thatched with weed from the flats: straw was lost against the sand (the author, 25 December 2026)


def drift(h, l, s):
    if .17 < h < .45 or l > .93:
        return None
    return (.09, l * .85, .12)


def wreck(h, l, s):
    if .45 < h < .7 and s > .5:                                     # blue trim, long faded; spray goes
        return (.62, l * .5, .15)
    if .17 < h < .45:                                               # woven mats: weed
        return (.36, l * .5, .2)
    return (.085, l * .58, min(s, .5) * .4) if l < .8 else (.12, l * .62, .12)


def soft(m):
    from types import SimpleNamespace
    import town_forge as T
    return T.Town.soften(SimpleNamespace(w=W, h=H), m)      # its edge read every eight pixels: it bends, and its tiles repeat


def plan():
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; n = np.random.default_rng(47); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q))
    slow, quick, fine = noise(34), noise(10), noise(2.2)
    shore = np.minimum(np.interp(X, (0, 8, 20, 34, 46, 54), (31, 35.5, 39.5, 40, 37, 31)) - Z, np.interp(Z, (0, 8, 20, 32, 44), (3, 4.4, 3.2, 5, 11)) * -1 + X); land = np.minimum(shore, 9) + slow * .4 + quick * .16
    k = np.where(land > 0, np.where(land < 1.5 + quick * .3, WET, SAND), SEA)
    k[(np.interp(X, (0, 14, 25, 30, 42, 54), (6.4, 5, 3.4, 3.2, 4.6, 7)) - Z + slow * .3 + quick * .2 > 0) & (land > .8)] = GRASS
    def line(p):
        far = np.full(X.shape, 99.)
        for (x0, z0, r0), (x1, z1, r1) in zip(p, p[1:]):
            t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.minimum(far, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
        return far + slow * .22 + quick * .2
    # what the last tide left: two winding channels and a few pools, each with its rim of wet sand
    for p in (((2, 14, 1.), (7, 15.5, .9), (9.5, 19, .8), (8.5, 24, 1.), (4, 27, 1.3)), ((53, 17, 1.2), (48, 18.5, .9), (45.5, 23, .8), (47, 28.5, 1.), (52, 31, 1.4)), ((19.5, 33.6, .9), (22.5, 34.2, .7)), ((37, 34.6, .8), (39.2, 33.8, .9)), ((14, 9.6, .5), (16, 9.2, .7)), ((41, 10.2, .7), (42.5, 10.8, .5))):
        d = line(p); k[(d < .75) & np.isin(k, (SAND, GRASS))] = WET; k[(d < 0) & (k != SEA)] = POOL
    d = np.minimum.reduce([line(w) for w in WAYS]); k[soft(d < 0) & (k == SAND)] = TROD
    d = line(((27, -1, 1.4), (27.4, 4, 1.3), (26.6, 8, 1.1), (27.6, 11, .9))); k[(d < 0) & np.isin(k, (GRASS,))] = PATH
    return k


def ground(k):
    im = np.zeros((H * 16, W * 16, 4), np.uint8)
    def fill(name, m, w=1, h=1):
        im[m] = np.dstack([np.tile(D.texture(name, w, h), (H // h + 1, W // w + 1, 1))[:H * 16, :W * 16], np.full(m.shape, 255, np.uint8)])[m]
    for name, v in (('sand', SAND), ('trod', TROD), ('wet', WET), ('grass', GRASS), ('path', PATH), ('pool', POOL)):
        fill(name, k == v)
    im[k == POOL] = 0                                                # the sea's own moving water shows through (25 December 2026: it stood still)
    wet = np.isin(k, (SEA, POOL)); d = distance_transform_edt(k == SEA); im[(k == SEA) & (d < 2.2)] = (176, 168, 208, 255)
    im[(k == POOL) & (distance_transform_edt(k == POOL) < 1.5)] = (152, 144, 184, 255); im[(k == WET) & (distance_transform_edt(~wet) < 1.5)] = (56, 48, 48, 255)
    e = distance_transform_edt(k == GRASS); im[(k == GRASS) & (e < 1.5) & np.isin(np.roll(k, -1, 0), (SAND, PATH, WET))] = (40, 56, 48, 255)
    return im


SHIP_AT = (13, 11)                                                  # where map 123's square (10, 13) goes
HUTS = {'a': (130, (24, 17, 30, 22), hut, (1,)), 'b': (130, (33, 16, 38, 21), hut, (1,)), 'twin': (130, (31, 4, 38, 10), hut, (1,))}
PLACED = (('twin', 3, 5), ('a', 40, 4), ('b', 37, 26), ('a', 10, 27))
FENCE = (130, (34, 15, 38, 17), drift, (1,))
TREES = ((8, 0), (14, 1), (20, -1), (33, -1), (40, 0), (46, 1), (50, 3), (17, -2), (11, -2), (36, 0), (24, -3), (48, -2))
PLANK = (44, 22, 48, 24)
STALL, POST, POST2, CRATE, BOAT = D.STALL, D.POST, D.POST2, D.CRATE, D.BOAT
BARREL, WOODPILE, CRATES = (50, (16, 30, 17, 31)), (50, (15, 28, 16, 29)), D.CRATES
THINGS = ((STALL, 18, 6), (STALL, 35, 7), (BARREL, 17, 9), (BARREL, 23, 9), (WOODPILE, 17, 8), (CRATES, 35, 11), (BARREL, 28, 26), (BARREL, 19, 29), (WOODPILE, 19, 28), (CRATES, 26, 26), (BARREL, 34, 31), (BARREL, 34, 30), (BARREL, 9, 12), (BARREL, 46, 9), (WOODPILE, 46, 8), (BARREL, 12, 31), (BARREL, 50, 24),
          (STALL, 20, 27), (STALL, 28, 28), (CRATE, 25, 30), (CRATE, 25, 31), (CRATE, 26, 31), (CRATE, 33, 31), (CRATE, 19, 30), (POST, 23, 5), (POST2, 30, 5), (POST, 34, 9), (POST2, 12, 13), (CRATE, 33, 6), (CRATE, 33, 7), (CRATE, 34, 7), (CRATE, 45, 9), (CRATE, 9, 11), (POST, 43, 31), (POST2, 16, 33), (CRATE, 42, 32), (CRATE, 51, 24), (CRATE, 50, 25), (CRATE, 51, 25))
FENCES = ((15, 4), (19, 4), (34, 3), (36, 37), (14, 36), (47, 10))
GATE = (88, (14, 11, 18, 14), drift, (1,))                          # a length of a town's fence, given back by the hole
LAMPS = ((24, 8), (31, 9), (25, 29), (33, 28), (10, 10), (43, 30), (17, 17), (38, 18))
STONES = ((123, (22, 8, 26, 12), D.stone, (1, 0)),)


def ship():
    a = art(123, (8, 13, 46, 30), (1, 2)); z, x = np.mgrid[:a.shape[0], :a.shape[1]]
    a[(x > 27.6 * 16 + (z - 110) * .10 + 5 * np.sin(z * .55))] = 0   # the figurehead was broken off long ago
    return lone(recolour(a, wreck))


def goods(t):
    if t in (BARREL, WOODPILE): return lone(recolour(art(*t), lambda h, l, s: None if .17 < h < .45 and s > .4 else (.62, l * .5, .2) if .5 < h < .7 else (.075, l * .55, .22)))
    a = D.thing(t)
    if t is STALL: a[:42] = recolour(a[:42], lambda h, l, s: (.975, .05 + l * .72, .30) if l > .14 else (h, l, s))      # its roof is an old red sail
    return a


def piece(t):
    return lone(recolour(art(t[0], t[1], t[3]), t[2]))


def compose():
    from weighhouse import Room, alone, piece as bit
    k = plan(); low = ground(k); high = np.zeros_like(low); S = ship(); hs, ws = S.shape[:2]
    X0, Z0 = (SHIP_AT[0] - 2) * 16, SHIP_AT[1] * 16; keel = np.nonzero(S[..., 3].any(1))[0][-1]      # sand has come up over the keel
    z, x = np.mgrid[:hs, :ws]; S[(z > keel - 7 - 3 * np.sin(x / 23.) - 2 * np.sin(x / 9.))] = 0
    over(low, S, X0, Z0); foot = (S[..., 3] > 0) & (np.roll(S[..., 3], -1, 0) == 0) & (z > hs * .6); edge = np.zeros_like(low); over(edge, np.dstack([np.zeros((hs, ws, 3), np.uint8), foot * np.uint8(255)]), X0, Z0)
    e = distance_transform_edt(edge[..., 3] == 0); shade = (e < 5) & (low[..., 3] > 0) & np.isin(k, (SAND, WET, TROD)) & (distance_transform_edt(np.pad(S[..., 3] == 0, ((Z0, H * 16 - Z0 - hs), (X0, W * 16 - X0 - ws)), constant_values=True)) > 0)
    low[shade, :3] = (low[shade, :3] * .7).astype(np.uint8) & 248
    over(low, D.thing(BOAT), 6 * 16, 33 * 16)
    along, leg = (recolour(art(126, b, (0, 1)), D.timber) for b in ((13, 57, 17, 58), (13, 58, 17, 59)))
    for z in range(PLANK[1], PLANK[3]):
        over(low, along, PLANK[0] * 16, z * 16)
    q = leg.copy(); m = k[PLANK[3] * 16:PLANK[3] * 16 + 16, PLANK[0] * 16:PLANK[2] * 16]; q[~np.isin(m, (POOL,))] = 0; over(low, q, PLANK[0] * 16, PLANK[3] * 16)
    for x, z in sorted(TREES, key=lambda t: t[1]):
        t = D.thing(D.TREE); c = t.astype(int); t[42:][c[42:, :, 1] > c[42:, :, 0] + 6] = 0; over(high, t, x * 16, z * 16)      # without the ring of grass it stood in
    for a, x, z in [(piece(HUTS[n]), x, z) for n, x, z in PLACED] + [(goods(STALL), x, z) for t, x, z in THINGS if t is STALL]:      # each throws its shade down and to the right
        m = np.zeros_like(low); q = a.copy(); q[:a.shape[0] // 3] = 0
        for u in range(0, 11, 2): over(m, q, x * 16 + u, z * 16 + u // 3)
        m = (m[..., 3] > 0) & (low[..., 3] > 0); low[m, :3] = (low[m, :3] * .70).astype(np.uint8) & 248
    for name, x, z in sorted(PLACED, key=lambda t: t[2]):
        over(high, piece(HUTS[name]), x * 16, z * 16)
    for t, x, z in THINGS:
        over(high, goods(t), x * 16, z * 16)
    f = recolour(art(*FENCE[:2], (1,)), drift)
    for x, z in FENCES:
        over(high, f, x * 16, z * 16)
    house = Room(252, 0, 0, 60, 60, None); over(high, recolour(alone(bit(house, 5, 29, 3, 2)), lambda h, l, s: (.08, l * .55, .2)), 31 * 16, 34 * 16 - 8); over(high, recolour(art(*GATE[:2], (1,)), drift), 22 * 16, 33 * 16)
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1))
    for x, z in LAMPS:
        D.lit(low, x * 16 + 8, z * 16 + 8); D.lit(high, x * 16 + 8, z * 16 + 8); over(high, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return k, low, high, grow(k, low, high)


PEOPLE = ((488, 312), (536, 552), (648, 504), (392, 600), (328, 504), (200, 552), (392, 488), (168, 552), (440, 40), (120, 184), (712, 152), (232, 520), (616, 504))


def grow(k, low, high):
    """Undergrowth in the grass, reeds and stones round the pools, weed and rocks in the water. What stands is drawn now; what is soft is given back, to be laid when the walls are settled."""
    cell = lambda m: m.reshape(H, 16, W, 16).mean((1, 3)); share = lambda *v: cell(np.isin(k, v)); taken = cell(high[..., 3] > 0) > 0; taken |= share(TROD, PATH) > .2; X0, Z0 = SHIP_AT[0] - 2, SHIP_AT[1]; taken[Z0 - 1:Z0 + 17, X0:X0 + 29] = True
    for x, z in [(x // 16, z // 16) for x, z in PEOPLE] + list(DOORS.values()) + list(LOOKS.values()) + list(LAMPS): taken[max(0, z - 1):z + 2, max(0, x - 1):x + 2] = True
    taken[PLANK[1] - 1:PLANK[3] + 1, PLANK[0] - 1:PLANK[2] + 1] = True; taken[33:43, 6:11] = True; Z, X = np.mgrid[:H, :W]
    grass = share(GRASS) > .97; wet = (share(WET) > .35) & (share(POOL) > 0) & (share(SEA) == 0); beach = (share(WET, SAND) > .97) & ((Z > 34) | (X < 7) | (X > 48)); sea = (share(SEA) > .99) & (Z < H - 1) & (distance_transform_edt(share(SEA) > .5) < 4.5); pool = share(POOL) > .8
    out = []
    def set_out(where, seed, counts):
        for q in flora.dress(where, taken, seed, counts, 'zealandia'):
            if q[0].startswith(('stone', 'rock')) and any(p[0].startswith(('stone', 'rock')) and np.hypot(p[2] - q[2], p[3] - q[3]) < 3.4 for p in out): continue
            out.append(q); taken[q[3], q[2]:q[2] - (-q[1].shape[1] // 16)] = True
    set_out({'open': grass & (Z > 0)}, 23, (('shrub', 12), ('shrub_b', 8), ('grass', 34), ('grass_b', 22), ('flowers', 14), ('stone', 3))); set_out({'shore': wet}, 9, (('reeds', 14), ('reeds_low', 10))); set_out({'open': beach}, 41, (('stone', 16), ('stones', 9), ('grass', 9), ('grass_b', 6)))
    set_out({'water': pool}, 3, (('weed', 3),)); set_out({'water': sea}, 8, (('rock', 22), ('rock_b', 22), ('weed', 8))); put = lambda to, q: over(to, q[1], q[2] * 16 + (-(-q[1].shape[1] // 16) * 16 - q[1].shape[1]) // 2 // 8 * 8, q[3] * 16 + 16 - q[1].shape[0])
    stands = lambda q: q[0].startswith(('stone', 'rock'))      # the shrubs look like tufts of grass: they are walked through
    for q in sorted(out, key=lambda q: q[3]):
        if stands(q): put(high, q)
    return [(put, q) for q in out if not stands(q)]


# ---------------------------------------------------------------- where the party can walk
LOOKS = {40: (51, 25), 41: (31, 34), 42: (22, 30), 43: (31, 31)}         # the crate on the far bank; the cart; the stall with the sign; the empty stall
DOORS = {2: (7, 10), 3: (44, 8), 4: (14, 31), 5: (38, 30)}           # the square under each hut's curtain, found by eye on the picture; a hut is entered from the south and from nowhere else
DECK = ((16, 17, 33, 23), (22, 23, 24, 24), (27, 23, 33, 24), (33, 21, 35, 23), (35, 17, 38, 22)); CARGO = ((14, 16, 17, 19), (17, 16, 28, 21), (21, 21, 28, 22), (37, 18, 38, 20), (28, 17, 31, 18), (28, 18, 29, 19)); LADDER = ((30, 23), (30, 24), (30, 25))


def walkable(k, high, low):
    """255 is solid. From what Nythera got wrong (19 December): nothing is solid without a picture on it, nothing drawn is walked through, no door opens from the side."""
    ev = np.full((H, W), 255); S = np.zeros((H, W), bool); X0, Z0 = (SHIP_AT[0] - 2) * 16, SHIP_AT[1] * 16; q = np.zeros_like(low); over(q, ship(), X0, Z0)
    for z, x in np.ndindex(H, W):
        c = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + 16]; S[z, x] = (q[c][..., 3] > 0).mean() > .12
        dry = np.isin(k[c], (SAND, GRASS, PATH, WET, TROD)).mean() > .72; cover = (high[c][..., 3] > 0).mean()
        ev[z, x] = 0 if dry and cover < .09 and not S[z, x] else 255
        if np.isin(k[c], (POOL, SEA)).mean() > .17 or (x < 4 and z == 10): ev[z, x] = 255           # nobody stands on water
    ev[33:43, 6:11] = np.where(np.mgrid[33:43, 6:11][1] < 10, 255, ev[33:43, 6:11])      # the raft is loaded and afloat
    for x0, z0, x1, z1 in (PLANK,):
        ev[z0:z1, x0:x1] = 0
    for n, (x, z) in DOORS.items():
        ev[z, x] = n; ev[z, x - 1] = ev[z, x + 1] = 255; ev[z + 1, x] = 0
    ev[0, 26:29] = 1; ev[[0, H - 1]] = np.where(ev[[0, H - 1]] == 0, 255, ev[[0, H - 1]]); ev[:, [0, W - 1]] = 255
    for x0, z0, x1, z1 in DECK:
        ev[z0:z1, x0:x1] = 0
    for x0, z0, x1, z1 in CARGO:
        ev[z0:z1, x0:x1] = 255
    for x, z in LADDER:
        ev[z, x] = 0
    for n, (x, z) in LOOKS.items():
        ev[z, x] = n
    ev[LOOKS[41][1], LOOKS[41][0] + 1] = 41; ev[LOOKS[42][1], 21] = ev[LOOKS[42][1], 23] = 42; ev[LOOKS[43][1], 29] = ev[LOOKS[43][1], 30] = 43
    seen = {(27, 1)}; todo = [(27, 1)]
    while todo:
        x, z = todo.pop()
        for p in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if p not in seen and 0 <= p[0] < W and 0 <= p[1] < H and ev[p[1], p[0]] != 255:
                seen.add(p)
                if ev[p[1], p[0]] == 0: todo.append(p)
    for z, x in np.argwhere(ev != 255):
        if (x, z) not in seen: ev[z, x] = 255
    for n, (x, z) in DOORS.items():
        assert (x, z) in seen and ev[z, x - 1] == ev[z, x + 1] == 255 and ev[z + 1, x] == 0, ('door', n)
    return ev


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    k, low, high, soft = compose(); ev = walkable(k, high, low); before = low.copy()
    for put, q in soft: put(low, q)
    bad = [(x // 16, z // 16) for x, z in PEOPLE if ev[z // 16, x // 16] == 255]; assert not bad, ('nobody can stand at', bad)
    for x, z in DOORS.values():                                     # a door and its posts are behind whoever stands before it
        q = np.s_[z * 16 - 16:z * 16 + 16, x * 16 - 16:x * 16 + 32]; m = high[q][..., 3] > 0; low[q][m] = high[q][m]; high[q] = 0
    before = low.copy(); D.sink(low, high, ev); D.GLOW |= (low != before).any(-1); D.GLOW[PLANK[1] * 16:PLANK[3] * 16 + 16, PLANK[0] * 16:PLANK[2] * 16] = True      # what stands on the sand stays as it was drawn
    t = lambda a: a.reshape(H * 2, 8, W * 2, 8, -1).swapaxes(1, 2).reshape(H * W * 4, 8, 8, -1); q = low.copy(); q[q[..., 3] == 0] = 0
    X0, Z0 = SHIP_AT[0] - 2, SHIP_AT[1]                             # the ship is most of the ground's tiles: what nobody can stand under goes to the layer above, which has room
    for z, x in np.ndindex(H, W):
        c = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + 16]
        if X0 <= x < X0 + 28 and Z0 <= z < Z0 + 16 and (ev[z:z + 3, x] == 255).all() and (ev[z:z + 3, x - 1] == 255).all() and (ev[z:z + 3, x + 1] == 255).all() and not high[c][..., 3].any():
            high[c] = low[c]; low[c] = low[40, 40]
    low = D.fewer(low, 1010, keep={v.tobytes() for v, g in zip(t(q), t(D.GLOW)) if g.any()} | {v for v, n in Counter(v.tobytes() for v in t(q)).most_common(90)})
    c = Canvas(W, H); c.event = ev; found = []
    for seed in range(6): c.tiles = D.tiles(low, high, 13, seed=seed); found.append((D.Mixed.error, seed))
    c.tiles = D.tiles(low, high, 13, seed=min(found)[1])
    for z, x in np.argwhere((ev >= 40) & (ev < 255)):
        c.shape[z][x] = (0, 16, 0, 0)                               # what is looked at stands up, or it can't be looked at
    if args.png:
        im = D.picture(c, D.show((np.zeros_like(low),), args.png)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(args.png); D.overlay(im, ev, args.png.replace('.png', '_walk.png'))
    if args.write:
        sea = D.source(91)
        print(pack(c, 'fab_shoal', 'Field_FabShoal', 'Our own tidal market, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/shoal.py', (D.Mixed, sea), sea=(sea, 2),
                   recolour=lambda key, n, v: list(v) if key[0] == 'mix' else [min(248, int(q * 255 / 8 + .5) * 8) for q in (lambda h, l, s: colorsys.hls_to_rgb(.725, l * .74, min(.5, s * .46)))(*colorsys.rgb_to_hls(*(int(u) / 255 for u in v)))],
                   anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
