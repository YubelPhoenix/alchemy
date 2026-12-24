"""Fill the design map's pits (chasms, lava lakes) with the deep-water art that each land's light turns into void or lava.
Works on finished words: every remaining light-water cell inside a land's pits, and any lake the design does not draw."""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, binary_opening, label, gaussian_filter
import beaches as B, nereth_design as D, nereth_lands as N
OLD = None
DEEP = (1, 2, 3, 6)

def art_index(st, t):
    from PIL import Image
    from naval_continents import ROOT, ART
    ts = np.concatenate([np.array(Image.open(ROOT/ART/f'tiles_{s}.png')).reshape(8, 8, 16, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8) for s in ('a', 'b', 'lower_c', 'lower_d')]); met = np.asarray(t.metatiles)
    sh = [ts[met+256*l].reshape(-1, 2, 2, 8, 8).transpose(0, 1, 3, 2, 4).reshape(-1, 16, 16) for l in (0, 1)]; a, b = sh[0][st.lo & 0xffff], sh[1][st.up & 0xffff]; return np.where(b, b, a)

def fill(name, w, st, ix):
    x0, z0, x1, z1 = N.BOX[name]; px, _ = D.classes(); k = D.cells(px)[z0:z1, x0:x1]; h, wd = k.shape
    deepf = np.isin(ix, DEEP).reshape(-1, 256).mean(1); lw = (st.cat == 0).reshape(len(st.lo), 64)                    # share of deep art; water by collision
    lightwater = (st.cat == 0).mean((1, 2)) - deepf; key = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(st.lo, st.up))}
    cur = np.array([[key[(int(a), int(b))] for a, b in zip(r, s)] for r, s in zip(w[0, z0:z1, x0:x1], w[1, z0:z1, x0:x1])])
    c4 = st.cat[cur].transpose(0, 2, 1, 3).reshape(h*8, wd*8); sea, n = label(c4 == 0); s = np.bincount(sea.ravel()); s[0] = 0; outer = sea == s.argmax(); inland = (c4 == 0) & ~outer
    wide = binary_dilation(binary_opening(k == D.PIT, np.ones((3, 3)))) & (k == D.PIT); cls = N.design(name, OLD)[0]       # narrow chasms keep the river art they were drawn with
    cross = binary_dilation(cls == N.BRIDGE, np.ones((3, 3))) | (cls == N.PATH); wide &= ~cross; want = np.repeat(np.repeat(wide, 8, 0), 8, 1); want = gaussian_filter(want.astype(float), 3.) > .42
    lake = inland.reshape(h, 8, wd, 8).any((1, 3)) & (lightwater[cur] > .12); pit = want | (inland & np.repeat(np.repeat(lake, 8, 0), 8, 1))
    act = (want.reshape(h, 8, wd, 8).any((1, 3)) | lake) & ~(outer.reshape(h, 8, wd, 8).any((1, 3)))
    act = binary_dilation(act) & ~cross & ~(outer.reshape(h, 8, wd, 8).any((1, 3))) & (k != D.ABYSS) & (k != D.WALL); act[[0, -1]] = act[:, [0, -1]] = False
    tall = (st.cat[cur] == B.M).mean((2, 3)) > .5; act &= ~(tall & ~lake & ~wide)                                       # leave peaks standing
    if name == 'Hollow Lands':
        for X, Z in N.FIXED: act[max(0, Z//32-z0-4):Z//32-z0+5, max(0, (X-5120)//32-x0-4):(X-5120)//32-x0+5] = False
    dm = np.isin(ix, DEEP).reshape(-1, 8, 2, 8, 2).mean((2, 4)) > .4; ok = np.nonzero((lightwater < .03) & (deepf+lightwater < 1.01))[0]          # each stack's own deep pattern
    pat = (want | (inland & np.repeat(np.repeat(lake, 8, 0), 8, 1))); pat = gaussian_filter(pat.astype(float), 2.5) > .5
    P4 = pat.reshape(h, 8, wd, 8).transpose(0, 2, 1, 3).reshape(h, wd, 64); dk = dm[ok].reshape(len(ok), 64).astype(np.float32); rockk = (st.cat[ok] == B.M).reshape(len(ok), 64).astype(np.float32); wetk = (st.cat[ok] == 0).reshape(len(ok), 64).astype(np.float32); sandk = (st.cat[ok] == B.S).reshape(len(ok), 64).astype(np.float32)
    nh, nv = st.join_costs(80.); zs, xs = np.nonzero(act); print(name, 'banks available', int(((deepf[ok] > .1) & (deepf[ok] < .9)).sum()))
    unary = {}
    for z, x in zip(zs, xs):
        t = P4[z, x].astype(np.float32); unary[z, x] = 2.2*(dk @ (1-t) + (1-dk) @ t) + 2.*(rockk.sum(1)) + 3*(wetk*(1-dk)).sum(1) + .4*sandk.sum(1); cur[z, x] = ok[unary[z, x].argmin()]
    for it in range(14):
        moved = 0
        for z, x in zip(zs, xs):
            if (z+x+it) % 2: continue
            e = unary[z, x]+.8*(nh[cur[z, x-1], ok]+nh[ok, cur[z, x+1]]+nv[cur[z-1, x], ok]+nv[ok, cur[z+1, x]]); b = ok[e.argmin()]
            if b != cur[z, x]: cur[z, x] = b; moved += 1
        if it > 2 and not moved: break
    w[0, z0:z1, x0:x1], w[1, z0:z1, x0:x1] = st.lo[cur], st.up[cur]; print(name, 'pit cells', len(zs)); return w
def run(w, old, lands=('Hollow Lands', 'Namaris', 'Obsidian Expanse')):
    from naval_extended_world import ExtendedTerrain
    global OLD; OLD = old; t = ExtendedTerrain(B.ROOT, block_rows=656); B.TERRAIN = t; st = B.Stacks(t, w); ix = art_index(st, t)
    for n in lands: w = fill(n, w, st, ix)
    return w
if __name__ == '__main__': w = np.load(sys.argv[1]); np.save(sys.argv[2], run(w, np.load(sys.argv[3])))
