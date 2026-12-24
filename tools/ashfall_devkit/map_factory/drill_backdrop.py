#!/usr/bin/env python3
"""The battle picture for the bottom of the Sunken Lockworks: the Lost Age's flooded blue ruin, its stone gone to green bronze and wet dark, its water Nereth's."""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
BG = ROOT / 'games/tbs/src/graphics/battle_bg'
SHORE_X, SHORE_Y = (18, 45, 100, 112, 145, 186, 195, 228), (91, 79, 77, 75, 75, 77, 82, 91)                # where the water meets the wall, and the ledge
LEDGE_X, LEDGE_Y = (18, 75, 83, 173, 180, 228), (91, 91, 87, 87, 91, 91)


def turn(c, x, y):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if y >= 92: return colorsys.hls_to_rgb(.70 if l < .5 else .62, l * .62, .13)                          # the wet floor
    if np.interp(x, SHORE_X, SHORE_Y) < y < np.interp(x, LEDGE_X, LEDGE_Y): return colorsys.hls_to_rgb(.72, min(.62, l * .82 + .06), .38)          # water
    if s > .30 and not (y < 34 and l < .25): return colorsys.hls_to_rgb(.44 + .06 * (1 - l), l * .72, .26)                  # stone, under bronze
    return colorsys.hls_to_rgb(.70, l * .62, .12)                                                         # the roof


if __name__ == '__main__':
    im = Image.open(ROOT / 'games/tla/src/graphics/backdrop/blue_ruins.png').convert('RGB'); like = Image.open(BG / 'nereth_sea_cave.png'); src = np.asarray(im)
    out = np.array([[[int(v * 255) & 248 for v in turn(c, x, y)] for x, c in enumerate(r)] for y, r in enumerate(src)], np.uint8)
    n = len(set(like.getdata())); lo = min(like.getdata()); q = Image.fromarray(out).quantize(n, Image.Quantize.MEDIANCUT, dither=0)
    p = Image.fromarray(np.asarray(q) + lo, 'P'); pal = like.getpalette(); k = [v & 248 for v in q.getpalette()[:n * 3]]; pal[lo * 3:lo * 3 + len(k)] = k; p.putpalette(pal); p.save(BG / 'nereth_drill.png')
