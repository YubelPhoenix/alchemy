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
                river_per_land=0.06, lakes=1, paths=4, meander=30.0, seed=0)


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
    # Rough ground (noise at ~5 cells) the river must go around: the cheapest descent bends instead of running
    # ruler-straight to the sea.
    rough = p['meander'] * np.maximum(noise((h, w), 5, seed + 5), 0) ** 2
    cost = np.where(land, 1 + 6 * elev + rough, np.inf)
    cost[mt] = np.inf                                                    # rivers run between ranges, not over them
    sea = ~land
    acc, parent = _flood(cost, sea & binary_dilation(land))
    # Rivers descend `acc` (always toward the sea), choosing among the downhill neighbours the one lowest in a
    # smooth noise field, so they wander along its valleys instead of running ruler-straight.
    valley = noise((h, w), 4, seed + 6)

    def downhill(cz, cx):
        best, bv = None, np.inf
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nz, nx = cz + dz, cx + dx
            if 0 <= nz < h and 0 <= nx < w and acc[nz, nx] < acc[cz, cx]:
                v = valley[nz, nx] * p['meander'] + (acc[nz, nx] - acc[cz, cx])
                if v < bv:
                    best, bv = (nz, nx), v
        return best if best is not None else tuple(parent[cz, cx])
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
            pz, px = downhill(cz, cx)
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
    return connect(cls)


def connect(cls):
    """Every piece of walkable land joins the largest: the cheapest route from each cut-off piece to it crosses a
    river by a bridge (cost 4 a cell) or a range by a pass (cost 9 a cell, which becomes grass); lakes and the sea
    are never crossed. Repeats until one piece remains."""
    cls = cls.copy()
    passable = (GRASS, SAND, BEACH, PATH, DIRT, FOREST, BRIDGE, SNOW)
    for _ in range(64):
        walk = np.isin(cls, passable)
        lab, n = label(walk)
        if n <= 1:
            break
        sizes = np.bincount(lab.ravel())
        sizes[0] = 0
        main = sizes.argmax()
        cost = np.full(cls.shape, np.inf)
        cost[walk] = 0.01
        cost[cls == RIVER] = 4.0
        cost[cls == MOUNTAIN] = 9.0
        acc, par = _flood(cost, lab == main)
        other = [i for i in range(1, n + 1) if i != main]
        # Join the nearest piece first; its route may serve the others.
        best = min(other, key=lambda i: acc[lab == i].min())
        cells = np.argwhere(lab == best)
        z, x = cells[np.argmin(acc[lab == best])]
        if not np.isfinite(acc[z, x]):
            break
        while lab[z, x] != main:
            if cls[z, x] == RIVER:
                cls[z, x] = BRIDGE
            elif cls[z, x] == MOUNTAIN:
                cls[z, x] = GRASS
            pz, px = par[z, x]
            if pz < 0:
                break
            z, x = pz, px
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


# ---------------------------------------------------------------------------------------------------------------
# Seam repair, feature continuity and encounter attributes (2026-12-08).

def _pair_err(E, a, b, horizontal):
    """Art discontinuity between stacks a (left/top) and b (right/bottom): mean abs RGB over the shared edge."""
    if horizontal:
        return np.abs(E['r'][a] - E['l'][b]).mean(-1)
    return np.abs(E['b'][a] - E['t'][b]).mean(-1)


def native_seam_threshold(A, q=0.9):
    """The art error that `q` of Angara's own neighbour pairs stay under: the bar for a visible seam."""
    ok = A.authentic & (A.ix >= 0)
    ix = A.ix
    h = ok[:, :-1] & ok[:, 1:]
    v = ok[:-1] & ok[1:]
    e = np.concatenate([_pair_err(A.edge, ix[:, :-1][h], ix[:, 1:][h], True),
                        _pair_err(A.edge, ix[:-1][v], ix[1:][v], False)])
    return float(np.quantile(e, q))


def stack_class(A):
    """Each Angara stack's commonest class."""
    return A.count.argmax(0)


WATER_KIND, WALK_KIND, BLOCK_KIND = 0, 1, 2
NEEDS = {OCEAN: WATER_KIND, SHALLOWS: WATER_KIND, RIVER: WATER_KIND, LAKE: WATER_KIND, MOUNTAIN: BLOCK_KIND}


def stack_kind(A):
    """What the engine does with each Angara stack, from its own collision: water, walkable or blocking."""
    if getattr(A, '_kind', None) is not None:
        return A._kind
    from native import cell_collision
    col = cell_collision(A._terrain, A.lo[None], A.up[None])[0].reshape(A.k, -1)
    water = np.isin(col, (1, 2, 3, 4, 6)).mean(-1)
    block = np.isin(col, (14, 15)).mean(-1)
    A._kind = np.where(water > 0.5, WATER_KIND, np.where(block > 0.4, BLOCK_KIND, WALK_KIND))
    return A._kind


def needed_kind(cls):
    return np.vectorize(lambda c: NEEDS.get(int(c), WALK_KIND))(cls)


def repair(A, cls, cur, rounds=5, pool=500, class_weight=0.08, keep=0.01, threshold=None, native_weight=0.03,
           frozen=None):
    """Re-choose native stacks where a quilting cut shows, and where a river, bridge or range was cut away.

    A cell is reconsidered when any of its four joins is worse than Angara's own 90th-percentile seam, or when
    its stack's class differs from the geography (a river cell drawn as grass breaks the river). Candidates are
    the `pool` commonest Angara stacks of the target class (rivers and bridges also draw from each other); the
    choice minimises the art error to all four neighbours, plus a class penalty and a small cost for each join
    Angara never makes (an equally good native pair wins), in checkerboard order so
    neighbours settle together. Water stays water: ocean and shallows are never touched.
    """
    E = A.edge
    thr = native_seam_threshold(A) if threshold is None else threshold
    sc = stack_class(A)
    h, w = cls.shape
    pools = {}
    kind = stack_kind(A)
    for c in range(len(CLASSES)):
        allowed = {c}
        if c in (RIVER, LAKE):
            allowed = {RIVER, LAKE}
        if c in (BEACH, SAND):
            allowed = {BEACH, SAND}
        if c == BRIDGE:
            allowed = {BRIDGE, PATH}
        # The engine decides what a cell is: a river must be water, a bridge or path walkable, a range blocking.
        cand = np.where(np.isin(sc, list(allowed)) & A.used & (kind == NEEDS.get(c, WALK_KIND)))[0]
        if not len(cand):
            cand = np.where(A.used & (kind == NEEDS.get(c, WALK_KIND)))[0]
        cnt = A.count[c, cand] + A.count[:, cand].sum(0) * 0.05
        pools[c] = cand[np.argsort(-cnt)[:pool]]
    need = needed_kind(cls)
    changed = 0
    for _ in range(rounds):
        moved = 0
        pad = np.pad(cur, 1, constant_values=A.ocean)
        eh = _pair_err(E, pad[1:-1, :-2], pad[1:-1, 1:-1], True)    # join to the west
        ee = _pair_err(E, pad[1:-1, 1:-1], pad[1:-1, 2:], True)     # join to the east
        en = _pair_err(E, pad[:-2, 1:-1], pad[1:-1, 1:-1], False)
        es = _pair_err(E, pad[1:-1, 1:-1], pad[2:, 1:-1], False)
        worst = np.maximum.reduce([eh, ee, en, es])
        wrong = (sc[cur] != cls) & ~((np.isin(cls, (RIVER, LAKE)) & np.isin(sc[cur], (RIVER, LAKE))) |
                                     (np.isin(cls, (BEACH, SAND)) & np.isin(sc[cur], (BEACH, SAND))) |
                                     ((cls == BRIDGE) & np.isin(sc[cur], (BRIDGE, PATH))))
        wrong |= kind[cur] != need
        todo = ((worst > thr) | wrong) & ~np.isin(cls, (OCEAN, SHALLOWS))
        if frozen is not None:
            todo &= ~frozen
        for parity in (0, 1):
            zs, xs = np.where(todo & (((np.arange(h)[:, None] + np.arange(w)[None]) % 2) == parity))
            for z, x in zip(zs, xs):
                c = int(cls[z, x])
                cand = pools[c] if kind[cur[z, x]] != need[z, x] else np.append(pools[c], cur[z, x])
                cost = np.zeros(len(cand), np.float32)
                if x > 0:
                    cost += _pair_err(E, np.full(len(cand), cur[z, x - 1]), cand, True)
                if x < w - 1:
                    cost += _pair_err(E, cand, np.full(len(cand), cur[z, x + 1]), True)
                if z > 0:
                    cost += _pair_err(E, np.full(len(cand), cur[z - 1, x]), cand, False)
                if z < h - 1:
                    cost += _pair_err(E, cand, np.full(len(cand), cur[z + 1, x]), False)
                if native_weight:
                    if x > 0:
                        cost += native_weight * ~A.h[cur[z, x - 1], cand]
                    if x < w - 1:
                        cost += native_weight * ~A.h[cand, cur[z, x + 1]]
                    if z > 0:
                        cost += native_weight * ~A.v[cur[z - 1, x], cand]
                    if z < h - 1:
                        cost += native_weight * ~A.v[cand, cur[z + 1, x]]
                cost += class_weight * CLASS_COST[c, sc[cand]]
                if kind[cur[z, x]] == need[z, x]:
                    cost[-1] -= keep
                best = cand[int(np.argmin(cost))]
                if best != cur[z, x]:
                    cur[z, x] = best
                    moved += 1
        changed += moved
        if not moved:
            break
    return A.lo[cur], A.up[cur], cur, dict(changed=int(changed), seam_threshold=round(thr, 4))


REGION_BITS = 0x7f << 24     # bits 24-30 of a lower word: the World Map encounter region (terrain.c)


def neutral_encounters(lo):
    """Provisional neutral encounter data: region 0 matches no gWorldMap_EncounterRules row, so no random battles.
    Bit 31 (the battle-backdrop bank, part of how the ground looks) and the other bits are kept as copied."""
    lo = np.asarray(lo).copy()
    return lo & ~np.int64(REGION_BITS)


def collision_4px(A, lo, up):
    """Walkability at the engine's 4 px collision resolution (8x8 samples per 32 px cell)."""
    from native import cell_collision
    col = cell_collision(A._terrain, lo, up)                      # h w 8 8
    h, w = lo.shape
    col = col.transpose(0, 2, 1, 3).reshape(h * 8, w * 8)
    return col


def traversal(A, cls, lo, up):
    """Who can walk where, at 4 px: the main walkable region, land cut off from it, beach landings, mountains and
    rivers that block, bridges that cross."""
    col = collision_4px(A, lo, up)
    water = np.isin(col, (1, 2, 3, 4, 6))
    block = np.isin(col, (14, 15))
    walk = np.isin(col, (5, 7, 8, 9, 10, 11, 12))     # land the party can stand on (GPT's land set less 14, 15)
    lab, n = label(walk)
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    main = sizes.argmax() if n else 0
    cls4 = np.repeat(np.repeat(cls, 8, 0), 8, 1)
    sea4 = np.isin(cls4, (OCEAN, SHALLOWS))
    landing = walk & binary_dilation(sea4 & water)
    big_cut = [int(s) for i, s in enumerate(sizes) if i and i != main and s >= 64]   # >= one 32 px cell
    bridge = cls4 == BRIDGE
    return dict(
        walkable_samples=int(walk.sum()),
        main_region_share=round(float(sizes[main] / max(walk.sum(), 1)), 4) if n else 0.0,
        cut_off_regions=len(big_cut), cut_off_samples=int(sum(big_cut)),
        landings=int(landing.sum()), landings_on_main=int((landing & (lab == main)).sum()) if n else 0,
        mountains_blocking=round(float(block[cls4 == MOUNTAIN].mean()) if (cls4 == MOUNTAIN).any() else 1.0, 3),
        rivers_blocking=round(float((water | block)[cls4 == RIVER].mean()) if (cls4 == RIVER).any() else 1.0, 3),
        bridges_walkable=round(float(walk[bridge].mean()) if bridge.any() else 1.0, 3),
        bridges_on_main=round(float((lab[bridge] == main).mean()) if bridge.any() else 1.0, 3))


# ---------------------------------------------------------------------------------------------------------------
# Passes in the drawn collision. `connect` joins the class map; the stacks that draw it can still close a pass
# with a cliff sample or offset their walkable edges. `link_passes` works at the engine's 4 px resolution: it routes
# each cut-off region to the main one, then redraws the cells on the route with stacks that open from the side the
# route enters to the side it leaves, and whose open samples meet the neighbour's.
WALK_CODES = (5, 7, 8, 9, 10, 11, 12)
N_, E_, S_, W_ = 0, 1, 2, 3
OPP = {N_: S_, E_: W_, S_: N_, W_: E_}


def stack_sides(A):
    """Per Angara stack: an 8-bit walkable mask for each side, and which sides join inside the cell (4 px)."""
    if getattr(A, '_sides', None) is not None:
        return A._sides
    from native import cell_collision
    col = cell_collision(A._terrain, A.lo[None], A.up[None])[0]            # k 8 8 (row, column)
    walk = np.isin(col, WALK_CODES)
    k = walk.shape[0]
    bits = (1 << np.arange(8)).astype(np.uint16)
    side = np.zeros((k, 4), np.uint16)
    side[:, N_] = (walk[:, 0, :] * bits).sum(-1)
    side[:, E_] = (walk[:, :, -1] * bits).sum(-1)
    side[:, S_] = (walk[:, -1, :] * bits).sum(-1)
    side[:, W_] = (walk[:, :, 0] * bits).sum(-1)
    joins = np.zeros((k, 4, 4), bool)
    whole = np.zeros(k, bool)                    # every walkable sample in one piece
    for i in range(k):
        lab, n = label(walk[i])
        whole[i] = n == 1
        if not n:
            continue
        edge = [set(lab[0, :]) - {0}, set(lab[:, -1]) - {0}, set(lab[-1, :]) - {0}, set(lab[:, 0]) - {0}]
        for a in range(4):
            for b in range(4):
                joins[i, a, b] = bool(edge[a] & edge[b])
    A._sides = (side, joins, whole)
    return A._sides


def _route_4px(col, cls, lab, main, region):
    """Cheapest 4 px route from `region` to the main region: open land is cheap, a range or river is dear, a cliff
    inside walkable land is cheap to open, the sea and lakes are never crossed."""
    h, w = cls.shape
    cls4 = np.repeat(np.repeat(cls, 8, 0), 8, 1)
    walk = np.isin(col, WALK_CODES)
    cost = np.where(walk, 0.01, 1.0)
    cost = np.where(~walk & (cls4 == MOUNTAIN), 6.0, cost)
    cost = np.where(~walk & np.isin(cls4, (RIVER,)), 3.0, cost)
    cost = np.where(~walk & np.isin(cls4, (OCEAN, SHALLOWS, LAKE)), np.inf, cost)
    acc, par = _flood(cost, lab == main)
    pts = np.argwhere(lab == region)
    z, x = pts[np.argmin(acc[lab == region])]
    if not np.isfinite(acc[z, x]):
        return None
    path = []
    while lab[z, x] != main and z >= 0:
        path.append((z, x))
        z, x = par[z, x]
    path.append((z, x))
    return path


def _cell_steps(path):
    """A 4 px route as the cells it crosses, each with the side it enters by and the side it leaves by."""
    cells = []
    for z, x in path:
        c = (z // 8, x // 8)
        if not cells or cells[-1] != c:
            cells.append(c)
    steps = {}
    for i, c in enumerate(cells):
        sides = []
        for j in (i - 1, i + 1):
            if 0 <= j < len(cells):
                dz, dx = cells[j][0] - c[0], cells[j][1] - c[1]
                sides.append({(-1, 0): N_, (1, 0): S_, (0, 1): E_, (0, -1): W_}[(dz, dx)])
        if len(sides) == 1:
            sides = sides * 2
        steps[c] = tuple(sides)      # () when the route stays inside one cell
    return steps


def link_passes(A, cls, cur, min_samples=64, rounds=8, pool=800, frozen=None, ignore=None):
    """Open a walkable pass from every cut-off region of at least `min_samples` (4 px) to the main region.

    Route cells that were range become grass, river cells become bridge; every route cell is redrawn with the
    native stack of its class that (1) joins its entry and exit sides inside the cell, (2) shares open samples
    with each route neighbour on those sides, and (3) shows the smallest art seam with all four neighbours.
    Repeats until no such region remains or nothing more can be opened. Returns (lo, up, cls, cur, report)."""
    E = A.edge
    side, joins, whole = stack_sides(A)
    sc = stack_class(A)
    kind = stack_kind(A)
    cls = cls.copy()
    cur = cur.copy()
    h, w = cls.shape
    opened, passes = 0, 0
    for _ in range(rounds):
        col = collision_4px(A, A.lo[cur], A.up[cur])
        walk = np.isin(col, WALK_CODES)
        lab, n = label(walk)
        sizes = np.bincount(lab.ravel())
        sizes[0] = 0
        main = sizes.argmax()
        skip = set() if ignore is None else set(np.unique(lab[ignore & walk]))   # e.g. another island
        cut = sorted((i for i in range(1, n + 1) if i != main and sizes[i] >= min_samples and i not in skip),
                     key=lambda i: -sizes[i])
        steps = None
        for region in cut:          # the largest region an allowed route can open
            path = _route_4px(col, cls, lab, main, region)
            if path is None:
                continue
            st = _cell_steps(path)
            if frozen is not None:
                st = {c: e for c, e in st.items() if not frozen[c]}      # protected cells are never redrawn
            if st:
                steps = st
                break
        if steps is None:
            break
        passes += 1
        for (z, x) in steps:
            if cls[z, x] == MOUNTAIN:
                cls[z, x] = GRASS
            elif cls[z, x] == RIVER:
                cls[z, x] = BRIDGE
        # Two sweeps so each route cell sees its route neighbours' new stacks.
        for _sweep in range(2):
            for (z, x), ends in steps.items():
                a, b = ends if ends else (None, None)
                fits = joins[:, a, b] if ends else whole
                c = int(cls[z, x])
                allowed = {BRIDGE, PATH} if c == BRIDGE else ({c, GRASS, PATH, DIRT} if c != BEACH else {BEACH, SAND})
                cand = np.where(np.isin(sc, list(allowed)) & A.used & (kind == WALK_KIND) & fits)[0]
                if not len(cand):
                    cand = np.where(A.used & (kind == WALK_KIND) & fits)[0]
                cnt = A.count[:, cand].sum(0)
                cand = cand[np.argsort(-cnt)[:pool]]
                cost = np.zeros(len(cand), np.float32)
                for s, (dz, dx) in zip((N_, E_, S_, W_), ((-1, 0), (0, 1), (1, 0), (0, -1))):
                    nz, nx = z + dz, x + dx
                    if not (0 <= nz < h and 0 <= nx < w):
                        continue
                    nb = cur[nz, nx]
                    if s in (E_, W_):
                        cost += _pair_err(E, cand, np.full(len(cand), nb), True) if s == E_ else \
                            _pair_err(E, np.full(len(cand), nb), cand, True)
                    else:
                        cost += _pair_err(E, cand, np.full(len(cand), nb), False) if s == S_ else \
                            _pair_err(E, np.full(len(cand), nb), cand, False)
                    if s in (a, b):
                        meet = (side[cand, s] & side[nb, OPP[s]]) != 0
                        cost += np.where(meet, 0.0, 10.0)
                cost += 0.08 * CLASS_COST[c, sc[cand]]
                best = cand[int(np.argmin(cost))]
                if best != cur[z, x]:
                    cur[z, x] = best
                    opened += 1
    return A.lo[cur], A.up[cur], cls, cur, dict(passes=passes, cells_redrawn=opened)


# ---------------------------------------------------------------------------------------------------------------
# Coastline at 4 px. The class map is cell-aligned (32 px), so a coast drawn from it steps in 32 px squares and
# can lose its surf. `coast` redraws every cell the design's 4 px shoreline crosses, and their neighbours, with
# the native stack whose own water/land pattern best follows the design there, then joins best with its
# neighbours' art and pairs Angara makes itself.
def stack_water8(A):
    if getattr(A, '_water8', None) is not None:
        return A._water8
    from native import cell_collision
    col = cell_collision(A._terrain, A.lo[None], A.up[None])[0]          # k 8 8
    A._water8 = np.isin(col, (1, 2, 3, 4, 6)).reshape(len(col), 64)
    return A._water8


def coast(A, cls, cur, land4, rounds=3, shape_weight=1.0, native_weight=0.03, ring=1):
    """Follow the design's 4 px shoreline (`land4`, 8x8 samples per cell, aligned with `cls`) with native stacks.

    Returns (lo, up, cur, frozen, report); `frozen` marks the redrawn cells so later repair keeps them."""
    E = A.edge
    h, w = cls.shape
    water8 = stack_water8(A)
    blocks = ~land4.reshape(h, 8, w, 8).transpose(0, 2, 1, 3).reshape(h, w, 64)   # target water pattern
    frac = blocks.mean(-1)
    mixed = (frac > 0) & (frac < 1)
    # Keep inland water (rivers, lakes) and ranges out of it: the coast is sea against land.
    sea = np.isin(cls, (OCEAN, SHALLOWS))
    todo = binary_dilation(mixed, iterations=ring) & (sea | np.isin(cls, (BEACH, SAND, GRASS, PATH, DIRT, FOREST)))
    todo &= binary_dilation(sea, iterations=ring + 1)
    cand_all = np.where(A.used & ~np.isin(stack_class(A), (RIVER, LAKE, MOUNTAIN, BRIDGE, SNOW)))[0]
    w8 = water8[cand_all]
    kind = stack_kind(A)
    changed = 0
    for _ in range(rounds):
        moved = 0
        for parity in (0, 1):
            zs, xs = np.where(todo & (((np.arange(h)[:, None] + np.arange(w)[None]) % 2) == parity))
            for z, x in zip(zs, xs):
                mis = (w8 != blocks[z, x]).mean(-1)
                # Pure sea stays water and pure land stays walkable; mixed cells follow the pattern.
                if frac[z, x] == 1:
                    ok = kind[cand_all] == WATER_KIND
                elif frac[z, x] == 0:
                    ok = kind[cand_all] == WALK_KIND
                else:
                    ok = mis < 0.25
                cand = cand_all[ok]
                if not len(cand):
                    continue
                cost = shape_weight * mis[ok]
                for s, (dz, dx) in zip((N_, E_, S_, W_), ((-1, 0), (0, 1), (1, 0), (0, -1))):
                    nz, nx = z + dz, x + dx
                    if not (0 <= nz < h and 0 <= nx < w):
                        continue
                    nb = np.full(len(cand), cur[nz, nx])
                    if s == E_:
                        cost += _pair_err(E, cand, nb, True) + native_weight * ~A.h[cand, cur[nz, nx]]
                    elif s == W_:
                        cost += _pair_err(E, nb, cand, True) + native_weight * ~A.h[cur[nz, nx], cand]
                    elif s == S_:
                        cost += _pair_err(E, cand, nb, False) + native_weight * ~A.v[cand, cur[nz, nx]]
                    else:
                        cost += _pair_err(E, nb, cand, False) + native_weight * ~A.v[cur[nz, nx], cand]
                best = cand[int(np.argmin(cost))]
                if best != cur[z, x]:
                    cur[z, x] = best
                    moved += 1
        changed += moved
        if not moved:
            break
    drawn = water8[cur[todo]]
    fit = float((drawn == blocks[todo]).mean()) if todo.any() else 1.0
    return A.lo[cur], A.up[cur], cur, todo, dict(cells=int(todo.sum()), changed=int(changed),
                                                 shoreline_match=round(fit, 4))


def stack_light8(A, deep_dist=0.15):
    """Per Angara stack, 64 flags (one per 4 px sample): land, or water lighter than the open sea (surf, shelf)."""
    if getattr(A, '_light8', None) is not None:
        return A._light8
    from coast import NativeModel

    class _S:
        lo, up = A.lo, A.up
    rgb = NativeModel.art(_S, A._terrain)                                 # k 16 16 3
    r8 = rgb.reshape(len(rgb), 8, 2, 8, 2, 3).mean((2, 4))
    deep = r8[A.ocean].reshape(-1, 3).mean(0)
    light = np.linalg.norm(r8 - deep, axis=-1) > deep_dist
    A._light8 = (light.reshape(len(rgb), 64) | ~stack_water8(A))
    return A._light8


def shelf(A, cls, cur, land4, frozen=None, seed=0, width=2.5, wobble=1.2, rounds=3, native_weight=0.03,
          shape_weight=0.3):
    """Give the shallow shelf a natural outer edge: a 4 px target (sea within `width` cells of the design's
    land, varied by `wobble` cells of noise) drawn by the water stacks whose light/deep pattern fits it best."""
    E = A.edge
    h, w = cls.shape
    d = distance_transform_edt(~land4) / 8.0                              # cells from land, at 4 px
    n = zoom(noise((max(h // 4, 2), max(w // 4, 2)), 1, seed + 77), (h * 8 / max(h // 4, 2), w * 8 / max(w // 4, 2)), order=1)
    n = n[:h * 8, :w * 8]                                                   # in [-1, 1]
    target = (d <= width + wobble * n) | land4
    blocks = target.reshape(h, 8, w, 8).transpose(0, 2, 1, 3).reshape(h, w, 64)
    frac = blocks.mean(-1)
    sea = np.isin(cls, (OCEAN, SHALLOWS))
    todo = sea & binary_dilation((frac > 0) & (frac < 1), iterations=1) & ~land4.reshape(h, 8, w, 8).any((1, 3))
    if frozen is not None:
        todo &= ~frozen
    kind = stack_kind(A)
    cand_all = np.where(A.used & (kind == WATER_KIND) & np.isin(stack_class(A), (OCEAN, SHALLOWS)))[0]
    l8 = stack_light8(A)[cand_all]
    changed = 0
    for _ in range(rounds):
        moved = 0
        for parity in (0, 1):
            zs, xs = np.where(todo & (((np.arange(h)[:, None] + np.arange(w)[None]) % 2) == parity))
            for z, x in zip(zs, xs):
                cand = cand_all
                cost = shape_weight * (l8 != blocks[z, x]).mean(-1).astype(np.float32)
                for s, (dz, dx) in zip((N_, E_, S_, W_), ((-1, 0), (0, 1), (1, 0), (0, -1))):
                    nz, nx = z + dz, x + dx
                    if not (0 <= nz < h and 0 <= nx < w):
                        continue
                    nb = np.full(len(cand), cur[nz, nx])
                    if s == E_:
                        cost += _pair_err(E, cand, nb, True) + native_weight * ~A.h[cand, cur[nz, nx]]
                    elif s == W_:
                        cost += _pair_err(E, nb, cand, True) + native_weight * ~A.h[cur[nz, nx], cand]
                    elif s == S_:
                        cost += _pair_err(E, cand, nb, False) + native_weight * ~A.v[cand, cur[nz, nx]]
                    else:
                        cost += _pair_err(E, nb, cand, False) + native_weight * ~A.v[cur[nz, nx], cand]
                best = cand[int(np.argmin(cost))]
                if best != cur[z, x]:
                    cur[z, x] = best
                    moved += 1
        changed += moved
        if not moved:
            break
    fit = float((stack_light8(A)[cur[todo]] == blocks[todo]).mean()) if todo.any() else 1.0
    return A.lo[cur], A.up[cur], cur, todo, dict(cells=int(todo.sum()), changed=int(changed), shelf_match=round(fit, 4))


# ---------------------------------------------------------------------------------------------------------------
def _join_cost(A, cur, z, x, cand, native_weight=0.03):
    E = A.edge
    h, w = cur.shape
    cost = np.zeros(len(cand), np.float32)
    for s, (dz, dx) in zip((N_, E_, S_, W_), ((-1, 0), (0, 1), (1, 0), (0, -1))):
        nz, nx = z + dz, x + dx
        if not (0 <= nz < h and 0 <= nx < w):
            continue
        nb = np.full(len(cand), cur[nz, nx])
        if s == E_:
            cost += _pair_err(E, cand, nb, True) + native_weight * ~A.h[cand, cur[nz, nx]]
        elif s == W_:
            cost += _pair_err(E, nb, cand, True) + native_weight * ~A.h[cur[nz, nx], cand]
        elif s == S_:
            cost += _pair_err(E, cand, nb, False) + native_weight * ~A.v[cand, cur[nz, nx]]
        else:
            cost += _pair_err(E, nb, cand, False) + native_weight * ~A.v[cur[nz, nx], cand]
    return cost


def detail(A, cls, cur, frozen=None, classes=(GRASS, FOREST, PATH), slack=0.03, pool=400, seed=0):
    """Bring each class's upper-layer use (tufts, trees, rocks drawn over the ground) up to Angara's own rate for
    that class: cells without upper art take the best-joining native stack of their class that has it, when its
    joins cost at most `slack` more than the current stack's. Returns (lo, up, cur, report)."""
    from native import EMPTY_UP
    rng = np.random.default_rng(seed + 31)
    sc = stack_class(A)
    kind = stack_kind(A)
    has_up = A.up != EMPTY_UP
    m = A.authentic & (A.ix >= 0)
    report = {}
    for c in classes:
        cells_c = (cls == c) & (np.ones_like(cls, bool) if frozen is None else ~frozen)
        if not cells_c.any() or not (m & (A.cls == c)).any():
            continue
        rate = float(has_up[A.ix[m & (A.cls == c)]].mean())
        cand = np.where((sc == c) & A.used & has_up & (kind == NEEDS.get(c, WALK_KIND)))[0]
        cand = cand[np.argsort(-A.count[c, cand])[:pool]]
        if not len(cand):
            continue
        need = int(rate * (cls == c).sum()) - int(has_up[cur[cls == c]].sum())
        before = float(has_up[cur[cls == c]].mean())
        zs, xs = np.where(cells_c & ~has_up[cur])
        order = rng.permutation(len(zs))
        done = 0
        for i in order:
            if done >= need:
                break
            z, x = zs[i], xs[i]
            now = _join_cost(A, cur, z, x, np.array([cur[z, x]]))[0]
            cost = _join_cost(A, cur, z, x, cand)
            j = int(np.argmin(cost))
            if cost[j] <= now + slack:
                cur[z, x] = cand[j]
                done += 1
        report[CLASSES[c]] = dict(angara=round(rate, 3), before=round(before, 3),
                                  after=round(float(has_up[cur[cls == c]].mean()), 3))
    return A.lo[cur], A.up[cur], cur, report
