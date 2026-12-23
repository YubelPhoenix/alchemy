#!/usr/bin/env python3
"""The Weighhouse, cut into the rock behind Bleakwatch's gate: a guarded passage, the ledger room, the weighing floor and the room where people wait.

The plan is ours. Each square of it is drawn with a square of the Lost Age's rock (map 115) that has the same walls and floor around it, chosen so that neighbours
in the plan were neighbours there. Dark squares are where Cloak holds (event 0xfb).
"""
import argparse
import numpy as np
from PIL import Image
from tla_import import MAPS, TLA
from tla_rooms import Room
import bleakwatch_rooms as R
from port_veylan import tint

N, ART, NAME, W, H = 115, 'fab_weighhouse', 'Field_FabWeighhouse', 38, 44
FLOORS = ((17, 35, 21, 41), (5, 31, 33, 35), (7, 24, 10, 31), (3, 17, 13, 24), (28, 24, 31, 31), (15, 16, 34, 24), (23, 11, 26, 16), (16, 5, 32, 11))
SHADE = ((5, 34, 17, 35), (21, 34, 33, 35), (15, 23, 28, 24), (15, 16, 16, 23), (16, 16, 23, 17))
CLOAK = 0xfb
EVENTS = {1: [(17, 40), (18, 40), (19, 40), (20, 40)], 40: [(23, 7), (24, 7)], 41: [(18, 20), (19, 20), (20, 20), (21, 20), (22, 20)], 42: [(28, 7), (29, 7), (30, 7), (31, 7)], 43: [(4, 18), (5, 18)], 60: [(17, 37), (18, 37), (19, 37), (20, 37)], 61: [(7, 23), (8, 23), (9, 23)]}


def colour(row, k, c):
    import colorsys
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .03 < h < .12 and s > .55 and l > .45:
        return tint(c, None, .8, .7)                                # the ladders' and crates' wood
    if .02 < h < .13:
        return tint(c, .72, 1.05, .16)                              # the floor: trodden salt over clay
    return tint(c, .70, .92, .5)


def plan():
    m = np.zeros((H, W), bool)
    for x0, z0, x1, z1 in FLOORS:
        m[z0:z1, x0:x1] = True
    return m


VOID, WALL, FLOOR = 0, 1, 2


def doubled(p):
    """The source with its mirror image beside it: it has corners on one side only that we need on both."""
    n = p.w
    for l in range(3):
        a = np.hstack([p.art[l], p.art[l][:, ::-1]])
        for z in range(p.h):
            for x in range(n, 2 * n):
                m = p.metatiles[int(a[z, x])]
                a[z, x] = p.metatile(m if m == p.metatiles[p.blank] else tuple(e ^ 1024 if e else 0 for e in (m[1], m[0], m[3], m[2])))
        p.art[l] = a
    p.event = np.hstack([p.event, p.event[:, ::-1]]); p.shape = np.hstack([p.shape, p.shape[:, ::-1]])
    p.w = 2 * n
    return p


def seen(p):
    """What each square of the source shows: nothing, rock or floor."""
    raw = doubled(Room(N, 0, 0, p.w // 2, p.h, None, sun=()))
    raw.event[:] = 0
    R.picture(raw, '/tmp/weighhouse_source.png', 1)
    im = np.array(Image.open('/tmp/weighhouse_source.png')).astype(int)
    global IMAGE
    IMAGE = im
    q = im.reshape(p.h, 16, p.w, 16, 3).transpose(0, 2, 1, 3, 4).reshape(p.h, p.w, 256, 3)
    brown = (q[..., 0] > q[..., 2] + 25).mean(-1)
    lit = (q.sum(-1) > 30).mean(-1)
    return np.where(brown > .55, FLOOR, np.where(lit > .72, WALL, VOID)), brown, lit


def wanted(m):
    """The plan the same way: two squares and a rim of rock stand above every floor's far side."""
    t = np.where(m, FLOOR, VOID)
    for z in range(H):
        for x in range(W):
            if not m[z, x] and m[z + 1:z + 3, x].any():
                t[z, x] = WALL
    return t


def lay(p, m, seed=1):
    """Which square of the source stands at each square of the plan."""
    (src, brown, lit), goal = seen(p), wanted(m)
    # Pits, ladders, ledges and slopes are not for us.
    use = np.zeros(src.shape, bool)
    for x0, z0, x1, z1 in ((22, 0, 48, 6), (22, 4, 26, 14), (22, 10, 34, 14), (31, 12, 37, 22), (10, 12, 31, 19), (25, 17, 31, 23), (33, 20, 38, 32), (25, 25, 29, 32), (25, 28, 38, 33), (0, 0, 10, 16)):
        use[z0:z1, x0:x1] = True
    use[30:32, 4:15] = True
    use |= use[:, ::-1]
    pad = lambda a: np.pad(a, 4)
    S, T = pad(src), pad(goal)
    near = [(z, x, {0: 200, 1: 60, 2: 14, 3: 6, 4: 2}[max(abs(z), abs(x))] * (1.5 if x == 0 else 1)) for z in range(-3, 5) for x in range(-2, 3)]
    spots = np.argwhere(use)
    hood = np.array([[S[z + 4 + a, x + 4 + b] for a, b, _ in near] for z, x in spots])
    weight = np.array([w for *_, w in near])
    cost = np.zeros((H, W, len(spots)))
    for z in range(H):
        for x in range(W):
            cost[z, x] = ((hood != np.array([T[z + 4 + a, x + 4 + b] for a, b, _ in near])) * weight).sum(1)
    B, L = np.array([[brown[z, x], lit[z, x]] for z, x in spots]).T
    G = np.pad(goal, 1)
    near_side = {(z, x) for z, a, b in ((11, 25, 33), (29, 28, 35), (30, 4, 15)) for x in range(a, b)}
    edge = {d: np.array([(int(z) - d, min(int(x), p.w - 1 - int(x))) in near_side for z, x in spots]) for d in (0, 1)}
    for z in range(H):
        for x in range(W):
            round_ = G[z:z + 3, x:x + 3]
            if (round_[1] == FLOOR).all() and (round_[2] == VOID).all():
                cost[z, x] += 900 * ~edge[0]
            elif (round_[0] == FLOOR).all() and (round_[1] == VOID).all():
                cost[z, x] += 900 * ~edge[1]
            elif (round_ == FLOOR).all():
                cost[z, x] += 900 * (B < .97)                       # open floor is open: no rim or crack in it
            elif goal[z, x] == VOID and FLOOR in (G[z + 1, x], G[z + 1, x + 2], G[z, x + 1]):
                cost[z, x] += 160 * (L < .03)                       # rock shows beside a floor
            elif goal[z, x] == VOID and not (round_ == WALL).any() and G[z + 2, x + 1] != FLOOR:
                cost[z, x] += 600 * (L > 0)
    # Two squares go together when one looks like what really stood beside the other.
    tile = IMAGE.reshape(p.h, 16, p.w, 16, 3).transpose(0, 2, 1, 3, 4).reshape(p.h, p.w, -1).astype(np.float32)
    T = tile[spots[:, 0], spots[:, 1]]
    fits = {}
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        there = spots + d
        ok = (there >= 0).all(1) & (there[:, 0] < p.h) & (there[:, 1] < p.w)
        t = np.where(ok[:, None], tile[there[:, 0] % p.h, there[:, 1] % p.w], -500)
        far = np.stack([np.abs(T - v).mean(1) for v in t])                    # [this one][its neighbour]
        fits[d] = 160 * np.minimum(1, far / 40)
    best = None
    for start in range(10):
        rng = np.random.default_rng(seed + start)
        pick = (cost + rng.random(cost.shape) * 60).argmin(-1)
        for it in range(60):
            for z in range(H):
                for x in range(W):
                    e = cost[z, x] + (rng.random(len(spots)) * 60 * (1 - it / 45) if it < 45 else 0)
                    for dz, dx in fits:
                        if 0 <= z + dz < H and 0 <= x + dx < W:
                            e = e + fits[-dz, -dx][pick[z + dz, x + dx]]
                    pick[z, x] = e.argmin()
        total = sum(cost[z, x, pick[z, x]] + sum(fits[d][pick[z, x], pick[z + d[0], x + d[1]]] for d in ((0, 1), (1, 0)) if z + d[0] < H and x + d[1] < W) for z in range(H) for x in range(W))
        if best is None or total < best[0]:
            best = total, pick.copy()
    pick = best[1]
    return spots[pick], cost


def sheet(files):
    return np.concatenate([(np.array(Image.open(f)) & 15).reshape(16, 8, 32, 8).swapaxes(1, 2).reshape(512, 8, 8) for f in files])


def piece(p, x, z, w, h, layer=2):
    """What stands on some squares of a map, as a picture; clear where nothing does."""
    S, o = sheet(p.files[1:4]), np.zeros((h * 16, w * 16, 4), np.uint8)
    for j, i in np.ndindex(h, w):
        for q, e in enumerate(p.metatiles[int(p.art[layer][z + j, x + i])]):
            n = p.header[7 + layer] * 512 + (e & 1023) - 512
            if not e or not 0 <= n < 1536:
                continue
            t = S[n][::-1] if e & 2048 else S[n]
            t = t[:, ::-1] if e & 1024 else t
            y, X = j * 16 + q // 2 * 8, i * 16 + q % 2 * 8
            o[y:y + 8, X:X + 8][t > 0] = np.dstack([p.colours[(e >> 12) % 14][t], np.full((8, 8), 255)])[t > 0]
    return o


def alone(im):
    """The largest thing in a picture, without the scraps of its neighbours."""
    from scipy.ndimage import label
    n, k = label(im[..., 3] > 0, np.ones((3, 3)))
    im = im.copy()
    im[n != 1 + np.bincount(n.ravel())[1:].argmax()] = 0
    ys, xs = np.nonzero(im[..., 3])
    return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def over(o, im, x, y):
    m = im[..., 3] > 0
    o[y:y + im.shape[0], x:x + im.shape[1]][m] = im[m]


def scale(house, cave):
    """The salt scale: post and beam out of a ladder's rails, two crate lids hung from it, salt lying on the one that is down."""
    rungs = piece(cave, 49, 3, 1, 2, 0)[2:28]
    rail = rungs[:, 0:4]
    wood = lambda c: tint(c, None, .74, .72)
    rail = np.dstack([[[wood(v[:3]) for v in r] for r in rail], np.full(rail.shape[:2], 255)]).astype(np.uint8)
    lid = alone(piece(house, 51, 3, 3, 3))[:17]
    dark, mid = (52, 36, 30, 255), (150, 146, 160, 255)
    o = np.zeros((64, 96, 4), np.uint8)
    for y in range(6, 58):                                          # the post
        o[y, 45:49] = rail[8 + y % 14]
        o[y, 49] = dark
    for x in range(36, 60):                                         # its foot
        o[57:61, x] = rail[8 + x % 14][:4]; o[61, x] = dark
    for x in range(12, 85):                                          # the beam, down on the salt's side
        y = 9 - (x - 48) // 12
        o[y:y + 4, x] = rail[8 + x % 14]; o[y + 4, x] = dark; o[y - 1, x] = dark
    for cx, top, y in ((17, 16, 40), (79, 11, 29)):                 # the chains and the lids
        for k in range(top, y + 3):
            for side in (-1, 1):
                x = cx + side * (k - top) * 11 // (y + 3 - top)
                o[k, x] = mid if k % 3 else dark
        w = lid.shape[1]
        over(o, lid, cx - w // 2, y)
    for x, y, k in ((7, 36, 0), (17, 37, 1), (12, 34, 0), (12, 40, 1)):   # salt
        for j, i in np.ndindex(7, 10):
            d = ((j - 3) / 3.4) ** 2 + ((i - 4.5) / 4.8) ** 2
            if d < 1:
                v = (236, 238, 246, 255) if j + i * .3 < 3.4 else (186, 190, 210, 255) if d < .62 else (120, 122, 150, 255)
                o[y + j, x + i] = v
    return o


class Bench:
    """Things from other maps set down on ours: their pixels get tiles and a palette row here."""

    def __init__(self, p):
        self.p, self.S = p, sheet(p.files[1:4])
        self.used = {512 * p.header[7 + l] + (e & 1023) - 512 for l in range(3) for a in np.unique(p.art[l]) for e in p.metatiles[int(a)] if e}
        self.rows, self.taken = {}, {e >> 12 for l in range(3) for a in np.unique(p.art[l]) for e in p.metatiles[int(a)] if e and e & 1023 != 512}
        self.made = {}

    def row(self, key):
        if key not in self.rows:
            self.rows[key] = next(r for r in (1, 2, 6, 7, 8, 10, 11, 12, 4, 9) if r not in self.taken)
            self.taken.add(self.rows[key])
        return self.rows[key]

    def low(self, t):
        """A tile for the lowest layer, which draws from the first sheet only."""
        for f, v in ((0, t), (1024, t[:, ::-1]), (2048, t[::-1])):
            if (0, v.tobytes()) in self.made:
                return self.made[0, v.tobytes()] | f
        n = next(n for n in range(1, 512) if n not in self.used)
        self.used.add(n)
        self.S[n] = t
        self.made[0, t.tobytes()] = n + 512
        return n + 512

    def tile(self, t):
        for f, v in ((0, t), (1024, t[:, ::-1]), (2048, t[::-1])):
            if v.tobytes() in self.made:
                return self.made[v.tobytes()] | f
        n = next(n for n in range(513, 1536) if n not in self.used)
        self.used.add(n)
        self.S[n] = t
        self.made[t.tobytes()] = n - 512
        return n - 512

    def palette(self, key, images):
        """One row for everything under one name."""
        c = np.concatenate([i[i[..., 3] > 0][:, :3] for i in images])
        im = Image.fromarray(c[None].astype(np.uint8)).quantize(15, Image.Quantize.MEDIANCUT, dither=0)
        self.p.colours[self.row(key), 1:16] = np.array((im.getpalette() + [0] * 45)[:45]).reshape(15, 3)

    def put(self, key, im, px, pz, layer=2):
        p, r = self.p, self.row(key)
        h, w = -(-(pz + im.shape[0]) // 16) - pz // 16, -(-(px + im.shape[1]) // 16) - px // 16
        full = np.zeros((h * 16, w * 16, 4), np.uint8)
        full[pz % 16:pz % 16 + im.shape[0], px % 16:px % 16 + im.shape[1]] = im
        want = p.colours[r, 1:16].astype(int)
        index = np.where(full[..., 3] > 0, 1 + np.abs(full[:, :, None, :3].astype(int) - want).sum(-1).argmin(-1), 0).astype(np.uint8)
        for j, i in np.ndindex(h, w):
            z, x = pz // 16 + j, px // 16 + i
            old, new = p.metatiles[int(p.art[layer][z, x])], []
            for q in range(4):
                t = index[j * 16 + q // 2 * 8:, i * 16 + q % 2 * 8:][:8, :8].copy()
                new.append((r << 12 | self.tile(t)) if t.any() else old[q])
            p.art[layer][z, x] = p.metatile(new)

    def light(self, f, x, z, w, h, to_x, to_z):
        """The light round a lamp, as it is drawn there."""
        S = sheet(f.files[1:4])
        self.taken.add(13)
        self.p.colours[13] = f.colours[13]
        for j, i in np.ndindex(h, w):
            new = []
            for e in f.metatiles[int(f.art[1][z + j, x + i])]:
                t = S[f.header[8] * 512 + (e & 1023) - 512] if e >> 12 == 13 else np.zeros((8, 8))
                new.append((13 << 12 | e & 3072) ^ self.tile(t.astype(np.uint8)) if t.any() else 512)
            self.p.art[1][to_z + j, to_x + i] = self.p.metatile(new)


# What stops people, beside the walls.
SOLID = [(x, z) for x0, z0, x1, z1 in ((10, 31, 12, 32), (24, 31, 26, 32), (31, 31, 33, 32), (5, 31, 6, 33), (18, 18, 23, 21), (27, 18, 29, 20), (32, 16, 34, 18), (33, 18, 34, 19), (22, 6, 26, 8), (28, 6, 32, 8), (16, 5, 18, 7), (18, 5, 19, 6), (7, 27, 8, 28), (9, 27, 10, 28), (3, 17, 6, 19), (11, 17, 13, 18), (12, 18, 13, 19)) for x in range(x0, x1) for z in range(z0, z1)]
LAMPS = ((13, 29), (22, 29), (18, 14), (29, 14), (20, 3), (27, 3), (8, 15))


def furnish(p, m):
    from bleakwatch_rooms import colour as warm
    house, cave, b = Room(252, 0, 0, 60, 36, warm), Room(N, 0, 0, 56, 34, colour, sun=()), Bench(p)
    crate, keg, lamp = alone(piece(house, 51, 3, 3, 3)), alone(piece(house, 12, 23, 1, 1)), alone(piece(house, 26, 21, 1, 1))
    desk, barrow, thing = alone(piece(house, 26, 25, 4, 2)), alone(piece(house, 5, 29, 3, 2)), scale(house, cave)
    b.palette('wood', [crate, keg, lamp, lamp, lamp]); b.palette('desk', [desk]); b.palette('barrow', [barrow]); b.palette('scale', [thing])
    b.put('scale', thing, 17 * 16 + 8, 17 * 16 + 4)
    for x, z in ((10, 30), (24, 30), (27, 18), (28, 6), (30, 6), (32, 16), (16, 5)):
        b.put('wood', crate, x * 16 + 1, (z + 2) * 16 - crate.shape[0] - 1)
    for x, z in ((7, 27), (9, 27), (18, 5), (11, 17), (12, 17), (12, 18), (31, 31), (32, 31), (33, 18), (5, 31), (5, 32)):
        b.put('wood', keg, x * 16, z * 16)
    b.put('desk', desk, 22 * 16 + 8, 6 * 16)
    b.put('barrow', barrow, 3 * 16 + 6, 17 * 16 + 4)
    for x, z in LAMPS:
        b.put('wood', lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16)
        b.light(house, 25, 20, 3, 3, x - 1, z - 1)
    # The floor the lamps do not reach.
    dark = np.zeros((H * 2, W * 2))
    for x0, z0, x1, z1 in SHADE:
        dark[z0 * 2:z1 * 2, x0 * 2:x1 * 2] = 1
        for z in range(z0, z1):
            for x in range(x0, x1):
                if p.event[z, x] == 0:
                    p.event[z, x] = CLOAK
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    far = distance_transform_edt(np.kron(dark, np.ones((8, 8))) == 0)
    far += np.tile(gaussian_filter(np.random.default_rng(5).random((32, 32)), 3, mode='wrap') * 90 - 45, (H // 2 + 1, W // 2 + 1))[:H * 16, :W * 16]
    grain = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]), (H * 4, W * 4)) / 16 * 4 - 2
    level = np.where(far + grain < 5, 2, np.where(far + grain < 14, 1, 0))
    fade = (1, (.72, .72, .8), (.44, .44, .57))
    # The floor has a row of its own: its five colours in the light, half lit and dark.
    floor = [e for z, x in np.argwhere(m) for e in p.metatiles[int(p.art[0][z, x])] if e]
    main = np.bincount([e >> 12 for e in floor]).argmax()
    many = np.bincount(np.concatenate([b.S[(e & 1023) - 512].ravel() for e in floor if e >> 12 == main]), minlength=16)
    five = [int(v) for v in many.argsort()[::-1] if v][:5]
    near = np.abs(p.colours[main][:, None].astype(int) - p.colours[main][five]).sum(-1).argmin(1)
    row = b.row('floor')
    for l in range(3):
        p.colours[row, 1 + 5 * l:6 + 5 * l] = (p.colours[main][five] * fade[l]).astype(int)
    dim = {}
    for z, x in np.ndindex(H, W):
        quarters = list(p.metatiles[int(p.art[0][z, x])])
        for q, e in enumerate(quarters):
            at = level[z * 16 + q // 2 * 8:, x * 16 + q % 2 * 8:][:8, :8]
            if not e or not at.any():
                continue
            t = b.S[(e & 1023) - 512]
            if (p.colours[e >> 12][t].sum(-1) < 60).mean() > .8:
                continue
            t = t[::-1] if e & 2048 else t
            t = t[:, ::-1] if e & 1024 else t
            if e >> 12 == main and (t > 0).all():
                quarters[q] = b.low((1 + near[t] + 5 * at).astype(np.uint8)) | 0
                quarters[q] ^= row << 12
                continue
            l = int(round(at.mean()))
            if l and (e >> 12, l) not in dim:
                dim[e >> 12, l] = b.row(('dim', e >> 12, l))
                p.colours[dim[e >> 12, l]] = (p.colours[e >> 12] * fade[l]).astype(int)
            if l:
                quarters[q] = e & 4095 | dim[e >> 12, l] << 12
        p.art[0][z, x] = p.metatile(quarters)
    for x, z in SOLID:
        p.event[z, x] = 255
    p.files = [p.files[0], *(b.S[k * 512:k * 512 + 512] for k in range(3)), p.files[4]]
    p.colours = np.asarray(p.colours).astype(int) & 248
    print('left in the first sheet', 511 - len({n for n in b.used if n < 512}))
    print('palette rows', sorted(b.taken), 'tiles of ours', len(b.made))


def build():
    p = doubled(Room(N, 0, 0, 56, 34, colour, sun=()))
    m = plan()
    at, cost = lay(p, m)
    for z in range(27, 32):                                         # the second passage's corner is the first one's, turned round
        for k in range(3):
            at[z, 27 - k] = at[z, 10 + k][0], p.w - 1 - at[z, 10 + k][1]
    out = Room(N, 0, 0, W, H, colour, sun=())
    for l in range(3):
        for z in range(H):
            for x in range(W):
                a, b = at[z, x]
                out.art[l][z, x] = out.metatile(p.metatiles[int(p.art[l][a, b])])
    out.event = np.where(m, 0, 255)
    out.header[5:7] = 1, 2                                          # people are drawn over the furniture, and light over people
    out.shape = np.full((H, W), out.level(0))
    furnish(out, m)
    for n, squares in EVENTS.items():
        for x, z in squares:
            out.event[z, x] = n
            if 40 <= n < 60:
                out.shape[z, x] = out.level(16)                     # looked at, not walked on
    return out, m


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    p, m = build()
    if args.png:
        R.picture(p, args.png)
    if args.write:
        print(p.write(ART, NAME, 'Our own plan in the Lost Age\'s rock: tools/ashfall_devkit/map_factory/weighhouse.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
