"""Where Nereth's ground is cut off in a straight line (half a hill, a wood that ends like a hedge, sand or dark water with a square corner), the cells round the cut are chosen again from the original map's own
stacks. What can be walked, sailed or not stays so within a few dots; places, landings, roads, rivers and bridges are left alone.   nereth_mend.py [--from W.npy] [--install] [--only LAND]"""
import argparse, re, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'runner')]
import beaches as B, nereth_lands as N, nereth_ways as Y, nereth_pits as P
BOX = {**N.BOX, 'Varethia': (32, 60, 148, 186)}
def sites():
    h = (B.ROOT/'games/tbs/include/ashfall_lower_world.h').read_text(); d = {k: int(v) for k, v in re.findall(r'#define (\w+_[XZ]) (\d+)\b', h)}; out = [(d[k], d[k[:-1]+'Z']) for k in d if k.endswith('_X') and k[:-1]+'Z' in d]
    return out+N.FIXED+[(7888, 3928), (7912, 3928), (8128, 3384), (8128, 3412)]+[(int(a), int(b)) for a, b in re.findall(r'\{(\d{4,5}), (\d{3,4})', (B.ROOT/'games/tbs/src/scene/lower_world.c').read_text()) if int(a) >= 5120]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--from', dest='src'); ap.add_argument('--install', action='store_true'); ap.add_argument('--out', default='/tmp/mend.npy'); ap.add_argument('--only'); ap.add_argument('--wide', type=int, default=1); ap.add_argument('--look', action='store_true'); a = ap.parse_args()
    was = B.load(); w = np.load(a.src) if a.src else was.copy(); t = B.TERRAIN = B.ExtendedTerrain(B.ROOT, block_rows=656); st = B.Stacks(t, w); H, W = w.shape[1:]; K = len(st.lo)
    ix = P.art_index(st, t); deep = np.isin(ix, P.DEEP).reshape(K, -1).mean(1); nh, nv = Y.joins(st, strict=True); key = {(int(p), int(q)): i for i, (p, q) in enumerate(zip(st.lo, st.up))}; cur = np.array([[key[int(p), int(q)] for p, q in zip(r, s)] for r, s in zip(w[0], w[1])])
    from PIL import Image
    pal = np.array(Image.open(B.ROOT/P_ART()/'palette_a.png').getpalette(), float).reshape(-1, 3); lum = (pal @ (.3, .59, .11))[ix]                                          # and how hard the drawing itself breaks between two stacks
    e = {'r': lum[:, :, -1], 'l': lum[:, :, 0], 'b': lum[:, -1], 't': lum[:, 0], 'r1': lum[:, :, -2], 'l1': lum[:, :, 1], 'b1': lum[:, -2], 't1': lum[:, 1]}; own = np.array([(int(q) & 0xffff) >= 4488 for q in st.up])
    def hard(p, q, s, u): return (np.abs(e[s][p]-e[u][q]) > 16) & (np.abs(e[s][p]-e[u][q]) > 1.5*np.maximum(np.abs(e[s][p]-e[s+'1'][p]), np.abs(e[u][q]-e[u+'1'][q])))
    def jars(c):
        m = np.zeros((H, W), bool); q = (nh[c[:, :-1], c[:, 1:]] > 16) & (hard(c[:, :-1], c[:, 1:], 'r', 'l').mean(-1) > .45); m[:, :-1] |= q; m[:, 1:] |= q; q = (nv[c[:-1], c[1:]] > 16) & (hard(c[:-1], c[1:], 'b', 't').mean(-1) > .45); m[:-1] |= q; m[1:] |= q; return m
    for M, p, q in ((nh, 'r', 'l'), (nv, 'b', 't')):                                                         # a cut that shows costs as much again
        for i in range(0, K, 64): n = np.arange(i, min(K, i+64)); f = (np.abs(e[p][n][:, None]-e[q][None]) > np.maximum(16, 1.5*np.maximum(np.abs(e[p][n]-e[p+'1'][n])[:, None], np.abs(e[q]-e[q+'1'])[None]))).mean(-1); M[n] += np.where((M[n] > 16) & (f > .45), 45, 0)
    land = np.zeros((H, W), bool)
    for n, (x0, z0, x1, z1) in BOX.items():
        if not a.only or a.only == n: land[z0:z1, x0:x1] = True
    keep = own[cur] | np.isin(w[1] & 0xffff, (0xeca, 0x491)); zz, xx = np.indices((H, W))
    import json
    for d in json.loads((HERE/'nereth_ways.json').read_text())['drawn'].values():
        for line in d['roads']+d['rivers']:
            for (ax, az), (bx, bz) in zip(line, line[1:]):
                for f in np.linspace(0, 1, 12): keep[int((az+(bz-az)*f)//32), int((ax+(bx-ax)*f-5120)//32)] = True
    for X, Z in sites(): keep |= np.hypot(zz+.5-Z/32, xx+.5-(X-5120)/32) < 2.4
    bad = jars(cur) & land
    shade = lum.reshape(K, -1).mean(1); wetk = (st.cat == B.W).reshape(K, 64).all(1)
    wet4 = (st.cat[cur] == B.W).transpose(0, 2, 1, 3).reshape(H*8, W*8); lb, _ = label(wet4); big = np.bincount(lb.ravel()); big[0] = 0; sea4 = lb == big.argmax(); inland = (wet4 & ~sea4).reshape(H, 8, W, 8).any((1, 3)); open_ = sea4.reshape(H, 8, W, 8).all((1, 3)) & wetk[cur]
    away = distance_transform_edt(sea4.reshape(H, 8, W, 8).all((1, 3))); tone = shade[cur]; light, dark = np.median(tone[open_ & (away <= 2)]), np.median(tone[open_ & (away > 9)])          # shallow by the shore, deep further out
    usual = np.where(open_, np.interp(away, (2.5, 6), (light, dark)), np.nan); odd = open_ & (np.abs(tone-np.nan_to_num(usual)) > .55*abs(light-dark)) & (away < 5) & land; bad |= odd; keep |= inland       # rivers and lakes were drawn with care
    from nereth_design import classes, cells, ABYSS, WALL
    edge = np.isin(cells(classes()[0])[:H, :W], (ABYSS, WALL)); keep |= binary_dilation(edge, np.ones((5, 5)))
    bad &= ~own[cur]
    act = binary_dilation(bad, np.ones((2*a.wide+1,)*2)) & land & ~keep; act[:3] = act[-3:] = False; act[:, :3] = act[:, -3:] = False; print('cuts', int(bad.sum()), 'to choose again', int(act.sum()), flush=True)
    if a.look: np.save('/tmp/cuts.npy', bad); return
    cat = st.cat[cur]; flat = cat.transpose(0, 2, 1, 3).reshape(H*8, W*8); hot = np.eye(5, dtype=np.float32)[st.cat.reshape(K, 64)]; soft = np.stack([gaussian_filter((flat == k).astype(np.float32), 1.8) for k in range(5)], -1).argmax(-1); want = soft.reshape(H, 8, W, 8).transpose(0, 2, 1, 3).reshape(H, W, 64)
    wet = flat == B.W; ids, _ = label(wet); size = np.bincount(ids.ravel()); size[0] = 0; sea = ids == size.argmax(); foot = np.isin(st.cat.reshape(K, 64), (B.S, B.G)).mean(1); U = {}
    far = distance_transform_edt(sea)/8
    for z, x in np.argwhere(act):
        u = np.zeros(K, np.float32)
        for k in range(5):
            m = want[z, x] == k
            if m.any(): u += hot[:, m].sum(1) @ B.COST[k]
        u = u/64*9; now = cat[z, x].reshape(64); u += 260*np.maximum(0, np.abs(hot[:, :, B.W].mean(1)-(now == B.W).mean())-.25)+120*np.maximum(0, np.abs(foot-np.isin(now, (B.S, B.G)).mean())-.35); u[own] += 900
        if sea[z*8:z*8+8, x*8:x*8+8].mean() > .5: u += 460*(deep > .25)
        if wetk[cur[z, x]] and usual[z, x] == usual[z, x]: u += 4*np.maximum(0, np.abs(shade-usual[z, x])-4)
        U[z, x] = u
    spots = [tuple(map(int, q)) for q in np.argwhere(act)]; best = None; start = cur.copy()
    def energy(c): return sum(U[q][c[q]] for q in spots)+nh[c[:, :-1], c[:, 1:]][act[:, 1:] | act[:, :-1]].sum()+nv[c[:-1], c[1:]][act[1:] | act[:-1]].sum()
    for seed in (1, 2):
        rng = np.random.default_rng(seed); c = start.copy()
        for it in range(40):
            heat = 8*(1-it/30)**2 if it < 30 else 0
            for z, x in spots:
                if (z+x+it) % 2: continue
                v = U[z, x]+nh[c[z, x-1]]+nh[:, c[z, x+1]]+nv[c[z-1, x]]+nv[:, c[z+1, x]]
                if heat: v = v-heat*rng.gumbel(size=K).astype(np.float32)*.6
                c[z, x] = v.argmin()
        v = energy(c); print('try', seed, round(float(v)), 'cuts left', int((jars(c) & land).sum()), flush=True)
        if best is None or v < best[0]: best = (v, c)
    w = w.copy(); w[0], w[1] = st.lo[best[1]], st.up[best[1]]; np.save(a.out, w); print('cells changed', int((w != was).any(0).sum()))
    if a.install: B.save(w, was)
def P_ART():
    from naval_continents import ART
    return ART
if __name__ == '__main__': main()
