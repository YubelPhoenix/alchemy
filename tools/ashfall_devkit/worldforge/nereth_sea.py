"""The sea round Nereth's lands: scraps of land lost in the water go, and the water is shallow by the shore and deepens smoothly outward.
Only cells that are wholly water on the finished map, or that belong to a scrap, are drawn again; every shore cell stays as it is."""
import sys
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label
import beaches as B, nereth_lands as N, nereth_pits as P
def run(w, old):
    from naval_extended_world import ExtendedTerrain
    t = ExtendedTerrain(B.ROOT, block_rows=656); B.TERRAIN = t; st = B.Stacks(t, old); ix = P.art_index(st, t); K = len(st.lo); n = ix.reshape(K, 256)
    key = {(int(a) & 0xffffffff, int(b)): i for i, (a, b) in enumerate(zip(st.lo, st.up))}
    cur = np.array([[key.get((int(a) & 0xffffffff, int(b)), -1) for a, b in zip(r, s)] for r, s in zip(w[0], w[1])]); wet = (st.cat == 0).all(axis=tuple(range(1, st.cat.ndim)))
    # plain water: wholly sea, and only the colours the old open sea uses
    ok = [(int(a) & 0xffffffff, int(b)) for a, b in zip(old[0].ravel(), old[1].ravel())]; q = np.array([key.get(k, -1) for k in ok]).reshape(old[0].shape); land_old = ~wet[np.maximum(q, 0)] | (q < 0)
    open_sea = q[~binary_dilation(land_old, iterations=1)]; ids, count = np.unique(open_sea[open_sea >= 0], return_counts=True); common = np.unique(n[ids[np.argsort(-count)[:12]]])
    use = np.array([i for i in ids if wet[i] and np.isin(n[i], common).mean() > .97]); hist = np.array([np.bincount(n[i], minlength=256)[:256] for i in use])
    # depth of each stack from how far offshore the old world used it
    d0 = distance_transform_edt(~land_old); depth = np.array([d0[q == i].mean() for i in use]); lum = t_lum(n[use]); print('water stacks', len(use), 'depth/lum', np.corrcoef(depth, lum)[0, 1].round(2))
    dark = (lum.max()-lum)/(np.ptp(lum)+1e-6); have = cur >= 0; sea = have & wet[np.maximum(cur, 0)]; lab, m = label(~sea, np.ones((3, 3))); size = np.bincount(lab.ravel()); scrap = np.zeros_like(sea)
    same = (w == old).all(0)
    for i in range(1, m+1):
        if size[i] <= 5 and not same[lab == i].all(): scrap |= lab == i
    zone = np.zeros_like(sea)
    for x0, z0, x1, z1 in N.BOX.values(): zone[max(0, z0-3):z1+3, max(0, x0-3):x1+3] = True
    zone |= binary_dilation(~same, iterations=2)
    for X, Z in N.FIXED:
        a, b = (X-5120)//32, Z//32; scrap[max(0, b-3):b+4, max(0, a-3):a+4] = False
    main = ~sea & ~scrap; lab2, m2 = label(sea | scrap); s2 = np.bincount(lab2.ravel()); lake = (s2[lab2] < 400) & (lab2 > 0)
    blue = np.isin(n, np.unique(n[use])).mean(1) > .985; todo = zone & (sea | scrap) & (np.isin(cur, list(use)+list(cur[scrap])) | (have & blue[np.maximum(cur, 0)])) & ~(lake & ~scrap & same); todo[[0, -1]] = False; todo[:, [0, -1]] = False
    for X, Z in N.FIXED: a, b = (X-5120)//32, Z//32; todo[max(0, b-3):b+4, max(0, a-3):a+4] = False      # the passage and the berth stay exactly as they are
    rng = np.random.default_rng(6); noise = gaussian_filter(rng.normal(size=sea.shape), 4); noise /= noise.std(); d = distance_transform_edt(~main); want = np.clip((d-3.2+noise*1.1)/2.6, 0, 1); want[lake] = 0
    side = lambda a: n[use].reshape(-1, 16, 16)[a].astype(np.int32); col = PAL[n[use]].reshape(len(use), 16, 16, 3); allc = PAL[n].reshape(K, 16, 16, 3)
    dist = lambda a, b: np.abs(a-b).mean((-1, -2)); C = np.maximum(cur, 0).copy(); U = {}; moved = 0
    start = np.where(todo, use[np.abs(dark[None, None]-want[..., None]).argmin(-1)], C); C = start; zs, xs = np.nonzero(todo)
    for it in range(8):
        for z, x in zip(zs, xs):
            if (z+x+it) % 2: continue
            e = 34*np.abs(dark-want[z, x])+1.6*(dist(col[:, :, 0], allc[C[z, x-1], :, 15])+dist(col[:, :, 15], allc[C[z, x+1], :, 0])+dist(col[:, 0], allc[C[z-1, x], 15])+dist(col[:, 15], allc[C[z+1, x], 0]))
            C[z, x] = use[int(e.argmin())]
    ch = todo & (C != cur); w = w.copy(); w[0][ch] = st.lo[C[ch]] & 0xffffffff; w[1][ch] = st.up[C[ch]]; print('sea cells redrawn', int(ch.sum()), 'scraps', int((scrap & todo).sum())); return w
from PIL import Image
PAL = None
def t_lum(n): return PAL[n].mean((1, 2))
if __name__ == '__main__':
    import re
    L = (B.ROOT/'games/tbs/src/scene/lower_world_light.inc').read_text().split('sLights', 1)[1].split('=', 1)[1]; c = np.array([int(v, 0) for v in re.findall(r'0x[0-9a-fA-F]+|\d+', re.findall(r'\{([^{}]+)\}', L)[3])]); c = np.concatenate([c, np.zeros(256-len(c), int)])
    PAL = np.stack([(c & 31)*8, (c >> 5 & 31)*8, (c >> 10 & 31)*8], 1).astype(np.float32); np.save(sys.argv[2], run(np.load(sys.argv[1]), np.load(sys.argv[3])))
