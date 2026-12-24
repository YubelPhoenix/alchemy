"""A narrow land's inland drawn from whole pieces of Angara (nereth_compose), inside a shore and round roads that are settled already.
Woods wrap the foot of every range and fill the hollows; open ground is what is left between them, as in Angara itself (45% grass, 17% wood, 24% hill)."""
import sys
import numpy as np
from scipy.ndimage import binary_closing, binary_dilation, binary_opening, distance_transform_edt, gaussian_filter, label
import beaches as B, geography as G, nereth_compose as NC, nereth_design as D, nereth_lands as N, nereth_ways as Y

def wants(name, cls, need, keep, place, hills=.24, woods=.5, seed=3):
    h, w = cls.shape; land = ~np.isin(cls, (Y.OCEAN, Y.SHALLOWS)); coast = distance_transform_edt(land); zz, xx = np.indices((h, w)); c = np.where(land, Y.GRASS, cls); c[np.isin(cls, (Y.BEACH, Y.SAND)) & land & (coast <= 2.1)] = Y.BEACH                 # a beach is a strip, not a desert
    town = np.min([np.hypot(zz-a, xx-b)+(0 if k[0].isupper() else 1.6) for k, (a, b) in place.items()], 0); free = land & ~need & ~keep & (c == Y.GRASS); inner = free & (coast > 1.9)
    f = inner & (town > 3.2) & ~binary_dilation(keep); n = G.noise((h, w), 5, 21+seed)+.10*np.minimum(distance_transform_edt(~need), 4); q = f & (n > np.sort(n[f])[::-1][min(int(hills*land.sum()*1.25), f.sum()-1)]); q = binary_opening(q, np.ones((3, 3)))
    ids, _ = label(q); q &= np.bincount(ids.ravel())[ids] >= 9; c[q] = Y.MOUNTAIN
    f = free & (c == Y.GRASS) & (town > 2.2); n = G.noise((h, w), 4, 63+seed)+2.*gaussian_filter(q.astype(float), 1.6)
    q = f & (n > np.sort(n[f])[::-1][min(int(woods*land.sum()), f.sum()-1)]); q = binary_closing(q, np.ones((2, 2))) & f; q = binary_opening(q, np.ones((2, 2))); ids, _ = label(q); q &= np.bincount(ids.ravel())[ids] >= 5; c[q] = Y.FOREST
    return c

def ground(name, w, cls, need, keep, place, src=None, seeds=range(6), budget='60', **kw):
    x0, z0, x1, z1 = N.BOX[name]; want = wants(name, cls, need, keep, place, **kw); h, wd = cls.shape; land = ~np.isin(cls, (Y.OCEAN, Y.SHALLOWS)); coast = distance_transform_edt(land)
    st = B.Stacks(B.TERRAIN, w); cat = st.cat[st.ix[z0:z1, x0:x1]]; shore = (cat == B.W).any((2, 3)) & (coast <= 2.3); foam = (cat == B.S).any((2, 3)) & (coast <= 2.1)
    sandy = foam | (np.isin(cls, (Y.BEACH, Y.SAND)) & (coast <= 2.1)); land4 = (cat != B.W).transpose(0, 2, 1, 3).reshape(h*8, wd*8)
    draw = land & ~shore & ~(sandy & ~need) & ~keep & (coast > 1.2); draw[[0, 1, -1, -2]] = draw[:, [0, 1, -1, -2]] = False; k = np.full((h, wd), D.ABYSS); k[draw] = D.GROUND
    NC.FIT[:] = 6.; NC.fit(); NC.FIT[Y.FOREST, NC.FIT[Y.FOREST] > 5] = 45; NC.FIT[Y.MOUNTAIN] *= 2.2; NC.FIT[Y.MOUNTAIN, Y.FOREST] = 14; NC.FIT[Y.GRASS, Y.FOREST] = 2; NC.FIT[Y.GRASS, [Y.RIVER, Y.LAKE]] = 14
    tight = binary_dilation(sandy & ~need & ~draw) | ~draw; want[tight & np.isin(want, (Y.FOREST, Y.MOUNTAIN))] = Y.GRASS; print('wanted after trimming: wood', int((want == Y.FOREST).sum()), 'hill', int((want == Y.MOUNTAIN).sum()), 'drawn', int(draw.sum()))                 # nothing tall against ground that is settled already: it would be cut
    for dry in (Y.SAND, Y.BEACH): NC.FIT[Y.GRASS, dry] = 40
    NC.WOOD = (2, 2); N.PLAN[name] = dict(sites=[], roadlinks={}, riverlinks={}); NC.targets = lambda n, old: (want.copy(), land, land4, k, need & draw, np.zeros_like(land)); old = w.copy(); src = src or NC.Source(); import naval_extended_world as X; B.TERRAIN = X.ExtendedTerrain(B.ROOT, block_rows=656)
    argv, sys.argv = sys.argv, ['', '', '', '', '', '0', budget]; best = None
    try:
        for s in seeds:
            seen = []; lo, up, lab = NC.compose(name, old, src, s, lambda *a, **q: (seen.append(a), print(*a, flush=True))); e = float(str(seen[-1][1]).split()[1]) if len(seen[-1]) > 1 else 0
            if best is None or e < best[0]: best = (e, lo, up)
    finally: sys.argv = argv
    w = w.copy(); w[0, z0:z1, x0:x1][draw] = best[1][draw]; w[1, z0:z1, x0:x1][draw] = best[2][draw]; return w, want

def mend(name, w, frozen, share=.2, seed=4):
    """where two pieces still meet in a hard edge, the cells there are chosen again"""
    from native import classify
    x0, z0, x1, z1 = N.BOX[name]; t = B.TERRAIN; cls = classify(t, w[0], w[1])[z0:z1, x0:x1]; st = B.Stacks(t, w); J = Y.joins(st); Y.WAYS[name].setdefault('pits', [])
    want = cls.copy(); land = ~np.isin(cls, (Y.OCEAN, Y.SHALLOWS)); h, wd = cls.shape; zz, xx = np.indices((h, wd)); town = np.min([np.hypot(zz-a, xx-b) for k, (a, b) in Y.WAYS[name]['places'].items() if k[0].isupper()], 0)
    f = land & (cls == Y.GRASS) & ~frozen & (distance_transform_edt(land) > 1.6) & (town > 2.6); n = G.noise((h, wd), 3.6, 40+seed)+.5*gaussian_filter((cls == Y.FOREST).astype(float), 1.2); lack = int(share*land.sum()-(cls == Y.FOREST).sum())   # and woods where the ground is still open
    q = f & (n > np.sort(n[f])[::-1][min(max(lack, 0), f.sum()-1)]); q = binary_opening(q | (cls == Y.FOREST), np.ones((2, 2))) & f; ids, _ = label(q); q &= np.bincount(ids.ravel())[ids] >= 5; want[q] = Y.FOREST; print('more wood', int(q.sum()), 'of', int(f.sum()))
    w = Y.ground(name, w.copy(), st, J, cls, want, np.zeros(cls.shape, bool), frozen)
    import zealandia_shore as ZS; st = B.Stacks(t, w); nh, nv = ZS.joins(st)                       # what is still hard-edged: softened a run at a time
    for turn in range(3):
        c = st.ix[z0:z1, x0:x1].copy(); m = np.zeros((h, wd), bool); q = nh[c[:, :-1], c[:, 1:]] > 22; m[:, :-1] |= q; m[:, 1:] |= q; q = nv[c[:-1], c[1:]] > 22; m[:-1] |= q; m[1:] |= q
        m &= distance_transform_edt(land) > 1.2; act = binary_dilation(m, np.ones((3, 3)) if turn else None) & land & ~frozen; act[[0, 1, -1, -2]] = act[:, [0, 1, -1, -2]] = False
        flat = st.cat[c].transpose(0, 2, 1, 3).reshape(h*8, wd*8); rng = np.repeat(np.repeat(G.noise((h*2, wd*2), 2.5, 5+turn), 4, 0), 4, 1); soft = np.stack([gaussian_filter((flat == k).astype(np.float32), 4.) for k in range(5)], -1); soft[..., B.S] += .22*rng; soft[..., B.W] = flat == B.W
        T4 = np.where(flat == B.W, B.W, soft.argmax(-1)).reshape(h, 8, wd, 8).transpose(0, 2, 1, 3).reshape(h, wd, 64); st.ix[z0:z1, x0:x1] = ZS.lines(st, nh, nv, c, act, T4, 6-turn)
    # the woods last, as whole rounded patches on ground that is open by now
    c = st.ix[z0:z1, x0:x1].copy(); flat = st.cat[c].transpose(0, 2, 1, 3).reshape(h*8, wd*8).copy(); full = (flat.reshape(h, 8, wd, 8) == B.G).all((1, 3)); cl = classify(t, st.lo[st.ix], st.up[st.ix])[z0:z1, x0:x1]; lack = share*land.sum()-(cl == Y.FOREST).sum()
    g_ = (flat.reshape(h, 8, wd, 8) == B.G).mean((1, 3)) > .8; f = g_ & land & ~frozen & (distance_transform_edt(land) > 1.2) & (town > 2.2); n = G.noise((h, wd), 3.4, 90+seed)+.35*gaussian_filter((cl == Y.FOREST).astype(float), 1); q = f & (n > np.sort(n[f])[::-1][int(min(max(lack*1.5, 0), f.sum()*.8))])
    q = binary_opening(binary_closing(q, np.ones((2, 2))) & f, np.ones((2, 2))); ids, _ = label(q); q &= np.bincount(ids.ravel())[ids] >= 4; print('room for wood', int(f.sum()))
    big = np.repeat(np.repeat(q.astype(np.float32), 8, 0), 8, 1); big = gaussian_filter(big, 3.4)+.24*np.repeat(np.repeat(G.noise((h*2, wd*2), 2, 8), 4, 0), 4, 1)
    yy, xx4 = (np.indices((h*8, wd*8))+.5)/8
    for x, z, r in Y.WAYS[name].get('woods', ()): big = np.maximum(big, .5+.5*(r-np.hypot(yy-z, (xx4-x)*.85))+.55*np.repeat(np.repeat(G.noise((h*2, wd*2), 3, int(x*7+z)), 4, 0), 4, 1)); q |= (np.hypot(zz+.5-z, xx+.5-x) < r+.6) & f          # and by hand where the eye wants one
    big[~np.repeat(np.repeat(f, 8, 0), 8, 1)] = 0; big = gaussian_filter(big, 1.5); flat[(big > .5) & (flat == B.G)] = B.F; act = binary_dilation(q, np.ones((3, 3))) & land & ~frozen
    print('wood lacking', round(float(lack)), 'planted', int(q.sum())); T4 = flat.reshape(h, 8, wd, 8).transpose(0, 2, 1, 3).reshape(h, wd, 64); st.ix[z0:z1, x0:x1] = ZS.lines(st, nh, nv, c, act, T4, 9)
    w[0], w[1] = st.lo[st.ix], st.up[st.ix]; return w
