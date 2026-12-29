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
    im = Image.open(S/f'spr_{n:03d}.png'); a = np.asarray(im)[96:128].copy(); t = np.nonzero((a > 0).any(1))[0][0]; a[t+rows:] = 0
    for y in range(t+rows-3, t+rows):                                   # no hair or collar wider than the face at the chin
        a[y, :9] = a[y, 23:] = 0
    return np.roll(a, 19-(t+rows), 0), im.getpalette()
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); o = Image.new('RGB', (5*260, 256), (168, 150, 130))
    for i, (k, (n, src, rows)) in enumerate(WHO.items()):
        q, pal = head(src, rows); im = Image.fromarray(q, 'P'); im.putpalette(pal); P = np.array((pal+[0]*768)[:768]).reshape(-1, 3).astype('uint8')
        o.paste(Image.fromarray(P[q]).resize((256, 256), 0), (i*260, 0), Image.fromarray(((q > 0)*255).astype('uint8')).resize((256, 256), 0))
        if a.write: im.save(S/f'spr_{n:03d}.png', transparency=0); (S/f'spr_{n:03d}.tsv').write_bytes((S/'spr_683.tsv').read_bytes())
    if a.png: o.save(a.png)
