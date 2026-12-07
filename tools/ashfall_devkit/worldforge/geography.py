"""Worldforge geography: believable continental terrain on a landmass, then native Angara tiling.

1. `synthesize` turns a land mask (32 px cells) into a geographic class map that works as a system:
   * mountain ranges from ridged noise: connected, branching chains of peaks with passes and valleys, kept off
     the coast, biased by the design's mountain hint and sized to Angara's share of land;
   * an elevation field (distance from the sea, ranges, noise); rivers trace downhill from sources below the
     ranges to the sea through a pit-free drainage map, join as tributaries, and can pass through a lake;
   * woodland from two noise scales (irregular edges), favouring foothills, with clearings;
   * beaches with real length and depth (beach at the waterline, sand behind it, then grass);
   * regional paths: least-cost routes linking landings and the interior, bridging rivers where they cross.
2. `tile` draws the class map with native Angara stacks, texture-by-numbers: each cell's candidates are the
   stacks Angara uses in the same 3x3 class context (backing off to smaller contexts), and rows and columns are
   solved exactly (Viterbi) so neighbours join the way Angara's own stacks join.

Everything is seeded and reproducible. Nothing here edits games/.
"""
import heapq
import numpy as np
from scipy.ndimage import (distance_transform_edt, label, zoom, binary_dilation, binary_opening,
                           binary_closing, binary_fill_holes)

from native import (CLASSES, OCEAN, SHALLOWS, RIVER, LAKE, BEACH, SAND, GRASS, PATH, DIRT, FOREST, MOUNTAIN,
                    BRIDGE, SNOW, WATERS, LANDS, SHALLOW_CELLS)

# Shares of land, measured from Angara (native.Angara.stats) unless the design asks otherwise.
DEFAULTS = dict(mountain=0.24, forest=0.16, clearing=0.12, beach_coast=0.65, beach_depth=(2, 4),
                river_per_land=0.06, lakes=1, paths=4, seed=0)


def noise(shape, scale, seed, octaves=3):
    """Smooth fractal noise in [-1, 1]: bicubic-upsampled random grids, `scale` cells per feature."""
    rng = np.random.default_rng(seed)
    h, w = shape
    out = np.zeros(shape)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(scale / 2 ** o, 1.5)
        gh, gw = int(np.ceil(h / s)) + 3, int(np.ceil(w / s)) + 3
        g = rng.standard_normal((gh, gw))
        up = zoom(g, s, order=3)[:h, :w]
        out += amp * up
        tot += amp
        amp *= 0.5
    out /= tot
    return np.clip(out / (np.abs(out).max() + 1e-9), -1, 1)


def _quantile_mask(score, where, share):
    if share <= 0 or not where.any():
        return np.zeros_like(where)
    thr = np.quantile(score[where], 1 - share)
    return where & (score >= thr)


def _drop_small(mask, min_cells, structure=None):
    c, n = label(mask, structure=structure)
    s = np.bincount(c.ravel())
    s[0] = 0
    return s[c] >= min_cells


def _flood(cost, sources):
    """Priority flood from `sources` over finite-cost cells: returns accumulated cost and the downstream parent."""
    h, w = cost.shape
    acc = np.full((h, w), np.inf)
    parent = np.full((h, w, 2), -1, int)
    pq = []
    for z, x in zip(*np.where(sources)):
        acc[z, x] = 0
        heapq.heappush(pq, (0.0, z, x))
    while pq:
        a, z, x = heapq.heappop(pq)
        if a > acc[z, x]:
            continue
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nz, nx = z + dz, x + dx
            if 0 <= nz < h and 0 <= nx < w and np.isfinite(cost[nz, nx]):
                na = a + cost[nz, nx]
                if na < acc[nz, nx]:
                    acc[nz, nx] = na
                    parent[nz, nx] = (z, x)
                    heapq.heappush(pq, (na, nz, nx))
    return acc, parent


def synthesize(land, mountain_hint=None, forest_hint=None, **kw):
    """Geographic class map (uint8, CLASSES) for a boolean land mask of 32 px cells."""
    p = dict(DEFAULTS, **kw)
    seed = p['seed']
    rng = np.random.default_rng(seed)
    h, w = land.shape
    land = binary_fill_holes(land) & land | land
    cls = np.full((h, w), OCEAN, np.uint8)
    dsea = distance_transform_edt(land)
    dland = distance_transform_edt(~land)
    cls[~land & (dland <= SHALLOW_CELLS)] = SHALLOWS
    cls[land] = GRASS
    n_land = land.sum()
    mh = np.zeros_like(land) if mountain_hint is None else mountain_hint
    fh = np.zeros_like(land) if forest_hint is None else forest_hint

    # -- mountain ranges -------------------------------------------------------------------------------------
    base = noise((h, w), 14, seed + 1)
    ridge = (1 - np.abs(base)) ** 2.2                                   # high along branching zero-lines
    ridge += 0.35 * (1 - np.abs(noise((h, w), 6, seed + 2))) ** 3        # spurs and side ridges
    passes = noise((h, w), 5, seed + 3) > 0.55                           # gaps that break ranges into chains
    inland = np.clip((dsea - 2.5) / 5, 0, 1)
    score = ridge * inland + 0.45 * mh * inland
    mt = _quantile_mask(score, land & (dsea >= 3) & ~passes, p['mountain'])
    mt = _drop_small(mt, 4, np.ones((3, 3)))
    cls[mt] = MOUNTAIN

    # -- elevation and rivers --------------------------------------------------------------------------------
    dmt = distance_transform_edt(~mt)
    elev = 0.45 * np.clip(dsea / max(dsea.max(), 1), 0, 1) + 0.4 * np.exp(-dmt / 4) + 0.15 * noise((h, w), 9, seed + 4)
    cost = np.where(land, 1 + 6 * elev, np.inf)
    cost[mt] = np.inf                                                    # rivers run between ranges, not over them
    sea = ~land
    _, parent = _flood(cost, sea & binary_dilation(land))
    rivers = np.zeros_like(land)
    target = p['river_per_land'] * n_land
    foot = land & ~mt & (dmt <= 2) & (dsea >= 6)
    cand = list(zip(*np.where(foot)))
    rng.shuffle(cand)
    for z, x in cand:
        if rivers.sum() >= target:
            break
        if rivers[max(z - 4, 0):z + 5, max(x - 4, 0):x + 5].any():
            continue                                                     # keep sources apart
        path = []
        cz, cx = z, x
        while 0 <= cz < h and 0 <= cx < w and land[cz, cx] and not rivers[cz, cx]:
            path.append((cz, cx))
            pz, px = parent[cz, cx]
            if pz < 0:
                break
            cz, cx = pz, px
        if len(path) < 6:
            continue
        for a, b in path:
            rivers[a, b] = True
    # A lake where a river crosses broad low ground far from the sea.
    lakes = np.zeros_like(land)
    for _ in range(p['lakes']):
        spots = np.argwhere(rivers & (dsea >= 7) & (dmt >= 4))
        if not len(spots):
            break
        z, x = spots[rng.integers(len(spots))]
        rz, rx = rng.integers(2, 4), rng.integers(3, 5)
        zz, xx = np.ogrid[:h, :w]
        blob = ((zz - z) / rz) ** 2 + ((xx - x) / rx) ** 2 + 0.35 * noise((h, w), 3, seed + 9) <= 1
        lakes |= blob & land & ~mt
    cls[rivers & ~mt] = RIVER
    cls[lakes] = LAKE

    # -- beaches ---------------------------------------------------------------------------------------------
    lo_d, hi_d = p['beach_depth']
    depth = lo_d + (hi_d - lo_d) * (noise((h, w), 10, seed + 5) + 1) / 2
    stretch = noise((h, w), 12, seed + 6)
    on_coast = _quantile_mask(stretch, land & (dsea <= 1.5), p['beach_coast'])
    beach_zone = land & binary_dilation(on_coast, iterations=hi_d) & (dsea <= depth) & ~mt & ~np.isin(cls, (RIVER, LAKE))
    cls[beach_zone & (dsea <= 1.5)] = BEACH
    cls[beach_zone & (dsea > 1.5)] = SAND

    # -- woodland --------------------------------------------------------------------------------------------
    wood = noise((h, w), 9, seed + 7) + 0.45 * noise((h, w), 3, seed + 8) + 0.5 * np.exp(-dmt / 3) * (~mt) + 0.6 * fh
    free = (cls == GRASS)
    fo = _quantile_mask(wood, free, p['forest'] / max(free.sum() / n_land, 1e-6))
    clear = noise((h, w), 2.5, seed + 10) > 1 - 2 * p['clearing']
    fo &= ~clear
    fo = _drop_small(fo, 2)
    cls[fo] = FOREST

    # -- regional paths --------------------------------------------------------------------------------------
    walk_cost = np.full((h, w), np.inf)
    walk_cost[np.isin(cls, (GRASS, SAND, BEACH))] = 1.0
    walk_cost[cls == FOREST] = 4.0
    walk_cost[np.isin(cls, (RIVER,))] = 25.0
    pts = []
    beaches = np.argwhere(cls == BEACH)
    if len(beaches):
        pts.append(tuple(beaches[rng.integers(len(beaches))]))
    interior = np.argwhere((cls == GRASS) & (dsea >= 5))
    for _ in range(max(p['paths'] - len(pts), 0)):
        if len(interior):
            pts.append(tuple(interior[rng.integers(len(interior))]))
    for a, b in zip(pts, pts[1:]):
        src = np.zeros_like(land)
        src[a] = True
        acc, par = _flood(walk_cost, src)
        if not np.isfinite(acc[b]):
            continue
        z, x = b
        while (z, x) != a:
            if cls[z, x] == RIVER:
                cls[z, x] = BRIDGE
            elif cls[z, x] in (GRASS, FOREST):
                cls[z, x] = PATH
            z, x = par[z, x]
    return cls


def class_shares(cls):
    land = np.isin(cls, LANDS)
    n = max(land.sum(), 1)
    out = {CLASSES[c]: round(float((cls == c).sum() / n), 4) for c in LANDS}
    out['river_and_lake_per_land'] = round(float(np.isin(cls, (RIVER, LAKE)).sum() / n), 4)
    return out


# ---------------------------------------------------------------------------------------------------------------
def _class_cost():
    n = len(CLASSES)
    c = np.full((n, n), 3.0, np.float32)
    np.fill_diagonal(c, 0)
    def near(group, v):
        for a in group:
            for b in group:
                if a != b:
                    c[a, b] = min(c[a, b], v)
    near((OCEAN, SHALLOWS), 0.6)
    near((RIVER, LAKE), 0.4)
    near((BEACH, SAND), 0.3)
    near((GRASS, PATH, DIRT, BRIDGE), 0.5)
    near((GRASS, SAND), 1.2)
    near((GRASS, FOREST), 1.2)
    near((GRASS, MOUNTAIN, FOREST), 2.0)
    near((SNOW, MOUNTAIN), 1.0)
    near((RIVER, BRIDGE), 0.8)
    return c


CLASS_COST = _class_cost()
# Linear and rare features cost more to drop than broad ones, or a patch match would erase rivers and passes.
FEATURE_WEIGHT = np.ones(len(CLASSES), np.float32)
FEATURE_WEIGHT[[RIVER, BRIDGE]] = 4.0
FEATURE_WEIGHT[[LAKE, BEACH, PATH]] = 2.0
FEATURE_WEIGHT[MOUNTAIN] = 1.5
CLASS_COST = CLASS_COST * FEATURE_WEIGHT[:, None]


class Quilter:
    """Image quilting from Angara: copy native patches whose geography matches the target, overlapping their
    neighbours by `overlap` cells. A patch is chosen for its class match and for how closely its art agrees with
    what is already placed in the overlap; it is then cut in along the seam of least art error, so seams follow
    natural boundaries instead of a grid. Inside a patch every join is native by construction."""

    def __init__(self, A, patch=6, overlap=2, min_detail=6, overlap_weight=6.0, prefilter=1500):
        self.A, self.P, self.O, self.ow, self.pre = A, patch, overlap, overlap_weight, prefilter
        from numpy.lib.stride_tricks import sliding_window_view as win
        ok = A.authentic & (A.ix >= 0)
        water = np.isin(A.cls, WATERS)
        good = ok & ((A.detail >= min_detail) | water)
        full = win(good, (patch, patch)).all((-1, -2))
        self.pos = np.argwhere(full)
        src_ix = np.where(ok, A.ix, A.ocean)
        self.win_cls = win(A.cls, (patch, patch))[self.pos[:, 0], self.pos[:, 1]]
        self.win_ix = win(src_ix, (patch, patch))[self.pos[:, 0], self.pos[:, 1]]
        self.ocean = A.ocean

    def tile(self, cls, seed=0, top=3):
        A, P, O = self.A, self.P, self.O
        step = P - O
        rng = np.random.default_rng(seed)
        h, w = cls.shape
        H = -(-max(h - O, 1) // step) * step + O
        W = -(-max(w - O, 1) // step) * step + O
        tgt = np.pad(cls, ((0, H - h), (0, W - w)), constant_values=OCEAN)
        out = np.full((H, W), -1, np.int64)
        deep = ~binary_dilation(tgt != OCEAN, iterations=2)
        D = A.desc
        for z0 in range(0, H - O, step):
            for x0 in range(0, W - O, step):
                region = out[z0:z0 + P, x0:x0 + P]
                if deep[z0:z0 + P, x0:x0 + P].all():
                    region[region < 0] = self.ocean
                    continue
                t = tgt[z0:z0 + P, x0:x0 + P]
                ccost = CLASS_COST[t[None], self.win_cls].sum((1, 2))
                have = region >= 0
                if have.any():
                    idx = np.argpartition(ccost, min(self.pre, len(ccost) - 1))[:self.pre]
                    hz, hx = np.where(have)
                    err = np.abs(D[self.win_ix[idx][:, hz, hx]] - D[region[hz, hx]][None]).mean((1, 2))
                    cost = ccost[idx] + self.ow * err * len(hz)
                    best = idx[np.argpartition(cost, top)[:top]]
                    sel = cost[np.argpartition(cost, top)[:top]]
                else:
                    best = np.argpartition(ccost, top)[:top]
                    sel = ccost[best]
                pick = best[rng.integers(len(best))] if rng.random() < 0.4 else best[np.argmin(sel)]
                src = self.win_ix[pick]
                region[:] = self._cut(region, src, have)
        out = out[:h, :w]
        out[out < 0] = self.ocean
        return A.lo[out], A.up[out], out

    def _cut(self, placed, src, have):
        """Minimum-error boundary through the overlap: placed cells stay on their side, the patch fills the rest."""
        if not have.any():
            return src
        D = self.A.desc
        err = np.where(have, np.abs(D[np.maximum(placed, 0)] - D[src]).mean(-1), np.inf)
        P, O = self.P, self.O
        keep = np.zeros((P, P), bool)
        # Vertical seam in the left overlap: cut column per row, |change| <= 1 between rows.
        if have[:, :O].all():
            acc = err[0, :O].copy()
            back = []
            for r in range(1, P):
                nb = np.full(O, np.inf)
                arg = np.zeros(O, int)
                for c in range(O):
                    for d in (-1, 0, 1):
                        if 0 <= c + d < O and acc[c + d] < nb[c]:
                            nb[c], arg[c] = acc[c + d], c + d
                back.append(arg)
                acc = nb + err[r, :O]
            c = int(np.argmin(acc))
            cuts = [c]
            for arg in reversed(back):
                c = arg[c]
                cuts.append(c)
            for r, c in enumerate(cuts[::-1]):
                keep[r, :c] = True                    # cells left of the cut keep what was placed
        if have[:O, :].all():
            acc = err[:O, 0].copy()
            back = []
            for c in range(1, P):
                nb = np.full(O, np.inf)
                arg = np.zeros(O, int)
                for r in range(O):
                    for d in (-1, 0, 1):
                        if 0 <= r + d < O and acc[r + d] < nb[r]:
                            nb[r], arg[r] = acc[r + d], r + d
                back.append(arg)
                acc = nb + err[:O, c]
            r = int(np.argmin(acc))
            cuts = [r]
            for arg in reversed(back):
                r = arg[r]
                cuts.append(r)
            for c, r in enumerate(cuts[::-1]):
                keep[:r, c] = True
        keep &= have
        return np.where(keep, placed, src)

    def seams(self, cur, threshold=0.12):
        """Share of joins whose art jumps across the edge by more than `threshold` (mean abs RGB)."""
        E = self.A.edge
        pad = np.pad(cur, 1, constant_values=self.ocean)
        dh = np.abs(E['r'][pad[:, :-1]] - E['l'][pad[:, 1:]]).mean(-1)
        dv = np.abs(E['b'][pad[:-1]] - E['t'][pad[1:]]).mean(-1)
        bad = (dh > threshold).sum() + (dv > threshold).sum()
        return int(bad), round(float(bad / (dh.size + dv.size)), 4)

    def nonnative(self, cur):
        A = self.A
        pad = np.pad(cur, 1, constant_values=self.ocean)
        hb = ~A.h[pad[:, :-1], pad[:, 1:]]
        vb = ~A.v[pad[:-1], pad[1:]]
        return int(hb.sum() + vb.sum()), round(float((hb.sum() + vb.sum()) / (hb.size + vb.size)), 4)


def validate(A, cls, lo, up, cur, quilter):
    """Collision behaviour and native-fidelity report for a generated continent (cell grids)."""
    from native import cell_collision, EMPTY_UP
    t = A._terrain
    col = cell_collision(t, lo, up).reshape(*lo.shape, -1)
    walk = np.isin(col, (5, 7, 8, 9)).mean(-1) > 0.5          # forest (9) is passable on the world map
    block = np.isin(col, (14, 15)).mean(-1) > 0.3
    water = np.isin(col, (1, 2, 3, 4, 6)).mean(-1) > 0.5
    land = np.isin(cls, LANDS)
    wc, n = label(walk & land)
    sizes = np.bincount(wc.ravel())
    sizes[0] = 0
    landing = walk & binary_dilation(np.isin(cls, (SHALLOWS,)))
    main = sizes.argmax() if n else 0
    return dict(
        class_share_of_land=class_shares(cls),
        angara_share_of_land=A.stats['class_share_of_land'],
        upper_layer_share_of_land=round(float(((up != EMPTY_UP) & land).sum() / max(land.sum(), 1)), 3),
        angara_upper_layer_share_of_land=A.stats['upper_layer_share_of_land'],
        nonnative_pairs=quilter.nonnative(cur), visible_seams=quilter.seams(cur),
        angara_visible_seams_reference=quilter.seams(np.where(A.authentic & (A.ix >= 0), A.ix, A.ocean)[20:110, 30:130]),
        collision=dict(
            walkable_regions=int(n),
            main_region_share=round(float(sizes.max() / max(sizes.sum(), 1)), 3) if n else 0,
            landings_on_main=int((landing & (wc == main)).sum()) if n else 0,
            mountains_blocking=round(float((block & (cls == MOUNTAIN)).sum() / max((cls == MOUNTAIN).sum(), 1)), 3),
            rivers_are_water=round(float((water & (cls == RIVER)).sum() / max((cls == RIVER).sum(), 1)), 3),
            bridges_walkable=round(float((walk & (cls == BRIDGE)).sum() / max((cls == BRIDGE).sum(), 1)), 3)),
    )
