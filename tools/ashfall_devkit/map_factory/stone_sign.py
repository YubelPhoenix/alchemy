#!/usr/bin/env python3
"""Jenna's stones (sprite 643): one boulder of Suhalla Gate's own map (0x9d), at the size a hand can carry, in the actors' colours."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; S = ROOT/'games/tbs/src/graphics/sprite'; sys.path.insert(0, str(ROOT/'tools/qa'))
from test_pass358_mournhollow import viewer
if __name__ == '__main__':
    a = np.asarray(viewer.Project(ROOT).render(0x9d)[0].convert('RGB').crop((48, 288, 64, 304))).astype(float)
    yy, xx = np.mgrid[:16, :16]; keep = ((xx-7.4)/6.8)**2+((yy-7.6)/7.2)**2 < 1
    small = np.zeros((10, 10, 3)); on = np.zeros((10, 10), bool)
    for y in range(10):
        for x in range(10):
            v, u = min(15, int(y*1.5+.7)), min(15, int(x*1.5+.4)); on[y, x] = keep[v, u]; small[y, x] = a[v, u]
    pal = Image.open(S/'spr_293.png').getpalette(); C = np.array(pal[:672]).reshape(-1, 3)[1:224]; q = np.zeros((16, 16), 'uint8')
    for y, x in np.argwhere(on): q[y+5, x+3] = (((small[y, x]-C)**2).sum(-1)+3*((small[y, x, 0]-small[y, x, 1])-(C[:, 0]-C[:, 1]))**2).argmin()+1
    im = Image.fromarray(q, 'P'); im.putpalette(pal); im.save(S/'spr_643.png'); (S/'spr_643.tsv').write_text('anim\tframe 0 6, hold\n'*4)
