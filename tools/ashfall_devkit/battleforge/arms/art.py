#!/usr/bin/env python3
"""What the unleashes of Nereth's weapons are drawn with (src/battle_anim/nereth_arms.c): light levels 0 to 63, painted here at four
times the size and brought down. The canvas shows every column twice as wide as every row, so each picture is half as wide as it looks.
`art.py` writes parts/nereth_arms_art.h; `art.py --png OUT` shows them."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[4]; S = 4

def canvas(w, h): im = Image.new('L', (w*S, h*S), 0); return im, ImageDraw.Draw(im)
def down(im, w, h):
    """to canvas texels: half the width"""
    return np.asarray(im.resize((w//2, h), Image.LANCZOS)).astype(int)*63//255
def P(*pts): return [(x*S, y*S) for x, y in pts]

def grave_sword(w=72, h=108):
    im, d = canvas(w, h); c = w/2
    d.polygon(P((c-13, 34), (c+13, 34), (c+10, 92), (c, 107), (c-10, 92)), fill=120)
    d.polygon(P((c-13, 34), (c, 34), (c, 107), (c-10, 92)), fill=200); d.polygon(P((c-4, 36), (c+4, 36), (c+2, 88), (c, 94), (c-2, 88)), fill=70)
    d.line(P((c-12, 35), (c-9, 91), (c, 105)), fill=255, width=6)
    d.polygon(P((c-30, 26), (c+30, 26), (c+24, 35), (c-24, 35)), fill=210)
    for x in (-30, -15, 0, 15, 30): d.polygon(P((c+x-4, 27), (c+x+4, 27), (c+x, 15 if x == 0 else 19)), fill=250)       # a crown for a guard
    d.rectangle(P((c-4, 6), (c+4, 27))[0]+P((c-4, 6), (c+4, 27))[1], fill=140); d.ellipse(P((c-7, 0), (c+7, 12))[0]+P((c-7, 0), (c+7, 12))[1], fill=240)
    return down(im, w, h)
def scale_axe(w=104, h=100):
    """a double axe: the Weighhouse's two pans for its blades, their edges ground, and its beam for a haft"""
    Z, X = np.mgrid[:h*S, :w*S]/S; x = np.abs(X-w/2); a = np.zeros(X.shape)
    half = 10+27*np.clip(x/46, 0, 1)**1.5; edge = 47-((Z-50)/37)**2*11       # how tall the blade is that far out; where it ends
    on = (x < edge) & (np.abs(Z-50) < half); a = np.where(on, 120+50*(X < w/2)-1.0*(Z-50), 0)
    a = np.where(on & (edge-x < 5), 255, a); a = np.where(on & (edge-x >= 5) & (edge-x < 7), 80, a); a = np.where(on & (half-np.abs(Z-50) < 2.2), 215, a)
    a = np.where(on & (np.abs(np.hypot(x-27, Z-50)-9) < 1.4), 60, a); a = np.where(on & (np.hypot(x-27, Z-50) < 3), 245, a)
    a = np.where((x < 5) & (Z > 4), 95+120*np.clip(1-np.abs(X-w/2+2)/3, 0, 1), a); a = np.where((x < 7) & (np.abs(Z-50) < 14), 190-6*np.abs(X-w/2+3), a); a = np.where((x < 7) & (np.abs(np.abs(Z-50)-13) < 1.6), 250, a)
    return down(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), w, h)
def dike_hammer(w=88, h=72):
    im, d = canvas(w, h); c = w/2
    d.rectangle(P((c-4, 0), (c+4, 40))[0]+P((c-4, 0), (c+4, 40))[1], fill=110)
    d.polygon(P((6, 34), (w-6, 34), (w-2, 42), (w-2, 64), (w-8, 71), (8, 71), (2, 64), (2, 42)), fill=125); d.polygon(P((6, 34), (w-6, 34), (w-2, 42), (2, 42)), fill=235)
    for x in range(12, w-8, 16): d.line(P((x, 44), (x+3, 66)), fill=70, width=5)
    d.line(P((3, 43), (3, 64), (9, 70)), fill=255, width=6)
    return down(im, w, h)
def wave(w=192, h=64):
    """a breaker: its back rising, the lip thrown forward over the hollow, foam along both"""
    Z, X = np.mgrid[:h*S, :w*S]/S; n = np.random.default_rng(4)
    top = 60-54*np.clip(X/140, 0, 1)**2.2; hollow = ((X-176)/38)**2+((Z-38)/27)**2 < 1; body = (Z > top) & (X < 178-np.clip(Z-10, 0, 60)*.05) & ~hollow & ~((X > 150) & (Z < 9)) | ((Z > 57+2*np.sin(X/6)))
    lip = (np.hypot((X-150)/30, (Z-20)/16) < 1) & ~hollow & (Z > 6); on = body | lip
    a = np.where(on, 105+45*np.sin((Z-top)/4.2+X/40)+40*np.clip(1-(Z-top)/14, 0, 1), 0); im = Image.fromarray((on*255).astype('uint8'))
    rim = np.asarray(im.filter(ImageFilter.GaussianBlur(S*2.2)))/255; lumps = np.asarray(Image.fromarray((n.random((h//4, w//5))*255).astype('uint8')).resize((w*S, h*S), Image.BICUBIC))/255
    foam = on & (rim < .62+.22*lumps) & (Z < 58) & (X > 30); a = np.where(foam, 215+40*lumps, a)
    drops = np.zeros(on.shape, bool)
    for _ in range(46):
        x = n.uniform(70, 190); z = 60-54*min(x/140, 1)**2.2+n.uniform(-9, 4)+(n.uniform(0, 26) if x > 150 else 0); drops |= np.hypot((X-x)/2.2, (Z-z)/1.3) < 1
    a = np.where(drops, 235, a); return down(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), w, h)
def moon(w=80, h=80):
    Z, X = np.mgrid[:h*S, :w*S]/S-w/2+.1; r = np.hypot(X, Z)/(w/2-1); a = np.where(r < 1, 205+40*(1-r)-55*np.clip(X/40+Z/60, 0, 1), 0)
    for x, z, q, v in ((-14, -10, 10, 55), (9, -18, 6, 45), (12, 9, 12, 55), (-8, 17, 7, 45), (-24, 8, 5, 35), (24, -6, 5, 35)):
        k = np.hypot(X-x, Z-z)/q; a = np.where((k < 1) & (r < .97), a-v*(1-k*.4), a); a = np.where((k > .95) & (k < 1.14) & (r < .95), a+22, a)
    return down(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), w, h)
def ripple(n, w=128, h=36):
    """six of them, spreading and thinning"""
    Z, X = np.mgrid[:h*S, :w*S]/S; r = np.hypot((X-w/2)/(w/2), (Z-h/2)/(h/2)); q = .2+.125*n
    a = 255*np.exp(-((r-q)/(.05+.006*n))**2)*(1-n*.12)+110*np.exp(-((r-q*.62)/.05)**2)*(1-n*.14)
    return down(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), w, h)
def arc(w=112, h=88):
    """what a sword leaves behind it: a crescent, thin at both ends"""
    Z, X = np.mgrid[:h*S, :w*S]/S; o = np.hypot((X-w*.62)/(w*.6), (Z-h*.42)/(h*.56)); i = np.hypot((X-w*.72)/(w*.6), (Z-h*.36)/(h*.54))
    a = np.where((o < 1) & (i > 1) & (X < w*.8), 130+125*np.clip((i-1)/.16, 0, 1), 0); return down(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), w, h)
def glow(d): Z, X = np.mgrid[:d, :d]-(d-1)/2; return np.clip(63*np.exp(-(np.hypot(X, Z)/(d*.27))**2)*1.05-1, 0, 63).astype(int)[:, ::2] if d > 2 else np.full((d, 1), 50)
def beam(w=64, h=108):
    Z, X = np.mgrid[:h, :w//2]; c = (w//2-1)/2; return np.clip((26*np.exp(-((X-c)/(c*.7))**2)+30*np.exp(-((X-c)/(c*.22))**2))*(.55+.45*Z/h), 0, 63).astype(int)
def crystal(w, h):
    im, d = canvas(w, h); d.polygon(P((w/2, 0), (w-.5, h*.3), (w*.75, h-.5), (w*.25, h-.5), (.5, h*.3)), fill=150); d.polygon(P((w/2, 0), (w*.45, h-1), (w*.25, h-.5), (.5, h*.3)), fill=245); d.line(P((w/2, 0), (w*.55, h-1)), fill=255, width=3)
    return down(im, w, h)
USED = ('Glow', 'Ripple', 'Arc')      # what the game takes; the rest is there to draw on
ART = {'Arc': [arc()], 'GraveSword': [grave_sword()], 'ScaleAxe': [scale_axe()], 'DikeHammer': [dike_hammer()], 'Wave': [wave()], 'Moon': [moon()], 'Ripple': [ripple(n) for n in range(6)],
       'Glow': [glow(d) for d in (4, 8, 12, 18, 28, 44)], 'Beam': [beam()], 'Crystal': [crystal(w, h) for w, h in ((8, 12), (12, 20), (18, 30))]}
def header():
    o = ['/* Drawn by tools/ashfall_devkit/battleforge/arms/art.py; edit that. Light levels, row by row. */', 'struct ArmsPicture { const u8 *levels; u8 width, height; };']
    for n, fs in ART.items():
        if n not in USED: continue
        for i, a in enumerate(fs): o.append(f'static const u8 s{n}{i}[] = {{'+','.join(str(int(v)) for v in np.clip(a, 0, 63).ravel())+'};')
        o.append(f'static const struct ArmsPicture s{n}[] = {{'+', '.join(f'{{s{n}{i}, {a.shape[1]}, {a.shape[0]}}}' for i, a in enumerate(fs))+'};')
    return '\n'.join(o)+'\n'
if __name__ == '__main__':
    if sys.argv[1:2] == ['--png']:
        o = Image.new('L', (1400, 560), 20); x = 4; y = 4; row = 0
        for fs in ART.values():
            for a in fs:
                im = Image.fromarray((np.clip(a, 0, 63)*4).astype('uint8')).resize((a.shape[1]*4, a.shape[0]*2), 0)
                if x+im.width > 1396: x = 4; y += row+6; row = 0
                o.paste(im, (x, y)); x += im.width+6; row = max(row, im.height)
        o.save(sys.argv[2])
    else: (ROOT/'games/tbs/src/battle_anim/parts/nereth_arms_art.h').write_text(header())
