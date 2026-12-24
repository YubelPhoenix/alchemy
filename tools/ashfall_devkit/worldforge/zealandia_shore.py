"""Zealandia's square-cut shores drawn again with bends in them, before its roads are laid. The outline is given here; the cells along it are chosen
from the game's own stacks, a whole row or column at a time so that each joins the next. Usage: zealandia_shore.py IN.npy OUT.npy [ways.pkl]"""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'runner')]
import beaches as B, geography as G, nereth_lands as N, nereth_pits as P, nereth_ways as Y
# where the sea begins, in cells of the whole map; the water lies on the right hand on the way along the line, as seen on the screen. kind: what the shore itself is
SHORE = [
 ('south-west of the north island', [(158.6, 107.4), (159.8, 109.2), (160.4, 111), (162.2, 112), (163, 113.4), (164.8, 113.8), (166, 115), (168.2, 115.2), (170, 115.9), (171.5, 117.3)]),
 ('the river mouth', [(154.2, 94.4), (155.3, 96), (154.9, 97.6), (156.2, 99.2), (156, 100.8), (157.4, 102), (157.9, 103.4), (158.3, 105), (158.7, 106.6)]),
 ('the east notch', [(171.8, 110.2), (170, 109), (169.3, 107.2), (167.8, 106.2), (167.4, 104.8), (165.8, 103.6)]),
 ('west of the lake', [(175.4, 125.6), (176.8, 126.6), (176.4, 128), (177.4, 129.3), (177.8, 130.6), (178.8, 131.8), (180, 132.7)]),
 ('the long shore north of Deep Berth', [(184.4, 135.3), (185.4, 136.4), (185, 137.8), (186.2, 139), (185.5, 140.6), (186.2, 142.2), (184.9, 143.8), (184.3, 145.2)])]
# ground cleared first (x0, z0, x1, z1, water too): a hill and woods the sea had sliced through, an inlet with square sides, what was left of a lake
CLEAR = [(182, 136, 190, 145, 0), (185, 134, 190, 137, 1), (157, 99, 162, 104, 1), (160, 107, 170, 112, 1), (165, 105, 172, 111, 0), (161, 110, 166, 115, 0)]
def joins(st):
    nh, nv = Y.joins(st, strict=True); return np.minimum(nh, 60), np.minimum(nv, 60)
def lines(st, nh, nv, cur, act, T4, weight=8):
    """choose the cells of `act` again, a whole run of a row or column at a time, so that each joins the next"""
    K = len(st.lo); h, wd = cur.shape; hot = np.eye(5, dtype=np.float32)[st.cat.reshape(K, 64)]; t = B.TERRAIN
    deep = np.isin(P.art_index(st, t), P.DEEP).reshape(K, -1).mean(1); mine = ((st.up & 0xffff) >= 4488) | np.isin(st.up & 0xffff, (0xeca, 0x491)); inkind = (hot[:, :, B.W].mean(1) > 0) & (deep > .02)
    M = 700; U, C = {}, {}
    for z, x in np.argwhere(act):
        e = np.zeros(K, np.float32)
        for k in range(5):
            m = T4[z, x] == k
            if m.any(): e += hot[:, m].sum(1) @ B.COST[k]
        e = e/64*weight+200*inkind+60*(deep > .1)+900*mine; c = np.argpartition(e, M)[:M]; U[z, x], C[z, x] = e[c], c
    best = None; runs = []
    for ax in (0, 1):
        for a in range(h if ax == 0 else wd):
            on = act[a] if ax == 0 else act[:, a]; i = 0
            while i < len(on):
                if on[i]:
                    j = i
                    while j < len(on) and on[j]: j += 1
                    runs.append([(a, k) if ax == 0 else (k, a) for k in range(i, j)]); i = j
                i += 1
    for seed in range(3):
        rng = np.random.default_rng(seed); c = cur.copy()
        for q in U: c[q] = C[q][(U[q]+rng.random(M)*12).argmin()]
        for it in range(9):
            old = c.copy(); hot_ = max(0, 10-2.2*it)
            for r in runs:
                flat_run = r[0][0] == r[-1][0] if len(r) > 1 else True; side, along = (nv, nh) if flat_run else (nh, nv); acc = back = None; B_ = []
                for n_, (z, x) in enumerate(r):
                    k = C[z, x]; up, dn = ((z-1, x), (z+1, x)) if flat_run else ((z, x-1), (z, x+1)); e = U[z, x]+side[c[up], k]+side[k, c[dn]]
                    if hot_: e = e+hot_*rng.random(M)
                    pr = (z, x-1) if flat_run else (z-1, x)
                    if n_ == 0: acc = e+along[c[pr], k]
                    else: s = acc[:, None]+along[np.ix_(C[pr], k)]; j = s.argmin(0); B_.append(j); acc = s[j, np.arange(M)]+e
                z, x = r[-1]; nx = (z, x+1) if flat_run else (z+1, x); acc = acc+along[C[z, x], c[nx]]; j = int(acc.argmin())
                for n_ in range(len(r)-1, -1, -1):
                    c[r[n_]] = C[r[n_]][j]
                    if n_: j = int(B_[n_-1][j])
            if it > 5 and (old == c).all(): break
        v = sum(U[q][C[q] == c[q]][0] for q in U)+nh[c[:, :-1], c[:, 1:]][act[:, 1:] | act[:, :-1]].sum()+nv[c[:-1], c[1:]][act[1:] | act[:-1]].sum(); a = act[:, 1:] | act[:, :-1]
        print('try', seed, round(float(v)), 'cells', len(U), 'joins that jar', int((nh[c[:, :-1], c[:, 1:]][a] > 24).sum()+(nv[c[:-1], c[1:]][act[1:] | act[:-1]] > 24).sum()), flush=True)
        if best is None or v < best[0]: best = (v, c)
    return best[1]
def main(src, dst, need=None, reach=2.3):
    w = np.load(src); t = B.TERRAIN = B.ExtendedTerrain(B.ROOT, block_rows=656); x0, z0, x1, z1 = N.BOX['Zealandia']; h, wd = z1-z0, x1-x0; st = B.Stacks(t, w); K = len(st.lo); nh, nv = joins(st); cur = st.ix[z0:z1, x0:x1].copy()
    if need is None: need = np.zeros((h, wd), bool)
    plain = np.nonzero(((st.up & 0xffff) == (B.EMPTY_UP & 0xffff)) & (st.cat == B.G).all((1, 2)))[0]; common = plain[np.bincount(st.ix[100:150, 90:135].ravel(), minlength=K)[plain].argmax()]
    for a, b, c, d, too in CLEAR:
        k = cur[b-z0:d-z0, a-x0:c-x0]; k[((~(st.cat[k] == B.W).all((2, 3)) & ~(st.cat[k] == B.S).any((2, 3))) | bool(too)) & ~need[b-z0:d-z0, a-x0:c-x0]] = common
    flat = st.cat[cur].transpose(0, 2, 1, 3).reshape(h*8, wd*8).copy(); yy, xx = np.indices(flat.shape); py, px = (yy+.5)/8+z0, (xx+.5)/8+x0; act = np.zeros((h, wd), bool); wob = np.repeat(np.repeat(G.noise((h*2, wd*2), 3, 9), 4, 0), 4, 1)
    for name, line in SHORE:
        q = np.array(line, float); best = np.full(flat.shape, 1e9); side = np.zeros(flat.shape); inside = np.zeros(flat.shape, bool)
        for i, (a, b) in enumerate(zip(q, q[1:])):
            v = b-a; u = ((px-a[0])*v[0]+(py-a[1])*v[1])/(v@v); s = np.clip(u, 0, 1); d = np.hypot(px-a[0]-s*v[0], py-a[1]-s*v[1]); near = d < best; best[near] = d[near]
            side[near] = ((px-a[0])*v[1]-(py-a[1])*v[0])[near]; ends = ((i > 0) | (u >= 0)) & ((i < len(q)-2) | (u <= 1)); inside[near] = ends[near]
        d = -np.sign(side)*best+.22*wob; near = inside & (best < (1.1 if name == 'west of the lake' else reach)); land = d < 0
        flat[near & land & (flat == B.W)] = B.G; flat[near & ~land] = B.W
        flat[near & land & (d > -1.05) & (flat != B.W)] = B.S
        act |= near.reshape(h, 8, wd, 8).any((1, 3))
    act &= ~need; act[[0, 1, -1, -2]] = act[:, [0, 1, -1, -2]] = False; hot = np.eye(5, dtype=np.float32)[st.cat.reshape(K, 64)]; soft = np.stack([gaussian_filter((flat == k).astype(np.float32), 1.) for k in range(5)], -1).argmax(-1); T4 = soft.reshape(h, 8, wd, 8).transpose(0, 2, 1, 3).reshape(h, wd, 64)
    best = lines(st, nh, nv, cur, act, T4)
    w[0, z0:z1, x0:x1], w[1, z0:z1, x0:x1] = st.lo[best], st.up[best]; np.save(dst, w); return w
if __name__ == '__main__':
    import pickle; main(sys.argv[1], sys.argv[2], pickle.load(open(sys.argv[3], 'rb'))['need'] if len(sys.argv) > 3 else None)
