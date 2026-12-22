"""Dress a flat plan in the original game's palace (map row 0x7e, the Babi palace interior): stone faces three rows high, half-square side walls, rims to the south,
rugs, shelves, tables, beds. Coordinates never move: a wall must have three rows between two floors (Castle.check says where it has not).
Cells are taken from the palace, or made of quarters of its cells where two walls share a square."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics')]
import viewer
KIT = 0x7e; MASK = 4095
class Kit:
    def __init__(s, P): s.d = P.load(KIT); s.mt = [(0, 0, 0, 0)]; s.ix = {}; s.off = [(l[0]//2, l[1]//2) for l in s.d['layers']]
    def raw(s, l, x, z): return s.d['cells'][(z+s.off[l][1])*128+x+s.off[l][0]][0]
    def q(s, l, x, z): w = s.raw(l, x, z) & MASK; return tuple(s.d['mt'][w]) if w else None
    def add(s, q):
        if not q: return 0
        if q not in s.ix: s.ix[q] = len(s.mt); s.mt.append(q)
        return s.ix[q]
    def word(s, l, x, z): return s.add(s.q(l, x, z))
    def pri(s, x, z): return s.raw(0, x, z) >> 14 & 3
STONE = (6, 7, 6, 7)                                                                                  # quiet stone; lamps and banners bring their own light
class Castle:
    def __init__(s, K, W, H, floor):
        s.K, s.W, s.H, s.f = K, W, H, set(floor); s.L = np.zeros((3, H, W), int); s.pri = np.zeros((H, W), int); s.B = np.full((H, W), 255); s.S = np.zeros((H, W), int); s.deco = {}
        for x, z in s.f: s.B[z, x] = 0
        s.k = np.zeros((H, W), int)
        for x in range(W):
            for z in range(H-1, -1, -1):
                if (x, z) not in s.f: s.k[z, x] = 1 if (x, z+1) in s.f else s.k[z+1, x]+1 if z+1 < H and 0 < s.k[z+1, x] < 3 else 0
    def check(s):
        return [(x, z) for x, z in s.f if (x, z-1) not in s.f and z > 0 and any((x, z-j) in s.f for j in (2, 3))]
    def lay(s):
        K, F, k = s.K, lambda x, z: (x, z) in s.f, s.k
        for z in range(s.H):
            for x in range(s.W):
                if F(x, z):
                    l, r = not F(x-1, z), not F(x+1, z); a = (32, 26+z % 2) if l and F(x+1, z) and not F(x+2, z) else (33, 26+z % 2) if r and F(x-1, z) and not F(x-2, z) else None
                    s.L[0, z, x] = K.word(0, *a) if a else K.word(0, 36+x % 2, 21) if not F(x, z-1) and z else K.word(0, 23+x % 2, 8+z % 2); continue
                l, r, u, d = F(x-1, z), F(x+1, z), F(x, z-1), k[z, x]; fl, fr = x > 0 and k[z, x-1] == d and d, x+1 < s.W and k[z, x+1] == d and d
                if d:
                    q = K.q(0, STONE[x % 4], 3-d); a, b = K.q(0, 34, 31-d), K.q(0, 31, 31-d)
                    if r and l: q = (a[0], b[1], a[2], b[3])
                    elif r: q = b
                    elif l: q = a
                    w2, e2 = k[z, x-1] if x else 0, k[z, x+1] if x+1 < s.W else 0
                    if d == 3 and not l and 0 < w2 < 3: q = (K.q(0, 34, 16)[0],)+tuple(q[1:])     # the end of a taller wall beside this one
                    if d == 3 and not r and 0 < e2 < 3: q = (q[0], K.q(0, 31, 16)[1])+tuple(q[2:])
                    if u: q = K.q(1, 40, 23)[:2]+(K.q(0, STONE[x % 4], 0) if d == 3 else q)[2:]
                    s.L[0, z, x] = K.add(q); continue
                e, w = 0 if not (x+1 < s.W) else k[z, x+1], 0 if x == 0 else k[z, x-1]                 # beside a face: its outer corner
                if u and r and l:
                    for y in (0, 1): a, b = K.q(y, 34, 24), K.q(y, 31, 24); s.L[y, z, x] = K.add((a[0], b[1], a[2], b[3]))
                elif u and r: s.L[0, z, x], s.L[1, z, x] = K.word(0, 31, 24), K.word(1, 31, 24)
                elif u and l: s.L[0, z, x], s.L[1, z, x] = K.word(0, 34, 24), K.word(1, 34, 24)
                elif l and r: a, b = K.q(0, 34, 25+z % 3), K.q(0, 31, 25+z % 3); s.L[0, z, x] = K.add((a[0], b[1], a[2], b[3]))
                elif r and w: a, b = K.q(0, 34, 15 if w == 3 else 16), K.q(0, 31, 25+z % 3); s.L[0, z, x] = K.add((a[0], b[1], a[2], b[3]))
                elif l and e: a, b = K.q(0, 34, 25+z % 3), K.q(0, 31, 15 if e == 3 else 16); s.L[0, z, x] = K.add((a[0], b[1], a[2], b[3]))
                elif r: s.L[0, z, x] = K.word(0, 31, 25+z % 3)
                elif l: s.L[0, z, x] = K.word(0, 34, 25+z % 3)
                elif u: s.L[1, z, x] = K.word(1, 38+x % 6, 23)
                elif e and w: a, b = K.q(0, 34, 15 if w == 3 else 16), K.q(0, 31, 15 if e == 3 else 16); s.L[0, z, x] = K.add((a[0], b[1], a[2], b[3]))
                elif e: s.L[0, z, x] = K.word(0, 31, 15 if e == 3 else 16)
                elif w: s.L[0, z, x] = K.word(0, 34, 15 if w == 3 else 16)
                if w == 3 and F(x-1, z-1) and not (l or r or u): s.L[0, z, x] = K.add(K.q(1, 30, 12)[:2]+K.q(0, 34, 15)[2:])
                elif e == 3 and F(x+1, z-1) and not (l or r or u): s.L[0, z, x] = K.add(K.q(1, 1, 12)[:2]+K.q(0, 31, 15)[2:])
                if not (u or l or r or e or w):
                    if F(x+1, z-1) and not k[z, x]:                                                       # the foot of a side wall
                        a = K.q(1, 1, 12); s.L[1, z, x] = K.add(a)
                    elif F(x-1, z-1): s.L[1, z, x] = K.word(1, 30, 12)
        return s
    def put(s, x, z, sx, sz, w, h, ls=(2,), solid=()):
        """copy palace squares; solid: rows (from the top) nobody walks through"""
        for j in range(h):
            for i in range(w):
                for l in ls:
                    v = s.K.word(l, sx+i, sz+j)
                    if v: s.L[l, z+j, x+i] = v
                if j in solid: s.B[z+j, x+i] = 255
    def rug(s, x0, z0, x1, z1):
        assert all((x, z) in s.f for x in range(x0, x1+1) for z in range(z0, z1+1)), (x0, z0, x1, z1)
        X = {x: 24 if x == x0 else 28 if x == x1 else 25+(x-x0) % 3 for x in range(x0, x1+1)}; Z = {z: 4 if z == z0 else 7 if z == z1 else 5+(z-z0) % 2 for z in range(z0, z1+1)}
        for z in Z:
            for x in X: s.L[0, z, x] = s.K.word(0, X[x], Z[z])
    def door(s, x, z): s.put(x, z-2, 32, 15, 2, 3, (0, 1)); s.B[z, x:x+2] = 0                              # double door, base row z
    def banner(s, x, z):
        assert s.k[z, x] == s.k[z, x+1] == 1 and s.k[z, x-1] == 1 and s.k[z, x+2] == 1, (x, z); s.put(x, z-2, 12, 1, 2, 3, (0,))                                                 # base row z of the wall
    def shelf(s, x, z): s.put(x, z-2, 6, 1, 2, 3, (2,), (2,))                                             # its foot on floor row z
    def cabinet(s, x, z): s.put(x, z-2, 24, 1, 2, 3, (2,), (2,))
    def desk(s, x, z, w=2):                                                                               # rows z-1 and z
        for i in range(w): s.put(x+i, z-1, 25 if i == 0 else 27 if i == w-1 else 26, 5, 1, 2, (2,), (0, 1))
    def bed(s, x, z): s.put(x-1, z, 8, 4, 3, 3, (2,)); s.B[z:z+3, x] = 255; s.B[z:z+3, x-1] = 255; s.B[z:z+3, x+1] = 255
    def barrel(s, x, z): s.put(x, z, 29, 9, 1, 1, (2,), (0,))
    def vase(s, x, z): s.put(x, z-1, 30, 19, 1, 2, (2,), (1,))
    def lamp(s, x, z): s.put(x, z-1, 40, 19, 2, 2, (2,))                                             # the flame, and the bowl it burns in
    def draw(s):
        d = s.K.d; pal = np.array(d['palette']).reshape(-1, 16, 3).astype(np.uint8); im = Image.new('RGBA', (s.W*16, s.H*16), (0, 0, 0, 255))
        for l in range(3):
            for z in range(s.H):
                for x in range(s.W):
                    w = s.L[l, z, x]
                    if not w: continue
                    t = np.zeros((16, 16, 4), np.uint8)
                    for q, e in enumerate(s.K.mt[w]): p = np.array(viewer.tile_pixels(d['art'], d['header'][7+l]*512+(e & 1023), e)).reshape(8, 8); t[q//2*8:q//2*8+8, q % 2*8:q % 2*8+8] = np.dstack([pal[e >> 12][p], (p > 0)*255])
                    im.alpha_composite(Image.fromarray(t, 'RGBA'), (x*16, z*16))
        return im
