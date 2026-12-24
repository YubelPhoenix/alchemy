"""Angara reference model: native terrain as geography, measured from the vanilla TBS world map.

Every authentic Angara cell (32 px) gets a geographic class from its own context, never from a guess about the
stack: collision says water, forest, mountain or walkable ground; the ocean connection separates sea from
rivers and lakes; distance to the sea separates shallows from open water and beaches from inland sand; art colour
separates grass, tan paths and orange dirt. The model then learns, from Angara only:

  * which native (lower, upper) stacks draw each class, and how often (P(stack | class));
  * which stacks sit side by side (the only joins the tiler may use for free);
  * the proportions of the land (mountain, forest, grass, paths, rivers, beaches), beach depth, how much of the
    land the upper graphics layer covers, and how mountains and forests are shaped.

Placeholder fills west of Angara (uniform grey 0x1d9 and green 0x1b rectangles in unfinished blocks) and the
detached north-west fragment are excluded, so their cheap uniform stacks can never be chosen.
"""
import numpy as np
from scipy.ndimage import label, distance_transform_edt, binary_dilation, uniform_filter

from canon import CELL

EMPTY_UP = 0xc80
CLASSES = ('ocean', 'shallows', 'river', 'lake', 'beach', 'sand', 'grass', 'path', 'dirt', 'forest',
           'mountain', 'bridge', 'snow')
(OCEAN, SHALLOWS, RIVER, LAKE, BEACH, SAND, GRASS, PATH, DIRT, FOREST, MOUNTAIN, BRIDGE, SNOW) = range(len(CLASSES))
WATERS = (OCEAN, SHALLOWS, RIVER, LAKE)
LANDS = (BEACH, SAND, GRASS, PATH, DIRT, FOREST, MOUNTAIN, BRIDGE, SNOW)
PLACEHOLDER = (0x1d9, 0x1b)
ANGARA = (118, 0, 256, 128)          # cells: x0, z0, x1, z1 of the authored Angara/Gondowan block
SHALLOW_CELLS = 3                    # sea within this many cells of land is shallows/surf
BEACH_CELLS = 3                      # sand within this many cells of the sea is beach


def cell_collision(t, lo, up):
    from coast import NativeModel
    low, high = NativeModel.collision_banks(t)
    a, b = low[lo & 0xffff], high[up & 0xffff]
    return np.where(b, b, np.where(a, a, 7))                                            # h w 8 8


def stack_art(t, lo, up):
    """Mean RGB (0-1) of each cell's 16 px art."""
    from PIL import Image
    from naval_continents import ROOT, ART
    banks = [np.array(Image.open(ROOT / ART / f'tiles_{s}.png')) for s in ('a', 'b', 'lower_c', 'lower_d')]
    palette = np.array(Image.open(ROOT / ART / 'palette_a.png').getpalette(), np.uint8).reshape(-1, 3)
    ts = np.concatenate([b.reshape(8, 8, 16, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8) for b in banks])
    met = np.asarray(t.metatiles)
    sheets = [ts[met + 256 * layer].reshape(-1, 2, 2, 8, 8).transpose(0, 1, 3, 2, 4).reshape(-1, 16, 16)
              for layer in (0, 1)]
    a, b = sheets[0][lo & 0xffff], sheets[1][up & 0xffff]
    return palette[np.where(b, b, a)].reshape(*lo.shape, -1, 3).mean(-2) / 255


def stack_pixels(t, lo, up):
    """16x16 RGB art (0-1) of each (lower, upper) word pair."""
    from PIL import Image
    from naval_continents import ROOT, ART
    banks = [np.array(Image.open(ROOT / ART / f'tiles_{s}.png')) for s in ('a', 'b', 'lower_c', 'lower_d')]
    palette = np.array(Image.open(ROOT / ART / 'palette_a.png').getpalette(), np.uint8).reshape(-1, 3)
    ts = np.concatenate([b.reshape(8, 8, 16, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8) for b in banks])
    met = np.asarray(t.metatiles)
    sheets = [ts[met + 256 * layer].reshape(-1, 2, 2, 8, 8).transpose(0, 1, 3, 2, 4).reshape(-1, 16, 16)
              for layer in (0, 1)]
    a, b = sheets[0][np.asarray(lo) & 0xffff], sheets[1][np.asarray(up) & 0xffff]
    return palette[np.where(b, b, a)].astype(np.float32) / 255


def classify(t, lo, up, region=None):
    """Geographic class of every cell of a (lower, upper) word grid, from its own context."""
    col = cell_collision(t, lo, up).reshape(*lo.shape, -1)
    water = np.isin(col, (1, 2, 3, 4, 6)).mean(-1) > 0.5
    forest = (col == 9).mean(-1) > 0.4
    mountain = np.isin(col, (14, 15)).mean(-1) > 0.4
    rgb = stack_art(t, lo, up)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    cls = np.full(lo.shape, GRASS, np.uint8)
    # Water: connected to the open edge of the grid = sea; enclosed = river or lake.
    wc, _ = label(water)
    edge = set(np.unique(np.concatenate([wc[0], wc[-1], wc[:, 0], wc[:, -1]]))) - {0}
    sea = np.isin(wc, list(edge))
    inland = water & ~sea
    ic, n = label(inland)
    sizes = np.bincount(ic.ravel())
    sizes[0] = 0
    # A lake is a broad body: it has cells with water on every side for at least two cells.
    core = distance_transform_edt(inland) >= 2.5
    lake_ids = set(np.unique(ic[core])) - {0}
    cls[inland] = RIVER
    cls[np.isin(ic, list(lake_ids)) & inland] = LAKE
    land = ~water
    dland = distance_transform_edt(~land)
    cls[sea] = np.where(dland[sea] <= SHALLOW_CELLS, SHALLOWS, OCEAN)
    dsea = distance_transform_edt(~sea)
    walk = land & ~forest & ~mountain
    sandy = walk & (r > 0.78) & (g > 0.72) & (b < 0.66)
    snowy = walk & (r > 0.85) & (g > 0.85) & (b > 0.85)
    dirty = walk & (r > 0.6) & (g < 0.62) & (r - g > 0.12)
    sc, _ = label(sandy)
    ss = np.bincount(sc.ravel())
    ss[0] = 0
    big_sand = (ss[sc] >= 30) & sandy
    cls[walk & sandy] = PATH
    cls[big_sand] = SAND
    cls[sandy & (dsea <= BEACH_CELLS)] = BEACH
    cls[dirty] = DIRT
    cls[snowy] = SNOW
    cls[forest & land] = FOREST
    cls[mountain & land] = MOUNTAIN
    # A walkable cell with river on two opposite sides is a bridge or ford.
    riv = np.isin(cls, (RIVER, LAKE))
    p = np.pad(riv, 1)
    across = (p[1:-1, :-2] & p[1:-1, 2:]) | (p[:-2, 1:-1] & p[2:, 1:-1])
    cls[walk & across & ~sandy] = BRIDGE
    return cls


class Angara:
    """Native statistics of authentic Angara. Build once (a few seconds) and pickle."""

    def __init__(self, t, model):
        lo, up = model.vanilla   # NativeModel only supplies the decoded vanilla grids
        self._terrain = t
        x0, z0, x1, z1 = ANGARA
        self.lo_grid, self.up_grid = lo[z0:z1, x0:x1], up[z0:z1, x0:x1]
        lo_a, up_a = self.lo_grid, self.up_grid
        fill = np.isin(lo_a, PLACEHOLDER) & (up_a == EMPTY_UP)
        # Placeholder rectangles: large uniform fills; keep isolated legitimate uses of those words.
        fc, _ = label(fill)
        fs = np.bincount(fc.ravel())
        fs[0] = 0
        bad = binary_dilation((fs[fc] >= 40) & fill, iterations=2)
        self.authentic = ~bad
        self.cls = classify(t, lo_a, up_a)
        self.cls_plain = self.cls.copy()
        # Angara's own stack vocabulary: every (lower, upper) pair used in authentic cells, once is enough.
        key = lo_a.astype(np.int64) << 20 | up_a
        keys, inv = np.unique(np.where(self.authentic, key, -1), return_inverse=True)
        inv = inv.reshape(key.shape)
        if keys[0] == -1:
            keys, inv = keys[1:], inv - 1
        self.lo, self.up = keys >> 20, keys & 0xfffff
        self.k = len(keys)
        ix = np.where(self.authentic, inv, -1)
        self.ix = ix
        self.index = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(self.lo, self.up))}
        self.ocean = self.index[(0, EMPTY_UP)]
        ok = self.authentic & (ix >= 0)
        n = len(CLASSES)
        self.count = np.zeros((n, self.k))
        np.add.at(self.count, (self.cls[ok], ix[ok]), 1)
        # Native joins, Angara only.
        self.h = np.zeros((self.k, self.k), bool)
        self.v = np.zeros((self.k, self.k), bool)
        for arr, a, b, oa, ob in ((self.h, ix[:, :-1], ix[:, 1:], ok[:, :-1], ok[:, 1:]),
                                  (self.v, ix[:-1], ix[1:], ok[:-1], ok[1:])):
            m = oa & ob & (a >= 0) & (b >= 0)
            arr[a[m], b[m]] = True
        # Class adjacency: which classes touch natively (the synthesizer must only create these borders).
        self.class_adj = np.zeros((n, n), int)
        for a, b, oa, ob in ((self.cls[:, :-1], self.cls[:, 1:], ok[:, :-1], ok[:, 1:]),
                             (self.cls[:-1], self.cls[1:], ok[:-1], ok[1:])):
            m = oa & ob
            np.add.at(self.class_adj, (a[m], b[m]), 1)
            np.add.at(self.class_adj, (b[m], a[m]), 1)
        self.used = self.count.sum(0) > 0
        # Art edges (2 px) of every stack, for seams between copied patches.
        px = stack_pixels(t, self.lo, self.up)
        self.desc = px.reshape(self.k, 4, 4, 4, 4, 3).mean((2, 4)).reshape(self.k, -1)   # 4x4 colour layout
        self.edge = {'l': px[:, :, :2].reshape(self.k, -1), 'r': px[:, :, -2:].reshape(self.k, -1),
                     't': px[:, :2, :].reshape(self.k, -1), 'b': px[:, -2:, :].reshape(self.k, -1)}
        # Detail: distinct art in each 5x5 window. Flat windows (unfinished fills, featureless plains) are not
        # Angara's standard and are never copied, except open water.
        from numpy.lib.stride_tricks import sliding_window_view as win
        art = np.where(self.authentic, (self.lo_grid & 0xffff) << 16 | (self.up_grid & 0xffff), -1)
        wv = win(np.pad(art, 2, constant_values=-1), (5, 5)).reshape(*art.shape, 25)
        srt = np.sort(wv, -1)
        self.detail = (np.diff(srt, axis=-1) != 0).sum(-1) + 1
        self.stats = self._stats(ok)

    def _stats(self, ok):
        cls = self.cls
        land = ok & np.isin(cls, LANDS)
        lands = land.sum()
        frac = {CLASSES[c]: round(float(((cls == c) & land).sum() / lands), 4) for c in LANDS}
        frac['river_and_lake_per_land'] = round(float((ok & np.isin(cls, (RIVER, LAKE))).sum() / lands), 4)
        # Beach depth: for each beach cell, its distance to the sea; report the distribution of maxima along coast.
        sea = np.isin(cls, (OCEAN, SHALLOWS))
        dsea = distance_transform_edt(~sea)
        beach = (cls == BEACH) & ok
        depth = np.bincount(np.clip(dsea[beach].round().astype(int), 0, 8), minlength=9)
        coast = land & (dsea <= 1.5)
        beach_coast = round(float((coast & (cls == BEACH)).sum() / max(coast.sum(), 1)), 4)
        # Upper layer coverage per class (share of cells whose upper word is not empty).
        upper = (self.up_grid != EMPTY_UP) & ok
        up_share = {CLASSES[c]: round(float((upper & (cls == c)).sum() / max(((cls == c) & ok).sum(), 1)), 3)
                    for c in range(len(CLASSES)) if ((cls == c) & ok).sum()}
        up_land = round(float((upper & land).sum() / lands), 4)
        # Shape: mountain components (ranges) and how elongated/branched they are; forest patches and clearings.
        mt = (cls == MOUNTAIN) & ok
        mc, nm = label(mt, structure=np.ones((3, 3)))
        msz = np.bincount(mc.ravel())[1:]
        fo = (cls == FOREST) & ok
        fc, nf = label(fo)
        fsz = np.bincount(fc.ravel())[1:]
        perim = (fo & ~binary_dilation(~fo) if False else fo & binary_dilation(~fo)).sum()
        return dict(land_cells=int(lands), class_share_of_land=frac, beach_depth_hist=depth.tolist(),
                    coast_share_beach=beach_coast, upper_layer_share_of_land=up_land, upper_layer_share_by_class=up_share,
                    mountain_ranges=int(nm), mountain_largest=int(msz.max()) if nm else 0,
                    mountain_median_size=float(np.median(msz)) if nm else 0,
                    forest_patches=int(nf), forest_median_size=float(np.median(fsz)) if nf else 0,
                    forest_edge_share=round(float(perim / max(fo.sum(), 1)), 3),
                    stacks_used=int(self.used.sum()),
                    native_joins=int(self.h.sum() + self.v.sum()))

    def unary(self, smooth=0.05):
        """-log P(stack | class) for every class, with unseen stacks very expensive."""
        c = self.count + smooth * (self.count.sum(1, keepdims=True) > 0) / self.k
        p = c / np.maximum(c.sum(1, keepdims=True), 1e-9)
        return -np.log(np.maximum(p, 1e-12)).astype(np.float32)
