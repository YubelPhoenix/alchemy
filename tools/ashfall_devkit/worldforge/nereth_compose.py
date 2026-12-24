"""Compose Nereth's lands from whole pieces of Angara. Each cell of a land is given a place in Angara to be copied from; a graph cut
chooses, for every way Angara can be slid over the land, how much of it to take, so ranges, woods, rivers and shores stay whole and
the seams between pieces run through ground where both pieces are the very same picture (open grass, open sea).
Usage: nereth_compose.py LAND base.npy out.npy old.npy [seed]"""
import sys, time
import numpy as np
from scipy.ndimage import binary_closing, binary_dilation, binary_opening, distance_transform_edt, label
import canon, nereth_design as D, nereth_lands as N, beaches as B, geography as G
from native import ANGARA, OCEAN, SHALLOWS, RIVER, LAKE, BEACH, SAND, GRASS, PATH, FOREST, MOUNTAIN, BRIDGE, SNOW, DIRT, Angara, cell_collision
from coast import NativeModel, EMPTY_UP, render_words
from reference import stock_reference
WOOD = (2, 3); PLAIN = 0x1b; S = 5                                                                                 # plain grass; width of the strip two pictures must share at a seam

class Source:
    def __init__(self):
        t = canon.Terrain(stock_reference()); m = NativeModel(t); A = Angara(t, m); x0, z0, x1, z1 = ANGARA; self.t = t
        lo, up = m.vanilla; lo, up = lo[z0:z1, x0:x1].astype(np.int64), up[z0:z1, x0:x1].astype(np.int64); H, W = lo.shape; self.H, self.W = H, W
        v = cell_collision(t, lo, up); img = np.concatenate([np.asarray(render_words(t, lo[z:z+8], up[z:z+8], scale=1))[..., :3] for z in range(0, H, 8)]).reshape(H, 16, W, 16, 3).transpose(0, 2, 1, 3, 4).astype(np.int16)
        cls = A.cls.copy(); good = A.authentic & ~binary_dilation(cls == SNOW, iterations=2); plain = (lo & 0xffffff == PLAIN) & (up == EMPTY_UP)
        run = binary_opening(plain, np.ones((7, 7))); good &= ~run                                    # the unfinished fields beyond the mountains
        wood = binary_opening(((lo & 0xffffff) == 0x1d9) & (up == EMPTY_UP), np.ones((6, 6))); good &= ~wood
        wet = np.isin(cls, (OCEAN, SHALLOWS, LAKE)) | (np.isin(v, (1, 2, 3)).mean((2, 3)) > .9); cls[wet & (cls != OCEAN)] = SHALLOWS; sea = np.isin(v, (1, 2, 3)) & binary_dilation(wet, np.ones((3, 3)))[..., None, None]
        blue = (img[..., 2] > 190) & (img[..., 0] < 45) & (img[..., 1] < 175); near = binary_dilation(wet, np.ones((3, 3)))[..., None, None]; murk = (blue & near & (img[..., 1] < 85)).mean((2, 3)); img[blue & near] = (24, 90, 235)      # depth is drawn afterwards
        self.pure = sea.all((2, 3)); n = H*W; self.n = n; self.G, self.O, self.F = n, n+1, n+2
        f = lambda a: a.reshape((n,)+a.shape[2:]); gi = np.flatnonzero(f(plain))[0]; oi = np.flatnonzero(f(self.pure & (cls == SHALLOWS) & (up == EMPTY_UP)))[0]; fi = np.flatnonzero(f(((lo & 0xffffff) == 0x1d9) & (up == EMPTY_UP)))[0]; add = lambda a: np.concatenate([a, a[[gi, oi, fi]]])
        self.lo, self.up, self.cls, self.v, self.sea, img = (add(f(a)) for a in (lo, up, cls, v, sea, img)); img[[n+1]] = (24, 90, 235); self.good = np.append(f(good), [True, True, True]); self.cls[n] = GRASS; self.cls[n+2] = FOREST
        idx = np.arange(n).reshape(H, W); self.nb = {}
        for k, dz, dx in (('r', 0, 1), ('l', 0, -1), ('d', 1, 0), ('u', -1, 0)):
            a = np.full((H, W), -1); zs, xs = np.indices((H, W)); q, w = zs+dz, xs+dx; ok = (q >= 0) & (q < H) & (w >= 0) & (w < W); a[ok] = idx[q[ok], w[ok]]; self.nb[k] = np.append(a.ravel(), [n, n+1, n+2])
        cut = {'l': np.s_[:, :, :S], 'r': np.s_[:, :, -S:], 't': np.s_[:, :S], 'b': np.s_[:, -S:]}; self.st = {k: img[c].reshape(n+3, -1).astype(np.int16) for k, c in cut.items()}
        self.edge = {'l': img[:, :, 0].reshape(n+3, -1), 'r': img[:, :, -1].reshape(n+3, -1), 't': img[:, 0].reshape(n+3, -1), 'b': img[:, -1].reshape(n+3, -1)}
        self.murk = np.append(f(murk) > .04, [False]*3) & ~self.sea.all((1, 2)); self.ways = np.zeros(n+3, np.uint8)
        for shift, vals in ((0, (5,)), (4, (3, 4, 6))):                                             # sides a trail, or a river, leaves by
            m = np.isin(self.v, vals)
            for i, e in enumerate((m[:, 0], m[:, :, -1], m[:, -1], m[:, :, 0])): self.ways |= ((e.any(1) & ~(e.mean(1) > .9)) << (shift+i)).astype(np.uint8)
        self.ways[(self.v == 5).mean((1, 2)) > .85] &= 0xf0; self.ways[np.isin(self.v, (3, 4, 6)).mean((1, 2)) > .9] &= 0x0f
        _, first, self.stack = np.unique(img.reshape(n+3, -1), axis=0, return_index=True, return_inverse=True); self.stack = self.stack.ravel(); self.K = K = len(first); self.uedge = {k: a[first] for k, a in self.edge.items()}
        self.D = np.zeros((4, K, K), np.uint8); import ctypes as C, os, subprocess, tempfile; so = os.path.join(tempfile.gettempdir(), 'nereth_compose.so'); cpp = str(B.ROOT/'tools/ashfall_devkit/worldforge/nereth_compose.cpp')
        if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(cpp): subprocess.run(['g++', '-O3', '-march=native', '-std=c++17', '-shared', '-fPIC', '-o', so, cpp], check=True)
        L = C.CDLL(so)
        for i, k in enumerate('lrtb'): a = np.ascontiguousarray(self.st[k][first], np.uint8); L.strips(K, a.shape[1], a.ctypes.data_as(C.c_void_p), self.D[i].ctypes.data_as(C.c_void_p))
        self.block = np.isin(self.v, (1, 2, 3, 4, 6, 14, 15)).mean((1, 2)); self.isplain = np.append(f(plain), [True, False, False]); m_ = img.reshape(n+3, -1, 3).astype(np.float32).mean(1); g_ = img[n].reshape(-1, 3).astype(np.int16); d_ = np.abs(img.reshape(n+3, -1, 3)-g_[None]).sum(-1) > 40; self.deco = (d_.mean(1) > .3); self.deco[n+2] = False; self.tuft = (d_.mean(1) > .02) & (d_.mean(1) <= .2); self.trail = (self.v == 5).mean((1, 2)) > .15
    def diff(self, k, a, b):
        out = np.zeros(a.shape, np.float32); m = (a != b) & (a >= 0) & (b >= 0); out[(a < 0) | (b < 0)] = 60.
        if m.any():
            d = np.abs(self.st[k][a[m]]-self.st[k][b[m]]).mean(1); out[m] = np.where(d < .6, d*.5, 7+np.minimum(d, 70)*.7)
        return out
    def seam(self, a, b, k):
        """how visible the join is between place a and, to its right ('h') or below ('v'), place b"""
        fw, bw, s1, s2 = ('r', 'l', 'l', 'r') if k == 'h' else ('d', 'u', 't', 'b'); return np.minimum(self.diff(s1, self.nb[fw][a], b), self.diff(s2, a, self.nb[bw][b]))

FIT = np.full((13, 13), 6., np.float32)
def fit():
    for w, row in {GRASS: {GRASS: 0, PATH: 0, DIRT: 0, SAND: 1.6, BEACH: 1.5, FOREST: 4, RIVER: 1.5, BRIDGE: 0, LAKE: 4, MOUNTAIN: 9}, FOREST: {FOREST: 0, GRASS: 17, PATH: 18, DIRT: 17, SAND: 19, BEACH: 19, RIVER: 19, MOUNTAIN: 13}, MOUNTAIN: {MOUNTAIN: 0, GRASS: 28, FOREST: 20, DIRT: 28, PATH: 29, SAND: 30, BEACH: 30, RIVER: 29, BRIDGE: 29},
                   RIVER: {RIVER: 0, LAKE: 1, BRIDGE: 1, GRASS: 14, FOREST: 14, MOUNTAIN: 14, SAND: 15, BEACH: 9}, BRIDGE: {BRIDGE: 0, PATH: 2, GRASS: 2, RIVER: 6}, PATH: {PATH: 0, GRASS: .8, DIRT: .5, BRIDGE: .5, SAND: .8, BEACH: .8, FOREST: 2.5, RIVER: 9, MOUNTAIN: 12},
                   BEACH: {BEACH: 0, SAND: .6, GRASS: 4, SHALLOWS: 2, PATH: 3}, SAND: {SAND: 0, BEACH: .5, GRASS: 1.8, PATH: 1}, SNOW: {MOUNTAIN: 3, GRASS: 1, FOREST: 1.5}}.items():
        for c, x in row.items(): FIT[w, c] = x
fit()

def targets(name, old):
    cls, land, land4, k = N.design(name, old); plan = N.PLAN[name]; h, w = cls.shape; pit = (k == D.PIT) & land; zz, xx = np.indices(cls.shape)
    plot = np.zeros((h, w), bool)
    for z, x in plan['sites']: plot[max(0, z-3):z+2, max(0, x-3):x+3] = True                        # six cells by five of open ground for every town and dungeon
    return cls, land, land4, k, plot & land, binary_dilation(pit, np.ones((3, 3))) & land

def compose(name, old, src, seed=0, log=print):
    x0, z0, x1, z1 = N.BOX[name]; cls, land, land4, k, plot, pit = targets(name, old); h, w = cls.shape; m4 = land4.reshape(h, 8, w, 8).transpose(0, 2, 1, 3); d = np.where(land, distance_transform_edt(land), distance_transform_edt(~land))
    touch = binary_dilation(land, iterations=4) | (cls == SHALLOWS) | binary_dilation(B.cats_cell(old[:, z0:z1, x0:x1]) == 1, iterations=5); touch &= (k != D.ABYSS) & (k != D.WALL)
    for X, Z in N.FIXED:
        cx, cz = (X-5120)//32-x0, Z//32-z0
        if 0 <= cx < w and 0 <= cz < h: touch[max(0, cz-4):cz+5, max(0, cx-4):cx+5] = False
    want = cls.copy(); slack = np.where(d <= 1.5, .3, np.where(d <= 2.3, .7, 1.)).astype(np.float32); road = np.isin(cls, (PATH, BRIDGE)); sites = N.PLAN[name]['sites']; hard = plot | pit; want[plot & (want != BEACH)] = GRASS
    for c, r in ((FOREST, 1), (MOUNTAIN, 1)):                                                      # whole woods and ranges, not crumbs
        m = binary_opening(binary_closing((want == c) & land, np.ones((3, 3))) & land & ~hard & ~road & (want != RIVER), np.ones((3, 3) if c == MOUNTAIN else WOOD)); want[(want == c) & ~m] = GRASS; want[m & (want != RIVER)] = c
    patch = land & (want == GRASS) & ~hard & ~road & (G.noise(cls.shape, 4, 91) > .3)
    lab = np.where(land, np.where(want == FOREST, src.F, src.G), src.O); inside = touch
    fixed_lo, fixed_up = old[0, z0:z1, x0:x1], old[1, z0:z1, x0:x1]
    # what stands just outside the part being drawn: compare edges with it
    rim = np.asarray(render_words(B.TERRAIN, fixed_lo & 0xffffffff, fixed_up, scale=1))[..., :3].reshape(h, 16, w, 16, 3).transpose(0, 2, 1, 3, 4).astype(np.int16); blue = (rim[..., 2] > 190) & (rim[..., 0] < 45) & (rim[..., 1] < 175); rim[blue] = (24, 90, 235)
    out = ~touch; R = {'l': rim[:, :, :, 0], 'r': rim[:, :, :, -1], 't': rim[:, :, 0], 'b': rim[:, :, -1]}; R = {q: a.reshape(h, w, -1) for q, a in R.items()}; B_ = []
    for me, ot, dz, dx in (('r', 'l', 0, 1), ('l', 'r', 0, -1), ('b', 't', 1, 0), ('t', 'b', -1, 0)):
        zs, xs = np.nonzero(touch); q, p = zs+dz, xs+dx; ok = (q >= 0) & (q < h) & (p >= 0) & (p < w); zs, xs, q, p = zs[ok], xs[ok], q[ok], p[ok]; ok = out[q, p]; B_.append((me, zs[ok], xs[ok], R[ot][q[ok], p[ok]]))
    import ctypes as C, subprocess, tempfile, os
    so = os.path.join(tempfile.gettempdir(), 'nereth_compose.so'); cpp = str(B.ROOT/'tools/ashfall_devkit/worldforge/nereth_compose.cpp')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(cpp): subprocess.run(['g++', '-O3', '-march=native', '-std=c++17', '-shared', '-fPIC', '-o', so, cpp], check=True)
    L = C.CDLL(so); L.compose.restype = C.c_double; P = lambda a, t: np.ascontiguousarray(a, t); ptr = lambda a: a.ctypes.data_as(C.c_void_p); K = src.K; n = h*w; nsrc = src.n+3
    cells = {}
    for me, zs, xs, a in B_:
        for z, x, e in zip(zs, xs, a): dd = np.abs(src.uedge[me]-e).mean(1); q = z*w+x; cells[q] = cells.get(q, 0)+np.where(dd < 24, dd*.1, dd*.45)
    bc = P(sorted(cells), np.int32); bt = P(np.array([cells[q] for q in sorted(cells)]).reshape(len(cells), K), np.float32); bits = lambda m: P(np.packbits(m.reshape(-1, 64), axis=1).view('>u8')[:, 0], np.uint64)
    kind = np.where(plot, 13, want); F = np.vstack([FIT, np.full((1, 13), 45., np.float32)]); F[13, [GRASS, SAND, BEACH, PATH, DIRT]] = 0; open_ = land & (want == GRASS) & ~hard
    fw = np.stack([np.where(plot, 60., np.where(road, 14., 0.)), np.where(open_, np.where(road, 3., 12.), 0.), np.where(road, 9., 0.), np.where(pit, 45., 0.)], -1); need = np.zeros((h, w), np.uint8)
    for (z, x), m_ in N.PLAN[name]['roadlinks'].items(): need[z, x] |= m_
    for (z, x), m_ in N.PLAN[name]['riverlinks'].items(): need[z, x] |= m_ << 4
    need[plot] &= 0xf0; flags = src.deco*1+src.trail*2+src.isplain*4+src.murk*8; lab = P(lab.ravel(), np.int32); st = np.zeros(3); budget = float(sys.argv[6]) if len(sys.argv) > 6 else 200
    args = [P(src.stack, np.int32), P(np.stack([src.nb[q] for q in 'rldu']), np.int32), src.D, P(inside, np.uint8), None, bits(src.sea), bits(~m4), P(slack, np.float32), P(src.cls, np.uint8), P(F, np.float32), P(kind, np.int32), P(land, np.uint8), P(fw, np.float32), P(src.block, np.float32), P(flags, np.uint8), P(src.good, np.uint8), P(need, np.uint8), P(src.ways, np.uint8)]
    e = L.compose(h, w, src.H, src.W, nsrc, K, *[None if a is None else ptr(a) for a in args], len(bc), ptr(bc), ptr(bt), ptr(lab), C.c_double(budget), seed, ptr(st)); lab = lab.reshape(h, w).astype(int); log(name, 'energy %.0f seams %.0f visible %d check %.0f' % (e, st[0], st[1], st[2]), flush=True)
    lo, up = old[0, z0:z1, x0:x1].copy(), old[1, z0:z1, x0:x1].copy(); lo[inside] = G.neutral_encounters(src.lo[lab])[inside]; up[inside] = src.up[lab][inside]; return lo, up, lab
def islets(w, old):
    """the small islands between the lands stay as they were"""
    land = np.zeros(old[0].shape, bool)
    for n, (x0, z0, x1, z1) in N.BOX.items(): land[z0:z1, x0:x1] |= N.design(n, old)[1]
    lab, k = label(B.cats_cell(old) == 1); near = binary_dilation(land, iterations=3); w = w.copy(); size = np.bincount(lab.ravel()); kept = 0
    for i in range(1, k+1):
        m = lab == i
        zs, xs = np.nonzero(m); home = xs.min() >= 40 and xs.max() < 140 and zs.min() >= 60 and zs.max() < 175             # Varethia and its islets
        if home or size[i] < 200 and not (m & near).any(): m = binary_dilation(m, np.ones((3, 3)), iterations=2) & (home | ~near); w[:, m] = old[:, m]; kept += 1
    print('islands kept', kept); return w
if __name__ == '__main__':
    name = sys.argv[1]; w = np.load(sys.argv[2]); old = np.load(sys.argv[4]); src = Source(); B.TERRAIN = __import__('naval_extended_world').ExtendedTerrain(B.ROOT, block_rows=656)
    x0, z0, x1, z1 = N.BOX[name]; lo, up, lab = compose(name, old, src, int(sys.argv[5]) if len(sys.argv) > 5 else 0); w[0, z0:z1, x0:x1] = lo; w[1, z0:z1, x0:x1] = up; np.save(sys.argv[3], w)
