#!/usr/bin/env python3
"""A hut of Solace-Terrace from inside: the round walls of map 131 of the Lost Age, the bed, table and chair of map 174. Every bed is made, and no two blankets are alike:
people brought them from home. `solace_hut.py --png OUT.png`"""
import argparse
import numpy as np
from PIL import Image
import deepberth as D
import solace as S

W, H = 24, 18
art, recolour, over = D.art, D.recolour, D.over
AT = (4, 2)                                                          # where the picture (5, 17, 21, 31) of map 131 lies
BLANKETS = {'red': (.97, .62), 'green': (.40, .40), 'gold': (.11, .55), 'blue': (.60, .55)}
BEDS = (('red', 6, 5), ('green', 9, 5), ('gold', 16, 8))
ON_FLOOR = (('blue', 11.5, 10.6),)
TABLE = (7, 9)
CHAIR = (6.1, 9.3)


def walls(h, l, s):
    if .45 <= h < .82: return (.68, l * .62, .26)
    return (.72, l * .50, .16)


def bed(kind):
    a = art(174, (10, 10, 12, 14), (1,)).copy(); a[:7] = 0; a = D.lone(a); hue, sat = BLANKETS[kind]; Z = np.mgrid[:64, :32][0]; c = a[..., :3].astype(int); cloth = (c[..., 2] > c[..., 1]) & (Z > 22) & (a[..., 3] > 0); frame = recolour(a, lambda h, l, s: (.09, l * .55, .3) if .04 < h < .2 else (.66, l * .74, .12)); q = recolour(a, lambda h, l, s: (hue, max(.12, (l - .45) * .85), sat)); frame[cloth] = q[cloth]; return frame


def rug(kind):
    a = art(174, (10, 12, 15, 15), (0,))[8:40]; a = np.concatenate([a[:, :24], a[:, -24:]], 1); hue, sat = BLANKETS[kind]; return recolour(a, lambda h, l, s: (hue, l * .50, sat * .8) if h < .3 else (hue, l * .74, sat * .4))


def compose():
    low = np.zeros((H * 16, W * 16, 4), np.uint8); high = np.zeros_like(low); room = art(131, (5, 17, 21, 31), (0,)); bg = room[0, 0, :3].copy(); c = room[..., :3].astype(int)
    floor = (c[..., 0] > c[..., 2] + 24) & (room[..., 3] > 0); over(low, recolour(room, walls), AT[0] * 16, AT[1] * 16)
    f = np.zeros((H * 16, W * 16), bool); f[AT[1] * 16:AT[1] * 16 + floor.shape[0], AT[0] * 16:AT[0] * 16 + floor.shape[1]] = floor
    ev = np.where(f.reshape(H, 16, W, 16).mean((1, 3)) > .7, 0, 255); d = (14, 13)                                                    # the way out
    for k, x, z in ON_FLOOR: q = np.zeros_like(low); over(q, rug(k), int(x * 16), int(z * 16)); m = (q[..., 3] > 0) & f; low[m] = q[m]
    put = []
    for k, x, z in BEDS: put.append((z + 4, bed(k), x, z)); ev[z:z + 4, x:x + 2] = 255; ev[z + 3, x:x + 2] = 42
    wood = lambda h, l, s: (.08, l * .52, .26)
    t = art(174, (12, 11, 14, 13), (1,)); put.append((TABLE[1] + 2, recolour(t, wood), *TABLE)); ev[TABLE[1]:TABLE[1] + 2, TABLE[0]:TABLE[0] + 2] = 255; ev[TABLE[1] + 1, TABLE[0]:TABLE[0] + 2] = 43
    put.append((CHAIR[1] + 1, recolour(D.lone(art(174, (14, 11, 15, 13), (1,))), wood), CHAIR[0] + 3.1, CHAIR[1] - .2)); ev[int(CHAIR[1]), 9] = 255
    for _, a, x, z in sorted(put, key=lambda q: q[0]):
        s = np.zeros_like(low); over(s, a, int(x * 16) + 3, int(z * 16) + 2); m = (s[..., 3] > 0) & f; low[m, :3] = (low[m, :3] * .7).astype(np.uint8) & 248
    for _, a, x, z in sorted(put, key=lambda q: q[0]): over(low, a, int(x * 16), int(z * 16))
    for dx, dz in ((.35, .15), (1.05, .25), (.7, .5)):                      # four bowls and nobody at them
        x, z = int((TABLE[0] + dx) * 16), int((TABLE[1] + dz) * 16); b = low[z:z + 5, x:x + 7, :3]; b[0, 1:6] = (200, 208, 232); b[1, :] = (200, 208, 232); b[1, 1:6] = (136, 160, 208); b[2, :] = (160, 160, 192); b[3, 1:6] = (104, 104, 144)
    Z, X = np.mgrid[:H * 16, :W * 16] / 16; k = np.clip(1.25 - np.hypot((X - 15.3) / 2.6, (Z - 14.2) / 5.2), 0, 1); k = np.ceil(k * 5) / 5 * (low[..., 3] > 0)
    fac = np.array([.74, .77, .94]) + np.array([.42, .44, .40]) * k[..., None]; low[..., :3] = np.clip(low[..., :3] * fac, 0, 248).astype(np.uint8) & 248
    return low, high, ev, f


if __name__ == '__main__':
    from tla_pieces import Canvas, pack
    D.W, D.H = W, H
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--write', action='store_true'); a = p.parse_args(); low, high, ev, f = compose()
    ex = np.argwhere(f.reshape(H, 16, W, 16).mean((1, 3)) > .15); bottom = ex[:, 0].max(); print('floor ends at row', bottom, [int(x) for z, x in ex if z == bottom])
    for x in (14, 15): ev[bottom, x] = 2; ev[bottom - 1, x] = 0
    low[(low[..., :3] == 0).all(-1)] = 0; low[low[..., 3] == 0] = 0
    c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 11)
    if a.png: im = low[..., :3].copy(); Image.fromarray(im).resize((W * 48, H * 48), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 2)
    if a.write: print(pack(c, 'fab_solace_hut', 'Field_FabSolaceHut', 'Our own room, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/solace_hut.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True))
