"""Dress a flat plan in the original lighthouses' stone (tileset 43, map rows 0x38-0x3b): a face three rows high to the north, thin bright rims at the sides and south.
Coordinates never move. Rims lie on the middle layer, so two rooms may stand one square apart. See observatory_hall.py."""
import numpy as np
import nythera_lighthouse as N
from nythera_lighthouse import HALL, POOLS, PIPES, FALLS, ROOT, viewer
FACE = (9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21)
class Stone(N.Room):
    def __init__(s, K, W, H, floor):
        super().__init__(K, W, H); s.f = set(floor); s.k = np.zeros((H, W), int)
        for x, z in s.f: s.B[z, x] = 0; s.plain.add((x, z))
        for x in range(W):
            for z in range(H-1, -1, -1):
                if (x, z) not in s.f: s.k[z, x] = 1 if (x, z+1) in s.f else s.k[z+1, x]+1 if z+1 < H and 0 < s.k[z+1, x] < 3 else 0
    def check(s): return sorted((x, z) for x, z in s.f if z and (x, z-1) not in s.f and any((x, z-j) in s.f for j in (2, 3)))
    def lay(s):
        F = lambda x, z: (x, z) in s.f; q = lambda x, z, i: s.K.quad(PIPES, 1, x, z, i); void = [s.K.quad(HALL, 1, 2, 1, i) for i in range(4)]
        body = lambda x, z: F(x, z) or (0 <= x < s.W and 0 <= z < s.H and s.k[z, x] > 0)
        for z in range(s.H):
            for x in range(s.W):
                if F(x, z): continue
                k = s.k[z, x]; m = list(void)
                if k: s.put(x, z, PIPES, FACE[x % len(FACE)], 29-k, (0, 1)); m = [0]*4 if k < 3 else list(s.K.mt[s.L[1, z, x]]) if s.L[1, z, x] else [0]*4
                if not k:                                                                              # outside: rims of whatever stands beside
                    l, r, u = body(x-1, z), body(x+1, z), F(x, z-1); top_l, top_r = l and s.k[z, x-1] == 3, r and s.k[z, x+1] == 3
                    if u: m = [q(15+x % 2, 51, i) for i in range(4)]
                    if r:
                        src = (3, 26) if top_r else (3, 30+z % 8)
                        for i in (1, 3): m[i] = q(*src, i)
                        if u: m[1] = q(8, 51, 1); m[3] = q(8, 51, 3)
                    if l:
                        src = (28, 26) if top_l else (28, 30+z % 8)
                        for i in (0, 2): m[i] = q(*src, i)
                        if u: m[0] = q(10, 51, 0); m[2] = q(10, 51, 2)
                    if not (l or r or u):
                        if F(x+1, z-1): m[1] = q(3, 51, 1); m[3] = q(3, 51, 3)
                        if F(x-1, z-1): m[0] = q(28, 51, 0); m[2] = q(28, 51, 2)
                    s.L[1, z, x] = s.K.add(tuple(m)); continue
                l, r, u = body(x-1, z), body(x+1, z), F(x, z-1)                                        # a face at the edge of its wall
                if u and k == 3: s.L[1, z, x] = s.K.add((q(15, 51, 0), q(15, 51, 1), 0, 0))
        return s
