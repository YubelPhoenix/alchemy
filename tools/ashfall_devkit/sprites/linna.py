"""Linna, the young guard at the Undertow's door: the guard's uniform as Lethe's map sheet has it (spr_668), her hair chestnut and what was gold on it plain grey (690);
and Linna on the ground (691), from the same sheet, at the size she stands (scale 0x100 in sprites.tsv). linna.py [--png F] [--write]"""
import argparse, colorsys, shutil
from pathlib import Path
import numpy as np
from PIL import Image
S = Path(__file__).resolve().parents[3]/'games/tbs/src/graphics/sprite'
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    im = Image.open(S/'spr_668.png'); A = np.asarray(im).copy(); pal = (im.getpalette()+[0]*768)[:768]; P = np.array(pal).reshape(-1, 3).astype(float)
    near = lambda c: 1+int(((P[1:224]-np.array(c))**2@np.array((.3, .59, .11))).argmin()); B = A.copy(); n = A.shape[0]//32
    for k in range(n):
        F = A[k*32:k*32+32]; rows = np.nonzero((F > 0).any(1))[0]
        if not len(rows): continue
        for y, x in zip(*np.nonzero(F)):
            c = P[F[y, x]]; h, l, s = colorsys.rgb_to_hls(*(c/255)); g = c@np.array((.3, .59, .11))
            if .04 < h < .2 and s > .3 and l < .93:
                skin = c[2] > 120 and h < .115 or l > .88
                if skin: continue
                B[k*32+y, x] = near(np.array((150, 92, 56))*(g/150)) if y < rows[0]+16 else near((g*.8, g*.8, g*.86))
    side = B[96:128]; fallen = np.zeros((32, 32), np.uint8); r = np.rot90(side, 1); q = np.nonzero((r > 0).any(1))[0]; fallen[24-(q[-1]-q[0]+1)+2:26] = r[q[0]:q[-1]+1]
    fallen[[15, 16, 19, 20], 13] = near((176, 112, 112))  # her eyes are closed
    for q, f in ((B, 690), (fallen, 691)):
        o = Image.fromarray(q, 'P'); o.putpalette(im.getpalette())
        if a.write: o.save(S/f'spr_{f}.png', transparency=0)
    if a.write: shutil.copy(S/'spr_668.tsv', S/'spr_690.tsv'); shutil.copy(S/'spr_683.tsv', S/'spr_691.tsv')
    if a.png:
        Q = [A[:32], B[:32], B[32:64], B[64:96], B[4*32:5*32], fallen]; o = Image.new('RGB', (len(Q)*200, 192), (150, 160, 160))
        for i, q in enumerate(Q): o.paste(Image.fromarray(P[q].astype('uint8')).resize((192, 192), 0), (i*200, 0), Image.fromarray(((q > 0)*255).astype('uint8')).resize((192, 192), 0))
        o.save(a.png)
