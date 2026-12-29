"""The sick of the Sealed Infirmary: heads of Golden Sun's own townsfolk on the pillows, in the frame where they blink. One still picture each (sprites 684 to 688).
    infirmary_people.py [--png F] [--write]"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
S = Path(__file__).resolve().parents[3]/'games/tbs/src/graphics/sprite'
#        number, whose head, how many rows of it before the shoulders
WHO = {'OLD_WOMAN': (684, 541, 13), 'OLD_MAN': (685, 117, 13), 'WOMAN': (686, 115, 12), 'MAN': (687, 124, 11), 'CHILD': (688, 107, 11)}
def head(n, rows):
    """The author, 29 December 2026: "Their heads in the bed are too big". Two thirds of the size: rows and columns of hair and cheek are left out, the eyes are not."""
    im = Image.open(S/f'spr_{n:03d}.png'); a = np.asarray(im)[96:128].copy(); t = np.nonzero((a > 0).any(1))[0][0]; h = a[t:t+rows]
    c = np.nonzero((h > 0).any(0))[0]; h = h[:, c[0]:c[-1]+1]; w = h.shape[1]
    y = [r for r in range(rows) if r not in (1, 3, 5, rows-1)]; mid = w//2
    x = [k for k in range(w) if k not in (0, w-1, 2, w-3, mid)][:]
    h = h[np.ix_(y, x)].copy(); H, W = h.shape
    h[0, :2] = h[0, W-2:] = 0; h[1, 0] = h[1, W-1] = 0; h[H-1, 0] = h[H-1, W-1] = 0
    out = np.zeros((32, 32), np.uint8); out[19-H:19, 16-W//2:16-W//2+W] = h
    return out, im.getpalette()
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); o = Image.new('RGB', (5*260, 256), (168, 150, 130))
    for i, (k, (n, src, rows)) in enumerate(WHO.items()):
        q, pal = head(src, rows); im = Image.fromarray(q, 'P'); im.putpalette(pal); P = np.array((pal+[0]*768)[:768]).reshape(-1, 3).astype('uint8')
        o.paste(Image.fromarray(P[q]).resize((256, 256), 0), (i*260, 0), Image.fromarray(((q > 0)*255).astype('uint8')).resize((256, 256), 0))
        if a.write: im.save(S/f'spr_{n:03d}.png', transparency=0); (S/f'spr_{n:03d}.tsv').write_bytes((S/'spr_683.tsv').read_bytes())
    if a.png: o.save(a.png)
