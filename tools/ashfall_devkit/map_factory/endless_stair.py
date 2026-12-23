#!/usr/bin/env python3
"""The Endless Stair: ten ledges down a shaft from the Tunnel Ruins to Nereth, one place so that the light can fade with
every step (scene/endless_stair.inc). The rock, floor and crystals are pieces of the Lost Age's crystal chamber (map 087);
its stone is the same rock before the crystal reaches it. The balcony at the foot looks out on Nereth's sea and moon."""
import colorsys, copy, random, sys
import numpy as np
from PIL import Image
from tla_pieces import Canvas, Source, pack
from tla_import import MAPS
from nereth_backdrop import view

W, H, PITCH = 30, 62, 5
# row, first and last column of each ledge; column of the stair down from it (two squares wide)
LEDGES = [(3, 8, 19), (8, 12, 24), (13, 6, 18), (18, 10, 22), (23, 5, 14), (28, 9, 23), (33, 15, 25), (38, 8, 20), (43, 4, 15), (48, 3, 13)]
STAIRS = [17, 13, 15, 11, 12, 20, 17, 10, 6, 4]
BALCONY = (59, 3, 29)          # to the map's edge: the way out
VISTA = (8, 52, 16, 7)


def recoloured(s, n, amount):
    """The same pieces in stone: how much of the violet is gone, 1 for all of it."""
    c = copy.copy(s); c.n, c.seen = n, {}
    out = np.array(s.colours, float)
    light = (out*[.35, .45, .2]).sum(-1, keepdims=True)
    c.colours = np.clip(out*(1-amount)+light*np.array([1.08, 1.0, .80])*amount, 0, 248).astype(int) & 0xf8
    return c


class Picture:
    """The view, in two palette rows of its own: one for the moon and one for all the rest."""
    def __init__(self, im):
        self.n, a = 2000, np.asarray(im)
        h, w = a.shape[0]//8, a.shape[1]//8
        self.moon = np.zeros((h, w), bool); self.moon[4:9, 16:22] = True
        self.colours, self.px = [], np.zeros(a.shape[:2], np.uint8)
        for want in (True, False):
            tiles = [(z, x) for z in range(h) for x in range(w) if self.moon[z, x] == want]
            q = Image.fromarray(np.concatenate([a[z*8:z*8+8, x*8:x*8+8] for z, x in tiles])).quantize(15, method=Image.MEDIANCUT, dither=Image.Dither.NONE)
            p = q.getpalette()[:45]; self.colours.append([[0, 0, 0]]+[[v & 0xf8 for v in p[k*3:k*3+3]] for k in range(15)])
            for k, (z, x) in enumerate(tiles): self.px[z*8:z*8+8, x*8:x*8+8] = np.asarray(q)[k*8:k*8+8]+1

    def tile(self, x, z): return self.px[z*8:z*8+8, x*8:x*8+8].tobytes(), (self.n, 0 if self.moon[z, x] else 1)


def build():
    violet = Source(87); stone, half = recoloured(violet, 1087, 1), recoloured(violet, 1587, .5)
    c, r = Canvas(W, H), random.Random(23)
    c.event[:] = 255
    def rock(i): return stone if i < 4 else half if i < 6 else violet
    def square(s, x, z, to_x, to_z, layers=(0, 1)):
        if not (0 <= to_x < W and 0 <= to_z < H): return
        for l in layers:
            for j in (0, 1):
                for k in (0, 1):
                    t = s.tile(l, x*2+k, z*2+j)
                    if t or l == 0: c.tiles[l][to_z*2+j, to_x*2+k] = t
    def cliff(s, x, z, rows, kind, end):
        """A face of rock from a ledge's edge: `rows` deep, and fading into the dark at its foot if `end`."""
        for k in range(rows): square(s, kind, 9 if k == 0 else 10, x, z+k)
        if end: square(s, kind, 11, x, z+rows, (0,)); square(s, kind, 12, x, z+rows+1, (0,))
    def steps(s, x, z, rows):
        key = s.tile(0, 24, 14) or s.tile(1, 24, 14); row = s.colours[key[1][1]]
        want = [(196, 170, 170), (164, 136, 140), (128, 100, 108), (72, 52, 70)] if s is violet else [(188, 182, 164), (152, 146, 130), (116, 110, 98), (60, 56, 52)]
        at = [1+int(((np.array(row[1:])-w)**2).sum(1).argmin()) for w in want]
        t = np.array([[at[q % 4]]*8 for q in range(8)], np.uint8).tobytes(), key[1]
        for j in range(rows*2):
            for k in range(4): c.tiles[0][z*2+j, x*2+k] = t; c.tiles[1][z*2+j, x*2+k] = None
        c.event[z:z+rows, x:x+2] = 0
    tops, faces = (10, 11, 13, 14), (8, 9, 15, 16)
    all_ledges = LEDGES+[BALCONY]
    for i, (z, a, b) in enumerate(all_ledges):
        s = rock(i); up = all_ledges[i-1] if i else None; down = all_ledges[i+1] if i+1 < len(all_ledges) else None
        for x in range(a, b+1):
            if i < 10 and not (up and up[1] <= x <= up[2]):
                for k in range(3): square(s, tops[(x+i) % 4], 3+k, x, z-3+k)
    for i, (z, a, b) in enumerate(all_ledges):
        s = rock(i); down = all_ledges[i+1] if i+1 < len(all_ledges) else None
        for x in range(a, b+1):
            square(s, tops[(x*3+i) % 4], 6, x, z); square(s, 10+(x+i) % 5, 7, x, z+1); kind = faces[(x*3+i) % 4]
            if i == 9: under = x <= 7
            else: under = down and down[1] <= x <= down[2]
            if under: cliff(s, x, z+2, down[0]-z-2, kind, False)
            else: cliff(s, x, z+2, 1+(r.random() < .5)+(x % 5 == i % 5), kind, True) if z+5 < H else cliff(s, x, z+2, 1, kind, False)
        for x, e in ((a-1, 3), (b+1, 21)):
            if x >= W: continue
            for k in (0, 1):
                if all(c.tiles[l][(z+k)*2, x*2+1] is None and c.tiles[l][(z+k)*2, x*2] is None for l in (0, 1)): square(s, e, 13+k, x, z+k)
        c.event[z:z+2, a:b+1] = 0
    for i, x in enumerate(STAIRS):
        z = LEDGES[i][0]+2; steps(rock(i), x, z, all_ledges[i+1][0]-z)
    # crystals, few at first, and never where one must walk
    plants = [(8, 7), (9, 7), (17, 7), (18, 9), (19, 10), (6, 10), (6, 17), (18, 17), (8, 20), (17, 20)]
    for i, n in ((4, 1), (5, 3), (6, 4), (7, 5), (8, 5), (9, 4)):
        z, a, b = LEDGES[i]; busy = {STAIRS[i], STAIRS[i]+1, STAIRS[i-1], STAIRS[i-1]+1}
        free = [x for x in range(a, b+1) if x not in busy]
        for x in r.sample(free, min(n, len(free))):
            square(violet if i > 5 else half, *r.choice(plants), x, z)
            c.event[z, x] = 255
    # the first sight of Nereth
    v = Picture(view(VISTA[3]*16))
    x0, z0, w, h = VISTA
    for j in range(h*2):
        for k in range(w*2): c.tiles[0][z0*2+j, x0*2+k] = v.tile(k, j); c.tiles[1][z0*2+j, x0*2+k] = None
    for x in range(x0, x0+w):                       # seen from under the last of the rock
        kind = faces[(x*3) % 4]
        if x > 13:
            square(violet, kind, 10, x, z0-3); square(violet, kind, 10, x, z0-2); square(violet, kind, 11, x, z0-1)
        deep = (x*5) % 3 == 0
        for j in range(2 if deep else 1):
            for l in (0, 1):
                for a in (0, 1):
                    for k in (0, 1):
                        t = violet.tile(l, kind*2+k, (12 if j == deep else 11)*2+a) if deep or j == 0 else None
                        if t:                      # its dark foot is a gap here, with the sky behind it
                            p = np.frombuffer(t[0], np.uint8); lit = np.array(violet.colours[t[1][1]]).sum(1) > 170
                            c.tiles[1][(z0+j)*2+a, x*2+k] = np.where(lit[p], p, 0).astype(np.uint8).tobytes(), t[1]
    for z in range(z0-3, BALCONY[0]):
        square(violet, 10 if z % 2 else 14, 10, x0+w, z); square(violet, 14 if z % 2 else 10, 10, x0+w+1, z)
    # the crack above and the way out below
    c.event[2, 12] = 1; c.event[3, 12] = 0
    c.event[59:61, 28:30] = 2
    # what the brothers left: a tally, a lamp (a sprite) and an arrow, scratched in the rock behind the ledges
    def scratch(s, x, z, rows):
        for j, k in np.ndindex(2, 2):
            for l in (1, 0):
                t = c.tiles[l][z*2+j, x*2+k]
                if t: break
            p = np.frombuffer(t[0], np.uint8).reshape(8, 8).copy(); row = np.array(s.colours[t[1][1]]).sum(1); row[0] = 0
            for y in range(8):
                for i in range(8):
                    if rows[j*8+y][k*8+i] == '#': p[y, i] = row.argmax()
            c.tiles[l][z*2+j, x*2+k] = p.tobytes(), t[1]
    tally = ['................', '................', '.#..#..#..#.....', '.#..#..#..#.#...', '.#..#..#..##....', '.#..#..#.##.....', '.#..#..##.#.....', '.#..#.##..#.....',
             '.#.##..#..#.....', '................', '...#..#..#..#...', '...#..#..#..#...', '...#..#..#..#...', '...#..#.........', '................', '................']
    arrow = ['................', '..##.#..#.##....', '................', '..#.##.#..#.#...', '................', '......##........', '......##........', '......##........',
             '......##........', '......##........', '...##.##.##.....', '....######......', '.....####.......', '......##........', '................', '................']
    scratch(stone, 8, 12, tally); glow = violet.tile(1, 16, 14)[1]; ink = 1+int(np.array(violet.colours[glow[1]])[1:].sum(1).argmax())
    for j, k in np.ndindex(2, 2):                # on the crystals' own layer, so that it shines with them
        p = np.array([[ink if arrow[j*8+y][k*8+i] == '#' else 0 for i in range(8)] for y in range(8)], np.uint8)
        if p.any(): c.tiles[1][84+j, 10+k] = p.tobytes(), glow
    c.event[12, 8], c.event[42, 5] = 50, 52
    c.shape[12][8] = c.shape[42][5] = (0, 4, 0, 0)     # readable walls: solid by their height, not by the wall mark
    c.event[25, 12:14] = 60; c.event[30, 20:22] = 61; c.event[59:61, 9] = 62
    return c, [stone, half, v, violet]


def preview(c, sources, path, z=2):
    colours = {s.n: s.colours for s in sources}; o = np.zeros((c.h*16, c.w*16, 3), np.uint8)
    for l in (0, 1):
        for y in range(c.h*2):
            for x in range(c.w*2):
                t = c.tiles[l][y, x]
                if t:
                    p = np.frombuffer(t[0], np.uint8).reshape(8, 8); row = np.array(colours[t[1][0]][t[1][1]], np.uint8); q = o[y*8:y*8+8, x*8:x*8+8]; q[p > 0] = row[p[p > 0]]
    Image.fromarray(o).resize((c.w*16*z, c.h*16*z), 0).save(path)


if __name__ == '__main__':
    c, sources = build()
    if sys.argv[1:]: preview(c, sources, sys.argv[1], 1)
    else: print(pack(c, 'fab_endless_stair', 'Field_FabEndlessStair', 'Our own place from Lost Age pieces: tools/ashfall_devkit/map_factory/endless_stair.py', sources,
                     anims='games/tbs/src/map/map_037/tileset_anims.script.lz'))
