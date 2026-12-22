"""Nereth's small islands that a ship can land on: two whole islands of the original world, copied square for square with their own beaches.
Each replaces the bare rock that stood there; the sea around it is drawn again by nereth_sea.py. See docs/nereth-islands.md.
Usage: nereth_islands.py --out new.npy [--install]"""
import argparse, sys
import numpy as np
from scipy.ndimage import binary_dilation, label
import beaches as B, canon, nereth_lands as N, nereth_sea as S, geography as G
from coast import NativeModel, EMPTY_UP
from reference import stock_reference
from native import cell_collision
SHAPES = {'woods': (135, 7, 15, 13), 'cove': (231, 105, 15, 9)}                                    # x, z, width, height in the original world, in squares
ISLES = (('Harbour Mercy', 'cove', 84, 101, (97, 105)), ("Keel's End", 'woods', 50, 170, (57, 175)), ('Cinder Shoal', 'cove', 79, 184, (86, 188)))
def native():
    t = canon.Terrain(stock_reference()); lo, up = NativeModel(t).vanilla; out = {}
    land = (~np.isin(cell_collision(t, lo, up), (1, 2, 3, 4, 6))).any((-1, -2)); lab, _ = label(land, np.ones((3, 3)))
    for k, (x, z, w, h) in SHAPES.items():
        s = lab[z:z+h, x:x+w]; i = np.bincount(s[s > 0]).argmax(); out[k] = (G.neutral_encounters(np.array(lo[z:z+h, x:x+w])), np.array(up[z:z+h, x:x+w]), s == i)
    return out
def build(old):
    w = old.copy(); A = native(); lab, _ = label(B.cats_cell(old), np.ones((3, 3))); win = np.zeros(old.shape[1:], bool)
    for name, k, x, z, (cx, cz) in ISLES:
        lo, up, m = A[k]; h, wd = m.shape; was = lab == lab[cz, cx]; assert lab[cz, cx] and was.sum() < 160, name
        w[0][was], w[1][was] = 0, EMPTY_UP; assert not ((lab[z-1:z+h+1, x-1:x+wd+1] > 0) & ~was[z-1:z+h+1, x-1:x+wd+1]).any(), name+' touches other land'
        w[0, z:z+h, x:x+wd][m] = lo[m]; w[1, z:z+h, x:x+wd][m] = up[m]; win[z-7:z+h+7, x-7:x+wd+7] = True; win |= binary_dilation(was, iterations=7)
    return w, win
if __name__ == '__main__':
    import re
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--install', action='store_true'); a = ap.parse_args(); old = B.load(); w, win = build(old)
    L = (B.ROOT/'games/tbs/src/scene/lower_world_light.inc').read_text().split('sLights', 1)[1].split('=', 1)[1]; c = np.array([int(v, 0) for v in re.findall(r'0x[0-9a-fA-F]+|\d+', re.findall(r'\{([^{}]+)\}', L)[3])]); c = np.concatenate([c, np.zeros(256-len(c), int)])
    S.PAL = np.stack([(c & 31)*8, (c >> 5 & 31)*8, (c >> 10 & 31)*8], 1).astype(np.float32); s = S.run(w, old); land = B.cats_cell(w) > 0
    new = np.where(win & ~land, s, w); new = np.where(win, new, old); np.save(a.out, new); print('squares changed', int((new != old).any(0).sum()))
    if a.install: B.save(new, old)
