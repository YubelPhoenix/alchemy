"""Re-seat Jezera's horns and far wing on the three leaning rear poses (11, 13, 15).
The approved R594 study moved her head but left both horns and the wing behind.
Usage: seat_jezera_rear.py battle-study.png jezera.png"""
import sys
import numpy as np
from PIL import Image
im = Image.open(sys.argv[1]); a = np.array(im); pal = np.array(im.getpalette() + [0] * 768)[:768].reshape(-1, 3)
for c in (11, 13, 15):
    o = a[c * 64:c * 64 + 64].copy(); rgb = pal[o].astype(int)
    lum = rgb.max(2); spread = lum - rgb.min(2); solid = o != 0
    yy, xx = np.mgrid[:64, :64]
    dark = solid & (lum < 50) & (spread < 12)
    hair = solid & (spread < 12) & (lum >= 50)
    edge = np.array([max([x for x in range(44) if hair[y, x]], default=0) for y in range(64)])[:, None]
    # horns: dark pixels above the crown, grown from the tips
    def grow(seed, allow):
        m = seed & allow
        while True:
            n = m.copy()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1): n |= np.roll(np.roll(m, dy, 0), dx, 1)
            n &= allow
            if (n == m).all(): return m
            m = n
    top = yy < 17
    rhorn = grow(top & (xx > 41) & (yy < 12), dark & top & (xx > 36))
    lhorn = grow(top & (xx < 27) & (yy < 9), dark & top & (xx > 21) & (xx < 35))
    crimson = (rgb[..., 0] > 80) & (rgb[..., 1] < 20)
    tail = (yy >= 40) & (xx >= 42) & (xx <= 52) & ~crimson
    wing = solid & ~hair & (xx > edge + 1) & (xx > 36) & (yy >= 12) & (yy < 46) & ~rhorn & ~tail
    n = o.copy(); n[wing | rhorn] = 0
    for y, x in zip(*np.where(lhorn)):          # hair closes where the near horn stood
        l = [k for k in range(x - 1, 20, -1) if hair[y, k]]; r = [k for k in range(x + 1, 40) if hair[y, k]]
        n[y, x] = o[y, l[0]] if l and r else 0
    for y, x in zip(*np.where(wing)):
        if n[y, x - 3] == 0: n[y, x - 3] = o[y, x]
    for y, x in zip(*np.where(lhorn)): n[y, x - 4] = o[y, x]
    for y, x in zip(*np.where(rhorn)): n[y, x - 6] = o[y, x]
    a[c * 64:c * 64 + 64] = n
out = Image.fromarray(a); out.putpalette(im.getpalette()); out.save(sys.argv[2])
