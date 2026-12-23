"""Do neighbouring tiles belong together? The author's screenshot of Forsaken Parish (22 December): "i still see tiles".
The original maps teach which pictures stand side by side; ours are held against that. Two things are listed:
repeat   an edge or corner piece set beside itself, which the original never does: it draws a sawtooth
seam     two pieces the original never joins, whose colours also break along the line between them; both must be the
         original's own pictures (art brought in from The Lost Age has nothing to be held against, and is judged by eye)
Usage: seamcheck.py [--only NAME] [--draw DIR]      a share of the ground per map, worst first; --draw outlines each place in red"""
import sys, collections
import numpy as np
from eyecheck import ROOT, viewer, Art, size, maps
class Pictures(Art):
    """a square's pixels as places in the whole palette: a tile says which of its rows it uses"""
    def pic(s, l, u):
        k = (s.d['header'][7+l], u)
        if k not in s.p:
            t = np.zeros((16, 16), np.uint8)
            for q, e in enumerate(s.d['mt'][u]):
                v = np.array(viewer.tile_pixels(s.d['art'], s.d['header'][7+l]*512+(e & 1023), e)).reshape(8, 8); t[q//2*8:q//2*8+8, q % 2*8:q % 2*8+8] = np.where(v > 0, v+(e >> 12)*16, 0)
            s.p[k] = t
        return s.p[k]
def ground(P, d):
    """each square as one picture: its layers laid over each other, in colour, with a name per square"""
    W, H = size(d); a = Pictures(d); pal = np.array(d['palette'], np.uint8).reshape(-1, 3); order = sorted((0, 1, 2), key=lambda l: -d['header'][4+l]); im = np.zeros((H*16, W*16, 3), np.uint8); base = np.zeros((H*16, W*16), np.uint8)
    for z in range(H):
        for x in range(W):
            for l in order:
                p = a.at(l, x, z); m = p > 0; im[z*16:z*16+16, x*16:x*16+16][m] = pal[np.minimum(p, len(pal)-1)][m]
            base[z*16:z*16+16, x*16:x*16+16] = a.at(0, x, z)
    return im, base
def names(base): H, W = base.shape[0]//16, base.shape[1]//16; return [[base[z*16:z*16+16, x*16:x*16+16].tobytes() for x in range(W)] for z in range(H)]
def learn(P):
    seen = set(); alone = set()
    for n, d in maps(P, False):
        im, b = ground(P, d); N = names(b); H, W = len(N), len(N[0])
        for z in range(H):
            for x in range(W):
                alone.add(hash(N[z][x]))
                if x+1 < W: seen.add((0, hash(N[z][x]), hash(N[z][x+1])))
                if z+1 < H: seen.add((1, hash(N[z][x]), hash(N[z+1][x])))
    return seen, alone
def step(im, x, z, way):
    """how much harder the colours break on the line between two squares than just inside them"""
    I = im.astype(int)
    if way == 0: s = I[z*16:z*16+16]; c = x*16+16; e = np.abs(s[:, c]-s[:, c-1]).sum(1); i = (np.abs(s[:, c-1]-s[:, c-2]).sum(1)+np.abs(s[:, c+1]-s[:, c]).sum(1))/2
    else: s = I[:, x*16:x*16+16]; c = z*16+16; e = np.abs(s[c]-s[c-1]).sum(1); i = (np.abs(s[c-1]-s[c-2]).sum(1)+np.abs(s[c+1]-s[c]).sum(1))/2
    return e.mean()-i.mean()
def check(P, d, seen, alone, hard=45):
    im, b = ground(P, d); N = names(b); H, W = len(N), len(N[0]); out = []; h = [[hash(q) for q in r] for r in N]; flat = lambda q: len(set(q)) < 2
    for z in range(H):
        for x in range(W):
            for way, X, Z in ((0, x+1, z), (1, x, z+1)):
                if X >= W or Z >= H or (way, h[z][x], h[Z][X]) in seen or flat(N[z][x]) or flat(N[Z][X]): continue
                s = step(im, x, z, way)
                if h[z][x] == h[Z][X] and h[z][x] in alone and s > hard/3: out.append(('repeat', way, x, z, s))
                elif h[z][x] != h[Z][X] and s > hard and h[z][x] in alone and h[Z][X] in alone: out.append(('seam', way, x, z, s))
    return out, im
def main():
    a = sys.argv[1:]; only = a[a.index('--only')+1] if '--only' in a else ''; draw = a[a.index('--draw')+1] if '--draw' in a else ''
    P = viewer.Project(str(ROOT)); seen, alone = learn(P); rows = []
    for n, d in maps(P):
        if only and only.lower() not in n.lower(): continue
        out, im = check(P, d, seen, alone); W, H = size(d); c = collections.Counter(q[0] for q in out); rows.append((len(out)*100/(W*H), n, c['repeat'], c['seam']))
        if draw:
            from PIL import Image, ImageDraw
            I = Image.fromarray(im).resize((im.shape[1]*2, im.shape[0]*2), 0); g = ImageDraw.Draw(I)
            for k, way, x, z, s in out: g.line([(x*32+32, z*32), (x*32+32, z*32+32)] if way == 0 else [(x*32, z*32+32), (x*32+32, z*32+32)], fill=(255, 0, 0) if k == 'repeat' else (255, 0, 255), width=3)
            I.save(f'{draw}/seam_{n}.png')
    for q in sorted(rows, reverse=True): print('%5.1f%%  %-42s repeat %3d  seam %3d' % q)
if __name__ == '__main__': main()
