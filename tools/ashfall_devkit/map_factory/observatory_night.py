"""The Observatory's stairs and summit under the hall's night colours (observatory_hall.py). Reads both maps as they stood at BASE and writes them finished.
Stairs: layout, heights, puzzle and donors unchanged; blue stone, gold instruments, and the raised floor's edges made to match what is drawn.
Summit: a night sky above the same dunes, the tower's stone in two depths, holes and loose stones cleared, and the whole terrace open.
A figure standing h pixels up is drawn h/16 squares north of its grid square: 'shown' below means that square.
Usage: observatory_night.py [--png DIR] [--write]"""
import argparse, colorsys, io, random, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; BASE = '8340251a'; MAPS = 'games/tbs/src/map/'; STAIRS, SUMMIT = 'fab_observatory_ascent', 'fab_observatory_desert_summit'
GOLDROW, FOOTROW, FARROW, SKYROW, INKROW = 3, 10, 11, 12, 13
def rgb(h, l, s): return tuple(min(248, int(round(v*31))*8) for v in colorsys.hls_to_rgb(h/360, min(1, max(0, l)), s))
def light(c): return (c[0]*.30+c[1]*.59+c[2]*.11)/255
class Map:
    """a map's own files at BASE: grid, squares, tile pictures and palette"""
    def __init__(s, name, W, H):
        s.name, s.W, s.H = name, W, H; get = lambda f: subprocess.run(['git', 'show', f'{BASE}:{MAPS}{name}/{f}'], cwd=ROOT, capture_output=True, check=True).stdout
        s.g = [[[int(v, 16) for v in c.split(':')] for c in l.split()] for l in get('map.txt').decode().splitlines()[1:]]; s.mt = [tuple(int(v, 0) for v in l.split()) for l in get('metatiles.tsv').decode().splitlines()[1:]]; s.at = {q: i for i, q in reversed(list(enumerate(s.mt)))}
        s.g = [r+[[0, 255, 0] for _ in range(128-len(r))] for r in s.g]+[[[0, 255, 0] for _ in range(128)] for _ in range(128-len(s.g))]
        sheets = [np.array(Image.open(io.BytesIO(get(f'tiles_{k}.png')))) for k in 'ab']; s.tiles = [a[i//32*8:i//32*8+8, i % 32*8:i % 32*8+8] & 15 for a in sheets for i in range(512)]; p = Image.open(io.BytesIO(get('palette.png'))); s.pal = np.array(p.getpalette()[:672]).reshape(14, 16, 3).astype(int); s.pal = s.pal//8*8
        s.o = ((0, 0), (W, 0), (0, H)); s.seen = {}; s.n = 0
    def cell(s, l, x, z): return s.g[z+s.o[l][1]][x+s.o[l][0]]
    def add(s, q):
        q = tuple(q)
        if q not in s.at: s.at[q] = len(s.mt); s.mt.append(q)
        return s.at[q]
    def quad(s, c): return s.mt[c[0] & 4095]
    def put(s, c, q): c[0] = (c[0] & 0xc000) | s.add(q)
    def repaint(s, c, frm, to): s.put(c, [(e & 0xfff) | to << 12 if e & 1023 and e >> 12 == frm else e for e in s.quad(c)])
    def pack(s):
        """keep only the tiles still in use, then take new ones behind them"""
        cells = [c for r in s.g for c in r]; used = sorted({c[0] & 4095 for c in cells}); num = {0: 0}; tiles = [s.tiles[0]]; new = []
        for w in used:
            q = []
            for e in s.mt[w]:
                i = e & 1023
                if i not in num: num[i] = len(tiles); tiles.append(s.tiles[i])
                q.append(e & 0xfc00 | num[i])
            new.append(tuple(q))
        ix = {w: i for i, w in enumerate(used)}; s.tiles = tiles; s.mt = new; s.at = {q: i for i, q in reversed(list(enumerate(new)))}
        for c in cells: c[0] = c[0] & 0xc000 | ix[c[0] & 4095]
        for i, t in enumerate(tiles):
            for f, v in ((0, t), (0x400, t[:, ::-1]), (0x800, t[::-1]), (0xc00, t[::-1, ::-1])): s.seen.setdefault(v.astype(np.uint8).tobytes(), i | f)
    def draw(s, a, row):
        """the square for a 16 by 16 picture in palette row"""
        q = []
        for k in range(4):
            t = a[k//2*8:k//2*8+8, k % 2*8:k % 2*8+8].astype(np.uint8)
            if not t.any(): q.append(0); continue
            if t.tobytes() not in s.seen:
                for f, v in ((0, t), (0x400, t[:, ::-1]), (0x800, t[::-1]), (0xc00, t[::-1, ::-1])): s.seen.setdefault(v.tobytes(), len(s.tiles) | f)
                s.tiles.append(t); assert len(s.tiles) <= 1024
            q.append(s.seen[t.tobytes()] | row << 12)
        return s.add(q)
    def image(s, scroll=True):
        im = np.zeros((s.H*16, s.W*16, 3), np.uint8)
        for l in sorted(range(3), key=lambda l: (-s.pri[l], l)):
            for z in range(s.H):
                for x in range(s.W):
                    for k, e in enumerate(s.quad(s.cell(l, x, z))):
                        t = s.tiles[e & 1023]; t = t[:, ::-1] if e & 0x400 else t; t = t[::-1] if e & 0x800 else t; b = im[z*16+k//2*8:z*16+k//2*8+8, x*16+k % 2*8:x*16+k % 2*8+8]; b[t > 0] = s.pal[e >> 12][t[t > 0]]
        return Image.fromarray(im)
    def write(s, out):
        out = Path(out); (out/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % tuple(c) for c in r)+'\n' for r in s.g)); (out/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in q)+'\n' for q in s.mt))
        im = Image.fromarray(np.arange(224, dtype=np.uint8).reshape(14, 16), 'P'); im.putpalette([int(v) for v in s.pal.ravel()]+[0]*96); im.save(out/'palette.png')
        for k, f in enumerate('ab'):
            a = np.zeros((128, 256), np.uint8)
            for i, t in enumerate(s.tiles[k*512:k*512+512]): a[i//32*8:i//32*8+8, i % 32*8:i % 32*8+8] = t
            im = Image.fromarray(a, 'P'); im.putpalette([v for i in range(16) for v in (i*17,)*3]+[0]*720); im.save(out/f'tiles_{f}.png')
def box(x0, x1, z0, z1): return {(x, z) for x in range(x0, x1+1) for z in range(z0, z1+1)}
def stairs():
    m = Map(STAIRS, 32, 20); m.pri = (3, 1, 2); p = m.pal; floor = {(128, 128, 72), (144, 144, 80), (160, 160, 96), (176, 176, 112), (184, 184, 136), (200, 200, 168), (208, 216, 168)}; old = p.copy()
    for i in range(1, 16):
        c = tuple(int(v) for v in old[0][i]); l = light(c); h, s, _ = 0, 0, 0; k = colorsys.rgb_to_hls(*(v/255 for v in c))[1]
        p[0][i] = (0, 0, 0) if not any(c) else rgb(238, .15+(l-.40)*.36, .22) if c in floor else rgb(208, .05+k*.95, .36)
        p[GOLDROW][i] = (24, 16, 40) if not any(c) else rgb(36, .10+l*.80, .30+l*.45)                   # the instruments, as in the hall
        k = colorsys.rgb_to_hls(*(v/255 for v in old[1][i]))[1]; p[1][i] = rgb(222, .03+k*.85, .42)      # moonlight at the windows
        k = colorsys.rgb_to_hls(*(v/255 for v in old[2][i]))[1]; p[2][i] = rgb(30, k*.85, .42)           # ladders
    for x, z in box(23, 25, 2, 3) | box(20, 21, 12, 13) | box(27, 28, 12, 13) | box(22, 26, 14, 16): m.repaint(m.cell(2, x, z), 0, GOLDROW)
    for x in range(66, 121): m.repaint(m.g[0][x], 0, GOLDROW)                                            # what the scripts copy in
    B = lambda x, z, b, h=1: m.cell(0, x, z).__setitem__(slice(1, 3), [b, h])
    for a in (0, 14):                                                                                    # raised floor, shown two squares north
        for x in range(5+a, 16+a):
            if m.cell(0, x, 10)[1] == 255: B(x, 10, 0)                                                   # its front row: shown on row 8, floor
        for x in (*range(5+a, 9+a), *range(12+a, 16+a)): B(x, 6, 255); B(x, 7, 255)                      # behind the light of the windows
    for x in (23, 24, 25): B(x, 6, 255)                                                                  # shown on the wall under the chart
    m.pack(); return m
STEPS = ((15, 14), (17, 14), (16, 15)); SCOPE = (11, 11); VIEW = (8, 0, 15, 10); VIEW_AT, KEEP_AT, NEXT_AT = (0, 50), (16, 50), (32, 50); FOG = (3, 4, 9, 3)      # the telescope; what it shows: place on the screen, donors, and the squares where the fog drifts
TERRACE = (box(10, 12, 10, 13) | box(18, 20, 10, 13) | {(11, 9), (12, 9), (12, 8), (13, 8), (13, 9), (17, 8), (17, 9), (18, 8), (18, 9), (19, 9)} | box(11, 19, 14, 15))
SKY = 11; TWINKLE = (9, 10); STARS = dict(white=9, blue=10, gold=11, dim=12)
def sky():
    """SKY rows of night, four phases of its twinkle, and the moon"""
    r = random.Random(7); h, w = SKY*16, 32*16; a = np.zeros((h, w), np.uint8); band = h/8
    for y in range(h):
        k = y/band; i = int(k); f = k-i
        for x in range(w): a[y, x] = min(8, 1+i+(1 if f > .86 and (x+y) % 2 == 0 or f > .72 and x % 4 == 0 and y % 4 == 0 else 0))
    live = []
    def star(x, y, c, big): a[y, x] = STARS[c]; big and [a.__setitem__((y+v, x+u), STARS['dim']) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for n in range(150):
        x, y = r.randrange(2, w-2), r.randrange(2, h-4); c = r.choice(('dim', 'dim', 'dim', 'blue', 'blue', 'white', 'gold')); big = c != 'dim' and r.random() < .35; star(x, y, c, big)
        if big and TWINKLE[0]*16+2 <= y < TWINKLE[1]*16+14: live.append((x, y, c))
    for n in range(330):                                                                                 # the bright band across the sky
        x = r.randrange(2, w-2); y = int(150-x*.27+r.gauss(0, 9)); 2 <= y < h-4 and star(x, y, 'dim' if r.random() < .85 else 'blue', False)
    while len(live) < 9: x, y = r.randrange(4, 400), r.randrange(TWINKLE[0]*16+3, TWINKLE[1]*16+13); star(x, y, 'white', True); live.append((x, y, 'white'))
    y, x = np.mgrid[0:h, 0:w]+.5; cx, cy = 324, 118; disc = np.hypot(x-cx, y-cy) <= 11.5; cut = np.hypot(x-cx-6, y-cy+3) <= 10.5; a[disc] = np.minimum(a[disc]+1, 8); a[disc & ~cut] = 14; a[disc & ~cut & (np.hypot(x-cx-4, y-cy+2) <= 12)] = 13
    ph = []
    for t in range(4):
        b = a.copy()
        for n, (x, y, c) in enumerate(live):
            k = (t+n) % 4 if t else 0; arms = ((1, 0), (-1, 0), (0, 1), (0, -1)); base = lambda yy: min(8, 1+int(yy/band))
            for u, v in arms: b[y+v, x+u] = {0: STARS['dim'], 1: STARS['blue'], 2: STARS['dim'], 3: base(y+v)}[k]
            if k == 3: b[y, x] = STARS['blue']
        ph.append(b)
    return ph
def view(drift=0):
    """through the telescope: a long low bank of fog that never leaves its place on the sea; drift 1 is the same bank a breath later"""
    r = random.Random(5); h, w = 160, 240; y, x = np.mgrid[0:h, 0:w]+.5; X, Y = x.astype(int), y.astype(int); cx, cy, R = 120, 74, 66; a = np.zeros((h, w), np.uint8); k = np.clip(2+(y-10)/20, 1, 7); a[:] = np.clip(np.floor(k)+((k % 1 > .75) & ((X+Y) % 2 == 0)), 1, 8).astype(np.uint8)
    for n in range(44): a[r.randrange(12, 62), r.randrange(56, 184)] = r.choice((9, 10, 12, 12, 12))
    a[y > 98] = 3; a[(y > 98) & (y < 99.5)] = 12                                                         # the sea, and glints on it
    for n in range(40): q, p = r.randrange(110, 139), r.randrange(60, 176); a[q, p:p+r.randrange(2, 7)] = r.choice((12, 5, 5))
    s = 3*drift; top = 82+1.6*np.sin((x+s)/19)+1.1*np.sin((x-2*s)/8.3+1); low = 101+1.6*np.sin((x-s)/9)
    a[(y > top-7) & (y < low) & (X % 2 == 0) & (Y % 2 == 0)] = 12; a[(y > top-3) & (y < low+2) & ((X+Y) % 2 == 0)] = 12; a[(y > top) & (y < low)] = 12          # thin above, thick at the water
    m = 90+1.2*np.sin((x+2*s)/13); a[(y > m) & (y < low-1) & ((X+Y) % 2 == 0)] = 13; a[(y > m+4) & (y < low-2)] = 13
    for q, p, l in ((90, 84, 34), (94, 128, 40), (87, 116, 22), (97, 74, 30), (97, 122, 46)): a[q, p+s:p+s+l] = 12                                                   # folds in it
    for q, p, l in ((104, 72, 26), (106, 112, 34), (103, 140, 24), (109, 88, 18), (108, 138, 14)): a[q, p-s:p-s+l] = 12                                            # shreds of it on the water
    d = np.hypot(x-cx, y-cy); a[d > R] = 15; a[(d > R-1.5) & (d <= R)] = 12; a[(d > R) & (d < R+3)] = 13; a[(d > R+2) & (d < R+4)] = 12
    a[(abs(x-cx) < .6) & ((abs(y-cy) > R-9) & (abs(y-cy) < R))] = 13; a[(abs(y-cy) < .6) & ((abs(x-cx) > R-9) & (abs(x-cx) < R))] = 13; return a
def summit():
    m = Map(SUMMIT, 32, 24); m.pri = (2, 2, 3); p = m.pal; old = p.copy(); W, H = 32, 24
    for i in range(1, 16):
        l = light(old[0][i]); p[0][i] = rgb(214, .05+l*.60, .30) if any(old[0][i]) else (0, 0, 0); p[FARROW][i] = rgb(230, .04+l*.27, .30) if any(old[0][i]) else (0, 0, 0)
        l = light(old[1][i]); p[1][i] = rgb(230, .20, .30) if l > .70 else rgb(214, .05+l*.60, .30) if any(old[1][i]) else (0, 0, 0)
        r, g, b = (int(v) for v in old[2][i]); p[2][i] = rgb(150, light((r, g, b))*.45, .30) if g > r and g > b else rgb(30, light((r, g, b))*.72, .40) if r+g+b else (0, 0, 0)
        for k in range(3, 11):
            c = [int(v) for v in old[k][i]]; l = light(c)
            if any(c): p[k][i] = rgb(230, .235, .40) if c[2] > 225 else rgb(226, .02+(l-.60)*.46+.10, .34) if c[1] >= c[0] else rgb(234, .06+(l-.50)*.34, .26)
    p[SKYROW][1:] = [rgb(236, .055+i*.0245, .52-i*.012) for i in range(8)]+[(248, 248, 240), (152, 184, 240), (248, 208, 128), (96, 104, 168), (176, 184, 216), (240, 240, 216), (8, 8, 16)]
    import observatory_hall as O; p[INKROW] = O.INKS; p[INKROW] = p[INKROW]//8*8
    copy = lambda a, b, l=0: m.cell(l, *b).__setitem__(0, m.cell(l, *a)[0])
    clean = [(13, 14), (14, 14), (15, 14), (17, 14)]
    for n, (x, z) in enumerate(sorted(box(11, 12, 10, 13) | box(18, 20, 10, 13) | {(10, 13)})): copy(clean[(x*3+z*5) % 4], (x, z))      # over the holes in the terrace and the cracks around them
    both = lambda s, x, z: [m.cell(l, x, z).__setitem__(0, m.cell(l, *s)[0]) for l in (0, 1)]               # the lowest wall gets its foot, and the stone runs on past the map's end
    for x in range(6, 25):
        for z in (22, 23): both(((7, 20), (8, 21), (8, 19), (7, 21))[(x*3+z) % 4], x, z); m.cell(1, x, z)[0] = 0
    for x in range(11, 20): both((x, 18), x, 22); m.repaint(m.cell(0, x, 22), 1, FOOTROW)
    own = TERRACE | box(14, 16, 6, 7) | box(13, 17, 8, 13) | box(10, 20, 14, 18)
    for z in range(H):
        for x in range(W):
            if (x, z) in TERRACE and not (x == 16 and z == 14): m.cell(1, x, z)[0] = 0                     # loose stones and a ladder to nowhere
            if (x, z) in box(10, 10, 16, 18) | box(20, 20, 16, 18) | {(11, 18), (19, 18)}: m.repaint(m.cell(0, x, z), 0, FARROW); continue
            if (x, z) not in own: [m.repaint(m.cell(l, x, z), 0, FARROW) for l in (0, 1)]
    S = lambda x, z, b, h: m.cell(0, x, z).__setitem__(slice(1, 3), [b, h])
    for z in range(8, 16):
        for x in range(W):
            if (x, z) in TERRACE and m.cell(0, x, z)[1] == 255: S(x, z, 0, 0)
    S(13, 12, 255, 0); S(17, 12, 255, 0); S(14, 11, 0, 2); S(16, 11, 0, 2); S(13, 13, 0, 1)                  # the tower's two upper floors, shown four and two squares north
    back = [[list(m.cell(2, x, z)) for x in range(W)] for z in range(H)]
    for z in range(SKY, H):
        for x in range(W): m.cell(2, x, z)[0] = back[min(z, 20)-SKY+2][x if x < 28 else x-12][0]      # the slow far plane never shows more than 28 by 21 squares: the rest repeats
    for r in range(100, 108):
        for x in range(W): m.g[r][x] = [0, 0, 0]
    for z in range(SKY):
        for x in range(W): m.cell(2, x, z)[0] = 0
    assert not any(e & 1023 and e >> 12 == FOOTROW for z in range(H) for x in range(W) for e in m.quad(m.cell(2, x, z)))
    for i in range(1, 16): l = light(old[1][i]); p[FOOTROW][i] = p[1][i] if l > .70 else rgb(230, .04+l*.27, .30) if any(old[1][i]) else (0, 0, 0)
    m.pack(); ph = sky()
    for b in ph: b[:, 28*16:] = b[:, 16*16:20*16]
    for z in range(SKY):
        for x in range(W): m.cell(2, x, z)[0] = 0x8000 | m.draw(ph[0][z*16:z*16+16, x*16:x*16+16], SKYROW)
    for t in range(4):
        for j, z in enumerate(TWINKLE):
            for x in range(W): m.g[100+t*2+j][x] = [0x8000 | m.draw(ph[t][z*16:z*16+16, x*16:x*16+16], SKYROW), 0, 0]
    k = O.Sky(); a = np.zeros((H*16, W*16), np.uint8)                                                     # a low gold rim where the terrace ends, and the record's stand
    for x, z in TERRACE:
        X, Z = x*16, z*16
        for side, (u, v) in dict(w=(-1, 0), e=(1, 0), n=(0, -1)).items():
            if (x+u, z+v) in own: continue
            if side == 'w': a[Z:Z+16, X:X+3] = O.DARK; a[Z:Z+16, X:X+2] = O.COPPER; a[Z:Z+16, X:X+1] = O.GOLD
            if side == 'e': a[Z:Z+16, X+13:X+16] = O.DARK; a[Z:Z+16, X+14:X+16] = O.COPPER; a[Z:Z+16, X+15:X+16] = O.GOLD
            if side == 'n': a[Z:Z+4, X:X+16] = O.DARK; a[Z:Z+3, X:X+16] = O.COPPER; a[Z:Z+1, X:X+16] = O.GOLD
    k.box(0, 0, 16, 16, 0); X, Z = 12*16, 14*16; a[Z+1:Z+15, X+1:X+15] = O.DARK; a[Z+2:Z+11, X+2:X+14] = O.GOLD; a[Z+3:Z+10, X+3:X+13] = O.NAVY; a[Z+11:Z+14, X+4:X+12] = O.COPPER
    for u, v in ((4, 4), (7, 6), (10, 4), (9, 8), (5, 8)): a[Z+v, X+u] = O.WHITE
    a[Z+6, X+4:X+12:2] = O.GOLD
    h = a[7*16:8*16, 15*16:16*16]; h[1:15, 1:15] = O.GOLD; h[2:14, 2:14] = O.COPPER; h[3:14, 3:13] = O.DARK      # the hatch the party climbs out of, its ladder standing in it
    h[1:14, 5] = h[1:14, 10] = O.BRONZE; h[1:14, 4] = h[1:14, 11] = O.GOLD
    for y in (4, 7, 10): h[y, 4:12] = O.GOLD; h[y+1, 5:11] = O.BRONZE
    h[12:14, 3:13] = O.DARK
    X, Z = SCOPE[0]*16, SCOPE[1]*16                                                                       # the telescope on its tripod, left pointing east
    for u, v, q, w in ((8, 2, 3, 15), (8, 2, 8, 15), (8, 2, 13, 15)):
        for n in range(15): s_ = n/14; a[Z+int(v+(w-v)*s_), X+int(u+(q-u)*s_)] = O.GOLD; a[Z+int(v+(w-v)*s_), min(X+15, X+int(u+(q-u)*s_)+1)] = O.DARK
    yy, xx = np.mgrid[0:H*16, 0:W*16]; c_, s_ = .866, -.5; u = (xx-X-8)*c_+(yy-Z)*s_; v = -(xx-X-8)*s_+(yy-Z)*c_; win = (abs(xx-X-7.5) < 8) & (yy > Z-14) & (yy < Z+7)
    for lo, hi, r_ in ((-9, 0, 2.6), (0, 6, 3.4), (6, 10, 4.4)):
        q = win & (u >= lo) & (u < hi); a[q & (abs(v) <= r_)] = O.DARK; a[q & (abs(v) <= r_-1)] = O.GOLD; a[q & (v > -r_+1) & (v < -r_+2.2)] = O.PALE; a[q & (v > r_-2) & (abs(v) <= r_-1)] = O.COPPER
    for x, z in TERRACE | {(15, 7)}:
        b = a[z*16:z*16+16, x*16:x*16+16]
        if b.any(): assert not m.cell(1, x, z)[0] & 4095, (x, z); m.cell(1, x, z)[0] = 0x8000 | m.draw(b, INKROW)
    for c in STEPS: m.cell(0, *c)[1] = 21                                                                 # wherever the ladder's foot is left, the scene of the two figures begins
    m.cell(0, SCOPE[0], SCOPE[1]-1)[1:] = [255, 0]; m.cell(0, *SCOPE)[1:] = [58, 1]                                                                       # examined from in front, too high to step on
    vx, vz, vw, vh = VIEW; A, B = view(), view(1)                                                      # what the scripts lay over the sky, and put back
    for z in range(vh):
        for x in range(vw): m.g[VIEW_AT[1]+z][VIEW_AT[0]+x] = [0x8000 | m.draw(A[z*16:z*16+16, x*16:x*16+16], SKYROW), 0, 0]; m.g[KEEP_AT[1]+z][KEEP_AT[0]+x] = list(m.cell(1, vx+x, vz+z))
    lx, lz, lw, lh = FOG
    for z in range(lh):
        for x in range(lw): m.g[NEXT_AT[1]+z][NEXT_AT[0]+x] = [0x8000 | m.draw(B[(lz+z)*16:(lz+z)*16+16, (lx+x)*16:(lx+x)*16+16], SKYROW), 0, 0]
    return m
def floor_table(m):
    rows = [sum(1 << x for x in range(32) if m.cell(0, x, z)[1] != 255 and m.cell(0, x, z)[2] == 0 and z < 16) for z in range(24)]
    return '/* Generated by observatory_night.py: the summit terrace, one bit a square. */\nstatic const unsigned long sObservatorySummitTerrace[24]={\n'+''.join('  '+', '.join('0x%08xul' % v for v in rows[i:i+4])+',\n' for i in range(0, 24, 4))+'};\n'
def dusk(c):
    """the desert's last light, on the way from its sun to the hall's night"""
    r, g, b = (int(v) for v in c); return tuple(min(248, int(v)//8*8) for v in (r*.80+4, g*.62+4, b*.78+26)) if r+g+b else (0, 0, 0)
def outside(write=False):
    q = ROOT/MAPS/'fab_observatory_exterior/palette.png'; base = subprocess.run(['git', 'show', f'{BASE}:{MAPS}fab_observatory_exterior/palette.png'], cwd=ROOT, capture_output=True, check=True).stdout; p = Image.open(io.BytesIO(base)); im = Image.fromarray(np.array(p), 'P'); v = p.getpalette()[:672]; n = [k for i in range(0, 672, 3) for k in dusk(v[i:i+3])]; im.putpalette(n+[0]*96); write and im.save(q); return n
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    for f in (stairs, summit):
        m = f(); print(f.__name__, 'tiles', len(m.tiles), 'squares', len(m.mt))
        if a.png: m.image().save(f'{a.png}/{f.__name__}.png')
        if a.write:
            m.write(ROOT/MAPS/m.name)
            if f is summit: (ROOT/'games/tbs/src/scene/observatory_summit_floor.inc').write_text(floor_table(m))
    a.write and outside(True)
