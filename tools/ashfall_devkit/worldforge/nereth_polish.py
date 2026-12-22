"""Last pass over Nereth's finished words: remove what the quilting left behind. Square patches, torn seams, snow or river corners where
there is no snow or river, and scraps in the open sea are re-drawn with the native stack that keeps the ground's shape and joins best."""
import sys
import numpy as np
from scipy.ndimage import binary_dilation, label
import beaches as B, nereth_lands as N, nereth_pits as P
LUM = None
def polish(w, st, ix, name, protect, rounds=10):
    x0, z0, x1, z1 = N.BOX[name]; key = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(st.lo, st.up))}; cur = np.array([[key.get((int(a), int(b)), -1) for a, b in zip(r, s)] for r, s in zip(w[0, z0:z1, x0:x1], w[1, z0:z1, x0:x1])])
    cls, land, _, k = N.design(name, protect); h, wd = cur.shape; K = len(st.lo); fl = st.cat.reshape(K, 64); one = np.eye(5, dtype=np.float32)[fl]
    n = ix.reshape(K, 256); blank = (n == 0).mean(1) > .3; snow = np.isin(n, (156, 158)).mean(1); deep = np.isin(n, P.DEEP).mean(1); orange = np.isin(n, (179, 198, 206, 215)).mean(1); nh, nv = st.join_costs(80.)
    wet = (st.cat == 0).reshape(K, -1).all(1); u_, c_ = np.unique(cur[(cur >= 0) & wet[np.maximum(cur, 0)]], return_counts=True); lum = LUM[n]; dark = lum[u_].mean(1); far = u_[dark <= np.quantile(np.repeat(dark, c_), .15)+1]; abyssal = np.setdiff1d(np.unique(n[far]), np.unique(n[u_[dark >= np.quantile(np.repeat(dark, c_), .8)]])); abyssal = np.intersect1d(abyssal, (8, 11, 15, 18)); shore = (st.cat == 0).reshape(K, -1).mean(1) > .1; dim = ~wet & shore & (np.isin(n, abyssal).mean(1) > .12)      # a shore piece drawn for deep water
    own = np.zeros((h, wd), bool); own[1:-1, 1:-1] = True; own &= (cur >= 0) & (k != N.D.ABYSS) & (k != N.D.WALL) & (binary_dilation(land, iterations=5))
    for X, Z in N.FIXED:
        a, b = (X-5120)//32-x0, Z//32-z0
        if 0 <= a < wd and 0 <= b < h: own[max(0, b-4):b+5, max(0, a-4):a+5] = False
    base = cur.copy(); water = (st.cat[np.maximum(cur, 0)] == 0).all((2, 3)); river = np.isin(cls, (N.RIVER, N.BRIDGE)); near = binary_dilation(river | (k == N.D.PIT), np.ones((3, 3)))
    total = 0
    for it in range(rounds):
        J = np.zeros((h, wd)); c = np.maximum(cur, 0); a = nh[c[:, :-1], c[:, 1:]]; b = nv[c[:-1], c[1:]]; J[:, :-1] += a; J[:, 1:] += a; J[:-1] += b; J[1:] += b
        odd = blank[c] | dim[c] | (snow[c] > .04) & ((name != 'Namaris') | (cls != N.SNOW)) | (deep[c] > .06) & ~near | (orange[c] > .08) & ~near
        zs, xs = np.nonzero(own & ((J > 26) | odd)); moved = 0
        for z, x in zip(zs, xs):
            if (z+x+it) % 2: continue
            t = one[base[z, x]]; u = .42*(t @ B.COST * one.swapaxes(0, 1).swapaxes(0, 1)).sum((1, 2)) if False else .42*np.einsum('si,ksi->k', t @ B.COST, one)
            if not (name == 'Namaris' and cls[z, x] == N.SNOW): u = u+400*snow
            u = u+900*blank+250*dim
            if not near[z, x]: u = u+300*deep+200*orange
            e = u+nh[c[z, x-1], :]+nh[:, c[z, x+1]]+nv[c[z-1, x], :]+nv[:, c[z+1, x]]; q = int(e.argmin())
            if q != cur[z, x]: cur[z, x] = q; c[z, x] = q; moved += 1
        total += moved
        if not moved and it % 2: break
    ch = cur != base; ok = cur >= 0; w[0, z0:z1, x0:x1][ok & ch] = st.lo[cur[ok & ch]] & 0xffffffff; w[1, z0:z1, x0:x1][ok & ch] = st.up[cur[ok & ch]]; print(name, 'cells redrawn', int(ch.sum())); return w
def run(w, old):
    from naval_extended_world import ExtendedTerrain
    t = ExtendedTerrain(B.ROOT, block_rows=656); B.TERRAIN = t; st = B.Stacks(t, old); have = {(int(a), int(b)) for a, b in zip(st.lo, st.up)}; print('stacks', len(have)); ix = P.art_index(st, t)
    for n in N.BOX: w = polish(w, st, ix, n, old)
    return w
if __name__ == '__main__':
    import re
    L = (B.ROOT/'games/tbs/src/scene/lower_world_light.inc').read_text().split('sLights', 1)[1].split('=', 1)[1]; c = np.array([int(v, 0) for v in re.findall(r'0x[0-9a-fA-F]+|\d+', re.findall(r'\{([^{}]+)\}', L)[3])]); c = np.concatenate([c, np.zeros(256-len(c), int)])
    LUM = ((c & 31)+(c >> 5 & 31)+(c >> 10 & 31))*8/3.
    np.save(sys.argv[2], run(np.load(sys.argv[1]), np.load(sys.argv[3])))
