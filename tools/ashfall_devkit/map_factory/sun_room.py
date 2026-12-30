#!/usr/bin/env python3
"""Under the false sun: the floor behind the great door of the Cathedral of the Unsetting Flame. The ring and rail of map 193 of the Lost Age, the walls of map 191, and over the
ring its golden sphere (sprite 665), gone dim. A second picture stands beside it, for when
the ring has been broken and the sun is bright again (scene/cathedral.c copies it over). `sun_room.py --png OUT.png [--write]`"""
import argparse
import numpy as np
from PIL import Image
from pathlib import Path
import cathedral as K
import deepberth as D

W, H = 21, 20
art, recolour, over = D.art, D.recolour, D.over
AT = (3, 5)                                                          # where the picture of map 193 lies
SUN = (10.5, 6.0)                                                    # its middle


def ring(h, l, s):
    if .12 < h < .2 and s > .6 and l > .45: return (.115, l * .92, .78)                 # the gold stays gold
    if .55 < h < .75 and s > .3: return (.74, l * .62, .42)                               # and the blue goes night
    if .2 < h < .4 and s > .8: return (.74, .10, .3)
    if h > .75 or h < .04: return (.72, l * .56, .22)
    return (.66, l * .62, .14)


def sun(bright=False):
    a = Image.open(Path(__file__).resolve().parents[3] / 'games/tla/src/graphics/sprite/spr_665.png'); q = np.array(a) > 0; o = np.zeros((64, 64, 4), np.uint8); o[..., :3] = np.array(a.convert('RGB')); o[..., 3] = q * 255
    Z, X = np.mgrid[:64, :64]; d = np.hypot(X - 24, Z - 40); c = o[..., :3].astype(float); k = np.clip(1.22 - d / 74, .42, 1.12)[..., None]; o[..., :3] = np.clip(c * k * ([1.2, 1.12, .96] if bright else [1, .88, .74]), 0, 248).astype(np.uint8) & 248; return o


def broken(r):
    """the ring in pieces: four breaks across it, wider outside, their edges ragged, and the gold gone out of what is left"""
    Z, X = np.mgrid[:r.shape[0], :r.shape[1]]; dx, dz = X - 87.5, Z - 54.5; d = np.hypot(dx, dz); t = np.degrees(np.arctan2(dz, dx)); n = np.random.default_rng(4); r = r.copy(); on = r[..., 3] > 0; gold = on & (r[..., 0] > 150) & (r[..., 1] > 100) & (r[..., 2] < 110)
    r[gold, :3] = (r[gold, :3] * [.52, .46, .62]).astype(np.uint8) & 248
    for at, wide in ((-38, 9), (22, 6), (76, 12), (151, 8), (-115, 5)):
        off = np.abs((t - at - np.sign(np.sin(d / 2.6)) * 60 / np.maximum(d, 9) + 180) % 360 - 180); gap = on & (d > 9) & (off < wide * (.12 + d / 75)); edge = on & (d > 9) & (off < wide * (.12 + d / 75) + 70 / np.maximum(d, 9)) & ~gap
        r[gap, :3] = (24, 20, 40); r[edge & gold, :3] = (56, 44, 56)
    for _ in range(26):                                                  # bits of it lie about
        a, q = n.uniform(0, 6.28), n.uniform(12, 44); x, z = int(87.5 + np.cos(a) * q), int(54.5 + np.sin(a) * q)
        if 2 < z < r.shape[0] - 3 and 2 < x < r.shape[1] - 4 and r[z, x, 3]: r[z:z + 2, x:x + 3, :3] = (184, 144, 72); r[z + 2, x:x + 3, :3] = (24, 20, 40)
    return r


def compose(after=False):
    low = np.zeros((H * 16, W * 16, 4), np.uint8); low[..., 3] = 255; low[..., :3] = (8, 8, 16); fl = recolour(np.tile(art(191, (9, 6, 10, 7)), (H, W, 1)), K.floor); low[4 * 16:18 * 16, 2 * 16:19 * 16] = fl[4 * 16:18 * 16, 2 * 16:19 * 16]; low[18 * 16:, 9 * 16:12 * 16] = fl[18 * 16:, 9 * 16:12 * 16]
    for x in range(0, 21, 3):                                            # the wall at the back
        a = K.wall(x in (3, 15)); n = K.niche(); m = n[..., 3] > 0; m[:14] = 0
        if x in (6, 12): a[m] = n[m]
        b = max(2, x); low[16:64, b * 16:min(19, x + 3) * 16] = a[:, (b - x) * 16:(min(19, x + 3) - x) * 16]
    side = recolour(art(191, (13, 5, 14, 9)), K.stone); side = np.tile(side, (5, 1, 1))[:14 * 16 + 48]; low[16:18 * 16, 19 * 16:20 * 16][:, :14] = side[:17 * 16, :14]; low[16:18 * 16, 16:32][:, 2:] = side[:17 * 16, :14][:, ::-1]
    t = recolour(art(191, (8, 10, 9, 11)), K.stone)[:5]; t = np.concatenate([t] * W, 1)
    for a, b in ((2, 9), (12, 19)): low[18 * 16:18 * 16 + 5, a * 16:b * 16] = t[:, a * 16:b * 16]
    low[4 * 16:4 * 16 + 5, 2 * 16:19 * 16, :3] = (low[4 * 16:4 * 16 + 5, 2 * 16:19 * 16, :3] * .6).astype(np.uint8)
    c = K.carpet(); c = np.tile(c, (3, 1, 1)); low[12 * 16:, 150:186] = c[:8 * 16]
    r = recolour(art(193, (2, 1, 13, 9)), ring); Z, X = np.mgrid[:r.shape[0], :r.shape[1]]; d = np.hypot(X - 87.5, Z - 54.5); r[d > 45] = 0; edge = (d > 40.5) & (d <= 45); r[edge, :3] = (120, 116, 160); r[edge & (Z > 60) & (d > 43), :3] = (48, 44, 88)
    over(low, broken(r) if after else r, 168 - 88, 6 * 16)
    s = sun(after); ev = np.full((H, W), 255); ev[4:18, 2:19] = 0; ev[18:, 9:12] = 0; ev[H - 1, 9:12] = 1
    Z, X = np.mgrid[:H * 16, :W * 16] / 16; d = np.hypot(X - SUN[0], (Z - 9.4) * 1.25); k = np.ceil(np.clip((1.62 if after else 1.25) - d / (10.6 if after else 8.6), 0, 1.25 if after else 1) * 4) / 4; f = np.array([.62, .58, .74]) + np.array([.62, .48, .10]) * k[..., None]; m = low[..., :3].max(-1) > 16; low[m, :3] = np.clip(low[m, :3] * f[m], 0, 248).astype(np.uint8) & 248
    return low, s, ev


def write():
    from tla_import import MAPS
    from tla_pieces import Canvas, pack
    D.W, D.H = 2 * W, H; two = [compose(), compose(True)]; low = np.concatenate([q[0] for q in two], 1); high = np.zeros_like(low)
    for i, q in enumerate(two): over(high, q[1], int((SUN[0] + i * W) * 16) - 32, int(SUN[1] * 16) - 32)
    c = Canvas(2 * W, H)                                                # the ground is copied over with the picture, so both have it
    c.event = np.concatenate([two[0][2]] * 2, 1); c.tiles = D.tiles(low, high, 13)
    print(pack(c, 'fab_sun_room', 'Field_FabSunRoom', 'Our own room, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/sun_room.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True))
    q = MAPS / 'fab_sun_room/map.s'; t = q.read_text(); a = f'map_header 0, 0, {4 * W}, {2 * H},'; assert a in t; q.write_text(t.replace(a, f'map_header 0, 0, {2 * W}, {2 * H},'))      # only the first of the two is the place


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--write', action='store_true'); a = p.parse_args(); D.W, D.H = W, H; ims = []
    for after in (False, True): low, s, ev = compose(after); im = low.copy(); over(im, s, int(SUN[0] * 16) - 32, int(SUN[1] * 16) - 32); ims.append(im[..., :3])
    if a.png: im = np.concatenate(ims, 1); Image.fromarray(im).resize((W * 64, H * 32), 0).save(a.png)
    if a.write: write()
