#!/usr/bin/env python3
"""Compose a new place out of pieces of Lost Age maps.

The rule (the author, 23 December 2026): borrow the pieces, never the map. A
building, a tree, a wharf is lifted with its heights; the ground between them is
laid anew, square by square, from ground that sat side by side in the original.
"""
import numpy as np
from PIL import Image
from tla_import import Place, MAPS, viewer


class Source(Place):
    """A whole Lost Age map as pieces to take from. A tile is its pixels and the palette row it wears."""

    def __init__(self, n):
        super().__init__(n, 0, 0, 64, 64, 8)
        self.sheet = []
        for f in self.files[1:4]:
            im = Image.open(f)
            self.sheet.append((im.width, [int(v) & 15 for v in np.array(im).ravel()]))
        self.seen = {}

    def tile(self, l, x, z):
        """The tile at an 8-pixel position of a layer, or None where the layer is empty."""
        m = int(self.art[l][z // 2, x // 2])
        if m >= len(self.metatiles):
            return None
        e = self.metatiles[m][z % 2 * 2 + x % 2]
        k = (l, e)
        if k not in self.seen:
            at = self.header[7 + l] * 512 + (e & 1023)
            p = np.array(viewer.tile_pixels(self.sheet, at, e), dtype=np.uint8).reshape(8, 8) if at < 2048 else np.zeros((8, 8), np.uint8)
            self.seen[k] = (p.tobytes(), (self.n, e >> 12)) if p.any() else None
        return self.seen[k]


class Canvas:
    """The new place: tiles for two layers over a third, and events and shapes per square."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.tiles = [np.full((h * 2, w * 2), None, object) for _ in range(2)]
        self.event = np.zeros((h, w), int)
        self.shape = [[(0, 0, 0, 0)] * w for _ in range(h)]

    def lift(self, s, x, z, w, h, to_x, to_z, base, layers=(0, 1), ground=False, skip=()):
        """Copy a piece drawn at x, z in the source, standing on ground of height `base` there, to height 0 here.

        Bare ground is left behind (unless `ground`), and so are the `skip` rectangles, in 8-pixel tiles of the piece."""
        for l in layers:
            for j in range(h * 2):
                for i in range(w * 2):
                    if any(x0 <= i < x1 and z0 <= j < z1 for x0, x1, z0, z1 in skip):
                        continue
                    t, X, Z = s.tile(l, x * 2 + i, z * 2 + j), to_x * 2 + i, to_z * 2 + j
                    if t and 0 <= X < self.w * 2 and 0 <= Z < self.h * 2 and (ground or l or not s.is_ground(t)):
                        self.tiles[l][Z, X] = t
        for j in range(h):
            for i in range(w):
                X, Z = to_x + i, to_z + j
                if not (0 <= X < self.w and 0 <= Z < self.h):
                    continue
                k, *v = s.shapes[s.shape[z + j + base // 2, x + i]]
                v = [(a - 256 if a > 200 else a) - base for a in v]
                used = {0: 1}.get(k, 2 if k < 8 else 3)
                v = [max(0, a) if n < used else 0 for n, a in enumerate(v)]
                self.shape[Z][X] = (k, *v) if any(v) else (0, 0, 0, 0)
                e = int(s.event[z + j + base // 2, x + i])
                self.event[Z, X] = e if e in (242, 243, 244, 245, 255) else 0


def pack(c, folder, label, note, sources, sea=None, recolour=None, anims=None, split=False, first=(), run=None, first_high=(), seen=None):
    """Write the canvas as a map with its own art. `sea` is (Source, layer) for the ground under everything.

    With `split` the second layer's tiles are its own, laid from the far end of the three sheets: half as many again fit. `run` is (squares, tiles): where the water
    goes another way than the sea, on tiles 0x7d8 to 0x7df (flowing.py moves them). `seen` (wide, high) says that only that corner of the canvas is the place, and the rest are pictures
    a scene copies from: one layer, and nothing above it."""
    out = MAPS / folder
    out.mkdir(exist_ok=True)
    sheet = np.zeros((1024 + 512, 64), np.uint8)                      # tiles 512 to 2047
    rows, row_of, index, taken = [], {}, {}, 1
    colours = {s.n: s.colours for s in sources}
    reserve = set(range(0x7e0, 0x7e8)) if sea else set()
    if run:
        reserve |= set(range(0x7d8, 0x7e0))
        sheet[0x7d8 - 512:0x7e0 - 512] = [t.ravel() for t in run[1]]
    if split:
        reserve.add(1024)                                           # the second layer's empty tile

    def row(key):
        if key not in row_of:
            row_of[key] = len(rows)
            rows.append([(recolour(key, k, v) if recolour else list(v)) for k, v in enumerate(colours[key[0]][key[1]])])
        return row_of[key]

    high, upper = 2048, {}

    def word(t, l=0):
        nonlocal taken, high
        if t is None:
            return 0
        if split and l:
            p, key = np.frombuffer(t[0], np.uint8).reshape(8, 8), t[1]
            for flip, q in ((0, p), (1024, p[:, ::-1]), (2048, p[::-1]), (3072, p[::-1, ::-1])):
                if q.tobytes() in upper:
                    return upper[q.tobytes()] | flip | row(key) << 12
            high -= 1
            while high in reserve:
                high -= 1
            assert high > max(1024, 512 + taken), 'too many different tiles'
            sheet[high - 512] = p.ravel()
            upper[t[0]] = high - 1024
            return upper[t[0]] | row(key) << 12
        p, key = np.frombuffer(t[0], np.uint8).reshape(8, 8), t[1]
        for flip, q in ((0, p), (1024, p[:, ::-1]), (2048, p[::-1]), (3072, p[::-1, ::-1])):
            if q.tobytes() in index:
                return index[q.tobytes()] | flip | row(key) << 12
        while 512 + taken in reserve:
            taken += 1
        assert taken < 1024, 'too many different tiles'
        sheet[taken] = p.ravel()
        index[t[0]] = taken
        taken += 1
        return index[t[0]] | row(key) << 12

    for t in reversed(first_high): word(t, 1)                         # and of the second layer: they fill the end of the sheets
    for t in first: word(t)                                           # tiles that must stand together, as moving ones do: from the second on
    mt, find = [(0, 0, 0, 0)], {(0, 0, 0, 0): 0}

    def square(q):
        if q not in find:
            find[q] = len(mt)
            mt.append(q)
        return find[q]

    art = [np.zeros((c.h, c.w), int) for _ in range(3)]
    for l in range(2):
        for z in range(c.h):
            for x in range(c.w):
                art[l][z, x] = square(tuple(word(c.tiles[l][z * 2 + j, x * 2 + i], l) for j in (0, 1) for i in (0, 1)))
    if sea:
        s, l = sea
        for z in range(c.h):
            for x in range(c.w):
                q = []
                for e in s.metatiles[int(s.art[l][z % 4, x % 4 + 4])]:
                    at = s.header[7 + l] * 512 + (e & 1023)
                    assert at in reserve, hex(at)
                    q.append((at - 1024) | (e & 0xc00) | row((s.n, e >> 12)) << 12)
                if run and run[0][z, x]:
                    q = [(0x7d8 - 1024 + (z % 2 * 2 + j) * 2 + i) | q[0] & 0xf000 for j in (0, 1) for i in (0, 1)]
                art[2][z, x] = square(tuple(q))
        w, px = s.sheet[2]
        for at in reserve & set(range(0x7e0, 0x7e8)):
            k = at - 1536
            sheet[at - 512] = [px[(k // 32 * 8 + j) * w + k % 32 * 8 + i] for j in range(8) for i in range(8)]
    assert len(rows) <= 14, ('palette rows', len(rows))
    kinds = sorted({s for r in c.shape for s in r} | {(0, 0, 0, 0)})
    g = [[[0, 255, 0] for _ in range(c.w * (1 if seen else 2))] for _ in range(c.h * (1 if seen else 2))]
    for l, (ox, oz) in enumerate(((0, 0),) if seen else ((0, 0), (c.w, 0), (0, c.h))):
        for z in range(c.h):
            for x in range(c.w):
                g[z + oz][x + ox][0] = int(art[l][z, x])
    for z in range(c.h):
        for x in range(c.w):
            g[z][x][1:] = [int(c.event[z, x]), kinds.index(c.shape[z][x])]
    (out / 'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n' + ''.join(' '.join('%x:%x:%x' % tuple(v) for v in r) + '\n' for r in g))
    (out / 'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n' + ''.join('\t'.join('0x%x' % v for v in m) + '\n' for m in mt))
    (out / 'shapes.tsv').write_text('shape:u8\theight0:u8\theight1:u8\theight2:u8\n' + ''.join('\t'.join(map(str, k)) + '\n' for k in kinds))
    p = Place.__new__(Place)
    p.colours = np.array(rows + [[[0, 0, 0]] * 16] * (14 - len(rows)))
    p.save_art(out, [sheet[k:k + 512] for k in (0, 512, 1024)], sources[-1].files[4])
    p.header, p.w, p.h = [0, 0, 0, 0, 2, 1, 3, 1, 2 if split else 1, 2, 0, 0], c.w, c.h
    if seen: p.w, p.h = seen
    p.write_source(out, folder, label, note, label, None, anims)
    if seen:
        q = out / 'map.s'; t = q.read_text(); a, b = f'map_layer {2 * p.w}, 0,', f'map_layer 0, {2 * p.h},'; assert a in t and b in t; q.write_text(t.replace(a, f'map_layer {2 * c.w}, 0,').replace(b, f'map_layer {2 * c.w}, 0,'))
    return dict(tiles=taken + 2048 - high, palettes=len(rows), squares=len(mt), shapes=len(kinds))


def pixels(t):
    """A tile's colours, and where it is open."""
    p = np.frombuffer(t[0], np.uint8).reshape(8, 8)
    return p


def lay_ground(c, plan, sources, kind, seed=7, rounds=3, steps=300, cache=None):
    """Lay layer 0 to follow `plan` (a kind of ground per pixel) with tiles that sat beside each other in the sources.

    `kind(t)` gives each pixel's ground (0..n-1), or -1 where the tile shows anything else.
    """
    n_kinds = int(plan.max()) + 1
    rs = np.random.RandomState(seed)
    look = {None: np.zeros((8, 8), int)}
    grids = []
    for s in sources:
        g = [[s.tile(0, x, z) for x in range(s.extent[0], s.extent[2])] for z in range(s.extent[1], s.extent[3])]
        grids.append(g)
        for r in g:
            for t in r:
                if t not in look:
                    look[t] = kind(t)
    keep = [t for t, k in look.items() if (k < 0).mean() < .03]
    at = {t: i for i, t in enumerate(keep)}
    n = len(keep)
    if cache and cache.exists():                                      # delete the file after changing the plan
        for z, r in enumerate(np.load(cache)):
            for x, k in enumerate(r):
                c.tiles[0][z, x] = keep[k]
        return
    share = np.array([[(look[t] == k).mean() for k in range(n_kinds)] for t in keep])
    edge = lambda t, a: look[t][a]
    across, down = np.zeros((n, n), bool), np.zeros((n, n), bool)
    for g in grids:
        for z in range(len(g)):
            for x in range(len(g[0])):
                a = at.get(g[z][x])
                if a is None:
                    continue
                if x + 1 < len(g[0]) and g[z][x + 1] in at:
                    across[a, at[g[z][x + 1]]] = True
                if z + 1 < len(g) and g[z + 1][x] in at:
                    down[a, at[g[z + 1][x]]] = True
    R, L = np.array([look[t][:, 7] for t in keep]), np.array([look[t][:, 0] for t in keep])
    B, T = np.array([look[t][7] for t in keep]), np.array([look[t][0] for t in keep])
    H = np.where(across, 0, 4. + 2.2 * (R[:, None] != L[None]).sum(-1))
    V = np.where(down, 0, 4. + 2.2 * (B[:, None] != T[None]).sum(-1))
    rows, cols = c.h * 2, c.w * 2
    want = np.stack([(plan == k).reshape(rows, 8, cols, 8).mean((1, 3)) for k in range(n_kinds)], -1)
    unit = ((want[:, :, None] - share[None, None]) ** 2).sum(-1) * 20
    pad = np.zeros((1, n))
    HL, HR, VT, VB = np.vstack([H, pad]), np.vstack([H.T, pad]), np.vstack([V, pad]), np.vstack([V.T, pad])

    def cost(cur):
        q = np.full((rows + 2, cols + 2), n)
        q[1:-1, 1:-1] = cur
        return unit + HL[q[1:-1, :-2]] + HR[q[1:-1, 2:]] + VT[q[:-2, 1:-1]] + VB[q[2:, 1:-1]]

    zz, xx = np.mgrid[0:rows, 0:cols]
    best = None
    for _ in range(rounds):
        cur = np.argmin(unit + rs.rand(rows, cols, n) * .5, -1)
        for step in range(steps):
            heat = 9 * (1 - step / steps) ** 2
            for side in (0, 1):
                e = cost(cur)
                if heat > .05:
                    e -= heat * rs.gumbel(size=e.shape) * .5
                m = (zz + xx) % 2 == side
                cur[m] = np.argmin(e, -1)[m]
        total = cost(cur)[zz, xx, cur].sum()
        if best is None or total < best[0]:
            best = (total, cur.copy())
    print('ground', n, 'tiles, cost', round(best[0]))
    for z in range(rows):
        for x in range(cols):
            c.tiles[0][z, x] = keep[best[1][z, x]]
    if cache:
        np.save(cache, best[1].astype(np.uint16))
