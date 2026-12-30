"""After nereth_mend.py: rivers that reach the sea get their own drawing back, and squares of water darker or lighter than all the water round them are chosen again.   nereth_tidy.py BEFORE.npy AFTER.npy OUT.npy [--install]"""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, generic_filter, label, distance_transform_edt
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'runner')]
import beaches as B, nereth_ways as Y, nereth_pits as P
from PIL import Image
from naval_continents import ART
def main():
    before, w = np.load(sys.argv[1]), np.load(sys.argv[2]); was = B.load(); t = B.TERRAIN = B.ExtendedTerrain(B.ROOT, block_rows=656); st = B.Stacks(t, np.concatenate([before, w], 1)); H, W = w.shape[1:]; K = len(st.lo); ix = P.art_index(st, t); deep = np.isin(ix, P.DEEP).reshape(K, -1).mean(1)
    key = {(int(p), int(q)): i for i, (p, q) in enumerate(zip(st.lo, st.up))}; idx = lambda v: np.array([[key[int(p), int(q)] for p, q in zip(r, s)] for r, s in zip(v[0], v[1])]); a, c = idx(before), idx(w)
    river = (deep[a] > .08) & (deep[a] < .9); river = binary_dilation(river, np.ones((3, 3))); c[river] = a[river]; print('river cells back', int((river & (idx(w) != a)).sum()))
    lum = (np.array(Image.open(B.ROOT/ART/'palette_a.png').getpalette(), float).reshape(-1, 3) @ (.3, .59, .11))[ix]; shade = lum.reshape(K, -1).mean(1); wetk = (st.cat == B.W).reshape(K, 64).all(1) & (deep < .02); nh, nv = Y.joins(st, strict=True)
    waters = np.unique(c[wetk[c]]); near = distance_transform_edt(wetk[c]) ; total = 0
    for it in range(8):
        tone = np.where(wetk[c], shade[c], np.nan); mid = generic_filter(tone, lambda v: np.nan if np.isnan(v).sum() > 14 else np.nanmedian(v), 5, mode='nearest'); odd = wetk[c] & ~river & (np.abs(tone-np.nan_to_num(mid, nan=1e3)) > 9) & ~np.isnan(mid); n = 0
        for z, x in np.argwhere(odd):
            if not (0 < z < H-1 and 0 < x < W-1): continue
            e = 5*np.abs(shade[waters]-mid[z, x])+nh[c[z, x-1], waters]+nh[waters, c[z, x+1]]+nv[c[z-1, x], waters]+nv[waters, c[z+1, x]]; k = waters[e.argmin()]
            if k != c[z, x]: c[z, x] = k; n += 1
        total += n; print('odd water', int(odd.sum()), 'changed', n)
        if not n: break
    w = w.copy(); w[0], w[1] = st.lo[c], st.up[c]; np.save(sys.argv[3], w); print('cells changed since the map', int((w != was).any(0).sum()))
    if '--install' in sys.argv: B.save(w, was)
main()
