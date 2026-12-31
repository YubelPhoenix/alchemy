#!/usr/bin/env python3
"""The Lava Altar, behind the gate under Cinderpost (docs/obsidian-story.md): a shore of black rock before a lake of fire, and the old altar standing in it. Kaelen, her sister and the miners are shut in
here with the thing Persephone bred; Menardi Atropos is waiting on the altar. The altar is map 216's. `lava_altar.py [--png OUT.png] [--write]`"""
import argparse
import numpy as np
from PIL import Image
import deepberth as D
import glass_cave as V
import last_quays as L
import old_hall as O
from scipy.ndimage import distance_transform_edt
from cinderpost import ROCK, basalt, art, recolour, over

W, H = 34, 40
ROOMS = ((3, 6, 31, 33, 4), (14, 31, 20, 42, 1.5))
WAYS = (((17, 42), (17.2, 34), (17, 29), (17, 26)), ((17, 29.4), (22, 28.6), (26, 28.4)))
ALTAR = (10, 9, 21, 21); AT = (11, 7)                                 # on map 216, and where it stands here
SHORE = 23.4


def old_stone(h, l, s): return (.72, min(.72, l * .80 + .03), .16)


def compose():
    noise = V.noises(W, H, 61); m = V.rooms(W, H, ROOMS, noise); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32
    edge = SHORE - np.clip(np.abs(X - 17) - 7, 0, 9) * .9 + noise(9) * .16 + noise(26) * .2; lava = Z < edge; low, up = V.cave(W, H, m, lava, WAYS, noise); lava &= m
    a = art(216, ALTAR, (0, 1, 2)).copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); fire = (r > 200) & (g < 230) & (b < 60); from_ = np.zeros(fire.shape, bool)
    from scipy.ndimage import label
    n, k = label(fire); ring = set(np.unique(np.concatenate([n[0], n[-1], n[:, 0], n[:, -1]]))) - {0}; from_ = np.isin(n, list(ring)); a[from_] = 0; a = D.lone(a); gold = (a[..., 0].astype(int) > a[..., 2].astype(int) + 90); c = recolour(a, old_stone); c[gold & (a[..., 3] > 0)] = a[gold & (a[..., 3] > 0)]
    laid = m & ~lava & (Z > 24.4 + noise(12) * .2) & (Z < 33.4) & (X > 4.4) & (X < 29.6) | m & (Z >= 32) & (X > 14.6) & (X < 19.6); O.floor(low, laid, noise, O.tint(.74, .12, .86, .0), .9)
    x0, z0 = AT; lay = np.zeros_like(low); over(lay, c, x0 * 16, z0 * 16)
    for fx in (5, 26): over(lay, O.face(lambda h, l, s: (h, l * .9, s) if h > .78 and s > .5 else (.80, l * .70, .13)), fx * 16, 5 * 16)          # they look out over the fire
    way = np.zeros_like(low); q = O.tiled(recolour(art(265, (4, 12, 6, 14)), O.tint(.74, .12, .86)), H, W)      # the way out to the altar, and where it has gone down
    k = (np.abs(X - 17) < 2 + noise(5) * .10) & (((Z > 18.9) & (Z < 20.4 + noise(6) * .4)) | ((Z > 22.1 + noise(6) * .5) & (Z < 25))); way[k] = q[k]; e = k & (distance_transform_edt(k) < 3) & (Z < 24.2); way[e, :3] = (112, 72, 88); wall = np.zeros_like(k)
    for d in range(1, 9): wall |= np.roll(k, d, 0)
    wall &= ~k & (Z < 21.5); way[wall] = (56, 24, 40, 255); w_ = way[..., 3] > 0; behind = w_ & (lay[..., 3] == 0); lay[behind] = way[behind]; on = lay[..., 3] > 0; low = V.light(low, lava); lay = V.light(lay, lava & ~on); low[on] = lay[on]
    ev = np.where((up | lava).reshape(H, 16, W, 16).mean((1, 3)) > .42, 255, 0); ev[23, 15:19] = 0; high = np.zeros_like(low); todo = []; stuff = {'barrel': L.item(L.BARREL), 'crate': L.item(D.CRATE), 'crates': L.item(D.CRATES), 'wood': L.item(L.WOODPILE)}
    for x, z in ((10, 25), (23, 25), (6, 27), (28, 26)):
        a = O.post(lambda h, l, s: (.09, l * .82, .5) if h < .13 and s > .55 and l < .7 else (.74, l * .74, .12)); todo.append((z + 1, x, z + .9 - a.shape[0] / 16, a)); ev[z, x] = 255
    for k, x, z in (('crates', 7, 29), ('barrel', 9, 31), ('crate', 27, 31), ('wood', 23, 31), ('barrel', 28, 28)):
        a = recolour(stuff[k], lambda h, l, s: (h, l * .74, s * .8)); w = (a.shape[1] + 15) // 16
        if (ev[z, x:x + w] == 0).all(): todo.append((z + 1, x, z + 1 - a.shape[0] / 16, a)); ev[z, x:x + w] = 255
        else: print('no room for', k, x, z)
    for k, x, z in (('one', 11, 26), ('stack', 6, 25), ('two', 26, 25), ('one', 13, 32), ('stack', 21, 32), ('one', 15, 35), ('two', 29, 28), ('one', 9, 28)):
        a = art(213, (*ROCK[k], ROCK[k][0] + 1, ROCK[k][1] + 1), (0, 1)); r, g, b = (a[..., i].astype(int) for i in range(3)); a = a.copy(); a[~(r > b + 24)] = 0
        if ev[z, x] == 0: todo.append((z + 1, x, z, recolour(a, basalt))); ev[z, x] = 255
        else: print('no room for', k, x, z)
    for _, x, z, a in todo:
        s = np.zeros_like(low); q = a.copy(); q[:a.shape[0] // 2] = 0; over(s, q, int(x * 16) + 4, int(z * 16) + 3); k = (s[..., 3] > 0) & ~up; low[k, :3] = (low[k, :3] * .66).astype(np.uint8) & 248
    for _, x, z, a in sorted(todo, key=lambda q: q[0]): over(high, V.light(a.copy(), np.zeros(a.shape[:2], bool)), int(x * 16), int(z * 16))
    ev[H - 1, ev[H - 1] == 0] = 1; print('squares', V.reach(ev, (17, 37))); return low, high, ev


def main(compose, name, label, doc, W, H, total=1300):
    from tla_pieces import Canvas, pack
    D.W, D.H = W, H; L.W, L.H = W, H
    p = argparse.ArgumentParser(description=doc); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args(); low, high, ev = compose(); D.W, D.H = W, H; high[high[..., 3] == 0] = 0
    if a.draft: im = low.copy(); over(im, high, 0, 0); im = im[..., :3]; Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); return
    D.sink(low, high, ev); low, high = D.balance(low, high, total); c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 13)
    if a.png: im = D.picture(c, np.zeros((H * 16, W * 16, 3), np.uint8)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write: print(pack(c, name, label, 'Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/' + name[4:] + '.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True))


if __name__ == '__main__': main(compose, 'fab_lava_altar', 'Field_FabLavaAltar', __doc__, W, H)
