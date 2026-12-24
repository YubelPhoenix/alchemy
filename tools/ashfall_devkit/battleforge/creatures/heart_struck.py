#!/usr/bin/env python3
"""Heart when she is struck (monster/purple_beast.png, frames 8 and 9). The first pose threw her forward, towards whoever hit her; the originals are
knocked back. This is that same drawing turned about, so that she falls away with a foot off the ground and her hair whipping past her, with the head
of her sixth frame, crying out, so that she still faces the party and her horn stays on its own side. Tipping her standing frame back was tried and
refused (the author, 24 December): it only looked like standing, tilted. `heart_struck.py OUT.png` to look, `--write` to put it in."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[4]; P = R/'games/tbs/src/graphics/monster/purple_beast.png'; FIRST = R/'assets/heart/battle_first_struck.png'
def build():
    im = Image.open(FIRST); a = np.asarray(im).reshape(-1, 64, 64).copy(); rgb = np.array(im.getpalette()).reshape(-1, 3).astype(int); Y, X = np.mgrid[:64, :64]
    b = a[8][:, ::-1].copy(); c = rgb[b]; pink = (c[..., 0] > c[..., 1]+40) & (c[..., 2] > c[..., 1]+30)
    b[(Y <= 22) & (X <= 21)] = 0; b[pink & (X <= 15) & (Y <= 27)] = 0
    s = a[6]; head = (s > 0) & (Y >= 8) & (Y <= 19) & (X >= 29) & (X <= 40) & ~((X > 38) & (Y > 18))
    for y, x in np.argwhere(head): b[y+4, x-16] = s[y, x]
    a[8] = a[9] = b; return a, im.getpalette()
if __name__ == '__main__':
    a, pal = build(); o = Image.fromarray(a.reshape(-1, 64), 'P'); o.putpalette(pal); o.save(P if sys.argv[1] == '--write' else sys.argv[1])
