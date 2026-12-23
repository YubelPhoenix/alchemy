"""Curved, uneven roads and rivers for the world map.

People found Varethia's roads too square and too neat. A road here is a line that wanders, with a width that changes, drawn with 8 pixel tiles
whose four corners each say how far inside the road they are (four steps). Neighbours share corners, so every tile joins, and an edge can
cross a tile side in three places, so lines curve. The world map cannot flip tiles and has few slots left, so a small set of tiles is chosen
from many random curves (vocabulary) and every drawing is fitted to that set (fit)."""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
import geography as G
STEP = np.array([-6., -2., 2., 6.])                                                              # pixels inside (+) or outside (-) at a corner

def code(L): return L[:-1, :-1]+4*L[:-1, 1:]+16*L[1:, 1:]+64*L[1:, :-1]                          # NW NE SE SW
CORNERS = np.stack([np.arange(256) >> s & 3 for s in (0, 2, 4, 6)], 1)
def inside(c, n=8):
    """how far inside every pixel of tile c is"""
    y, x = (np.indices((n, n))+.5)/n; a, b, d, e = STEP[CORNERS[c]]; return a*(1-y)*(1-x)+b*(1-y)*x+d*y*x+e*y*(1-x)

BLANK = [c for c in range(256) if not (inside(c) > 0).any()]

def distance(shape, lines):
    """pixels inside the drawn lines at every lattice point; lines: (points n x 2 in pixels, half width per point)"""
    best = np.full(shape, -99.); H, W = shape
    for p, r in lines:
        for (y, x), k in zip(p, r):
            if not (-16 < y < H*8+8 and -16 < x < W*8+8): continue
            a, b = max(0, int((y-24)//8)), max(0, int((x-24)//8)); Y, X = np.mgrid[a:min(H, a+8), b:min(W, b+8)]
            if Y.size: s = np.s_[a:a+Y.shape[0], b:b+Y.shape[1]]; best[s] = np.maximum(best[s], k-np.hypot(Y*8-y, X*8-x))
    return best

def _lib():
    import ctypes, hashlib, subprocess, tempfile
    src = Path(__file__).with_name('nereth_curves.c'); so = Path(tempfile.gettempdir())/('nereth_curves_'+hashlib.sha1(src.read_bytes()).hexdigest()[:12]+'.so')
    if not so.exists(): subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', str(so), str(src)], check=True)
    return ctypes.CDLL(str(so))
def _ready(want):
    c = np.clip(want, -7, 7)[..., None]; cost = (c-STEP)**2+300*((c > .8) & (STEP < 0))+60*((c < -4.5) & (STEP > 0)); L = cost.argmin(-1)
    near = np.abs(want) < 6.9; e = near.copy(); e[:-1] |= near[1:]; e[:, :-1] |= near[:, 1:]; e[:-1, :-1] |= near[1:, 1:]
    return np.ascontiguousarray(L, np.uint8), np.ascontiguousarray(cost, np.float32), np.ascontiguousarray(e, np.uint8)
_p = lambda a: a.ctypes.data
def fit(want, allowed, seed=0, polish=6):
    """corner steps closest to `want` using only allowed tiles"""
    import ctypes as C
    ok = np.zeros(256, np.uint8); ok[list(allowed)] = 1; ok[BLANK] = 1; L, cost, e = _ready(want); v = C.c_void_p
    bad = _lib().fit(*want.shape, v(_p(L)), v(_p(cost)), v(_p(ok)), v(_p(e)), 200, polish, seed+1); return L.astype(int), bad

def random_lines(shape, n, radius, seed):
    rng = np.random.default_rng(seed); out = []
    for k in range(n):
        m = 900; turn = gaussian_filter1d(rng.standard_normal(m), 14)*.55; a = rng.random()*6.283+np.cumsum(turn); p = np.cumsum(np.stack([np.sin(a), np.cos(a)], 1), 0)
        p += np.array([rng.random()*shape[0], rng.random()*shape[1]])*8; r = radius[0]+(radius[1]-radius[0])*np.clip(.5+gaussian_filter1d(rng.standard_normal(m), 25)*2.6, 0, 1); out.append((p, r))
    return out

def pool(shape, y, x, R, seed):
    """how far inside an uneven round pool every lattice point is"""
    Y, X = np.indices(shape)*8.; ang = np.arctan2(Y-y, X-x); g = np.random.default_rng(seed); return R*(1+sum(a/k*np.cos(k*ang+g.random()*6.28) for k, a in ((1, .12), (2, .4), (3, .3))))-np.hypot((Y-y)*1.25, X-x)

def vocabulary(size, radius, seed=1, must=(), also=(), pools=0):
    """the tiles that random wandering lines of this width need most: the rarest are taken out a few at a time and the lines fitted again"""
    shape = (110, 150)
    want = distance(shape, random_lines(shape, 18, radius, seed)); rng = np.random.default_rng(seed)
    for k in range(pools): want = np.maximum(want, pool(shape, rng.random()*880, rng.random()*1200, 12+rng.random()*34, k))
    wide = max([150]+[a.shape[1] for a in also])
    want = np.concatenate([np.pad(a, ((0, 1), (0, wide-a.shape[1])), constant_values=-99.) for a in (want, *also)])          # the lands' own lines count too
    import ctypes as C
    L, cost, e = _ready(want); ok = np.zeros(256, np.uint8); ok[np.unique(code(L.astype(int)))] = 1; ok[list(must)] = 1; ok[BLANK] = 1; fixed = np.zeros(256, np.uint8); fixed[BLANK] = 1; fixed[list(must)] = 1; v = C.c_void_p; ok0 = ok.copy()
    left = _lib().choose(*want.shape, v(_p(L)), v(_p(cost)), v(_p(ok)), v(_p(fixed)), v(_p(e)), size-len(must), seed)
    err = np.abs(STEP[L]-np.clip(want, -7, 7))[np.abs(want) < 6].mean(); print('needed', int(ok0.sum()-fixed.sum()), 'kept', left+len(must), 'mean error px', round(float(err), 2)); return sorted(int(i) for i in np.nonzero(ok)[0] if i not in BLANK)

def wander(lines, pins, amount, wave, seed, shape, blocked=None):
    """push lines about by one smooth random field (one field for roads and rivers, so nothing crosses that did not cross), not at the pins"""
    H, W = shape; f = [G.noise((H, W), wave, seed+i) for i in (0, 1)]; f = [(q-q.mean())/q.std() for q in f]; hold = np.ones((H, W)); Y, X = np.indices((H, W))
    for y, x, reach in pins: hold = np.minimum(hold, np.clip((np.hypot(Y-y, X-x)-reach)/5, 0, 1))
    g = [G.noise((H, W), wave*.5, seed+9+i) for i in (0, 1)]; f = [a+.55*(b-b.mean())/b.std() for a, b in zip(f, g)]; out = []
    for p in lines:
        q = np.array(p, float); iy, ix = (q[:, 0]/8).astype(int), (q[:, 1]/8).astype(int); h = hold[iy, ix]*amount; q[:, 0] += np.clip(f[0][iy, ix], -1.8, 1.8)*h; q[:, 1] += np.clip(f[1][iy, ix], -1.8, 1.8)*h; out.append(q)
    return out

def smooth(q, still, sigma=2.2):
    """round every corner; `still` points stay where they are"""
    n = len(q); s = np.interp(np.arange(0, n-1+.01, .12), np.arange(n), np.arange(n)); d = np.stack([np.interp(s, np.arange(n), q[:, k]) for k in (0, 1)], 1); e = np.stack([gaussian_filter1d(d[:, k], sigma/.12, mode='nearest') for k in (0, 1)], 1)
    w = np.zeros(n); w[list(still)] = 1; w[0] = w[-1] = 1; w = np.interp(s, np.arange(n), w); w = np.maximum(w, gaussian_filter1d(w, 1.2/.12)); return d*w[:, None]+e*(1-w[:, None])
