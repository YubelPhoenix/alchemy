"""The ground between the way up and the boat in the Hollow Lands, drawn again: the square ends of a road that went nowhere are grass now, and the
shore is a beach that carries on from the one to the north. The roads and the river laid by nereth_ways.py stay. Usage: hollow_doorstep.py OUT.npy [--install]"""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'runner')]
import beaches as B, geography as G, nereth_lands as N, zealandia_shore as Z
NAME = 'Hollow Lands'; ACT = (31, 88, 37, 99)                                                      # cells of the whole map
SHORE = [(88, 34.6), (89, 34.2), (90, 33.85), (91.5, 33.7), (93, 33.78), (94, 33.8), (95, 33.7), (96, 33.6), (97, 33.7), (98, 33.75), (99, 33.7)]   # row, where the sea begins
WIDE = 1.1                                                                                         # the beach, in cells
def main(out, install):
    old = B.load(); w = old.copy(); t = B.TERRAIN = B.ExtendedTerrain(B.ROOT, block_rows=656); x0, z0, x1, z1 = N.BOX[NAME]; h, wd = z1-z0, x1-x0
    st = B.Stacks(t, w); nh, nv = Z.joins(st); cur = st.ix[z0:z1, x0:x1].copy(); K = len(st.lo); up = st.up[cur] & 0xffff
    act = np.zeros((h, wd), bool); a, b, c, d = ACT; act[b-z0:d-z0, a-x0:c-x0] = True; act &= (up < 4488) & ~np.isin(up, (0xeca, 0x491))
    flat = st.cat[cur].transpose(0, 2, 1, 3).reshape(h*8, wd*8).copy(); yy, xx = np.indices(flat.shape); py, px = (yy+.5)/8+z0, (xx+.5)/8+x0
    zs, xs = np.array(SHORE).T; edge = np.interp(py, zs, xs)+.08*np.repeat(np.repeat(G.noise((h*2, wd*2), 3, 5), 4, 0), 4, 1); big = np.repeat(np.repeat(act, 8, 0), 8, 1)
    flat[big] = np.where(px >= edge, B.W, np.where(px > edge-WIDE, B.S, B.G))[big]
    soft = np.stack([gaussian_filter((flat == k).astype(np.float32), .7) for k in range(5)], -1).argmax(-1); T4 = soft.reshape(h, 8, wd, 8).transpose(0, 2, 1, 3).reshape(h, wd, 64)
    best = Z.lines(st, nh, nv, cur, act, T4, weight=14)
    w[0, z0:z1, x0:x1][act], w[1, z0:z1, x0:x1][act] = st.lo[best[act]], st.up[best[act]]; np.save(out, w); print('cells', int(act.sum()), 'changed', int((w != old).any(0).sum()))
    if install: B.save(w, old)
if __name__ == '__main__': main(sys.argv[1], '--install' in sys.argv)
