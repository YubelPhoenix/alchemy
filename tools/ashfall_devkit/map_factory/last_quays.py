#!/usr/bin/env python3
"""The Last Quays of the Drowned Reach: a marble harbour town on terraces, its lowest street already under water.

Our own place, built from pieces of the Lost Age's old harbour (map 190): colonnades, stairs, the fountain, the statues, the pier. The ground, the
terraces and the water line are laid here. `last_quays.py --png OUT.png` draws it; nothing is written into the game yet."""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import deepberth as D

W, H = 56, 52
art, recolour, over = D.art, D.recolour, D.over


def marble(h, l, s):
    """no sun: white stone goes to a cool grey, its violet shade stays, grass to a dark blue green"""
    if .17 < h < .42 and s > .45:
        return (.40, l * .42, .30)
    if .50 < h < .80:
        return (.70, l * .62, min(s, .5) * .62)
    return (.62, l * .66, .13)


def bare(h, l, s):
    """the same without the grass it stood on"""
    return None if .17 < h < .45 and s > .5 and l < .62 else marble(h, l, s)


D.TEXTURE.update(quay_grass=(160, (21, 9), .43, .235, .20), quay_sea=(160, (18, 14), .73, .25, .42))
STREETS = (((28, 9, 1.6), (28, 14, 1.5), (23.5, 15.5, 1.4), (23, 20, 1.4), (26, 24, 1.6), (31, 27, 1.5), (31.5, 33, 1.5)), ((8.5, 13.5, 1.), (17, 14.6, 1.1), (28, 13, 1.3), (40, 14.6, 1.1), (49, 16.6, 1.)),
           ((5.5, 27, 1.), (14.5, 28.4, 1.), (27, 26.6, 1.5), (36, 29.6, 1.1), (44.5, 28.4, 1.)), ((28, 20, 3.4), (28, 25, 3.2)))
GRASS, STONE, SEA = range(3)


def field(name, w=1, h=1):
    return np.tile(D.texture(name, w, h), (H // h + 1, W // w + 1, 1))[:H * 16, :W * 16]


def compose():
    D.W, D.H = W, H; rng = np.random.default_rng(5); X = np.arange(W); n = np.random.default_rng(31); noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal((H * 16, W * 16)), q)); slow, quick, fine = noise(26), noise(8), noise(1.6)
    Zp, Xp = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32
    e1 = np.interp(X, (0, 13, 14, 27, 28, 41, 42, 56), (15, 15, 17, 17, 16, 16, 18, 18)).astype(int); e2 = np.interp(X, (0, 9, 10, 25, 26, 45, 46, 56), (28, 28, 30, 30, 31, 31, 29, 29)).astype(int); e3 = np.interp(X, (0, 12, 13, 30, 31, 47, 48, 56), (39, 39, 41, 41, 40, 40, 42, 42)).astype(int)
    im = np.zeros((H * 16, W * 16, 4), np.uint8); im[..., 3] = 255; im[..., :3] = field('quay_grass')
    # paving: the harbour's own flagstones, worn away to grass at the edges of the streets and whole along the quay
    flags = [recolour(art(190, (x, z, x + 1, z + 1), (0, 1)), marble) for z in (15,) for x in (0, 1, 2, 3)] + [recolour(art(190, (x, z, x + 1, z + 1)), marble) for z in (19, 21) for x in (18, 19)]
    stone = np.zeros_like(im)
    for z in range(H):
        for x in range(W): stone[z * 16:z * 16 + 16, x * 16:x * 16 + 16] = flags[(x + (z % 2) * 2) % 4]
    far = np.full(Xp.shape, 99.)
    for line in STREETS:
        for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((Xp - x0) * (x1 - x0) + (Zp - z0) * (z1 - z0)) / max(1e-6, (x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.minimum(far, np.hypot(Xp - x0 - t * (x1 - x0), Zp - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    quay = Zp - np.repeat(e2, 16)[None, :] - 3.6
    m = (far + slow * .16 + quick * .22 + fine * .05 < 0) | (quay + slow * .5 + quick * .3 > 0); im[m] = stone[m]
    # the water
    wet = Zp >= np.repeat(e3, 16)[None, :]; im[wet, :3] = field('quay_sea')[wet]
    face = [recolour(art(190, (x, 38, x + 1, 41)), marble) for x in range(16, 28)]
    for x in range(W):
        for e in (e1, e2):
            a = face[x % 12]; at = im[e[x] * 16:(e[x] + 3) * 16, x * 16:x * 16 + 16]; at[a[..., 3] > 0] = a[a[..., 3] > 0]; im[(e[x] + 3) * 16:(e[x] + 3) * 16 + 5, x * 16:x * 16 + 16, :3] //= 2; im[e[x] * 16:e[x] * 16 + 2, x * 16:x * 16 + 16, :3] = (136, 136, 160)
        a = face[x % 12][:16]; at = im[e3[x] * 16:e3[x] * 16 + 16, x * 16:x * 16 + 16]; at[a[..., 3] > 0] = a[a[..., 3] > 0]; im[e3[x] * 16:e3[x] * 16 + 2, x * 16:x * 16 + 16, :3] = (136, 136, 160); im[e3[x] * 16 + 15:e3[x] * 16 + 17, x * 16:x * 16 + 16, :3] = (120, 112, 176)
    piece = lambda box, f=bare: recolour(art(190, box), f)
    house = piece((33, 9, 38, 16)); col = piece((16, 34, 29, 38)); ruin = piece((24, 10, 29, 14)); short = piece((9, 10, 14, 14)); fount = piece((16, 14, 22, 20)); steps = piece((13, 15, 15, 18)); statue = piece((8, 48, 9, 52)); pier = piece((10, 46, 11, 52), marble); jars = piece((30, 40, 32, 44)); log = piece((30, 14, 32, 16)); temple = piece((25, 1, 31, 6)); bush = recolour(art(190, (12, 7, 15, 8), (1,)), marble)
    pier = recolour(art(190, (9, 46, 12, 52)), lambda h, l, s: (.08, l * .55, .25) if h < .17 else None)
    things = [(temple, 25, 2), (house, 5, 5), (house, 14, 7), (house, 37, 6), (house, 47, 8), (ruin, 32, 4), (short, 21, 7), (fount, 25, 19), (house, 3, 20), (house, 12, 21), (house, 42, 21), (short, 18, 25), (ruin, 36, 25), (col, 1, 34), (col, 34, 35), (statue, 20, 37), (statue, 27, 37), (pier, 22, 41), (col, 12, 46), (ruin, 36, 45), (short, 3, 46), (jars, 49, 33), (log, 9, 32), (steps, 22, 17), (steps, 30, 31)]
    for a, x, z in things: over(im, a, x * 16, z * 16)
    # what stands in the water is dark below the line and fades with depth
    deep = (Zp > np.repeat(e3, 16)[None, :] + 4.2); mix = im[..., :3].astype(int); tone = field('quay_sea').astype(int); im[..., :3] = np.where(deep[..., None], (mix + tone) // 2, mix) // 8 * 8
    return im


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--png', required=True); a = p.parse_args(); Image.fromarray(compose()[..., :3]).save(a.png)
