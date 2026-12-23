"""Mend Nereth's shores: where the drawing of the coast or of the shallows is cut off square, the cells there are chosen again from the original
map's own stacks. Land stays land and water stays water. Usage: nereth_shore.py [--install] [--out F]"""
import argparse, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'runner')]
import beaches as B, nereth_lands as N, nereth_ways as Y
from native import cell_collision
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--install', action='store_true'); ap.add_argument('--out', default='/tmp/nereth_ways/shore.npy'); ap.add_argument('--load', action='store_true'); a = ap.parse_args(); out = Path(a.out); out.parent.mkdir(exist_ok=True)
    w = B.load(); old = w.copy(); t = B.TERRAIN = B.ExtendedTerrain(B.ROOT, block_rows=656)
    if a.load: w = np.load(out)
    else:
        st = B.Stacks(t, w); import nereth_pits as P; ix = P.art_index(st, t); deep = np.isin(ix, P.DEEP).reshape(len(st.lo), -1).mean(1); nh, nv = Y.joins(st, strict=True); key = {(int(p), int(q)): i for i, (p, q) in enumerate(zip(st.lo, st.up))}; H, W = w.shape[1:]
        cur = np.array([[key[int(p), int(q)] for p, q in zip(r, s)] for r, s in zip(w[0], w[1])]); K = len(st.lo); cat = st.cat[cur]; wet = (cat == B.W); sea4 = wet.transpose(0, 2, 1, 3).reshape(H*8, W*8)
        ids, _ = label(sea4); size = np.bincount(ids.ravel()); size[0] = 0; sea4 = ids == size.argmax(); sea = sea4.reshape(H, 8, W, 8).any((1, 3)); allsea = sea4.reshape(H, 8, W, 8).all((1, 3)); near = distance_transform_edt(allsea) <= 6; near &= distance_transform_edt(~sea) <= 2.5
        def jars(c):
            m = np.zeros((H, W), bool); q = nh[c[:, :-1], c[:, 1:]] > 24; m[:, :-1] |= q; m[:, 1:] |= q; q = nv[c[:-1], c[1:]] > 24; m[:-1] |= q; m[1:] |= q; return m
        plain = (st.up & 0xffff) == (B.EMPTY_UP & 0xffff); keep = np.zeros((H, W), bool)
        mine = np.array([(int(q) & 0xffff) >= 4488 for q in st.up]); keep |= mine[cur]                      # our own roads, rivers and pools
        zz, xx = np.indices((H, W))                                                               # berths and landings stand where the game's own numbers say
        for X, Z in N.FIXED+[(7888, 3928), (7912, 3928), (8128, 3384), (8128, 3412)]: keep |= np.hypot(zz+.5-Z/32, xx+.5-(X-5120)/32) < 2.4
        keep |= np.isin(w[1] & 0xffff, (0xeca, 0x491)); act = binary_dilation((jars(cur) & near) | ((deep[cur] > .25) & allsea), np.ones((3, 3))) & near & ~keep; act[:3] = act[-3:] = False; act[:, :3] = act[:, -3:] = False; print('jarring', int((jars(cur) & near).sum()), 'to choose again', int(act.sum()), flush=True)
        flat = cat.transpose(0, 2, 1, 3).reshape(H*8, W*8); hot = np.eye(5, dtype=np.float32)[st.cat.reshape(K, 64)]; soft = np.stack([gaussian_filter((flat == k).astype(np.float32), 1.6) for k in range(5)], -1).argmax(-1); P4 = soft.reshape(H, 8, W, 8).transpose(0, 2, 1, 3).reshape(H, W, 64); U = {}
        for z, x in np.argwhere(act):
            e = np.zeros(K, np.float32)
            for k in range(5):
                m = P4[z, x] == k
                if m.any(): e += hot[:, m].sum(1) @ B.COST[k]
            if allsea[z, x] or sea4[max(0, z*8-8):z*8+16, max(0, x*8-8):x*8+16].mean() > .55: e += 64*70*(deep > .25)/9                 # a river's dark water has no place in the open sea
            now = wet[z, x].reshape(64); e = e/64*9; e += 260*np.maximum(0, np.abs(hot[:, :, B.W].mean(1)-now.mean())-.3); e[mine] += 900; U[z, x] = e      # never much more land or water than before
        spots = [tuple(map(int, q)) for q in np.argwhere(act)]; start = cur.copy()
        def energy(c): return sum(U[q][c[q]] for q in spots)+nh[c[:, :-1], c[:, 1:]][act[:, 1:] | act[:, :-1]].sum()+nv[c[:-1], c[1:]][act[1:] | act[:-1]].sum()
        top = None
        for seed in (1,):
            rng = np.random.default_rng(seed); c = start.copy()
            for it in range(46):
                heat = 8*(1-it/36)**2 if it < 36 else 0
                for z, x in spots:
                    if (z+x+it) % 2: continue
                    e = U[z, x]+nh[c[z, x-1]]+nh[:, c[z, x+1]]+nv[c[z-1, x]]+nv[:, c[z+1, x]]
                    if heat: e = e-heat*rng.gumbel(size=K).astype(np.float32)*.6
                    c[z, x] = e.argmin()
            v = energy(c); print('try', seed, round(float(v)), 'left', int((jars(c) & near).sum()), flush=True)
            if top is None or v < top[0]: top = (v, c)
        w[0], w[1] = st.lo[top[1]], st.up[top[1]]; np.save(out, w)
    print('cells changed', int((w != old).any(0).sum()))
    if a.install: B.save(w, old)
if __name__ == '__main__': main()
