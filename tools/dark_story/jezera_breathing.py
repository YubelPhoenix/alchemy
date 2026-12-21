"""Jezera idle: one body (no sideways drift), symmetrical wings that rise with each breath.
Usage: jezera_breathing.py SRC.png OUT.png   Front idle 0/2/4, rear idle 1/3/5. Preview tool; output is not installed by itself."""
import sys
import numpy as np
from PIL import Image
WING = {217, 218, 38, 45, 39, 222}
def split(f, cx, top=9, bottom=47):
    yy, xx = np.mgrid[:64, :64]
    m = np.isin(f, list(WING)) & (yy >= top) & (yy < bottom) & ((xx < cx - 12) | (xx > cx + 12))
    return m
PAL = None
def rear_split(f, cx):
    # from behind: every non-hair pixel outside the hair band is wing (membrane and bones)
    yy, xx = np.mgrid[:64, :64]; light = PAL[f].max(2) > 150
    bone = np.isin(f, [38, 39, 45]) & (yy >= 9) & (yy < 40)   # black wing bones, also where they cross the hair
    return ((f != 0) & ~light & (yy >= 9) & (yy < 47) & ((xx <= cx - 7) | (xx >= cx + 7))) | bone
def frame(f, cx, rise, chest, mirror):
    m = rear_split(f, cx) if mirror == 'rear' else split(f, cx); wing = np.where(m, f, 0); body = np.where(m, 0, f)
    if mirror == 'rear':  # left wing mirrored about the centre of her hair, so the bones sit evenly
        left = wing.copy(); left[:, cx:] = 0; right = np.zeros_like(left)
        for x in range(cx): 
            if 0 <= 2 * cx - x < 64: right[:, 2 * cx - x] = left[:, x]
        wing = np.maximum(left, right)
    elif mirror:
        left = wing.copy(); left[:, cx:] = 0
        right = left[:, ::-1]; right = np.roll(right, 2 * cx - 63, axis=1); wing = np.maximum(left, right)
    if chest:  # everything above the knees rises; shins stretch one row; feet stay planted
        up = body.copy(); up[:52 - chest] = body[chest:52]
        # below the knees only the boots stay planted: hair ends and tail rise with the rest
        side = np.ones(64, bool); side[cx - 8:cx + 8] = False
        low = np.zeros_like(body); low[52 - chest:64 - chest] = body[52:64]
        up[52 - chest:, side] = 0; up[52 - chest:, side] = low[52 - chest:, side]
        keep = up[52 - chest:52, ~side]; up[52 - chest:52, ~side] = np.where(keep == 0, body[52 - chest:52, ~side], keep)
        body = up
    wing = np.roll(wing, -rise, axis=0)
    out = body.copy(); put = (wing != 0) & (out == 0)
    if mirror == 'rear': put |= np.isin(wing, [38, 39, 45])   # bones lie over the hair from behind
    out[put] = wing[put]
    return out
im = Image.open(sys.argv[1]); a = np.array(im); PAL = np.array(im.getpalette() + [0] * 768)[:768].reshape(-1, 3)
for base, cx, mirror in ((0, 32, True), (1, 34, 'rear')):
    f0 = a[base * 64:base * 64 + 64].copy()
    for k, (rise, chest) in enumerate(((0, 0), (2, 1), (3, 1))):
        n = base + 2 * k; a[n * 64:n * 64 + 64] = frame(f0, cx, rise, chest, mirror)
o = Image.fromarray(a, 'P'); o.putpalette(im.getpalette()); o.save(sys.argv[2])
