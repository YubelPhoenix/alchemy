"""Open the river bend beside Blackmere into the lake the town is named for, on the surface world map. Only the wood between the river and the
road is drawn again, with Angara's own cells; the road, the bridge and the town's approach stay. Usage: blackmere_lake.py [--write] [--png F]"""
import argparse, sys
import numpy as np
from PIL import Image
import beaches as B, geography as G, nereth_compose as C
from native import ANGARA, RIVER, LAKE, GRASS, FOREST, stack_pixels, MOUNTAIN, PATH, SAND, DIRT, BRIDGE, SHALLOWS, cell_collision
from naval_extended_world import ExtendedTerrain
from coast import render_words
X0, Z0, X1, Z1 = 170, 52, 178, 62; LAKE_CELLS = [(x, z) for x in range(172, 176) for z in (54, 55, 56)]; ICON = (5530, 1854); DOOR = (5530, 1902)
def words(t, a): return np.array([[t.cell(x*32, z*32, a) for x in range(X0, X1)] for z in range(Z0, Z1)], np.int64)
def picture(t, lo, up): return np.asarray(render_words(t, lo & 0xffffffff, up, scale=1))[..., :3]
def main():
    import ctypes as CT, os, subprocess, tempfile
    ap = argparse.ArgumentParser(); ap.add_argument('--write', action='store_true'); ap.add_argument('--png'); ap.add_argument('--cells'); a = ap.parse_args(); global LAKE_CELLS; LAKE_CELLS = eval(a.cells) if a.cells else LAKE_CELLS; t = ExtendedTerrain(B.ROOT, block_rows=656); B.TERRAIN = t; s = C.Source(); lo, up = words(t, 0), words(t, 1); h, w = lo.shape
    ax, az = ANGARA[:2]; lab = np.array([[(z-az)*s.W+(x-ax) for x in range(X0, X1)] for z in range(Z0, Z1)], np.int32); cls = s.cls[lab]; want = cls.copy(); free = np.zeros((h, w), bool); free[1:9, 1:7] = True
    for x, z in LAKE_CELLS: want[z-Z0, x-X0] = RIVER
    want[free & (want != RIVER)] = GRASS                          # everything round the open water may turn to shore
    free &= ~np.isin(cls, (PATH, BRIDGE, DIRT)) & ~((s.v[lab] == 5).mean((2, 3)) > .1); lake = np.zeros((h, w), bool)
    for x, z in LAKE_CELLS: lake[z-Z0, x-X0] = True
    so = os.path.join(tempfile.gettempdir(), 'nereth_compose.so'); L = CT.CDLL(so); L.compose.restype = CT.c_double; p = lambda q: q.ctypes.data_as(CT.c_void_p); K = s.K; n = h*w
    F = np.array(C.FIT, np.float32); F[RIVER] = 150; F[RIVER, [RIVER, LAKE]] = 0; F[GRASS] = 0; F[GRASS, FOREST] = 1; F[GRASS, [MOUNTAIN, BRIDGE]] = 60; F[GRASS, [SAND, DIRT, PATH]] = 8
    cells = {}
    for z, x in zip(*np.nonzero(~free)):                                                               # what stays is the wall the new cells must fit
        for dz, dx, side, me in ((0, 1, 'r', 0), (0, -1, 'l', 1), (1, 0, 'd', 2), (-1, 0, 'u', 3)):
            q, c = z+dz, x+dx
            if 0 <= q < h and 0 <= c < w and free[q, c]: cells[q*w+c] = cells.get(q*w+c, 0)+s.D[me][s.stack[s.nb[side][lab[z, x]]]].astype(np.float32)*.6
    bc = np.array(sorted(cells), np.int32); bt = np.ascontiguousarray([cells[c] for c in sorted(cells)], np.float32); nsrc = s.n+3; good = s.good.copy(); good &= ~np.isin(s.cls, (BRIDGE, 0, SHALLOWS)); px = np.asarray(stack_pixels(t, s.lo & 0xffff, s.up & 0xffff)).reshape(len(s.lo), -1, 3)*255
    good &= ((px[..., 2] > 190) & (px[..., 0] < 60)).mean(1) < .03                                    # only the dark river water of this country, never the bright sea
    Z = lambda k, ty: np.zeros(k, ty); best = None
    for seed in range(300):
        l = lab.copy(); st = np.zeros(3); args = [s.stack.astype(np.int32), np.ascontiguousarray(np.stack([s.nb[q] for q in 'rldu']), np.int32), s.D, np.ascontiguousarray(free, np.uint8), None, Z(nsrc, np.uint64), Z(n, np.uint64), Z(n, np.float32), s.cls.astype(np.uint8), F, np.ascontiguousarray(want.ravel(), np.int32), np.ones(n, np.uint8), Z((n, 4), np.float32), Z(nsrc, np.float32), np.full(nsrc, 7, np.uint8), good.astype(np.uint8), Z(n, np.uint8), Z(nsrc, np.uint8)]
        e = L.compose(h, w, s.H, s.W, nsrc, K, *[None if q is None else p(q) for q in args], len(bc), p(bc), p(bt), p(l), CT.c_double(12), seed, p(st))
        if best is None or e < best[0]: best = (e, st.copy(), l.copy())
    e, st, l = best; nlo, nup = lo.copy(), up.copy(); keep = G.REGION_BITS; nlo[free] = (s.lo[l] & ~np.int64(keep) | lo & keep)[free]; nup[free] = s.up[l][free]; ch = (nlo != lo) | (nup != up)
    v = cell_collision(t, nlo, nup); print('energy %.0f seams %.0f visible %d; cells redrawn %d; lake cells wet %.2f; approach open %.2f' % (e, st[0], st[1], ch.sum(), np.isin(v[lake], (1, 2, 3, 4, 6)).mean(), np.isin(v[DOOR[1]//32-Z0, DOOR[0]//32-X0], (5, 7, 8, 9, 10, 11)).mean()))
    if a.png: i = np.concatenate([picture(t, lo, up), picture(t, nlo, nup)], 1); Image.fromarray(i).resize((i.shape[1]*5, i.shape[0]*5), 0).save(a.png)
    if a.write:
        f = B.ROOT/'games/tbs/src/map/world/blocks.tsv'; T = f.read_text(); rows = [r.split('\t') for r in T.rstrip('\n').split('\n')]; from naval_extended_world import address
        for z, x in zip(*np.nonzero(ch)):
            for k, W_ in enumerate((nlo, nup)):
                i, j = address((X0+x)*32, (Z0+z)*32, k); old = rows[i][j]; rows[i][j] = format(int(W_[z, x]), 'x')
        f.write_text('\n'.join('\t'.join(r) for r in rows)+('\n' if T.endswith('\n') else ''))
if __name__ == '__main__': main()
