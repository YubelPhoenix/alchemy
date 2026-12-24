#!/usr/bin/env python3
"""The battle picture for the river at the bottom of the Rift-Scar Trench: the Lost Age's blue cave, its rock gone to wet slate, and the crack's violet light coming up behind it."""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
BG = ROOT / 'games/tbs/src/graphics/battle_bg'


def turn(c, x, y):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c)); far = h > .60 and s > .3 or l < .16                    # what is behind the pillars
    if far and y < 78: return colorsys.hls_to_rgb(.755, l * .75 + .30 * max(0, (y - 20) / 58) ** 2, .55)       # lit from below
    if y > 76: return colorsys.hls_to_rgb(.68, l * .66, .14)                                                  # the ground
    lit = max(0, (y - 40) / 40) * .10; return colorsys.hls_to_rgb(.66 + lit, l * .68, .16 + lit)               # the rock


if __name__ == '__main__':
    im = Image.open(ROOT / 'games/tla/src/graphics/backdrop/blue_cave.png').convert('RGB'); like = Image.open(BG / 'nereth_sea_cave.png'); src = np.asarray(im)
    out = np.array([[[int(v * 255) & 248 for v in turn(c, x, y)] for x, c in enumerate(r)] for y, r in enumerate(src)], np.uint8)
    n = len(set(like.getdata())); lo = min(like.getdata()); q = Image.fromarray(out).quantize(n, Image.Quantize.MEDIANCUT, dither=0)
    p = Image.fromarray(np.asarray(q) + lo, 'P'); pal = like.getpalette(); k = [v & 248 for v in q.getpalette()[:n * 3]]; pal[lo * 3:lo * 3 + len(k)] = k; p.putpalette(pal); p.save(BG / 'nereth_trench.png')
