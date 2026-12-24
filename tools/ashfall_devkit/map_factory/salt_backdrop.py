#!/usr/bin/env python3
"""The battle picture for the Salt-Vein Catacombs: the Lost Age's cave with a pool, its fires out, its rock turned to salt and its water to brine."""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
im = Image.open(ROOT / 'games/tla/src/graphics/backdrop/fire_cave_pool.png').convert('RGB')
def turn(c):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .42 < h < .72 and s > .12: return colorsys.hls_to_rgb(.72, l * .62, .34)                       # water
    if s > .75 and l > .45: l = .34 + l * .5                                                          # the fires' light, put out
    l = min(.95, l * 1.12 + .04); return colorsys.hls_to_rgb(.70 if l < .34 else .93, l, .24 * (1 - l) + .07)
pal = im.quantize(64, Image.Quantize.MEDIANCUT, dither=0); c = np.array(pal.getpalette()[:192]).reshape(-1, 3)
src = np.asarray(im); out = np.array([[int(v * 255) & 248 for v in turn(k)] for k in np.unique(src.reshape(-1, 3), axis=0)]); u, i = np.unique(src.reshape(-1, 3), axis=0, return_inverse=True)
o = Image.fromarray(out[i.ravel()].reshape(src.shape).astype(np.uint8)); like = Image.open(ROOT / 'games/tbs/src/graphics/battle_bg/nereth_sea_cave.png'); print(like.mode, like.size, len(set(like.getdata())), min(like.getdata()), max(like.getdata()), im.size)
if __name__ == '__main__':
    n = len(set(like.getdata())); lo = min(like.getdata()); q = o.quantize(n, Image.Quantize.MEDIANCUT, dither=0); p = Image.fromarray(np.asarray(q) + lo, 'P'); pal_ = like.getpalette(); k = [v & 248 for v in q.getpalette()[:n * 3]]; pal_[lo * 3:lo * 3 + len(k)] = k; p.putpalette(pal_)
    p.save(ROOT / 'games/tbs/src/graphics/battle_bg/nereth_salt.png')
