#!/usr/bin/env python3
"""Puts a new weapon in a character's hand. In battle a weapon is a sprite laid over the body's, frame for frame. For each frame this finds
how the original weapon was held (where, which way it points, how far it leans at us, how it is rolled), by fitting a plain model of it to
its picture, and what hid it; then it draws the new model held the same way and hides the same parts."""
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent)); from model import load, turn, render
HAND = 3.6      # pixels about the grip that are fingers
S = Path(__file__).resolve().parents[4]/'games/tbs/src/graphics/sprite'; K = 4
def frames(n): im = Image.open(S/f'spr_{n}.png'); a = np.asarray(im); return a.reshape(-1, 64, 64), im.getpalette()
def pairs(weapon, body):
    """which frame of the body each of the weapon's is laid over: their animations run side by side, three-quarter front then back"""
    q = lambda n: [[int(k) for k in re.findall(r'frame (\d+)', l)] for l in (S/f'spr_{n}.tsv').read_text().split('\n') if l.startswith('anim')]
    m = {}
    for a, b in zip(q(weapon), q(body)):
        for i, j in zip(a, b): m.setdefault(i, j); m.setdefault(i+1, j+1)
    return [m.get(i, i) for i in range(20)]
def pose(P, p):
    """p: x, y of the guard, angle on screen, lean towards us, roll, scale"""
    x, y, ang, lean, roll, sc = p; Q = turn(P, 0, roll, 0); Q = turn(Q, lean, 0, 0); Q = turn(Q, 0, 0, ang); Q = Q*sc; Q[..., 0] += x; Q[..., 1] -= y; return Q       # y up in the model, down on screen
def plain(kind):
    """boxes: (lo, hi, is blade)"""
    b = {'sword': [((-.75, 0, -.12), (.75, 9.6, .12), 1), ((-1.5, -.45, -.3), (1.5, .3, .3), 0), ((-.25, -2.7, -.25), (.25, -.3, .25), 0)],
         'thin': [((-.36, 0, -.08), (.36, 9.6, .08), 1), ((-1, -.5, -.3), (1, .6, .3), 0), ((-.14, -4.2, -.14), (.14, -.3, .14), 0)],                                              # Mia's old one
         'axe': [((-2.6, 2.5, -.12), (-1.2, 6.9, .12), 1), ((-1.3, 3.2, -.3), (.9, 5.7, .3), 0), ((-.25, -4, -.25), (.25, 6.2, .25), 0)],                                    # one blade
         'axe2': [((-2.3, 3, -.12), (2.3, 6.4, .12), 1), ((-1, 3.6, -.3), (1, 5.9, .3), 0), ((-.22, -4, -.22), (.22, 6.9, .22), 0)]}[kind]; return b
def hull(q):
    q = sorted(map(tuple, q)); 
    def half(q):
        h = []
        for p in q:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    a, b = half(q), half(q[::-1]); return a[:-1]+b[:-1]
def sil(boxes, p, blade=None):
    im = Image.new('L', (64*K, 64*K)); d = ImageDraw.Draw(im)
    for lo, hi, isb in boxes:
        if blade is not None and isb != blade: continue
        c = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float); q = pose(c, p); h = hull(np.stack([q[:, 0]*K, -q[:, 1]*K], 1).round(3))
        if len(h) > 2: d.polygon([tuple(x) for x in h], fill=255)
    return np.asarray(im).reshape(64, K, 64, K).mean((1, 3))/255
def fit(f, body, pal, kind, scale, near=None, rng=None):
    boxes = plain(kind); M = f > 0; rgb = np.array(pal, int).reshape(-1, 3)[f]; sat = rgb.max(-1)-rgb.min(-1); val = rgb.max(-1); Bl = M & (sat < 45) & (val > 120); Hi = M & ~Bl; B = (body > 0) & ~M; ys, xs = np.nonzero(M)
    def cost(p):
        b, h = sil(boxes, p, 1), sil(boxes, p, 0); r = np.maximum(b, h)
        return (M*(1-r)).sum()*1.6+(r*(~M & ~B)).sum()*1.6+(r*B).sum()*.45+(Bl*np.maximum(h-b, 0)).sum()*.7+(Hi*np.maximum(b-h, 0)).sum()*.35
    c = np.array([xs.mean(), ys.mean()]); u = np.linalg.svd(np.stack([xs, ys], 1)-c, full_matrices=False)[2][0]; base = np.degrees(np.arctan2(-u[1], u[0]))-90; best = []
    starts = [(c[0]-k*np.cos(np.radians(a+90)), c[1]+k*np.sin(np.radians(a+90)), a, l, r, scale) for a in (base, base+180) for k in (0, 6, 14) for l in (-60, -30, 0, 30, 60) for r in (0, 60, 120)]
    if near is not None: starts.append(near)
    sc = sorted((cost(p), p) for p in starts)[:8]; step0 = np.array([3, 3, 8, 14, 25, 0.])
    for v, p in sc:
        p = np.array(p, float); st = step0.copy()
        for it in range(60):
            q = p+rng.normal(size=6)*st; vq = cost(q)
            if vq < v: v, p = vq, q
            elif it % 6 == 5: st *= .8
        best.append((v, tuple(p)))
    return min(best)
def poses(weapon, body, kind, scale, cache=None):
    if cache and Path(cache).exists(): return [tuple(x) for x in np.load(cache)]
    W, pal = frames(weapon); B, _ = frames(body); B = B[pairs(weapon, body)]; rng = np.random.default_rng(1); out = []
    for i in range(len(W)): v, p = (0., (32, 32, 0, 0, 0, scale)) if (W[i] > 0).sum() < 8 else min(fit(W[i], B[i], pal, kind, scale, rng=rng) for _ in range(2)); out.append(p); print(i, round(v, 1), int((W[i] > 0).sum()), [round(x, 1) for x in p], flush=True)
    if cache: np.save(cache, np.array(out))
    return out
def nearest(rgb, pal):
    """palette entries for colours, judged as the eye does; 0 is see-through"""
    P = np.array(pal, float).reshape(-1, 3); w = np.array([.55, .8, .45]); d = (((rgb[..., None, :]-P[None, None])*w)**2).sum(-1); d[..., 0] = 1e9; return d.argmin(-1)
def held(P, T, tex, p, orig, body, pal, kind, size=1.0, light=(-.3, .5, .8), n=8):
    """the model `P` (guard at 0, blade up y) held as `p`, hidden where the original was"""
    if (orig > 0).sum() < 8: return np.zeros((64, 64), int)            # nothing in the hand here
    x, y, ang, lean, roll, sc = p
    while size > .7:                                                   # the tip stays inside the 64x64 picture
        Q = pose(P*size, p); q = Q.reshape(-1, 3); far = q[P.reshape(-1, 3)[:, 1] > 0]
        if far[:, 0].min() > 0 and far[:, 0].max() < 64 and far[:, 1].max() < 0 and far[:, 1].min() > -64: break
        size -= .02
    Q = Q*n; im = render(Q, T, tex, (64*n, 64*n), 1, np.array([32*n, -32*n, 0]), light, .86); a = np.asarray(im).astype(float).reshape(64, n, 64, n, 4).transpose(0, 2, 1, 3, 4).reshape(64, 64, -1, 4)
    cov = a[..., 3].mean(-1)/255; col = (a[..., :3]*a[..., 3:]).sum(2)/np.maximum(a[..., 3:].sum(2), 1); on = cov > .34
    M = orig > 0; r = sil(plain(kind), p) > .4; B = (body > 0) & ~M; ax = pose(np.array([[0, 0, 0], [0, 1., 0]]), p); u = (ax[1]-ax[0])[:2]*[1, -1]; L = np.hypot(*u); Y, X = np.mgrid[:64, :64]
    if L > .3:
        t = ((X-x)*u[0]+(Y-y)*u[1])/L; hid = np.zeros((64, 64), bool)
        for yy, xx in zip(*np.nonzero(on & B)):
            k = r & (abs(t-t[yy, xx]) < 1.6); hid[yy, xx] = not k.any() or (M & k).sum() < .5*k.sum()
        on &= ~hid
        # the hand is round the grip, not under it: below the guard, only what shows beside the body, or where the old handle was clear of the hand
        if kind in ('sword', 'thin'): g = (t < -.05*L*size) & (body > 0) & (t > -3.2*L*size); on &= ~(g & (~M | (np.hypot(X-x-u[0]*-1.3, Y-y-u[1]*-1.3) < HAND)))
    return np.where(on, nearest(col, pal), 0)
def recolour(tex, f):
    import colorsys
    a = np.asarray(tex.convert('RGBA')).copy()
    for c in np.unique(a.reshape(-1, 4), axis=0):
        h, s, v = colorsys.rgb_to_hsv(*c[:3]/255); q = [round(255*x) for x in colorsys.hsv_to_rgb(*f(h, s, v))]; a[(a == c).all(-1)] = [*q, c[3]]
    return Image.fromarray(a)
def faced(ps, idle=((0, 2, 4), (1, 3, 5)), up=(), share=.8):
    """rolls that show a broad blade's flat, its edge below (above for the frames in `up`), steady while the character only breathes"""
    ps = [list(p) for p in ps]
    for g in idle:
        ls = [abs(ps[i][3]) for i in g]; a = np.median([ps[i][2] for i in g]); l = np.median(ls)
        for i in g: ps[i][3] = l; ps[i][2] = a+np.clip(ps[i][2]-a, -3, 3)
    for i, p in enumerate(ps):
        def wide(r): q = pose(np.array([[0, 0, 0], [0, 1., 0], [-1., 0, 0]]), [0, 0, p[2], p[3], r, 1]); u = q[1, :2]-q[0, :2]; u = u/(np.hypot(*u)+1e-9); s = q[2, :2]-q[0, :2]; s = s-u*(s@u); return s
        best = max(range(0, 360, 5), key=lambda r: np.hypot(*wide(r))*(1 if (wide(r)[1] < 0) != (i in up) else -1) if abs(wide(r)[1]) > .15 else (1 if (wide(r)[0] < 0) != (i in up) else -1)*abs(wide(r)[0]))
        w = abs(np.sin(np.radians(best-p[4]))); d = (best-p[4]+180) % 360-180; d = d if abs(d) <= 90 else d-180*np.sign(d); p[4] = best-d*(1-share)
    return [tuple(p) for p in ps]
def moonlit(h, s, v):
    """the Darksword's red to the violet of Nereth's moon, paler where it is brighter"""
    return (.74, min(1, s)*(.86-.72*max(0, v-.42)/.58), min(1, .2+v*.95)) if h < .12 or h > .88 else (.68, s*.6, min(1, .18+v*1.1))
if __name__ == '__main__':           # hold.py darksword MODEL.dae TEXTURE.png: Isaac's (sprite 595) and Garet's (601); Mia's is mia.py's
    assert sys.argv[1] == 'darksword'; P, T = load(sys.argv[2]); P = turn(P, -90, 0, 0)*[.78, 1, 1]; tex = recolour(Image.open(sys.argv[3]), moonlit)
    for n, w, b, sc in ((595, 320, 300, 4.6), (601, 329, 301, 4.9)):
        W, pal = frames(w); B = frames(b)[0][pairs(w, b)]; ps = poses(w, b, 'sword', sc)
        if n == 601: q = list(ps[18]); q[0] = float(np.median(np.nonzero(W[19])[1])); q[2] = -q[2]; ps[19] = tuple(q)          # kneeling, seen from behind: the mirror of the front
        a = np.array([held(P, T, tex, p, x, y, pal, 'sword', 1.04) for p, x, y in zip(faced(ps), W, B)]); im = Image.fromarray(a.astype('uint8').reshape(-1, 64), 'P'); im.putpalette(pal); im.save(S/f'spr_{n}.png')
