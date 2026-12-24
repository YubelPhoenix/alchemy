"""Worldforge coastline and terrain tiling from native TBS world metatiles.

The old per-cell chooser matched each 32 px cell alone, so neighbours disagreed:
fragmented sand, broken surf, rectangular seams and split trees. Here every cell
choice is scored by (a) how well its collision matches the target terrain and
(b) whether each join with its four neighbours occurs in the vanilla world. Joins
never seen in vanilla cost more than any plausible mismatch, so the result is
built from native pairs, the way the cave layer engine builds walls.
"""
import numpy as np
from scipy.ndimage import (binary_closing, binary_opening, distance_transform_edt,
                           label, binary_fill_holes)
from canon import CELL
from place import K

WATER, PLAIN, FOREST, MOUNTAIN = range(4)
OCEAN = 0          # lower word of open sea
EMPTY_UP = 0xc80   # empty upper layer
# Cost of drawing class j where class i was wanted (rows: target).
MISMATCH = np.array([[0, 6, 6, 6],
                     [6, 0, 1, 2],
                     [6, 1, 0, 2],
                     [6, 2, 2, 0]], float)
JOIN_PENALTY = 60.0


def collision_class(v):
    c = np.full(v.shape, PLAIN, np.uint8)
    c[np.isin(v, (1, 2, 3, 4, 6))] = WATER
    c[v == 9] = FOREST
    c[np.isin(v, (14, 15))] = MOUNTAIN
    return c


BANDS = 4  # signed distance to the coast, in cells, clipped to [-BANDS, BANDS]


def coast_bands(water):
    """Signed cell distance to the coast: negative at sea, positive on land."""
    return np.clip(np.where(water, -distance_transform_edt(water), distance_transform_edt(~water)),
                   -BANDS, BANDS).round().astype(int)


class NativeModel:
    """The vanilla world's (lower, upper) cell stacks: their collision, art edges,
    which stacks sit side by side, and how far from the coast each is used."""

    def __init__(self, t, min_uses=2):
        lo = np.array([[t.cell(x, z, 0) for x in range(0, 8192, CELL)] for z in range(0, 8192, CELL)], np.int64)
        up = np.array([[t.cell(x, z, 1) for x in range(0, 8192, CELL)] for z in range(0, 8192, CELL)], np.int64)
        self.vanilla = (lo, up)
        key = lo << 20 | up
        keys, inv, counts = np.unique(key, return_inverse=True, return_counts=True)
        inv = inv.reshape(key.shape)
        keep = counts >= min_uses
        remap = np.full(len(keys), -1)
        remap[keep] = np.arange(keep.sum())
        ix = remap[inv]
        self.lo, self.up = keys[keep] >> 20, keys[keep] & 0xfffff
        k = len(self.lo)
        self.index = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(self.lo, self.up))}
        self.ocean = self.index[(OCEAN, EMPTY_UP)]
        self.h = np.zeros((k, k), bool)
        self.v = np.zeros((k, k), bool)
        for arr, a, b in ((self.h, ix[:, :-1], ix[:, 1:]), (self.v, ix[:-1], ix[1:])):
            m = (a >= 0) & (b >= 0)
            arr[a[m], b[m]] = True
        low_bank, upper_bank = self.collision_banks(t)
        ups = upper_bank[self.up & 0xffff]
        lows = low_bank[self.lo & 0xffff]
        self.collision = np.where(ups, ups, np.where(lows, lows, 7))
        self.classes = collision_class(self.collision)
        # Art edges for continuity of joins nobody has seen in vanilla.
        rgb = self.art(t)
        self.edge = {s: rgb[sl].reshape(k, -1).astype(np.float32) for s, sl in
                     (('l', np.s_[:, :, :2]), ('r', np.s_[:, :, -2:]), ('t', np.s_[:, :2, :]), ('b', np.s_[:, -2:, :]))}
        # Where each stack is used relative to the coast.
        vwater = (collision_class(self._vanilla_collision(t, lo, up)) == WATER).reshape(256, 8, 256, 8).mean((1, 3)) > 0.5
        band = coast_bands(vwater) + BANDS
        hist = np.ones((k, 2 * BANDS + 1))
        m = ix >= 0
        np.add.at(hist, (ix[m], band[m]), 1)
        # Inland distance beyond two cells says nothing about a stack: merge those bins.
        hist[:, BANDS + 2] += hist[:, BANDS + 3:].sum(1)
        hist[:, BANDS + 3:] = hist[:, [BANDS + 2]]
        self.band_cost = -np.log(hist / hist.sum(1, keepdims=True))

    @staticmethod
    def collision_banks(t):
        # The world engine has distinct lower and upper collision banks.
        # Match naval_landmass.raster, including the zero-to-grass fallback.
        tiles = np.asarray(t.tiles, dtype=np.uint8)
        meta = np.asarray(t.metatiles, dtype=np.int32)
        return [tiles[meta + layer * 256].reshape(-1, 2, 2, 4, 4)
                .transpose(0, 1, 3, 2, 4).reshape(-1, 8, 8) for layer in (0, 1)]

    @staticmethod
    def _vanilla_collision(t, lo, up):
        low, high = NativeModel.collision_banks(t)
        a, b = low[lo & 0xffff], high[up & 0xffff]
        c = np.where(b, b, np.where(a, a, 7))                 # 256 256 8 8
        return c.transpose(0, 2, 1, 3).reshape(2048, 2048)

    def art(self, t):
        from PIL import Image
        from naval_continents import ROOT, ART
        banks = [np.array(Image.open(ROOT / ART / f'tiles_{s}.png')) for s in ('a', 'b', 'lower_c', 'lower_d')]
        palette = np.array(Image.open(ROOT / ART / 'palette_a.png').getpalette(), np.uint8).reshape(-1, 3)
        ts = np.concatenate([b.reshape(8, 8, 16, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8) for b in banks])
        met = np.asarray(t.metatiles)
        sheets = [ts[met + 256 * layer].reshape(-1, 2, 2, 8, 8).transpose(0, 1, 3, 2, 4).reshape(-1, 16, 16)
                  for layer in (0, 1)]
        a, b = sheets[0][self.lo & 0xffff], sheets[1][self.up & 0xffff]
        return palette[np.where(b, b, a)].astype(np.float32) / 255

    def join_costs(self, penalty):
        """K x K costs for horizontal and vertical joins: 0 when vanilla has the
        pair, else the art discontinuity across the edge (capped at penalty)."""
        def dist(a, b):
            d = (a * a).sum(1)[:, None] + (b * b).sum(1)[None] - 2 * a @ b.T
            return np.sqrt(np.maximum(d, 0) / a.shape[1])
        h = np.minimum(penalty, penalty * 4 * dist(self.edge['r'], self.edge['l']) + penalty / 4)
        v = np.minimum(penalty, penalty * 4 * dist(self.edge['b'], self.edge['t']) + penalty / 4)
        h[self.h] = 0
        v[self.v] = 0
        return h.astype(np.float32), v.astype(np.float32)


def target_classes(lm, min_cells=4):
    """Clean a landmass into per-sample target classes a native tileset can draw:
    no spits or channels thinner than a cell, no specks or pinholes."""
    disk = np.ones((K, K), bool)
    land = binary_closing(binary_opening(lm.land, disk), disk)
    comp, n = label(land)
    sizes = np.bincount(comp.ravel())
    sizes[0] = 0
    land = sizes[comp] >= min_cells * K * K
    holes = binary_fill_holes(land) & ~land
    hc, _ = label(holes)
    hs = np.bincount(hc.ravel())
    hs[0] = 0
    land |= (hs[hc] > 0) & (hs[hc] < min_cells * K * K)
    inland = distance_transform_edt(land) * 4 > 3 * CELL
    out = np.where(land, PLAIN, WATER).astype(np.uint8)
    mt = binary_opening(lm.mountain & inland, disk)
    fo = binary_opening(lm.forest & inland & ~mt, disk)
    out[fo] = FOREST
    out[mt] = MOUNTAIN
    return out


def tile(model, target, rounds=4, seed=0, band_weight=3.0, noise=0.5, candidates=48):
    """Choose a (lower, upper) stack for every cell of `target` (samples, a
    multiple of 8 each way). Cells outside the region are open ocean.
    Returns (lower[hc, wc], upper[hc, wc])."""
    h, w = target.shape[0] // K, target.shape[1] // K
    tgt = target.reshape(h, K, w, K).transpose(0, 2, 1, 3).reshape(h * w, -1)
    weight = np.ones((K, K))
    weight[[0, -1], :] = 2
    weight[:, [0, -1]] = 2
    k = len(model.lo)
    onehot = np.eye(4, dtype=np.float32)[model.classes]                  # k 8 8 4
    unary = np.zeros((h * w, k), np.float32)
    for i in range(4):
        cost_i = (onehot @ MISMATCH[i].astype(np.float32) * weight).reshape(k, -1)
        unary += (tgt == i).astype(np.float32) @ cost_i.T
    water = (tgt == WATER).mean(1).reshape(h, w) > 0.5
    unary += band_weight * model.band_cost[:, (coast_bands(np.pad(water, 6, constant_values=True))[6:-6, 6:-6] + BANDS).ravel()].T
    unary += np.random.default_rng(seed).random(unary.shape, dtype=np.float32) * noise
    unary = unary.reshape(h, w, k)
    nh, nv = model.join_costs(JOIN_PENALTY)
    m = min(candidates, k)
    cand = np.argpartition(unary, m - 1, axis=-1)[..., :m]                  # h w m
    cu = np.take_along_axis(unary, cand, -1)
    cur = np.take_along_axis(cand, cu.argmin(-1)[..., None], -1)[..., 0]
    ocean = model.ocean

    def line(costs, ids, before, after, pair):
        """Viterbi along one line: costs[n, m], ids[n, m], fixed ends, pair[k, k]."""
        n = len(ids)
        acc = costs[0] + pair[before, ids[0]]
        back = []
        for i in range(1, n):
            step = acc[:, None] + pair[ids[i - 1][:, None], ids[i][None]]
            back.append(step.argmin(0))
            acc = step.min(0) + costs[i]
        acc = acc + pair[ids[-1], after]
        j = int(acc.argmin())
        out = [ids[-1][j]]
        for i in range(n - 2, -1, -1):
            j = back[i][j]
            out.append(ids[i][j])
        return np.array(out[::-1])

    for _ in range(rounds):
        old = cur.copy()
        pad = np.pad(cur, 1, constant_values=ocean)
        for z in range(h):
            extra = nv[pad[z, 1:-1][:, None], cand[z]] + nv[cand[z], pad[z + 2, 1:-1][:, None]]
            cur[z] = line(cu[z] + extra, cand[z], ocean, ocean, nh)
            pad[z + 1, 1:-1] = cur[z]
        for x in range(w):
            extra = nh[pad[1:-1, x][:, None], cand[:, x]] + nh[cand[:, x], pad[1:-1, x + 2][:, None]]
            cur[:, x] = line(cu[:, x] + extra, cand[:, x], ocean, ocean, nv)
            pad[1:-1, x + 1] = cur[:, x]
        if (old == cur).all():
            break
    return model.lo[cur], model.up[cur]


def edits_for(lower, upper, x0, z0, old_cell):
    """[x, z, layer, old, new] rows; old_cell(x, z, l) reads the current world."""
    rows = []
    for iz in range(lower.shape[0]):
        for ix in range(lower.shape[1]):
            x, z = x0 + ix * CELL, z0 + iz * CELL
            for layer, new in ((0, int(lower[iz, ix])), (1, int(upper[iz, ix]))):
                old = old_cell(x, z, layer)
                if old != new:
                    rows.append([x, z, layer, old, new])
    return rows


def render_words(t, lo, up=None, scale=2):
    """Full-resolution picture of lower/upper word grids (16 px per cell at scale 1
    is the world map's own half-resolution sheet; scale 2 gives 32 px cells)."""
    from PIL import Image
    from naval_continents import ROOT, ART
    banks = [np.array(Image.open(ROOT / ART / f'tiles_{s}.png')) for s in ('a', 'b', 'lower_c', 'lower_d')]
    palette = np.array(Image.open(ROOT / ART / 'palette_a.png').getpalette(), np.uint8).reshape(-1, 3)
    ts = np.concatenate([b.reshape(8, 8, 16, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8) for b in banks])
    met = np.asarray(t.metatiles)
    sheets = [ts[met + 256 * layer].reshape(-1, 2, 2, 8, 8).transpose(0, 1, 3, 2, 4).reshape(-1, 16, 16)
              for layer in (0, 1)]
    up = np.full(lo.shape, EMPTY_UP) if up is None else up
    a = sheets[0][lo & 0xffff]
    b = sheets[1][up & 0xffff]
    im = np.where(b, b, a).transpose(0, 2, 1, 3).reshape(lo.shape[0] * 16, lo.shape[1] * 16)
    pic = Image.fromarray(palette[im])
    return pic.resize((pic.width * scale // 2 * 2, pic.height * scale // 2 * 2), Image.Resampling.NEAREST) if scale != 1 else pic
