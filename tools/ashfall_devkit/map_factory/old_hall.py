"""What the first people of Nereth built in the black glass: laid floors, columns, steps, the sun in the floor. Pieces of the Lost Age (maps 211, 216, 217, 249, 265, 268 and 270) in one old stone, for the last rooms under and above the mine."""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
from cinderpost import art, recolour, over


def tint(hue, sat, k=1., up=0.): return lambda h, l, s: (hue, float(np.clip(l * k + up, 0, .86)), sat)


def lone(a, keep=None):
    """a piece cut out of the floor or wall it stands on: `keep` says which dots are its own"""
    a = a.copy(); a[~keep(*(a[..., i].astype(int) for i in range(3)))] = 0; return a


def tiled(a, H, W): return np.tile(a, (H * 16 // a.shape[0] + 1, W * 16 // a.shape[1] + 1, 1))[:H * 16, :W * 16]


def floor(low, where, noise, colour, worn=1.1, piece=(265, (4, 12, 6, 14))):
    """laid stone over `where`, its rim broken away by the glass; what is laid is given back"""
    H, W = low.shape[0] // 16, low.shape[1] // 16; f = tiled(recolour(art(*piece), colour), H, W); inside = distance_transform_edt(where); big = noise(7); fine = noise(1.6)
    # whole stones are missing, not dots: the pattern is 16 wide and 8 high
    zz, xx = np.arange(H * 16) // 8 * 8 + 4, np.arange(W * 16); hz, hx = np.clip(zz, 0, H * 16 - 1), xx // 8 * 8 + 4; k = (inside + big * 5 * worn)[hz][:, np.clip(hx, 0, W * 16 - 1)] > 5 * worn; laid = where & k & (inside > 1)
    low[laid] = f[laid]; lip = laid & (distance_transform_edt(laid) < 1.6); low[lip, :3] = (low[lip, :3] * .5).astype(np.uint8) & 248
    under = where & ~laid & (distance_transform_edt(~laid) < 2.6); low[under, :3] = (low[under, :3] * .62).astype(np.uint8) & 248; return laid


def column(colour, broken=0):
    """the tall column of map 265, 32 wide; `broken`: how many dots are gone from its top"""
    a = art(265, (12, 2, 13, 11))[14:]; a = np.concatenate([a[:32], a[-46:]]); c = recolour(a, colour)      # without the claws that lie over its middle
    if broken:
        n = np.random.default_rng(broken); e = broken + gaussian_filter(n.standard_normal(c.shape[1]), 1.6) * 9; q = np.arange(c.shape[0])[:, None] < e[None]; c[q] = 0; r = ~q & (np.arange(c.shape[0])[:, None] < e[None] + 2.2) & (c[..., 3] > 0); c[r, :3] = np.clip(c[r, :3] * 1.35 + 12, 0, 248).astype(np.uint8) & 248
    return c


def pad(a, w):
    if a.shape[1] >= w: return a
    o = np.zeros((a.shape[0], w, 4), np.uint8); x = (w - a.shape[1]) // 2; o[:, x:x + a.shape[1]] = a; return o


def post(colour):
    """the round column of map 217 on its foot"""
    a = art(217, (12, 9, 16, 14), (1,)); a = a[:, 16:32]; return recolour(a[np.flatnonzero(a[..., 3].any(1))[0]:np.flatnonzero(a[..., 3].any(1))[-1] + 1], colour)


def sun(colour):
    a = art(270, (12, 25, 16, 28)); c = lone(a, lambda r, g, b: (r > 110) & (g > 110) & (r > b - 10)); return recolour(c, colour)


def steps(colour, w=4):
    a = art(265, (12, 16, 16, 18)); m = np.concatenate([a[:, :16]] + [a[:, 16:32]] * (w - 2) + [a[:, 48:64]], 1); return recolour(m, colour)


def face(colour):
    a = art(211, (20, 5, 23, 11), (2,)); return recolour(a, colour)


def drop(low, gulf, stands, colour, deep=54):
    """where the floor ends: a wall of laid stone goes down under `stands`, and then nothing"""
    H, W = low.shape[:2]; low[gulf, :3] = (8, 4, 20); wall = tiled(recolour(art(268, (4, 30, 7, 32)), colour), H // 16, W // 16); run = np.zeros(W, int)
    for y in range(H):
        run = np.where(stands[y], 1, np.where((run > 0) & gulf[y], run + 1, 0)); k = (run > 1) & (run <= deep); f = np.clip(1.05 - run / deep, .12, 1); f = np.ceil(f * 5) / 5
        row = (y - (y - run[k])) % 32; low[y, k, :3] = np.clip(wall[row + 0, np.arange(W)[k] % 48, :3] * f[k][:, None], 0, 248).astype(np.uint8) & 248; low[y, (run == 2) | (run == 3), :3] = (24, 16, 40)
