"""Nythera's facility, composed from the original game's Mercury Lighthouse (map rows 0x38-0x3a, tileset 43): causeway, pipe gallery, spillway falls, receiver.
Every square is copied from those floors. Jezera's reveal (nythera_reveal.inc) keeps its coordinates: the receiver's floor stays open over x 12-20, z 9-20.
  nythera_lighthouse.py --png DIR   draw the rooms      --write   install maps, save-safety bitmaps and nythera_gates.inc"""
import argparse, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics')]
import viewer
HALL, POOLS, PIPES, FALLS = 0x38, 0x39, 0x3a, 0x3b; TONES = ((FALLS, 5, 20), (HALL, 31, 22), (POOLS, 3, 5)); MASK = 4095

class Room:
    def __init__(s, K, W, H): s.K, s.W, s.H = K, W, H; s.L = np.zeros((3, H, W), int); s.pri = np.zeros((H, W), int); s.B = np.full((H, W), 255); s.S = np.zeros((H, W), int); s.gates = {}; s.plain = set(); s.lit = set(); s.slide = set(); s.starts = []; s.tracks = []; s.wet = set()
    def put(s, x, z, r, sx, sz, ls=(0, 1, 2)):
        if not (0 <= x < s.W and 0 <= z < s.H): return
        for l in ls: s.L[l, z, x] = s.K.word(r, l, sx, sz)
        if 0 in ls: s.pri[z, x] = s.K.pri(r, sx, sz)
    def take(s, x, z, r, cols, rows, ls=(0, 1, 2)):
        for j, sz in enumerate(rows):
            for i, sx in enumerate(cols): s.put(x+i, z+j, r, sx, sz, ls)
    def open(s, x0, z0, x1, z1, v=0): s.B[z0:z1+1, x0:x1+1] = v
    def floor(s, x0, z0, x1, z1):
        for z in range(z0, z1+1):
            for x in range(x0, x1+1): s.L[1:, z, x] = 0; s.plain.add((x, z)); s.lit.discard((x, z))
        s.open(x0, z0, x1, z1)
    def light(s, x0, z0, x1, z1): s.lit |= {(x, z) for x in range(x0, x1+1) for z in range(z0, z1+1)}
    def done(s):
        """plain floor fades from bright beside water and rims to dull; the dark outside is filled"""
        for x, z in s.plain:
            if s.L[0, z, x]: continue
            q = min(((x-a)**2+(z-b)**2 for a, b in s.lit), default=99); m, a, b = TONES[0 if q < 4 else 1 if q < 17 else 2]; s.put(x, z, m, a+x % 2, b+z % 2, (0,))
        for z in range(s.H):
            for x in range(s.W):
                if not s.L[:, z, x].any(): s.put(x, z, HALL, 2, 1)
                if s.B[z, x] == 255 and s.pri[z, x] == 1: pass
        return s
    def shut(s, x, z): return s.take(x-1, z-1, PIPES, (8, 9, 10), (7, 8))
    def grate(s, x0, z0, x1, z1):
        """grating over water, x0..x1 by z0..z1, with its bright rim around it"""
        for x in range(x0, x1+1):
            for z in range(z0, z1+1): s.put(x, z, HALL, 9+x % 2, 55+z % 2, (0,))
            s.put(x, z0-1, PIPES, 12, 30, (0,)); s.put(x, z1+1, HALL, 10+x % 4, 57, (0,))
        for z in range(z0, z1+1): s.put(x0-1, z, PIPES, 9, 32, (0,)); s.put(x1+1, z, HALL, 18, 35, (0,))
        s.light(x0-1, z0-1, x1+1, z1+1)
        s.put(x0-1, z0-1, PIPES, 9, 30, (0,)); s.put(x1+1, z0-1, HALL, 18, 32, (0,)); s.put(x0-1, z1+1, PIPES, 9, 34, (0,)); s.put(x1+1, z1+1, PIPES, 13, 34, (0,))
    def pipe(s, pts, wall=False, tip=False):
        """a pipe through the points; wall: starts in the north wall; tip: ends in a nozzle"""
        cells = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            dx, dz = np.sign(b[0]-a[0]), np.sign(b[1]-a[1])
            while cells[-1] != tuple(b): cells.append((cells[-1][0]+int(dx), cells[-1][1]+int(dz)))
        for i, (x, z) in enumerate(cells):
            n = {(cells[j][0]-x, cells[j][1]-z) for j in (i-1, i+1) if 0 <= j < len(cells)}; u, d, l, r = (0, -1), (0, 1), (-1, 0), (1, 0); s.B[z, x] = 255
            if i == len(cells)-1 and tip:
                if n == {r}: s.put(x, z, PIPES, 19, 49, (1,))
                elif n == {l}: s.put(x, z, PIPES, 10, 38, (1,))
                elif n == {u}: s.put(x, z, PIPES, 22, 41, (1,))
                elif n == {d}: s.put(x, z, PIPES, 6, 35, (1,))
            elif n <= {u, d}: s.put(x, z, PIPES, 18, 28 if wall and i == 0 else 34+z % 2, (1,))
            elif n <= {l, r}: s.put(x, z, PIPES, 15+x % 2, 39, (0,))
            else: s.put(x, z, PIPES, *{frozenset((u, r)): (5, 30), frozenset((l, d)): (7, 30), frozenset((u, l)): (17, 32), frozenset((r, d)): (14, 32)}[frozenset(n)], (1,))
    def arch(s, x, z): s.take(x-1, z-2, PIPES, (6, 7, 8), (26, 27, 28)); s.B[z, x] = 0
    def nearside(s):
        """nothing in these rooms hangs over the floor, so whoever stands on it is in front (pipes and jets were drawn over Isaac and the stones, a pool's edge over the orb)"""
        s.pri[:] = 1
        for g in s.gates.values():
            for q in g: q[6][:] = 1
    def trim(s, xl, xr, top, rows, like):
        """the wall ends at its own corner: stubs of the next room's brick stood out into the dark at both sides"""
        for x, o in ((xl, xl-1), (xr, xr+1)):
            for i, z in enumerate(rows): s.L[0, z, x] = 0; s.L[1, z, x] = s.L[1, like+i % 2, x]
            for c in (x, o): s.L[:, top, c] = s.L[:, -1, 0]
    def orb(s, x, z):
        """the great orb is wide: the squares its foot covers are solid, and so are those where a person would vanish behind it; it is used from the front and never stood on"""
        for c in ((x-1, z), (x+1, z), *((a, b) for a in (x-1, x, x+1) for b in (z-1, z-2))): s.B[c[1], c[0]] = 255
    def solid(s, x0, z0, x1, z1): s.B[z0:z1+1, x0:x1+1] = 255
    def track(s, cells):
        """a dotted track one square wide, from quarters of the original's own; the last square is the socket. A pushed stone reads the overhead layer, which is wall everywhere but here"""
        cs = set(cells)
        for x, z in cells[:-1]:
            q = []
            for i in range(4):
                a, b = (x+(1 if i & 1 else -1), z) in cs, (x, z+(1 if i & 2 else -1)) in cs; low, right = i >> 1, i & 1
                src = ((13, 15) if right else (5, 15)) if low and not a and not b else (13, 11) if not a and not b else (5, 13) if not a else (7, 14+low) if not b else (7, 15-low)
                q.append(s.K.quad(PIPES, 0, *src, i))
            s.L[0, z, x] = s.K.add(tuple(q))
        s.put(*cells[-1], PIPES, 5, 11, (0,)); s.slide |= cs; s.starts.append(cells[0]); s.tracks.append(list(cells))
    def jet(s, name, x, z, w, right):
        """a leaking nozzle at (x, z) and its water, w squares long: solid while it runs; the shut nozzle and dry floor are kept for the gate"""
        cells = [(x+i, z) if right else (x-i, z) for i in range(w+1)]; lo = min(c[0] for c in cells)
        s.put(x, z, PIPES, *((12, 61) if right else (14, 58)), (1,)); s.B[z, x] = 255; s.gate(name, lo, z, w+1, 1, (0, 1))
        for i, (a, b) in enumerate(cells): s.put(a, b, PIPES, *(((12, 60) if i == 0 else (14, 60) if i == w else (13, 60)) if right else ((14, 59) if i == 0 else (12, 59) if i == w else (13, 59))), (1,)); s.B[b, a] = 255
        s.wet |= set(cells[1:])
    def gate(s, name, x, z, w, h, ls):
        """keep these squares as they are now, to be copied in when the way opens"""
        s.gates[name] = [(x, z, w, h, l, s.L[l, z:z+h, x:x+w].copy(), s.pri[z:z+h, x:x+w].copy(), s.B[z:z+h, x:x+w].copy()) for l in ls]

class Kit:
    def __init__(s, P): s.d = {r: P.load(r) for r in (HALL, POOLS, PIPES, FALLS)}; s.mt = [(0, 0, 0, 0)]; s.ix = {}
    def raw(s, r, l, x, z): d = s.d[r]; o = d['layers'][l]; return d['cells'][(z+o[1]//2)*128+x+o[0]//2][0]
    def word(s, r, l, x, z):
        w = s.raw(r, l, x, z) & MASK
        if not w: return 0
        q = tuple(s.d[r]['mt'][w])
        if q not in s.ix: s.ix[q] = len(s.mt); s.mt.append(q)
        return s.ix[q]
    def add(s, q):
        if q not in s.ix: s.ix[q] = len(s.mt); s.mt.append(q)
        return s.ix[q]
    def quad(s, r, l, x, z, i): return s.d[r]['mt'][s.raw(r, l, x, z) & MASK][i]
    def pri(s, r, x, z): return s.raw(r, 0, x, z) >> 14 & 3

def access(K):
    """the way in: a landing, two walks round a middle pool, a cross-walk with gratings over the water, and one causeway up to the three carved faces"""
    m = Room(K, 29, 27); rows = [1, 2, 3, 4, 5, 6, 7]+[8, 9, 10, 11]*4+[17, 18, 19]; m.take(8, 0, HALL, range(2, 15), rows); m.open(13, 6, 15, 12)
    for x in (10, 11, 12, 16, 17, 18): m.put(x, 23, HALL, x-6, 15)
    def across(z0, z1):
        """floor from wall to wall, with the pool's rim along its far side"""
        for z in range(z0, z1+1): m.put(9, z, HALL, 5, 56, (0, 1)); m.put(19, z, HALL, 23, 56, (0, 1))
        m.L[0, z0:z1+1, 10:19] = 0; m.floor(10, z0, 18, z1)
        for x in (10, 11, 12, 16, 17, 18) if z0 < 20 else range(13, 16): m.put(x, z0, HALL, 36+x % 4, 41, (0,))
    across(13, 17); across(21, 23)
    for z in range(18, 21):                                               # the two walks, and the pool between them
        m.put(9, z, HALL, 5, 56, (0, 1)); m.put(19, z, HALL, 23, 56, (0, 1)); m.L[0, z, [10, 11, 17, 18]] = 0; m.floor(10, z, 11, z); m.floor(17, z, 18, z); m.put(12, z, HALL, 9, 8+z % 4); m.put(16, z, HALL, 7, 8+z % 4); m.open(12, z, 12, z); m.open(16, z, 16, z)
        for x in (13, 14, 15): m.put(x, z, *((HALL, 36, 38) if z == 18 else (HALL, 4+x % 3, 10+z % 2))); m.solid(x, z, x, z)
    m.put(14, 19, HALL, 5, 8); m.put(14, 20, HALL, 5, 9)
    m.grate(11, 15, 12, 16); m.grate(16, 15, 17, 16); m.light(10, 13, 18, 13); m.light(12, 18, 16, 20); m.light(13, 21, 15, 21)
    m.B[24, 14] = 1; m.B[5, 14] = 2; m.done(); m.trim(9, 19, 1, (2, 3, 4), 5); m.nearside(); return m
def reflection(K):
    """pipe gallery: the way winds between the pipes, past the stone's socket, to a sealed arch"""
    m = Room(K, 32, 27); m.take(3, 0, PIPES, range(3, 30), range(26, 53)); m.take(0, 0, PIPES, (29,)*3, range(26, 53))
    for x in (6, 7, 8): m.take(x, 0, PIPES, (9+x % 2,), (26, 27, 28))
    for z in range(16, 22): m.put(3, z, PIPES, 3, 38); m.take(4, z, PIPES, (4, 5, 6), (38,))
    m.L[0, 3:25, 4:28] = 0; m.floor(4, 3, 27, 24); m.L[1:, 2, 4:28] = 0; m.L[1, 1, 4:28] = 0; m.take(4, 0, PIPES, range(4, 6), (26, 27, 28), (0,))
    for x in range(9, 28): m.put(x, 2, PIPES, 10 if x in (11, 17, 18, 20, 21) else x, 28, (0,))
    for x in (13, 14, 23): m.put(x, 25, PIPES, 15+x % 2, 51)
    m.arch(22, 2)
    m.grate(6, 7, 8, 9); m.grate(13, 6, 15, 8); m.grate(24, 13, 26, 17)
    m.pipe([(13, 24), (13, 17), (8, 17)]); m.pipe([(10, 2), (10, 13), (18, 13), (18, 20)], wall=True); m.put(18, 20, PIPES, 17, 32, (1,)); m.pipe([(22, 24), (22, 8), (25, 8)], tip=True); m.pipe([(19, 2), (19, 4)], wall=True); m.put(19, 4, PIPES, 5, 30, (1,))
    m.take(14, 2, PIPES, (11,), (28, 29, 30, 31), (1,)); m.solid(14, 3, 14, 5); m.B[21, 25] = 100; m.chests = [(25, 21, 100)]
    for x, z in ((6, 19), (16, 18), (22, 5), (25, 21)): m.light(x-1, z-1, x+1, z+1)
    m.light(21, 2, 23, 2); m.B[25, 9] = 1; m.B[2, 22] = 2; m.done()
    m.track([(7, 20), (6, 20), (6, 19), (6, 18), (6, 17)]); m.track([(15, 17), (15, 18), (16, 18), (16, 19), (16, 20)]); m.track([(23, 6), (22, 6), (21, 6), (21, 5), (21, 4)])
    m.jet('leak1', 7, 17, 3, False); m.jet('leak2', 17, 20, 3, False); m.jet('leak3', 20, 4, 7, True)
    m.gate('reflection', 21, 0, 3, 3, (0, 1)); m.take(21, 0, PIPES, (8, 9, 10), (6, 7, 8)); m.B[2, 22] = 255
    m.nearside(); return m
def spillway_rim(K, m):
    """Finish the two lower basin edges, copying only art on blocked water."""
    left = K.mt[int(m.L[0, 12, 17])]
    right = K.mt[int(m.L[0, 12, 11])]
    north = K.mt[int(m.L[0, 11, 6])]
    for z in range(12, 20):
        for x in (*range(6, 11), *range(18, 23)):
            rim = {}
            if z == 19:
                rim.update({2: north[2] ^ 2048, 3: north[3] ^ 2048})
            if x == 6:
                rim.update({0: left[1], 2: left[3]})
            elif x == 22:
                rim.update({1: right[0], 3: right[2]})
            if not rim:
                continue
            assert m.B[z, x] == 255
            ground = list(K.mt[int(m.L[0, z, x])])
            overlay = list(K.mt[int(m.L[1, z, x])])
            for i, word in rim.items():
                ground[i] = word
                overlay[i] = 0
            m.L[0, z, x] = K.add(tuple(ground))
            m.L[1, z, x] = K.add(tuple(overlay))

def spillway(K):
    """three falls over a grating, two pools below them, and the control between; it stops the fall beside the door, the others run on"""
    m = Room(K, 29, 24); rows = [48, 49, 50, 51, 52, 53, 54, 55, 56, 57]; m.take(4, 0, HALL, range(4, 25), rows); m.light(6, 9, 22, 9); m.floor(6, 10, 22, 11); m.open(6, 6, 22, 9)
    for z in range(10, 12): m.put(5, z, HALL, 5, 56, (0, 1)); m.put(23, z, HALL, 23, 56, (0, 1))
    left, right = (3, 4, 4, 5, 5, 6), (10, 11, 11, 12, 12, 13)
    for j, sz in enumerate([7, 10, 14, 11, 10, 14, 10, 15, 18, 19]):
        z = 12+j; pick = lambda sx: 4 if sx == 5 and sz in (8, 12, 16) else sx
        for i, sx in enumerate(left): m.put(5+i, z, HALL, sx, sz)
        for i, sx in enumerate(right): m.put(18+i, z, HALL, sx, sz)
        for i, sx in enumerate((7, 8, 8, 8, 8, 8, 9)): m.put(11+i, z, HALL, sx if sz < 18 else (6, 6, 7, 8, 9, 10, 10)[i], sz)
    for x in range(6, 23):
        if x < 11 or x > 17: m.put(x, 11, POOLS, 15, 21, (0,)); 
    m.open(11, 12, 17, 19); m.light(6, 11, 22, 11); m.B[20, 14] = 1; m.B[5, 21] = 2; m.orb(14, 11); m.done(); spillway_rim(K, m)
    m.L[0, 2:4, 5] = m.L[0, 2:4, 23] = 0; m.L[1, 2:4, 5], m.L[1, 2:4, 23] = m.L[1, 5:7, 5], m.L[1, 5:7, 23]; m.L[:, 1, [4, 5, 23, 24]] = m.L[:, 0, :1]                             # stubs of the next room's brick
    m.L[1, 5, 20] = 0; m.gate('door', 20, 3, 3, 3, (0, 1)); m.shut(21, 5); m.B[5, 21] = 255; keep = m.L[:, 1:7, 16:21].copy(), m.pri[1:7, 16:21].copy()
    m.take(17, 1, HALL, (6, 7, 8), (49, 50, 51, 52, 53)); m.put(16, 5, HALL, 9, 32, (0,))                        # the fall beside the door shut: the carved face it ran down, and none of its spray left behind
    for x in range(16, 21): m.put(x, 6, HALL, x, 55, (0,))
    for z in (5, 6):
        m.L[1, z, 17:21] = 0; q = K.mt[m.L[1, z, 16]]; m.L[1, z, 16] = K.add((q[0], 0, q[2], 0))
    m.gate('falls', 16, 1, 4, 6, (0, 1)); m.gate('spray', 20, 6, 1, 1, (0, 1)); m.L[:, 1:7, 16:21], m.pri[1:7, 16:21] = keep; m.nearside(); return m
def receiver(K):
    """the listener over her pool; the orb and guardian before it; open floor for all that follows"""
    m = Room(K, 33, 24); rows = [27, 28, 29, 30, 31, 32, 33, 36, 38]+[38]*11+[39, 40, 41, 42]; m.take(8, 0, HALL, range(4, 21), rows); m.light(10, 8, 22, 8); m.light(14, 20, 18, 20)
    for z in (7, 8): m.put(16, z, HALL, 11, rows[z])
    for z in range(9, 20): m.put(9, z, HALL, 5, 35, (0, 1)); m.put(23, z, HALL, 19, 35, (0, 1))
    m.L[0, 9:20, 10:23] = 0; m.floor(10, 9, 22, 19); m.open(10, 5, 10, 8); m.open(22, 5, 22, 8); m.open(10, 8, 22, 8); m.open(11, 5, 12, 5); m.open(20, 5, 21, 5); m.open(14, 20, 18, 21)
    for x in (10, 20):                                                                       # two sealed doors led nowhere: carved faces
        m.take(x, 0, HALL, (6, 7, 8), (49, 50, 51, 52, 53)); m.L[1, 4, x:x+3] = 0
    m.grate(11, 13, 12, 17); m.grate(20, 13, 21, 17); m.B[22, 16] = 1; m.orb(16, 9); m.done(); m.trim(9, 23, 0, (1, 2, 3), 5); m.nearside(); return m
ROOMS = dict(access=access, reflection=reflection, spillway=spillway, receiver=receiver)

def opened(K, m):
    import copy; n = copy.deepcopy(m)
    for g in m.gates.values():
        for x, z, w, h, l, a, p, b in g: n.L[l, z:z+h, x:x+w] = a; n.B[z:z+h, x:x+w] = b
    return n
def draw(K, m):
    d = K.d[HALL]; pal = np.array(d['palette']).reshape(-1, 16, 3).astype(np.uint8); im = Image.new('RGBA', (m.W*16, m.H*16), (0, 0, 0, 255)); glow = np.zeros((m.H*16, m.W*16, 3), int)
    for l in range(3):
        for z in range(m.H):
            for x in range(m.W):
                w = m.L[l, z, x]
                if not w: continue
                t = np.zeros((16, 16, 4), np.uint8)
                for q, e in enumerate(K.mt[w]): p = np.array(viewer.tile_pixels(d['art'], d['header'][7+l]*512+(e & 1023), e)).reshape(8, 8); t[q//2*8:q//2*8+8, q % 2*8:q % 2*8+8] = np.dstack([pal[e >> 12][p], (p > 0)*255])
                if l == 2: glow[z*16:z*16+16, x*16:x*16+16] = t[..., :3]*(t[..., 3:] > 0); continue
                im.alpha_composite(Image.fromarray(t, 'RGBA'), (x*16, z*16))
    return Image.fromarray((np.array(im)[..., :3]+glow*3//10).clip(0, 255).astype(np.uint8))
def write(K, rooms):
    base = ROOT/'games/tbs/src/map'; bits = ['/* Generated by nythera_lighthouse.py: squares of the rebuilt facility a kept position may stand on. */\n']; code = ['/* Generated by nythera_lighthouse.py: the sealed arches and the stopped falls. Grid cells. */\n']
    for n, m in rooms.items():
        f = base/f'fab_nythera_{n}'; used = sorted({int(v) for v in m.L.ravel()} | {int(v) for g in m.gates.values() for q in g for v in q[5].ravel()} | {0}); ix = {v: i for i, v in enumerate(used)}; W, H = m.W, m.H; g = [[(0, 255, 0)]*128 for _ in range(128)]
        for z in range(H):
            for x in range(W): g[z][x] = (int(m.pri[z, x]) << 14 | ix[int(m.L[0, z, x])], int(m.B[z, x]), 0); g[z][W+x] = (ix[int(m.L[1, z, x])], 0, 0); g[H+z][x] = (ix[int(m.L[2, z, x])], 255 if m.slide and (x, z) not in m.slide else 0, 0)
        sx, sz = W+1, H+1; lines = {}
        for name, q in m.gates.items():
            for x, z, w, h, l, a, p, b in q:
                for j in range(h):
                    for i in range(w): g[sz+j][sx+i] = (ix[int(a[j, i])] | (int(p[j, i]) << 14 if l == 0 else 0), int(b[j, i]) if l == 0 else 0, 0)
                lines.setdefault(name if name.startswith('leak') else n, []).append('    MapGrid_CopyCells(%d, %d, %d, %d, %d, %d);\n' % (sx, sz, w, h, x+(W if l == 1 else 0), z)); sz += h+1
        for k, v in lines.items(): code.append('static void Northroad_%s(void) {\n%s}\n' % ('Seal'+k.capitalize() if k.startswith('leak') else 'Open%sGate' % k.capitalize(), ''.join(v)))
        N = re.search(r'\.global (Field_FabNythera\w+?)\n', (f/'map.s').read_text()).group(1); L = '.L'+N; q = f'games/tbs/src/map/fab_nythera_{n}'; blob = lambda tag, file: f'{L}_{tag}:\n\t.incbin "{q}/{file}"\n\t.balign 4, 0\n'
        old = (f/'map.s').read_text(); tail = old[old.index(f'\t.global {N}_Palette'):]
        (f/'map.s').write_text('\t.include "games/tbs/src/map/map.inc"\n\t.section .rodata\n\t.balign 4\n@ Generated by tools/ashfall_devkit/map_factory/nythera_lighthouse.py; tileset 43 (maps.c).\n'+f'\t.global {N}\n{N}:\n\tmap_header 0, 0, {W*2}, {H*2}, 3, 1, 1, 0, 2, 2, 0, 0\n'
            +''.join(f'\tmap_layer {a}, {b}, 16, 16, 0, 0, 255, 255\n' for a, b in ((0, 0), (W*2, 0), (0, H*2)))+''.join(f'\tmap_offset {N}, {L}_{k}\n' for k in ('METATILES', 'SHAPES', 'GRID', 'ANIMATION', 'BLEND', 'MARKERS'))
            +blob('METATILES', 'metatiles.delta1.lz')+blob('SHAPES', 'shapes.table.lz')+blob('GRID', 'map.grid.lz')+blob('ANIMATION', 'tileset_anims.script.lz')+blob('BLEND', 'blend.script.lz')+f'{L}_MARKERS:\n'+''.join('\ttreasure_spot %d, %d, %d\n' % c for c in getattr(m, 'chests', ()))+'\ttreasure_spots_end\n\t.balign 4, 0\n'+tail)
        (f/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in K.mt[u])+'\n' for u in used)); (f/'shapes.tsv').write_text((f/'shapes.tsv').read_text().splitlines()[0]+'\n0\t0\t0\t0\n')
        (f/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % c for c in r)+'\n' for r in g)); d = K.d[HALL]; (f/'tileset_anims.tsv').write_text(d['animText']); (f/'blend.tsv').write_text(d['blendText'])
        s = (W+7)//8; bits.append('static const u8 sNythera%sWalkable[%d][%d] = {\n' % (n.capitalize(), H, s)+''.join('    {'+', '.join('0x%02x' % sum(int((m.B[z, x] == 0 or (x, z) in m.wet) and (x, z) not in m.starts) << i for i, x in enumerate(range(k*8, min(k*8+8, W)))) for k in range(s))+'},\n' for z in range(H))+'};\n')
    S = ROOT/'games/tbs/src/scene'; (S/'nythera_facility_walkable.inc').write_text(''.join(bits)); (S/'nythera_gates.inc').write_text(''.join(code))
def moonstone(c):
    """Nythera's own stone (the author: it still wore Mercury Lighthouse's green). Greens and teals become moon-silver with indigo shadows, just as bright; the olive patches a dusky violet. Water, white and pipe stay."""
    import colorsys
    night = {(64, 0, 48): (16, 8, 40), (88, 40, 88): (40, 32, 80)}                             # the dark beyond the walls was maroon
    if tuple(c) in night: return night[tuple(c)]
    r, g, b = (v/255 for v in c); h, sat, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    if sat < .18 or not 70 < h < 188 or c == (0, 160, 0): return tuple(c)
    lum = .3*r+.59*g+.11*b; lum = lum*.94; hue = 262 if h < 128 and v < .8 else 236-14*lum; k = .16+.42*(1-lum); lo = colorsys.hsv_to_rgb(hue/360, k, 1); f = lum/(.3*lo[0]+.59*lo[1]+.11*lo[2])
    return tuple(min(248, int(round(q*f*255/8))*8) for q in lo)
def recolour(K):
    pal = [tuple(c) for c in K.d[HALL]['palette']]; new = [moonstone(c) if i//16 not in (6, 9, 10, 11, 12, 13) else c for i, c in enumerate(pal)]
    im = Image.new('P', (16, 14)); im.putpalette([v for c in new for v in c]+[0]*96); im.putdata(list(range(224)))
    for n in ROOMS: im.save(ROOT/f'games/tbs/src/map/fab_nythera_{n}/palette.png')
    return new
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); K = Kit(viewer.Project(str(ROOT))); rooms = {n: f(K) for n, f in ROOMS.items()}
    for n, m in rooms.items():
        if a.png: draw(K, m).save(f'{a.png}/{n}.png'); m.gates and draw(K, opened(K, m)).save(f'{a.png}/{n}_open.png')
        print(n, m.W, m.H, 'open squares', int((m.B == 0).sum()))
    if a.write: write(K, rooms); recolour(K)
