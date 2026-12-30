#!/usr/bin/env python3
"""Brenna's forge in Caer Vareth, from Lost Age pieces: a stone room of the snow village (map 252), the lit stone hearth and the cut blocks of
the plains (map 226), and the swords, the shield and the knife that hang in Yallam's smithy (map 161).
brenna_forge.py [--png OUT.png] [--write] [--town]: `--town` gives the domed house by the gate the door it never had, copied from the other domed house."""
import argparse
import colorsys
import re
import numpy as np
import weighhouse as W
from bleakwatch_rooms import picture
from port_veylan import tint
from tla_import import MAPS, Place
from tla_rooms import Room

BOX = (39, 1, 17, 14)
KEG, POT = (12, 23, 1, 1), (30, 15, 1, 1)


def warm(row, k, c):
    """the stone a little warmer than in the snow: there is always a fire here"""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    return tint(c, .09, .84, .22) if .3 < h < .85 else [int(v) for v in c]


def steel(im, hue=.6, s=.10, l=1.05):
    o = im.copy()
    for y, x in np.argwhere(im[..., 3] > 0):
        h, _, sat = colorsys.rgb_to_hls(*(v / 255 for v in im[y, x, :3]))
        if .3 < h < .55: o[y, x, :3] = np.clip(tint([int(v) for v in im[y, x, :3]], hue, l, s), 0, 255)
    return o


def stone_only(im):
    """without the violet edge the plains' light puts on it"""
    o = im.copy()
    for y, x in np.argwhere(im[..., 3] > 0):
        h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in im[y, x, :3]))
        if .68 < h < .92 and s > .2: o[y, x, :3] = tint([int(v) for v in im[y, x, :3]], .08, .55, .15)
    return o


def hearth():
    f = Place(226, 0, 0, 64, 64)
    low, top = W.piece(f, 4, 0, 5, 6, 0), W.piece(f, 4, 0, 5, 6, 2)
    from scipy.ndimage import binary_fill_holes, label
    n, _ = label(top[..., 3] > 0); keep = n == 1 + np.bincount(n.ravel())[1:].argmax()   # the chimney, not what stands beside it
    o = np.zeros_like(top); inside = binary_fill_holes(keep)
    o[inside] = low[inside]; o[keep] = top[keep]
    hole = inside & ~keep & (top[..., 3] > 0); o[hole] = top[hole]                          # the fire in its mouth
    ys, xs = np.nonzero(o[..., 3]); return stone_only(o[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def shut(p, x0, z0, x1, z1):
    p.event[z0 - p.z:z1 - p.z, x0 - p.x:x1 - p.x] = 255; p.shape[z0 - p.z:z1 - p.z, x0 - p.x:x1 - p.x] = p.level(0)


def build():
    p = Room(252, *BOX, warm)
    p.clear(43, 3, 4, 8); p.clear(47, 3, 3, 3); p.clear(43, 10, 6, 3); p.put(*KEG, 48, 11); p.put(*KEG, 48, 12); p.put(*POT, 47, 12); p.put(*KEG, 44, 7)
    p.door(1, (52, 11), (53, 11)); p.solid()
    b = W.Bench(p); smithy, plains = Place(161, 0, 0, 64, 64), Place(226, 0, 0, 64, 64)
    put = lambda key, im, x, z, layer=2: b.put(key, im, x - p.x * 16, z - p.z * 16, layer)
    fire, blocks = hearth(), stone_only(W.alone(W.piece(plains, 45, 37, 4, 3)))
    b.palette('stone', [blocks]); b.palette('hearth', [fire])
    put('hearth', fire, 44 * 16 + 6, 5 * 16 + 4 - fire.shape[0])
    put('stone', blocks, 45 * 16 + 8, 7 * 16 + 2)
    racks = [steel(W.alone(W.piece(smithy, *q))) for q in ((5, 16, 2, 3), (7, 18, 2, 2), (8, 16, 1, 3))]
    b.palette('steel', racks)
    put('steel', racks[0], 52 * 16 - 8, 2 * 16 + 1); put('steel', racks[2], 47 * 16 + 1, 2 * 16)
    shut(p, 44, 2, 48, 5); shut(p, 46, 7, 49, 8); shut(p, 45, 8, 49, 9)
    p.seal(); p.shape[(p.event > 241) & (p.event < 255)] = p.level(16)                    # the crates and barrels stand as high as they look
    whole = Room(252, 0, 0, 64, 64).art[2]; p.art[2][p.art[2] == p.blank] = int(np.bincount(whole.ravel()).argmax())
    used = {0} | {512 * p.header[7 + l] + (e & 1023) - 512 for l in range(3) for m in np.unique(p.art[l]) for e in p.metatiles[int(m)] if e}
    b.S[[n for n in range(1536) if n not in used]] = 0             # nothing in the cartridge that is not in the room
    keep = p.colours[b.rows['hearth']].copy(); lamps = [r for r in range(14) if r in (12, 13)]; bright = p.colours.copy()
    p.colours = np.clip(p.colours * np.array([.90, .76, .64]), 0, 255)                       # no daylight here: the fire's colour on everything
    p.colours[lamps] = bright[lamps]
    hot = (keep[:, 0] > 190) & (keep[:, 2] < 150); p.colours[b.rows['hearth']][hot] = keep[hot]
    p.colours = (np.clip(p.colours + 4, 0, 255).astype(int) // 8) * 8
    p.files = [p.files[0], b.S[:512], b.S[512:1024], b.S[1024:1536], np.zeros((512, 8, 8), np.uint8)]
    return p


def town():
    """the door of the domed house by the square, ten squares east and two north of it, and its number on the ground before it"""
    f = MAPS / 'fab_caer_vareth/map.txt'; rows = [r.split(' ') for r in f.read_text().split('\n')[1:] if r]
    for z, x in ((29, 46), (30, 46)):
        for dx, dz in ((0, 0), (52, 0), (0, 38)):
            a, b = rows[z + dz][x + dx].split(':'), rows[z + 2 + dz][x - 10 + dx].split(':')
            rows[z + 2 + dz][x - 10 + dx] = ':'.join([a[0], *b[1:]])
    a = rows[33][36].split(':'); rows[33][36] = f'{a[0]}:b:{rows[31][46].split(":")[2]}'
    f.write_text(f.read_text().split('\n')[0] + '\n' + ''.join(' '.join(r) + '\n' for r in rows))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); ap.add_argument('--town', action='store_true')
    args = ap.parse_args()
    p = build(); print('in', p.spot(52 * 16 + 16, 10 * 16), 'she stands', p.spot(47 * 16 + 8, 6 * 16 + 12))
    if args.png: picture(p, args.png)
    if args.write:
        (MAPS / 'fab_brenna_forge').mkdir(exist_ok=True)
        print(p.write('fab_brenna_forge', 'Field_FabBrennaForge', "Brenna's forge from Lost Age pieces: tools/ashfall_devkit/map_factory/brenna_forge.py", own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
    if args.town: town()
