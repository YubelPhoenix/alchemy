"""Portraits for the people of Nereth, 32x32 with fifteen colours of their own, as every portrait in Golden Sun and The Lost Age has.
Built from those portraits: a face from one, hair from another, new eyes, crown, collar and colours, so that nobody is anybody else's double and all are drawn by the same hand.
`nereth_portraits.py --png OUT` shows them large beside three originals; `--write` saves the icons."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT/'games/tbs/src/graphics/ui/icons'
Y, X = np.mgrid[:32, :32]

def icon(k):
    g = {'b': 'tbs', 'l': 'tla'}[k[0]]
    return np.asarray(Image.open(ROOT/f'games/{g}/src/graphics/ui/icons/icon_{k[1:]}.png').convert('RGB')).astype(float)
lum = lambda a: a @ np.array([.3, .59, .11])
def spans(rows):
    """{row: (first, last)} to a mask, rows between given ones interpolated"""
    m = np.zeros((32, 32), bool); ks = sorted(rows)
    for z in range(ks[0], ks[-1]+1):
        a, b = (np.interp(z, ks, [rows[k][i] for k in ks]) for i in (0, 1)); m[z, max(0, int(round(a))):int(round(b))+1] = True
    return m
def shift(a, dx, dy):
    o = np.zeros_like(a)
    h = lambda n, d: (slice(max(0, d), 32+min(0, d)), slice(max(0, -d), 32+min(0, -d)))
    (ty, sy), (tx, sx) = h(32, dy), h(32, dx); o[ty, tx] = a[sy, sx]; return o
class Portrait:
    def __init__(s, bg): s.px = np.zeros((32, 32, 3)); s.px[:] = bg; s.fixed = [bg]
    def lay(s, donor, mask, ramp, lo=None, hi=None, dx=0, dy=0):
        """the donor's own shading under the mask, in this ramp: darkest to lightest, by where each pixel stood in the donor's range"""
        l = lum(shift(donor, dx, dy)); m = shift(mask, dx, dy) if (dx or dy) else mask
        if not m.any(): return
        v = l[m]; lo = v.min() if lo is None else lo; hi = v.max() if hi is None else hi
        i = np.clip(np.round((l-lo)/(hi-lo)*(len(ramp)-1)), 0, len(ramp)-1).astype(int)
        s.px[m] = np.array(ramp, float)[i][m]; s.fixed += [c for c in ramp]
    def art(s, x, y, rows, key):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c != ' ' and 0 <= x+i < 32 and 0 <= y+j < 32: s.px[y+j, x+i] = key[c]
        s.fixed += list(key.values())
    def done(s):
        col = sorted({tuple(int(v) & 248 for v in c) for c in s.fixed}); used = {tuple(int(v) & 248 for v in p) for p in s.px.reshape(-1, 3)}; col = [c for c in col if c in used]
        while len(col) > 15:                                                   # the two nearest become one
            P = np.array(col, float); D = ((P[:, None]-P[None])**2 @ np.array([.3, .59, .11])); n = np.array([(np.abs((s.px.astype(int) & 248)-np.array(c)).sum(-1) == 0).sum()+1 for c in col], float)
            D = D*np.minimum(n[:, None], n[None]); np.fill_diagonal(D, 1e18); i, j = np.unravel_index(D.argmin(), D.shape); drop, keep = (i, j) if n[i] < n[j] else (j, i)
            m = np.abs((s.px.astype(int) & 248)-np.array(col[drop])).sum(-1) == 0; s.px[m] = col[keep]; col.pop(drop)
        P = np.array(col, float); q = ((s.px[:, :, None].astype(int) & 248)-P[None, None])**2 @ np.array([.3, .59, .11])
        im = Image.fromarray((q.argmin(-1)+1).astype('uint8'), 'P'); im.putpalette([0, 0, 0]+[int(v) for c in col for v in c]+[0]*(3*(15-len(col)))); return im

SKIN = [(80, 48, 24), (144, 88, 56), (200, 136, 104), (232, 184, 136), (248, 224, 176)]
FAIR = [(88, 56, 48), (152, 96, 88), (208, 152, 128), (240, 200, 168), (248, 232, 208)]

L86 = spans({3: (13, 16), 4: (12, 17), 6: (10, 19), 8: (8, 21), 10: (7, 22), 12: (7, 24), 18: (6, 24), 20: (7, 23), 22: (7, 22), 24: (10, 21), 26: (12, 19), 27: (13, 18), 28: (13, 25), 31: (13, 23)})
L59 = spans({4: (7, 17), 6: (7, 19), 10: (6, 20), 13: (6, 23), 18: (6, 21), 22: (8, 20), 24: (10, 18), 26: (12, 16), 31: (10, 20)})
B24 = spans({5: (9, 19), 8: (7, 20), 12: (6, 23), 16: (6, 25), 22: (6, 23), 24: (8, 23), 27: (11, 22), 28: (12, 24), 31: (12, 25)})
L63 = spans({8: (7, 22), 11: (6, 23), 20: (7, 23), 23: (9, 22), 26: (12, 20), 27: (13, 18), 28: (10, 21), 31: (10, 21)})
B36 = spans({6: (10, 19), 8: (7, 22), 12: (6, 23), 18: (6, 23), 22: (7, 22), 24: (10, 21), 26: (12, 19), 27: (13, 18), 28: (13, 23), 31: (13, 22)})
L84 = spans({6: (9, 20), 9: (7, 22), 12: (7, 23), 18: (7, 23), 20: (8, 22), 22: (10, 20), 24: (13, 22), 28: (16, 23), 31: (17, 19)})

INK, WHITE = (40, 24, 32), (248, 248, 248)
# Eyes, pixel for pixel in the originals' own ways: a brown lid, never black; the pupil under it; the colour round the pupil, brightest at the bottom; one point of light.
OPEN = (['LKKl ', 'IIKWs', 'JIKJs', ' JJs '], ['lLKKKl ', 'LKIKKLs', 'wIIKWIs', 'sJIKJs ', ' sJJs  '])      # wide: Sheba, Feizhi
CALM = (['LLKl', 'IKWl', 'JJs '], [' lLKKL', 'wIKWKl', 'sJJJs '])                                                 # grown: Jenna, Karst
HARD = (['KKKL', 'dIKw', ' dd '], ['LKKKKL', 'dwIKId', ' ddds '])                                                 # men with a brow: McCoy, Saturos
def eyes(p, left, right, dark, bright, kind=CALM, skin=SKIN):
    k = dict(K=INK, L=skin[0], l=skin[1], d=skin[1], s=skin[2], w=skin[4], W=WHITE, I=dark, J=bright)
    p.art(*left, kind[0], k); p.art(*right, kind[1], k)

def maud():
    """Bleakwatch's mother: brown hair gone dull and tied back loosely, a shawl. Tired, not unkind."""
    HAIR = [(40, 24, 24), (88, 56, 48), (128, 88, 72), (176, 136, 112)]; CLOTH = [(72, 40, 48), (136, 72, 64), (184, 120, 96)]; p = Portrait((56, 72, 104))
    hair, face = icon('l59'), icon('l86'); bg = (hair[..., 2] > hair[..., 0]+20); gold = (hair[..., 0] > 220) & (hair[..., 2] < 60)
    p.lay(hair, ~bg, HAIR, 20, 190); p.lay(face, L86, SKIN, 40, 225)
    p.lay(hair, ~bg & ~gold & ~L59 & ~L86, HAIR, 20, 190); p.lay(hair, gold, HAIR[:2], 100, 250)
    p.lay(hair, ~bg & (X < 9) & (Y > 8) & (Y < 24) & ~L86, HAIR, 20, 190)
    eyes(p, (8, 12), (17, 11), (96, 56, 32), (168, 112, 56)); p.art(7, 10, ['ddd '], {'d': SKIN[1]}); p.art(19, 9, [' dddd'], {'d': SKIN[1]})
    p.art(23, 12, ['ab', 'ab', 'b '], {'a': SKIN[2], 'b': HAIR[1]}); p.art(8, 15, ['aa'], {'a': SKIN[3]}); p.art(19, 14, ['aaa'], {'a': SKIN[3]}); p.art(13, 21, ['ddddd'], {'d': SKIN[2]}); p.art(12, 22, ['d'], {'d': SKIN[2]})
    p.art(5, 28, ['    ab          ab     ', '  abbcb        abcbb   ', ' abbcccb      abcccbba ', 'abbcccccb    abccccbbba'], dict(zip('abc', CLOTH)))
    return p
def wen():
    """ten, dark blue hair in two bunches (her head on the map), a plain collar"""
    HAIR = [(16, 16, 40), (32, 40, 88), (56, 88, 152), (128, 168, 216)]; p = Portrait((192, 128, 80))
    face, hair, fringe = icon('b24'), icon('l86'), icon('l84'); top = ~L86 & ~((hair[..., 1] > 90) & (hair[..., 0] < 40)) & (Y < 9)
    p.art(0, 5, ['  oab  ', ' oabbo ', 'oabcbo ', 'oabbbo ', 'oabcbo ', 'oabcbo ', 'oabbo  ', ' oabo  ', ' oabo  ', '  oao  ', '   o   '], dict(o=HAIR[0], a=HAIR[1], b=HAIR[2], c=HAIR[3]))
    p.art(26, 3, [' oao  ', 'oabbo ', 'oabcbo', 'oabcbo', 'oabbbo', ' oabbo', ' oabbo', ' oabo ', '  oao ', '  oao ', '   o  '], dict(o=HAIR[0], a=HAIR[1], b=HAIR[2], c=HAIR[3]))
    p.lay(face, B24, FAIR, 40, 225); p.lay(hair, top, HAIR, 15, 170)
    p.lay(fringe, (fringe[..., 2] > 20) & ~L84 & (Y < 9) & (X > 3) & (X < 25) & (np.abs(fringe[..., 0]-fringe[..., 2]) < 40), HAIR, 15, 200, dy=1)
    p.lay(hair, ~L86 & (X > 22) & (X < 28) & (Y > 6) & (Y < 15), HAIR, 15, 170); p.lay(hair, ~L86 & (X > 3) & (X < 8) & (Y > 6) & (Y < 15), HAIR, 15, 170)
    eyes(p, (8, 13), (16, 12), (32, 56, 136), (96, 160, 232), OPEN, FAIR); p.art(7, 11, [' ddd'], {'d': HAIR[1]}); p.art(17, 11, ['dddd'], {'d': HAIR[1]})
    p.art(5, 5, [' t', 'tt', 'tr', 'r '], {'t': (216, 88, 72), 'r': (144, 40, 48)}); p.art(26, 4, ['t ', 'tt', 'rt', ' r'], {'t': (216, 88, 72), 'r': (144, 40, 48)})
    p.art(6, 28, ['      a         a     ', '    abba       abb    ', '  abbccba     abccbba ', ' abcccccba   abcccccba'], {'a': (88, 88, 112), 'b': (152, 152, 176), 'c': (208, 208, 224)})
    return p
def corvus():
    """long white hair and beard, a hard brow, a straight look: he has done the sum and is sure of it"""
    HAIR = [(64, 64, 88), (128, 128, 152), (192, 192, 216), (248, 248, 248)]; ROBE = {'a': (24, 32, 72), 'b': (48, 64, 128)}; p = Portrait((88, 56, 40))
    old, brow, beard = icon('l66'), icon('b41'), icon('b46'); green = (old[..., 1] > old[..., 0]+30) | (old[..., 0] < 20); orange = (old[..., 0] > 170) & (old[..., 2] < 60) & (X > 25)
    top = icon('b44'); red = (top[..., 0] > 100) & (top[..., 1] < 20)
    p.lay(old, ~green & (Y > 6), HAIR, 60, 245); p.lay(old, orange | (X > 27) & (Y > 7) & ~green, HAIR[:2], 40, 250)
    p.lay(top, ~red & (Y < 13), HAIR, 50, 190)
    face = spans({4: (12, 18), 5: (10, 20), 7: (8, 22), 9: (7, 23), 16: (7, 23), 19: (7, 22), 20: (8, 21)}); p.lay(brow, face, SKIN, 50, 222)
    p.art(7, 9, ['bcc  ', 'abbcb'], {'a': HAIR[0], 'b': HAIR[2], 'c': HAIR[3]}); p.art(16, 8, ['   cccb', 'ccccbba', 'abb    '], {'a': HAIR[0], 'b': HAIR[2], 'c': HAIR[3]})
    grey = np.abs(beard[..., 0]-beard[..., 2]) < 12; p.lay(beard, grey & (Y > 19) & (lum(beard) > 60), HAIR, 70, 245, dx=2)
    p.lay(old, ~green & ~orange & (Y > 18) & ((X < 6) | (X > 22)), HAIR, 60, 245)
    eyes(p, (8, 12), (16, 12), (40, 80, 160), (96, 152, 216), HARD)
    p.art(12, 14, ['  s', '  s', '  s', ' ds', ' dd'], {'s': SKIN[2], 'd': SKIN[1]})
    p.art(1, 29, [' aa', 'abba', 'abbbb'], ROBE); p.art(26, 29, [' aa ', 'abba', 'bbbbba'], ROBE)
    return p
LONG64 = spans({11: (12, 16), 12: (11, 16), 14: (9, 18), 16: (8, 20), 20: (8, 21), 23: (10, 20), 25: (13, 18), 26: (14, 20), 31: (14, 22)})
def maelis():
    """Varethia's steward: silver hair cut straight, wine and navy, a face that gives nothing away"""
    HAIR = [(48, 40, 72), (112, 104, 152), (168, 160, 208), (232, 232, 248)]; p = Portrait((24, 40, 72))
    face, hair = icon('l63'), icon('l64'); bg = hair[..., 1] > hair[..., 0]+40
    p.lay(face, L63, FAIR, 40, 225); p.lay(hair, ~bg & ~LONG64 & ((Y < 11) | ~L63), HAIR, 20, 170)
    eyes(p, (8, 13), (18, 13), (96, 40, 144), (184, 120, 224), CALM, FAIR); p.art(8, 11, ['dddd'], {'d': HAIR[0]}); p.art(19, 11, ['dddd'], {'d': HAIR[0]})
    p.art(12, 23, [' mmmmm', '  sss'], {'m': (168, 64, 80), 's': FAIR[3]})
    p.art(4, 28, ['    a              a    ', '  aabb           bbaa  ', ' aabbbc         cbbbaa ', 'aabbbcccc     ccccbbbaa'], {'a': (64, 16, 40), 'b': (120, 24, 56), 'c': (184, 56, 80)})
    return p
def veyra():
    """sworn to a dead king: gold hair she has stopped combing, black to the chin, eyes that measure"""
    HAIR = [(88, 48, 24), (176, 112, 32), (232, 184, 64), (248, 240, 168)]; p = Portrait((64, 88, 120))
    face, hair = icon('l59'), icon('b04'); bg = (hair[..., 2] > 180) & (hair[..., 0] < 80); green = (hair[..., 1] > hair[..., 0]+10)
    clear = spans({9: (12, 19), 11: (9, 21), 14: (7, 22), 20: (7, 22), 27: (9, 21)}); locks = ~bg & ~green & (Y < 28)
    p.lay(hair, locks, HAIR, 20, 165); p.lay(face, L59, FAIR, 40, 225, dy=2)
    p.lay(hair, locks & ~clear, HAIR, 20, 165)
    p.art(10, 7, ['     o', '   oa ', '  oab o', ' oabc ab', 'oabc  oab', 'abb    oa', 'ab      o'], dict(o=HAIR[0], a=HAIR[1], b=HAIR[2], c=HAIR[3]))
    eyes(p, (8, 15), (16, 14), (72, 48, 136), (152, 120, 208), CALM, FAIR); p.art(8, 13, ['ddd ', '   d'], {'d': HAIR[0]}); p.art(17, 13, ['  ddd', 'dd   '], {'d': HAIR[0]})
    p.art(12, 23, [' mmmm', '  s '], {'m': (176, 96, 88), 's': FAIR[2]})
    p.art(4, 25, ['            a    aaa', '          aabaaaabba', '       aabbcbbbbbbbbaa', '     aabbbbccbbbbbbbbba', '   aabbbbbbccbbbbbbbbbbaa', '  abbbbbbbbbccbbbbbbbbbbba', ' abbbbbbbbbbbccbbbbbbbbbbbb'], {'a': (16, 16, 24), 'b': (48, 48, 64), 'c': (112, 112, 136)})
    return p
def vaelen():
    """the Archon: gold hair parted under a crown of rays, white and gold, and a kind face that has already decided"""
    HAIR = [(120, 64, 24), (200, 128, 40), (240, 192, 88), (248, 240, 184)]; p = Portrait((40, 48, 104))
    face, hair, part = icon('b36'), icon('l64'), icon('b44'); bg = hair[..., 1] > hair[..., 0]+40; red = (part[..., 0] > 100) & (part[..., 1] < 20); D = 5
    p.lay(hair, ~bg & (Y > 9), HAIR, 20, 170); p.lay(part, ~red & (Y < 25), HAIR, 40, 190, dy=D); p.lay(face, B36 & (Y < 27), FAIR, 40, 225, dy=D)
    p.lay(part, ~red & (Y < 22) & ((X < 7) | (X > 22)), HAIR, 40, 190, dy=D); p.lay(part, (Y < 6) & ~red, HAIR, 40, 190, dy=D)
    eyes(p, (8, 14+D-1), (16, 14+D-2), (24, 80, 184), (104, 184, 248), OPEN, FAIR); p.art(7, 12+D-1, ['dddd'], {'d': HAIR[1]}); p.art(18, 12+D-1, ['dddd'], {'d': HAIR[1]})
    p.art(13, 22+D-1, ['m  m', ' mm '], {'m': (200, 104, 104)})
    g = {'o': HAIR[0], 'a': (208, 136, 32), 'b': (248, 208, 72), 'w': WHITE, 'j': (104, 176, 248)}
    p.art(4, 0, ['            w            ', '            b            ', '      w    bwb    w      ', '  w   b    bwb    b   w  ', '  b  bwb   bwb   bwb  b  ', ' bwb bwb  bbwbb  bwb bwb ', ' bbbbbbbbbbbjbbbbbbbbbbb ', ' oaaaaaaaaaajaaaaaaaaaao ', '  oooooooooooooooooooooo '], g)
    p.art(3, 29, ['   aaw             waa   ', '  awwwb           bwwwa  ', ' awwwwwbb       bbwwwwwa '], {'a': (152, 144, 176), 'w': WHITE, 'b': (248, 208, 72)})
    return p
WHO = dict(maud=maud, wen=wen, corvus=corvus, maelis=maelis, veyra=veyra, vaelen=vaelen)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    if a.png:
        o = Image.new('RGB', (3*330, 2*330), (20, 20, 30))
        for i, f in enumerate(WHO.values()): o.paste(f().done().convert('RGB').resize((320, 320), 0), (i % 3*330+5, i//3*330+5))
        o.save(a.png)
