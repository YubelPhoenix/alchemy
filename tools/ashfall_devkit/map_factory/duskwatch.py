#!/usr/bin/env python3
"""Duskwatch, the city of Namaris: a warm middle round the great vent, and the outer streets that were shut to keep it warm.

Our own city, from pieces of the Lost Age: the houses, colonnades and fountain of map 190, the snow and ice of map 199, the firs of map 127. The colonnade
that crosses it is where the warmth ends. `duskwatch.py --png OUT.png`"""
import argparse
import colorsys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import last_quays as L

W, H = L.W, L.H = D.W, D.H = 44, 42
art, recolour, over = D.art, D.recolour, D.over
WALL = 24                                                            # the row where the colonnade stands
VENT = (19, 11)
HOUSES = ((3, 7), (10, 3), (28, 5), (36, 3), (5, 16), (33, 15))       # warm
OUTER = ((4, 28), (12, 32), (27, 29), (36, 32))                       # shut out
STREETS = (((22, 43), (22, 20)), ((22, 13), (21.4, 6), (22.4, -1)), ((5.5, 14.6), (13, 15), (22, 14.4), (31, 13.4), (38.5, 11.4)), ((12.5, 10.5), (13, 15)), ((30.5, 12.2), (30.8, 13.6)), ((38.5, 10.2), (38.5, 11.6)), ((12.6, 26), (13, 15)), ((31, 26), (31, 13.4)))
COLD = (((22, 43), (21.6, 34), (22, 24)), ((6.5, 35.4), (6.8, 37.4), (13, 40), (21.6, 40.4)), ((21.8, 34.6), (29.5, 36.6), (34, 40.4), (39, 40.2)), ((12.6, 24), (12.4, 31)), ((31, 24), (33.4, 30), (33, 37)))
FIRS = ((0, 29), (9.6, 26.6), (17.2, 27), (24.6, 36), (24.8, 26), (41.4, 27), (40.6, 24.6), (0.4, 37), (9.2, 36.4), (19, 32), (33.4, 27.2), (0, 0), (41.6, 13.4), (41.4, -1), (0.2, 20.4))
ICE = ((2.2, 38.6), (34.4, 33), (17.6, 36.4), (1.6, 3), (41.4, 19), (26.6, 40))
HEAPS = (12.6, 31)                                                    # the streets that were shut: whatever was nearest, piled between the columns


def far(X, Z, lines):
    out = np.full(X.shape, 99.)
    for line in lines:
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); out = np.minimum(out, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)))
    return out


# ---------------------------------------------------------------- colours: marble gone ivory by the vent, blue where it freezes
def marble(h, l, s):
    if .17 < h < .5 and s > .35 and not (l > .62 and s < .5): return None                    # grass, and the shadow on it
    if .5 <= h < .8: return (.93, l * .62 + .05, .26)                                          # columns, door and shade: wine
    return (.095, min(.93, l * .93), .34)                                                    # stone: ivory


def frozen(h, l, s):
    if .17 < h < .5 and s > .35 and not (l > .62 and s < .5): return None
    if .5 <= h < .8: return (.66, l * .5 + .03, .28)
    return (.62, min(.9, l * .78), .26)


def piece(box, how, top=0, foot=None, n=190):
    a = art(n, box)[top:foot]; a = recolour(a, how); return a


def lifted(a, least=.74):
    """a thing off its snow: what is pale and joined to the edge goes"""
    from scipy.ndimage import label
    v = a[..., :3].astype(int); pale = (v.min(-1) > least * 248) | (a[..., 3] == 0); ids, _ = label(np.pad(pale, 1, constant_values=True)); a = a.copy(); a[(ids == ids[0, 0])[1:-1, 1:-1]] = 0; return D.lone(a)


def capped(a, deep=7, seed=1):
    """snow lies on whatever faces up: the first pixels of every column, raggedly, and thinly on the roof"""
    n = np.random.default_rng(seed); a = a.copy(); H_, W_ = a.shape[:2]; wave = (gaussian_filter(n.standard_normal(W_), 3, mode='wrap') * 8).round().astype(int); on = a[..., 3] > 0
    for x in range(W_):
        z = np.nonzero(on[:, x])[0]
        if not len(z): continue
        for k in range(max(2, deep + wave[x])):
            if z[0] + k < H_: a[z[0] + k, x] = (232, 240, 248, 255) if k < deep + wave[x] - 2 else (168, 192, 232, 255)
    return a


def pave(cold=False):
    s = art(190, (18, 9, 20, 11)); return recolour(s, (lambda h, l, s: (.62, l * .6, .24)) if cold else (lambda h, l, s: (.09, min(.9, l * .98), .34)))


def ground():
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; n = np.random.default_rng(9); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); slow, quick, fine = noise(26), noise(8), noise(1.8)
    t = lambda a: np.tile(a, (H, W, 1))[:H * 16, :W * 16]
    snow = t(art(199, (15, 10, 17, 11))); earth = t(recolour(art(190, (22, 21, 24, 22)), lambda h, l, s: (.075, l * .80, .26))); im = snow.copy()
    im[..., :3] = recolour(snow, lambda h, l, s: (.63, l * .86, .42))[..., :3]
    warm = np.hypot((X - 22) / 21.5, (Z - 12.5) / 14.5) + slow * .035 + quick * .02 + fine * .006; mid = warm < 1; mid &= Z < WALL + .6; im[mid] = earth[mid]
    rim = mid & (distance_transform_edt(mid) < 5) ; im[rim, :3] = (im[rim, :3] * .82).astype(np.uint8) & 248
    st = far(X, Z, STREETS) + quick * .1 + fine * .05 < 1.35; a = t(pave()); m = st & (Z < WALL + .5) & (a[..., 3] > 0); im[m] = a[m]
    co = far(X, Z, COLD) + quick * .32 + fine * .1 < 1.; a = t(pave(True)); m = co & (Z >= WALL + .5) & (a[..., 3] > 0) & (slow + quick * .7 < .9); im[m] = a[m]
    return im, mid


def compose():
    low, mid = ground(); high = np.zeros_like(low); stand = []
    put = lambda a, x, z: stand.append((a, int(x * 16), int(z * 16)))
    h1, h2 = piece((33, 9, 38, 16), marble), piece((33, 9, 38, 16), frozen)
    for x, z in HOUSES: put(h1, x, z)
    for i, (x, z) in enumerate(OUTER): put(capped(h2, 12, i), x, z)
    row = lambda how: piece((16, 34, 28, 39), how, 8, 69); c = row(marble); c[:, :][(c[..., 3] > 0) & False] = 0
    one = c[:, 32:]; span = lambda n: np.concatenate([c[:, :n * 32 + 16]], 1)
    for x, n in ((-1, 5), (14.6, 2), (24.4, 2), (33, 5)): put(capped(span(n), 4, int(x) + 3), x, WALL - 1.5)
    for x in HEAPS:
        for q, dx, dz in ((L.item(D.CRATES), -1.9, 0), (L.item(D.CRATE), .2, .5), (L.item(L.BARREL), 1.1, .1), (L.item(L.WOODPILE), -1.2, 1), (L.item(D.CRATE), -.6, -.6), (L.item(L.BARREL), -2, 1.1)): put(capped(q, 2, int(x + dx * 5)), x + dx, WALL - .6 + dz)
    fir = lambda: recolour(lifted(art(127, (20, 11, 23, 16))), lambda h, l, s: (.60, l * .8, .3) if l > .6 else (.47, l * .55, .4) if h > .3 else (.07, l * .6, .3))
    b = art(199, (19, 7, 21, 9)); b[:9, :14] = 0; ice = recolour(lifted(b), lambda h, l, s: (.60, l * .85, .45))
    for x, z in FIRS: put(fir(), x, z)
    for x, z in ICE: put(ice, x, z)
    v = piece((16, 13, 22, 21), marble); put(v, VENT[0], VENT[1])
    for a, x, z in sorted(stand, key=lambda q: q[2] + q[0].shape[0]):
        s = np.zeros_like(low); q = a.copy(); q[:a.shape[0] // 2] = 0; over(s, q, x + 5, z + 3); m = s[..., 3] > 0; low[m, :3] = (low[m, :3] * .68).astype(np.uint8) & 248
    for a, x, z in sorted(stand, key=lambda q: q[2] + q[0].shape[0]): over(high, a, x, z)
    return low, high, mid


def light(im):
    """amber round the vent, blue night beyond the colonnade"""
    Z, X = np.mgrid[:H * 16, :W * 16] / 16; d = np.hypot((X - 22) / 21., (Z - 14.5) / 13.); k = np.clip(1.15 - d, 0, 1) ** .8; k = np.floor(k * 5) / 5; k[Z > WALL + 1.4] = 0
    a, b = np.array([1.12, .98, .76]), np.array([.62, .68, .90]); f = b + (a - b) * k[..., None]
    for x, z in HOUSES:                                              # somebody is home: the doorways are lit
        q = (np.abs(X - x - 2.5) < .55) & (Z > z + 4.75) & (Z < z + 6.2); im[q, :3] = np.maximum(im[q, :3], np.array((224, 152, 72), np.uint8)); s_ = np.hypot((X - x - 2.5) / 1.7, (Z - z - 6.8) / .9) < 1; f[s_] = np.maximum(f[s_], (1.2, 1.02, .72))
    return np.clip(im[..., :3] * f, 0, 248).astype(np.uint8) & 248


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); a = p.parse_args(); low, high, mid = compose(); im = low.copy(); over(im, high, 0, 0)
    if a.png: Image.fromarray(light(im)).resize((W * 32, H * 32), 0).save(a.png)
