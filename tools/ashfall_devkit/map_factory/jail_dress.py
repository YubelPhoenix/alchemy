"""Dress a flat dungeon plan in the original game's own jail (map row 0x15, under Vault): four-row stone walls, piers, barred cells, straw, torches.
A plan keeps its rooms, gates and furniture; rows and columns are added only where a wall needs the room, so `Plan.at` carries every old position to
its new one. Cell rows are cut into north walls named in the plan. See gaol_rebuild.py for the plans."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics'), str(ROOT/'tools/qa/collision')]
import viewer
KIT = 0x15; WALL, FLOOR = 0, 1; TALL, DEEP = 4, 4                                                       # a face is four rows; a cell is four rows of floor under another face

class Plan:
    """floor: set of old cells a person could stand on once every gate is open and every prop is gone"""
    def __init__(self, W, H, floor, props, gates, cells=(), top=2, thick=3, keep=(), ways=()):
        self.props, self.gates, self.cells = props, gates, cells; g = np.zeros((H, W), int)
        for x, z in floor: g[z, x] = FLOOR
        busy_x, busy_z = set(), set()                                                                   # never cut a prop or a gate in two
        for name, x, z, w, h in props: busy_x |= set(range(x+1, x+w)); busy_z |= set(range(z+1, z+h))
        for n, x, z, w, h in props:                                                                    # nor a pair of the same thing
            if (n, x-1, z, w, h) in props: busy_x.add(x)
        for n, x, z, w, h in gates: busy_x |= set(range(x+1, x+w)); busy_z |= set(range(z+1, z+h))
        for x, z, w, h in keep: busy_x |= set(range(x+1, x+w)); busy_z |= set(range(z+1, z+h))      # tracks things are pushed along
        add_z, add_x = np.zeros(H+1, int), np.zeros(W+1, int); niche = {(z, x) for z, x0, x1 in cells for x in range(x0, x1+1)}
        def runs(line):
            i = 0; n = len(line)
            while i < n:
                j = i
                while j < n and line[j] == line[i]: j += 1
                yield i, j, line[i]; i = j
        for _ in range(12):                                                                            # rows, then columns, until every wall fits
            grew = False
            for x in range(W):
                for i, j, v in runs(g[:, x]):
                    if v == WALL and 0 < i and j < H:
                        have = j-i+add_z[i:j+1].sum(); need = TALL
                        if have < need: k = min((k for k in range(i, j+1) if k not in busy_z), key=lambda k: abs(k-(i+j)/2)); add_z[k] += need-have; grew = True
            for z in range(H):
                for i, j, v in runs(g[z]):
                    if v == WALL and 0 < i and j < W:
                        have = j-i+add_x[i:j+1].sum(); need = thick
                        if have < need: k = min((k for k in range(i, j+1) if k not in busy_x), key=lambda k: abs(k-(i+j)/2)); add_x[k] += need-have; grew = True
            if not grew: break
        first = min(z for x, z in floor); lead = TALL+(DEEP if cells else 0)+top; add_z[0] += max(0, lead-first); add_x[0] += max(0, 3-min(x for x, z in floor))
        self.mx = np.arange(W)+np.cumsum(add_x)[:W]; self.mz = np.arange(H)+np.cumsum(add_z)[:H]; self.W = int(self.mx[-1])+1; self.H = int(self.mz[-1])+1
        self.W = int(self.mx[max(x for x, z in floor)])+4; G = np.zeros((self.H, self.W), int)
        ix = np.searchsorted(self.mx, np.arange(self.W), side='left').clip(0, W-1); iz = np.searchsorted(self.mz, np.arange(self.H), side='left').clip(0, H-1)
        for z in range(self.H):                                                                         # an added row repeats the row it was cut from: wall if either side is wall
            for x in range(self.W):
                a, b = iz[z], ix[x]; same_z = self.mz[a] == z; same_x = self.mx[b] == x; zs = [a] if same_z or a == 0 else [a-1, a]; xs = [b] if same_x or b == 0 else [b-1, b]
                if x > self.mx[-1] or (not same_x and b == 0) or (not same_z and a == 0): continue
                G[z, x] = min(g[p, q] for p in zs for q in xs)
        self.G = G; self.cellrooms = []; self.ways = {self.at(x, z) for x, z in ways}
        for z, x0, x1 in cells:                                                                         # three wide, three apart, centred on the wall
            a, b, zz = int(self.mx[x0]), int(self.mx[x1]), int(self.mz[z]); w = b-a+1; n = (w+3)//6; s = a+(w-(6*n-3))//2
            for k in range(n): x = s+6*k; self.cellrooms.append((x, zz-DEEP)); self.G[zz-DEEP:zz, x:x+3] = FLOOR
    def at(self, x, z): return int(self.mx[x]), int(self.mz[z])
    def px(self, x, z): return int(self.mx[x//16])*16+x % 16, int(self.mz[z//16])*16+z % 16

class Kit:
    def __init__(self, P):
        self.d = d = P.load(KIT); self.c = d['cells']; self.off = [(l[0]//2, l[1]//2) for l in d['layers']]
    def n(self, l, x, z): ox, oz = self.off[l]; return self.c[(z+oz)*128+x+ox][0]

FACE = {4: 3, 3: 4, 2: 5, 1: 6}; PLAIN = [(9, 12), (10, 12), (11, 12), (14, 12), (10, 12)]; LITTER = [(6, 12, 2), (8, 11, 2), (3, 12, 2), (5, 13, 2), (14, 11, 2), (5, 11, 1), (11, 13, 1), (3, 13, 1)]
def dress(p, kit, seed=3):
    """three layers of kit words for the plan: stone and floor, light, bars and flames"""
    G, H, W = p.G, p.H, p.W; rng = np.random.default_rng(seed); L = [np.zeros((H, W), int) for _ in range(3)]; F = lambda x, z: 0 <= x < W and 0 <= z < H and G[z, x] == FLOOR
    k = np.zeros((H, W), int)
    for x in range(W):
        for z in range(H-1, -1, -1):
            if not F(x, z): k[z, x] = 0 if (x, z+1) in p.ways else 1 if F(x, z+1) else k[z+1, x]+1 if z+1 < H and k[z+1, x] and k[z+1, x] < TALL else 0
    mass = lambda x, z: F(x, z) or (0 <= x < W and 0 <= z < H and k[z, x] > 0)
    for z in range(H):
        for x in range(W):
            u = None
            if F(x, z): u = PLAIN[rng.integers(len(PLAIN))]
            elif k[z, x]:
                q = k[z, x]; r, l = F(x+1, z), F(x-1, z)                                                # beside a passage a wall ends in a pier
                if r and l: u = (7, 11-q) if q < 4 else (7, 7)
                elif r: u = (8, 11-q) if q < 4 else (8, 7)
                elif l: u = (6, 11-q) if q < 4 else (6, 7)
                elif F(x+2, z) and F(x-2, z): u = (7, 11-q)
                else:                                                                                  # the wide back wall, its stones in their own order
                    a = x
                    while a > 0 and k[z, a-1] == q and not F(a-1, z): a -= 1
                    u = (32 if x == a else 33+(x-a-1) % 4, FACE[q])
            else:
                r, l, r2, l2 = mass(x+1, z), mass(x-1, z), mass(x+2, z), mass(x-2, z); top = lambda i: not mass(x+i, z-1); low = lambda i: next((j for j in range(1, 4) if not mass(x+i, z+j)), 0)
                y = lambda i: FACE[k[z, x+i]] if k[z, x+i] else 14-low(i) if low(i) else 7+z % 3                 # beside a back wall, at the foot of a room, or beside open floor
                if (r and l) or (r2 and l2 and not r and not l): u = (7, 3 if top(1 if r else 2) else 5)
                elif r: u = (8 if mass(x-2, z) else 2, min(y(1), 7) if mass(x-2, z) else y(1))
                elif l: u = (6 if mass(x+2, z) else 18, min(y(-1), 7) if mass(x+2, z) else y(-1))
                elif r2: u = (1, y(2))
                elif l2: u = (19, y(-2))
            if u: L[0][z, x] = kit.n(0, *u)
    for z in range(H):                                                                                 # weeds and cracks, whole
        for x in range(W):
            if rng.random() < .07:
                a, b, w = LITTER[rng.integers(len(LITTER))]
                if all(F(x+i, z) for i in range(w)):
                    for i in range(w): L[0][z, x+i] = kit.n(0, a+i, b)
    def stamp(l, x, z, sx, sz, w, h):
        for j in range(h):
            for i in range(w):
                if 0 <= x+i < W and 0 <= z+j < H and kit.n(l, sx+i, sz+j) & 4095: L[l][z+j, x+i] = kit.n(l, sx+i, sz+j)
    def bars(x, z, w):                                                                                 # base row z; one door in the middle
        for i in range(-1, w+1):
            c = 8 if i == -1 else 12 if i == w else 10 if i in ((w-1)//2, w//2) else 9 if i < w//2 else 11      # an even gate has two doors
            if i in (-1, w) and not F(x+i, z):
                for j in range(3): L[0][z-2+j, x+i] = kit.n(0, 8 if i < 0 else 6, 8+j)                 # bars always meet a pier
            for j in range(3): L[2][z-2+j, x+i] = kit.n(2, c, 8+j)
    for x, z in p.cellrooms:
        bars(x, z+3, 3); s = [(3, 7), (10, 7), (15, 7)][(x//6) % 3]
        for j in range(2):
            for i in range(2): L[0][z+j, x+(1 if (x//6) % 2 else 0)+i] = kit.n(0, s[0]+i, s[1]+j)
    lit = []
    def torch(x, z):                                                                                   # x, base row of the wall
        L[2][z-2, x], L[2][z-1, x] = kit.n(2, 7, 8), kit.n(2, 7, 9); stamp(1, x-2, z-3, 5, 7, 5, 6); lit.append((x, z))
    for z in range(H):
        x = 0
        while x < W:
            j = x
            while j < W and k[z, j] == 1: j += 1
            if j > x:
                span = j-x; at = [x+1] if span == 3 and F(x-1, z) and F(x+3, z) else [] if span < 5 else [x+span//2] if span < 11 else [x+2+(span-5)*i//((span-5)//7+1) for i in range((span-5)//7+2)] if span > 12 else [x+2, j-3]
                for t in at:
                    if not L[2][z-1, t]: torch(t, z)
            x = max(j, x+1)
    return L, bars, k
