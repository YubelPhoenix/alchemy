"""The inside of the Obsidian Expanse: rooms and tunnels in black glass, with fire under them. From pieces of the Lost Age, as cinderpost.py: the rock of map 209, the floor of 143, the lava of 213."""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import cinderpost as C
import deepberth as D
from cinderpost import art, recolour, over, ash, glass, far

FACE = 52                                                             # how much of a wall is seen, in dots


FEW = False                                                           # small roughness repeats every two squares, for a map that needs its tiles for other things


def noises(W, H, seed):
    n = np.random.default_rng(seed)
    def noise(q):
        a = gaussian_filter(n.standard_normal((H * 16, W * 16)), q); a /= a.std(); return np.tile(a[:32, :32], (H // 2 + 1, W // 2 + 1))[:H * 16, :W * 16] if FEW and q < 3 else a
    return noise


def rooms(W, H, boxes, noise, rough=.30):
    """(x0, z0, x1, z1, how round) in squares, with uneven edges"""
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; m = np.zeros(X.shape, bool); e = noise(10) * rough
    for x0, z0, x1, z1, r in boxes:
        a, b = np.maximum(np.maximum(x0 + r - X, X - x1 + r), 0), np.maximum(np.maximum(z0 + r - Z, Z - z1 + r), 0); m |= np.hypot(a, b) < r - e * min(1, r / 1.5)
    return m


def cave(W, H, m, lava, ways, noise):
    """the picture of the ground and the walls, and what is wall"""
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; t = lambda a: np.tile(a, (H * 16 // a.shape[0] + 1, W * 16 // a.shape[1] + 1, 1))[:H * 16, :W * 16]
    low = t(recolour(art(143, (12, 14, 16, 16)), ash)); trod = t(recolour(art(143, (12, 14, 16, 16)), lambda h, l, s: (.06, min(.7, l * 1.55 + .10), .16)))
    if ways:
        w = far(X, Z, ways) + noise(8) * .30 + noise(1.8) * .12 < .95; low[w] = trod[w]; edge = w & (distance_transform_edt(w) < 2.5); low[edge, :3] = (low[edge, :3] * .82).astype(np.uint8) & 248

    lava = lava & m; low = burn(low, lava, noise, t)
    up = ~m; Y = np.arange(H * 16); t0 = np.full(X.shape, 9999); run = np.full(W * 16, 9999)
    for y in range(H * 16 - 1, -1, -1): run = np.where(up[y], run + 1, 0); t0[y] = np.where(up[y], run, 0)          # how far above the foot of its wall
    t0[t0 >= 9000] = 9999; rock = C.cliff(W * 16, H * 16); face = up & (t0 <= FACE); foot = (np.arange(H * 16)[:, None] + t0) // 8 * 8; ys = ((np.arange(H * 16)[:, None] - foot) % 64); xs = np.broadcast_to(np.arange(W * 16), X.shape)
    low[face] = rock[ys[face], xs[face]]; top = up & ~face; low[top] = rock[top]; low[top, :3] = (low[top, :3] * .34).astype(np.uint8) & 248
    low[up & (distance_transform_edt(up) > 6) & top, :3] = (8, 0, 16)                       # deep in the rock there is nothing to see
    lip = up & (t0 > FACE - 5) & (t0 <= FACE); low[lip, :3] = (96, 84, 112); low[up & (t0 > FACE) & (t0 <= FACE + 2), :3] = (136, 120, 152)
    d = distance_transform_edt(up); rim = up & (d < 2.4); low[rim, :3] = (16, 8, 24); rim = top & (d >= 2.4) & (d < 4.4); low[rim, :3] = (96, 84, 112)
    below = np.zeros(X.shape)
    for y in range(1, H * 16): below[y] = np.where(up[y], 0, np.where(up[y - 1], 1, np.where(below[y - 1] > 0, below[y - 1] + 1, 0)))
    s = (below > 0) & (below < 10) & ~lava; low[s, :3] = (low[s, :3] * .55).astype(np.uint8) & 248; return low, up


def burn(low, lava, noise, t, crust=True):
    fire = t(art(213, (12, 5, 14, 7))); shore = distance_transform_edt(~lava); inside = distance_transform_edt(lava); fine = noise(1.8)
    for k, f in ((17, (1.28, .94, .72)), (9, (1.56, .98, .66))): q = ~lava & (shore + fine * 2 < k); low[q, :3] = np.clip(low[q, :3] * np.array(f) ** (.5 if k > 17 else .62), 0, 248).astype(np.uint8) & 248
    low[~lava & (shore < 5), :3] = (40, 24, 32); low[~lava & (shore < 2.2), :3] = (88, 40, 32); low[lava] = fire[lava]; low[lava & (inside < 2.2), :3] = (120, 24, 16); low[lava & (inside >= 2.2) & (inside < 4.2), :3] = (248, 216, 96)
    return low


def lava_square(x, z): return art(213, (12, 5, 14, 7))[(z % 2) * 16:(z % 2) * 16 + 16, (x % 2) * 16:(x % 2) * 16 + 16].copy()


def plate(x, z, whole=False):
    """a square of crust on the lava: black, cracked, the fire showing round it; `whole` is rock that carries for good"""
    o = lava_square(x, z); n = np.random.default_rng(77); k = gaussian_filter(n.standard_normal((16, 16)), 1.2, mode='wrap'); k /= k.std(); Z, X = np.mgrid[:16, :16]; r = np.maximum(np.abs(X - 7.5), np.abs(Z - 7.5)) + .25 * np.minimum(np.abs(X - 7.5), np.abs(Z - 7.5)) + k * .35
    rock = recolour(art(143, (12, 14, 13, 15)), lambda h, l, s: (.70, min(.7, l * (1.25 if whole else .95) + (.09 if whole else .03)), .13)); on = r < 9.0; o[on] = rock[on]; edge = on & (r > 7.6); o[edge, :3] = (136, 48, 24) if not whole else (56, 32, 40)
    if not whole:
        for a, b in (((3, 5), (7, 8)), ((7, 8), (12, 6)), ((7, 8), (8, 13))):
            for q in np.linspace(0, 1, 14): o[int(round(a[1] + (b[1] - a[1]) * q)), int(round(a[0] + (b[0] - a[0]) * q)), :3] = (208, 72, 24)
    else: o[on & (Z < 2 + (r > 7)), :3] = (112, 100, 128)
    return o


def light(im, lava, reach=62):
    k = np.clip(gaussian_filter(lava.astype(float), reach) * 2.6, 0, 1); k = np.full_like(k, .6) if FEW else np.maximum(np.ceil(k * 2) / 2, .5); f = np.array([.86, .82, 1.0]) + np.array([.32, .12, -.14]) * k[..., None]; f[lava] = 1; out = im.copy(); out[..., :3] = np.clip(im[..., :3] * f, 0, 248).astype(np.uint8) & 248; return out


def reach(ev, start):
    """what can't be walked to is shut"""
    H, W = ev.shape; seen, st = {start}, [start]
    while st:
        x, z = st.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255: seen.add(q); st += [q] if ev[q[1], q[0]] == 0 else []
    for z, x in np.argwhere(ev != 255):
        if (x, z) not in seen: ev[z, x] = 255
    return len(seen)


def mouth(low, x, foot, w=2):
    """a way into the rock with props of wood: its left square, the dot its foot stands on"""
    hole = np.zeros((44, w * 16, 4), np.uint8); hole[...] = (8, 0, 16, 255); Hz, Hx = np.mgrid[:44, :w * 16]; arch = ((Hx - w * 8 + .5) / (w * 8 - 1.5)) ** 2 + (np.minimum(Hz, 16) / 16. - 1) ** 2 < 1; hole[~arch] = 0
    beam = np.zeros((52, w * 16 + 16, 4), np.uint8); wood = lambda q, l: q.__setitem__((..., slice(0, 4)), (*l, 255)); e = w * 16 + 16
    for x0, x1 in ((2, 9), (e - 9, e - 2)): wood(beam[6:52, x0:x1], (88, 56, 48)); wood(beam[6:52, x0:x0 + 2], (136, 96, 72)); wood(beam[6:52, x1 - 1:x1], (40, 24, 32))
    wood(beam[2:9], (104, 68, 56)); wood(beam[2:4], (152, 108, 80)); wood(beam[8:9], (40, 24, 32)); over(low, hole, x * 16, foot - 44); over(low, beam, x * 16 - 8, foot - 52)
