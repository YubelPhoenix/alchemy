"""Lethe on the floor of the cathedral, made from the way she stands (spr_668): the same girl, sat down where she fell, her boots out in front of her."""
from pathlib import Path
import numpy as np; from PIL import Image
S = Path(__file__).resolve().parents[4] / 'games/tbs/src/graphics/sprite'
if __name__ == '__main__':
    im = Image.open(S / 'spr_668.png'); a = np.array(im)[:32]; ys = np.nonzero((a > 0).any(1))[0]; foot = ys.max(); knee = foot - 5; boot = a[knee + 1:foot + 1].copy(); xs = np.nonzero((boot > 0).any(0))[0]; mid = (xs.min() + xs.max() + 1) // 2
    o = np.zeros_like(a); o[5:knee + 6] = a[:knee + 1]; left, right = boot[:, xs.min():mid], boot[:, mid:xs.max() + 1]
    for part, x in ((left, xs.min() - 4), (right, mid + 4)): q = o[foot + 1 - part.shape[0]:foot + 1, x:x + part.shape[1]]; q[part > 0] = part[part > 0]
    r = Image.fromarray(o, 'P'); r.putpalette(im.getpalette()); r.save(S / 'spr_737.png', transparency=0); (S / 'spr_737.tsv').write_text((S / 'spr_731.tsv').read_text())
