"""The story's own people on the map with all the shading the originals have (the author, 24 December: the first ones were flat, like another
game's). A vanilla frame holds forty to sixty colours; these were drawn with fifteen. So nothing is painted here: each is an original walking
figure, every pixel where it was, and only its colours moved, as the townspeople's cloth is dyed."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from hm import *
P = pal.astype(float); L = P @ [.35, .45, .2]
def index(c):
    """the nearest of the actor palette's colours, brightness first"""
    c = np.clip(c, 0, 255); return 1+int(((L[1:224]-c @ [.35, .45, .2])**2*1.6+(((P[1:224]-c)*[.8, 1, .75])**2).sum(1)).argmin())
def dye(px, m, stops, keep=.35, lift=1., among=None):
    """the pixels of m in another colour: dark stays dark and light stays light along `stops`, and each keeps some of what set it apart from its neighbours"""
    o = px.copy(); ids = [int(i) for i in np.unique(px[m]) if i]
    if not ids: return o
    ids = ids if among is None else among                                   # the same shades in every frame, or hair flickers as she walks
    lo, hi = L[ids].min(), L[ids].max(); at = np.linspace(0, 1, len(stops)); S = np.array(stops, float); new = {}
    want = lambda i: np.array([np.interp(min(1, (L[i]-lo)/max(1, hi-lo)*lift), at, S[:, k]) for k in range(3)])
    tint = lambda i: P[i]-L[i]; mean = np.mean([tint(i) for i in ids], 0)
    for i in ids: new[i] = index(want(i)+(tint(i)-mean)*keep)
    if stops is FAIR:                                                       # the game's own golds only: anything between them comes out red
        for i in ids: new[i] = STRAW[int(round(min(1, (L[i]-lo)/max(1, hi-lo)*lift)*(len(STRAW)-1)))]
    for y, x in np.argwhere(m & (px > 0)): o[y, x] = new[int(px[y, x])]
    return o
H, S_, V = (np.array([hsv(i)[k] for i in range(224)]) for k in range(3))
def hue(px, a_, b_, s=.25, v=0, vmax=1.01):
    """where a colour lies between two hues"""
    h, sa, va = H[px % 224], S_[px % 224], V[px % 224]; inside = (h >= a_) & (h <= b_) if a_ <= b_ else (h >= a_) | (h <= b_); return (px > 0) & inside & (sa >= s) & (va >= v) & (va < vmax)
rows = np.arange(32)[:, None]; cols = np.arange(32)[None]
GOLD = [(40, 24, 8), (112, 64, 16), (176, 112, 32), (232, 176, 56), (248, 224, 120), (255, 252, 216)]
WHITE = [(48, 48, 72), (112, 108, 144), (168, 164, 192), (216, 212, 232), (244, 242, 250), (255, 255, 255)]
SILVER = [(32, 32, 48), (80, 80, 112), (128, 128, 168), (176, 176, 208), (216, 216, 240), (252, 252, 255)]
NAVY = [(12, 12, 24), (24, 24, 56), (40, 40, 88), (64, 64, 128), (104, 104, 168)]
WINE = [(32, 0, 12), (80, 8, 28), (136, 24, 44), (184, 48, 60), (224, 112, 112)]
BLACK = [(8, 8, 14), (22, 22, 32), (44, 44, 58), (76, 76, 96), (128, 128, 152)]
RED = [(48, 0, 8), (112, 8, 24), (176, 16, 40), (232, 48, 64)]
PINK = [(72, 24, 64), (144, 56, 112), (208, 88, 152), (248, 128, 184), (255, 184, 220), (255, 232, 244)]
LILAC = [(40, 40, 80), (80, 80, 136), (128, 128, 192), (176, 176, 232), (224, 224, 255)]
SKIN = [(72, 40, 32), (144, 88, 64), (208, 144, 104), (240, 200, 152), (252, 232, 200), (255, 248, 232)]
def skull(head, body, nh, nb, long=0, hair=None):
    """one figure's head on another's shoulders, each in its own frame"""
    o = np.zeros_like(body)
    for f in range(FRAMES):
        drop = nb-top(body[0])+top(body[f]); t = top(head[f]); n = nh-top(head[0]); o[f, drop:] = body[f, drop:]
        for y in range(n+long):
            Y = drop-n+y
            if 0 <= Y < 32 and t+y < 32:
                r = head[f, t+y]; m = r > 0
                if y >= n: m &= hair[f, t+y]
                o[f, Y] = np.where(m, r, o[f, Y])
    return o
def each(px, *steps):
    out = px.copy()
    for f in range(FRAMES):
        o = px[f].copy()
        for mask, stops, *k in steps: o = dye(o, mask(px[f], f) & (px[f] > 0), stops, *k)
        out[f] = o
    return out
def under(p, f, y): return rows >= top(p)+y
RAYS = {0: ((11, 3), (13, 4), (15, 6), (18, 4), (20, 3)), 1: ((12, 3), (15, 4), (17, 6), (19, 4)), 2: ((11, 3), (13, 4), (16, 6), (18, 4), (20, 3))}
def crown(o, d):
    t = top(o); g = [index(np.array(c)) for c in GOLD]; xs = np.nonzero(o[t+3])[0]; l, r = xs[0], xs[-1]
    for x in range(l, r+1): o[t+3, x] = g[(3, 4, 2, 3, 5)[x % 5]] if l < x < r else g[1]; o[t+4, x] = g[(2, 1, 2, 3)[x % 4]] if o[t+4, x] and l < x < r else o[t+4, x]
    for x, h in RAYS[d]:
        if l <= x <= r:
            for k in range(h):
                y = t+2-k
                if y >= 0: o[y, x] = g[5 if k == h-1 else 4 if k > h-3 else 3]
                if y >= 0 and k < h-2 and o[y, x-1] == 0: o[y, x-1] = g[1]
    return o
FAIR = [(112, 56, 0), (184, 112, 56), (224, 176, 56), (248, 224, 112), (248, 248, 184)]
STRAW = [211, 211, 52, 11, 59, 59, 60, 66, 102, 102, 108, 144]
def split(q, f, parts):
    """masks one after another, each taking only what those before it left"""
    left = q > 0; out = []
    for m in parts: m = m & left; out.append(m); left = left & ~m
    return out
def painted(px, plan):
    """`plan(frame, f)` gives [(mask, stops, keep, lift)]; the first mask to claim a pixel has it"""
    out = px.copy(); plans = [plan(px[f], f) for f in range(FRAMES)]; masks = [split(px[f], f, [p[0] for p in plans[f]]) for f in range(FRAMES)]
    for d in range(3):
        for n in range(len(plans[d])):
            among = sorted({int(i) for f in range(d, FRAMES, 3) for i in np.unique(px[f][masks[f][n]]) if i})
            for f in range(d, FRAMES, 3):
                _, stops, *k = plans[f][n]; k = [*k, *(.35, 1.)[len(k):]]
                if stops is not None and among: out[f] = np.where(masks[f][n], dye(px[f], masks[f][n], stops, *k, among), out[f])
    return out
def of153(HAIR, COAT, BELT, CAPE, BOOT):
    """153's figure: long hair, a coat with a belt, a cape behind and boots"""
    def plan(q, f):
        d = f % 3; warm = hue(q, 330, 60, .22); y = lambda n: under(q, f, n); no = np.zeros((32, 32), bool)
        eye = (d == 0) & y(9) & ~y(11) & hue(q, 200, 280, .3, 0, .3)
        face = ~y(12) & y(5) & (cols > 11) & (cols < 20) & ~warm if d == 0 else ~y(12) & y(5) & (cols >= 20) if d == 1 else no
        hair = ~y(12) | warm & ~y(17) if d < 2 else ~y(13) | warm
        behind = (cols < 14) if d == 1 else (cols < 21) & y(16) if d == 2 else no
        return [(eye, None), (face, SKIN, .12, 1.08), (hair, HAIR, 0 if HAIR is FAIR else .06), (y(22) & hue(q, 200, 300, .3), BOOT, .2), (hue(q, 45, 70, .5) & ~behind, BELT, .3), (hue(q, 330, 45, .45), COAT, .35, 1.15),
                (y(13) & behind, CAPE, .15, .85 if CAPE is NAVY else .62), (y(12), COAT, .25, 1.1)]
    return plan
def looks(o, c):
    """the colour of her eyes, in the lower of their two dots, and the one dot of a side"""
    i = index(np.array(c, float)); dark = lambda v: v and L[v] < 62
    for f in range(FRAMES):
        t = top(o[f])
        if f % 3 == 0:
            for x in range(12, 20):
                if dark(o[f, t+9, x]) and dark(o[f, t+10, x]): o[f, t+10, x] = i
    return o
def maelis():
    """153, whole: his hair silver, his white cape dark blue, his coat wine with a gold clasp, and a living woman's skin"""
    return looks(painted(frames(a(153)), of153(SILVER, WINE, GOLD, NAVY, BLACK)), (112, 56, 200))
def cale():
    """160, whole: dark blue hair, a raker's rust shirt, and a face the sun has had"""
    INK = [(16, 16, 24), (32, 32, 56), (56, 56, 112), (80, 80, 144), (112, 112, 176)]; RUST = [(40, 16, 12), (104, 48, 32), (160, 80, 48), (208, 136, 88), (240, 200, 152)]
    def plan(q, f):
        y = lambda n: under(q, f, n); n = 13 if f % 3 == 0 else 14
        return [(~y(n) & hue(q, 61, 290, .18), INK, 0), (~y(n), None), (hue(q, 10, 45, .2, .55), None), (y(24), BLACK, .2), (hue(q, 200, 290, .4), BLACK, .25), (y(n), RUST, .2, .9)]
    return painted(frames(a(160)), plan)
from hw2 import HORN, stamp
from hw3 import CAP
def whole(o):
    """nothing loose: only the largest joined-up piece of each frame"""
    from scipy.ndimage import label
    for f in range(FRAMES):
        l, n = label(o[f] > 0, np.ones((3, 3)))
        if n > 1: o[f][l != 1+np.argmax(np.bincount(l.ravel())[1:])] = 0
    return o
def onto(head, body, nh, nb, fall):
    """the head and hair of one on another's body; `fall(f)` is what of the hair hangs lower than the neck"""
    o = np.zeros_like(body)
    for f in range(FRAMES):
        neck = nb-top(body[0])+top(body[f]); t = top(head[f]); n = nh-top(head[0]); o[f, neck:] = body[f, neck:]; m = fall(f)
        for y in range(t, 32):
            Y = y-t+neck-n
            if 0 <= Y < 32: w = (head[f, y] > 0) if y-t < n else m[y] & (head[f, y] > 0); o[f, Y] = np.where(w, head[f, y], o[f, Y])
    return o
def vaelen():
    """long fair hair, on the full robes of 202 in white with a collar of gold; her crown over it"""
    src = frames(a(153)); h = strands(looks(painted(src, of153(FAIR, WHITE, GOLD, FAIR, WHITE)), (56, 80, 232)), src, 20); b = frames(a(202))
    b = painted(b, lambda q, f: [(~under(q, f, 13), None), (hue(q, 160, 215, .35) & ~under(q, f, 19), GOLD, .2, 1.05), (hue(q, 330, 45, .3) & ~under(q, f, 18), GOLD, .1), (q > 0, WHITE, .1)])
    def fall(f):
        d = f % 3; q = src[f]; return (rows < top(q)+18) & ((cols < 12) | (cols > 19)) if d == 0 else (cols < 15) & (rows < top(q)+20) if d == 1 else (cols < 22) & (rows < top(q)+20)
    o = whole(onto(h, b, 17, 18, fall)); return np.stack([crown(o[f], f % 3) for f in range(FRAMES)])
def one_head(o, eye):
    """one head while she walks: the standing one, eyes and all, set on every step"""
    t = top(o[0]); e = np.argwhere(o[0] == index(np.array(eye, float))); chin = e[e[:, 0] > t+7][:, 0].min()+3      # below the badge of a cap
    for f in range(15, FRAMES, 3):
        d = top(o[f])-t; o[f, :chin+d] = 0; o[f, t+d:chin+d] = o[0][t:chin]
    return o
def still(o, eye):
    """while they stand only their eyes move: a blink on 3 and 6, and no turning of the head"""
    o = one_head(o, eye); s = o[0].copy()
    for y, x in np.argwhere(o[0] == index(np.array(eye, float))): s[y, x] = o[0][y-1, x]; s[y-2:y, x] = o[0][y-1, 16]
    o[3] = o[6] = s; o[9] = o[12] = o[0]
    return o
def cloaked(sheet):
    """her own figure as the author approved it, with 131's folds back in the cloak: only what was plain black or grey changes"""
    CLOTH = [(0, 0, 0), (24, 24, 24), (40, 40, 40), (72, 72, 72), (112, 112, 120)]; o = sheet.copy(); src = frames(a(131))
    for f in range(FRAMES):
        s_ = src[f]; plain = (o[f] > 0) & (S_[o[f] % 224] < .12) & (L[o[f] % 224] < 90); d = dye(s_, s_ > 0, CLOTH, 0, 1.); inside = (s_ > 0) & (L[s_ % 224] > 20)
        o[f] = np.where(plain & inside, d, o[f])
    return o
def strands(h, src, end):
    """her hair goes on down her back in the same strands, not as the flat cape 153 wore there"""
    for f in range(FRAMES):
        d = f % 3; t = top(src[f]); was = h[f].copy()
        if d == 0: continue
        for y in range(t+13, min(32, t+end)):
            k = (y-t-13) % 14; Y = t+12-(k if k < 7 else 13-k)
            for x in (range(9, 15) if d == 1 else range(10, 22)):
                e = 1 if y >= t+end-2 else 0
                if d == 1 and x-9 > 5-e or d == 2 and not 10+e <= x <= 21-e: continue
                if d == 2 and (y >= t+end-1) and x % 3 == 0: continue
                c = was[Y, x+(1 if d == 1 else 0)]
                if c: h[f, y, x] = c
    return h
ROSE = [(112, 40, 88), (184, 72, 128), (232, 112, 168), (248, 160, 208), (255, 208, 232)]
def heart_(horn=True):
    """153's long hair in pink, all the way down her back, on 198's figure: the blouse lilac, the skirt black. Her horn, and the lock over the left of her face"""
    src = frames(a(153)); h = strands(painted(src, of153(ROSE, LILAC, LILAC, ROSE, BLACK)), src, 23); b = frames(a(198))
    b = painted(b, lambda q, f: [(~under(q, f, 14), None), (hue(q, 140, 215, .3) & under(q, f, 14), LILAC, .15), (hue(q, 15, 45, .2, .85) & ~under(q, f, 24) & ((cols < 12) | (cols > 19) | (f % 3 == 1) & (cols > 18)), None), (under(q, f, 19), BLACK, .15, .9), (under(q, f, 14), LILAC, .15)])
    for f in range(FRAMES): b[f][:, :9] = 0                                        # the bundle 198 carries behind her
    def fall(f):
        d = f % 3; q = src[f]; return (rows < top(q)+18) & ((cols < 11) | (cols > 20)) if d == 0 else (cols < 15) & (rows < top(q)+23) if d == 1 else (cols < 22) & (rows < top(q)+23)
    o = onto(h, b, 17, 18, fall); g = [index(np.array(c, float)) for c in ROSE]; hc = {str(i): index(np.array(c, float)) for i, c in enumerate(((20, 20, 26), (64, 64, 76), (120, 120, 136), (184, 184, 200)))}
    whole(o)
    for f in range(FRAMES):
        d = f % 3; t = top(o[f])
        if d == 0:
            for y in range(t+4, t+15):                                       # the lock that hides what was done to her
                for x in range(16 if y < t+7 else 17, 21):
                    if o[f, y, x]: o[f, y, x] = g[(3, 4, 3, 2, 1)[x-16]] if (x+y) % 5 else g[4]
            if L[o[f, t+10, 15]] < 62: o[f, t+10, 15] = index(np.array((56, 80, 232.)))
        if f > 32: continue
        if horn: stamp(o[f], HORN[d], hc, {0: 4, 1: 11, 2: 20}[d], t+{0: 3, 1: 3, 2: 3}[d])
    return o
def left_sides():
    """her left side, frames 33 to 43: no horn, and the lock falling over her face. Drawn facing right; the game mirrors it."""
    o = heart_(False)[1::3]; g = [index(np.array(c, float)) for c in ROSE]
    for q in o:
        t = top(q)
        for y in range(t+5, t+16):
            r = np.nonzero(q[y] if y < t+12 else q[t+9])[0][-1]
            for k, x in enumerate(range(r-2, r+1)): q[y, x] = g[(2, 4, 3)[k] if y % 4 else (3, 3, 2)[k]]
    return o
def who_():
    PALE = [(56, 56, 72), (120, 120, 136), (184, 184, 200), (224, 224, 236), (252, 252, 252)]
    """her white hair from 153, on 202's great cloak in black with a red lining; her cap"""
    src = frames(a(153)); h = strands(looks(painted(src, of153(PALE, BLACK, RED, PALE, BLACK)), (224, 16, 40)), src, 21); b = frames(a(202)); INKY = [(8, 8, 14), (20, 20, 30), (40, 40, 54), (72, 72, 92), (120, 120, 144)]
    b = painted(b, lambda q, f: [(~under(q, f, 13), None), (under(q, f, 14) & hue(q, 330, 45, .3) & ~under(q, f, 20), INKY, .1), ((f % 3 == 0) & under(q, f, 18) & ((cols < 12-(rows < top(q)+20)) | (cols > 19+(rows < top(q)+20))) & (cols > 7) & (cols < 24), RED, .1, .85), ((f % 3 == 1) & hue(q, 160, 215, .35) & under(q, f, 17), RED, .2), (q > 0, INKY, .1, 1.)])
    def fall(f):
        d = f % 3; q = src[f]; return (rows < top(q)+17) & ((cols < 11) | (cols > 20)) if d == 0 else (cols < 15) & (rows < top(q)+21) if d == 1 else (cols < 22) & (rows < top(q)+21)
    o = onto(h, b, 17, 18, fall); K = [index(np.array(c, float)) for c in ((8, 8, 14), (28, 28, 38), (52, 52, 66), (88, 88, 108), (224, 16, 40), (240, 240, 250))]
    whole(o)
    for f in range(FRAMES):
        d = f % 3; t = top(o[f]); xs = np.nonzero(o[f, t+4])[0]; l, r = xs[0], xs[-1]; m = (l+r)/2; o[f, t:t+1] = 0
        for y, (inset, cs) in enumerate(((3, (0, 0)), (1, (1, 3)), (0, (1, 2)), (0, (1, 2)), (0, (0, 1)))):     # crown of the cap, lit from above, and its band
            for x in range(l+inset-(y > 0), r-inset+1+(y > 0)):
                e = abs(x-m)/(r-l)*2; o[f, max(0, t-1+y), x] = K[0] if e > .95 or y == 0 else K[cs[1]] if e < .45 and (x+y) % 3 else K[cs[0]] if e > .7 else K[min(cs[1], cs[0]+1)]
        if d < 2: x = int(m)+(0 if d == 0 else 4); o[f, t+2, x] = K[5]; o[f, t+3, x] = K[4]; o[f, t+2, x+1] = K[5]; o[f, t+3, x+1] = K[4]
        if d == 1: o[f, t+3, r+2] = K[0]
    return o
if __name__ == '__main__':
    D = {'Vaelen': vaelen(), 'Maelis': maelis(), 'Cale': cale(), 'Heart': heart_(), 'who': who_()}; F = [0, 1, 16, 22, 25, 30, 2, 17]; z = 6
    o = Image.new('RGB', (len(F)*32*z, len(D)*32*z), (90, 90, 120)); V0 = [('tla', 190), ('tla', 153), ('tla', 108)]
    for i, (n, S) in enumerate(D.items()):
        print(n, [len(np.unique(S[f][S[f] > 0])) for f in (0, 1, 2)])
        for r, T in enumerate((S,)):
            for j, f in enumerate(F):
                im = pal[T[f] % 224].astype('uint8'); im[T[f] == 0] = (90, 90, 120); o.paste(Image.fromarray(im).resize((32*z, 32*z), 0), (j*32*z, (i+r)*32*z))
    o.save(sys.argv[1])
