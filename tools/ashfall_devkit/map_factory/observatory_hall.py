"""The buried Observatory's hall, rebuilt in the lighthouses' stone under a night sky's colours. Every instrument, actor and puzzle position is unchanged."""
import argparse, colorsys, re, subprocess
import numpy as np
from PIL import Image
import lighthouse_dress as D, nythera_lighthouse as N
from lighthouse_dress import ROOT, viewer
BASE = 'b2f15d30'; DIR = 'games/tbs/src/map/fab_observatory_desert_hall'; W, H = 48, 32
def git(f, binary=False): r = subprocess.run(['git', 'show', f'{BASE}:{DIR}/{f}'], cwd=ROOT, capture_output=True, check=True).stdout; return r if binary else r.decode()
def flat(): return [[tuple(int(v, 16) for v in c.split(':')) for c in l.split()] for l in git('map.txt').splitlines()[1:]]
def night(c):
    """indigo floors, slate walls, gold rims"""
    r, g, b = (int(v)/255 for v in c); h, l, s = colorsys.rgb_to_hls(r, g, b); h *= 360
    if 80 <= h < 200 and s > .08: h, l, s = 214, .07+l*.60, .30                                        # walls
    elif l > .86: h, l, s = 43, .72, .60                                                               # rims and dots
    elif 25 <= h < 80 and s > .30: h, l, s = 234, .06+l*.40, .30                                        # lit floor
    else: h, l, s = 240, .05+l*.38, .22
    return [min(248, int(round(v*255/8))*8) for v in colorsys.hls_to_rgb(h/360, l, s)]
R = lambda x0, x1, z0, z1: {(x, z) for x in range(x0, x1+1) for z in range(z0, z1+1)}
CUT = R(6, 7, 5, 6) | R(10, 10, 5, 6) | R(10, 13, 21, 22) | R(12, 13, 25, 28) | R(22, 23, 25, 28) | R(36, 39, 15, 15) | R(42, 44, 15, 15) | R(29, 30, 22, 23) | R(4, 4, 8, 11) | R(12, 12, 8, 11) | R(23, 23, 9, 12) | R(31, 31, 9, 12)
TALL = ((15, 6), (20, 6), (15, 20), (20, 20)); SHORT = ((37, 6), (43, 6), (37, 19), (37, 24), (43, 24))           # two squares deep, one square deep
INK = 13                                                                                              # the palette row of the instruments, free in the lighthouses' own palette
INKS = [(0, 0, 0), (24, 16, 40), (80, 48, 40), (136, 88, 56), (200, 152, 80), (240, 208, 128), (248, 248, 224), (24, 40, 88), (56, 96, 152), (128, 224, 248), (248, 176, 56), (168, 112, 224), (216, 184, 248), (104, 104, 152), (152, 160, 208), (88, 88, 128)]
DARK, BRONZE, COPPER, GOLD, PALE, WHITE, NAVY, BLUE, CYAN, AMBER, VIOLET, LILAC, HAZE, BEAM, SLATE = range(1, 16)
LENS = dict(move=(136, 232, CYAN), force=(648, 152, AMBER), reveal=(648, 424, LILAC)); DIALS = ((8, 4), (32, 24), (27, 27))
DOOR = (29*16, 22*16)
class Sky:
    """the star instruments, drawn afresh in gold: painted on the middle layer, under the feet"""
    def __init__(s): s.a = np.zeros((H*16, W*16), np.uint8); s.y, s.x = np.mgrid[0:H*16, 0:W*16]+.5
    def disc(s, cx, cy, r, c): s.a[np.hypot(s.x-cx, s.y-cy) <= r] = c
    def ring(s, cx, cy, r, c, w=1.): s.a[abs(np.hypot(s.x-cx, s.y-cy)-r) <= w/2] = c
    def box(s, x0, y0, x1, y1, c): s.a[y0:y1, x0:x1] = c
    def gem(s, cx, cy, r, c): s.a[abs(s.x-cx)+abs(s.y-cy) <= r] = c
    def ray(s, cx, cy, r0, r1, t, c, w=1.):
        u, v = np.cos(t), np.sin(t); a, b = (s.x-cx)*u+(s.y-cy)*v, abs(-(s.x-cx)*v+(s.y-cy)*u); s.a[(a >= r0) & (a <= r1) & (b <= w/2)] = c
    def wheel(s, cx, cy):
        s.ring(cx, cy, 28, DARK, 5); s.ring(cx, cy, 28, GOLD, 2.4); s.ring(cx, cy, 21, BRONZE)
        for i in range(8):
            t = i*np.pi/4; s.ray(cx, cy, 8, 31 if i % 2 == 0 else 21, t, COPPER, 1.2); x, y = cx+21*np.cos(t), cy+21*np.sin(t); s.gem(x, y, 3.2, DARK); s.gem(x, y, 2.1, PALE)
        s.disc(cx, cy, 9, DARK); s.disc(cx, cy, 7.5, COPPER); s.gem(cx, cy, 6.6, PALE); s.gem(cx, cy, 3, WHITE)
    def lens(s, name, lit=None):
        cx, cy, c = LENS[name]; k = lit or GOLD
        for r in (18.5, 13.5): s.ring(cx, cy, r, DARK, 4); s.ring(cx, cy, r, k if r > 15 else COPPER, 1.8)
        for i in range(4): t = i*np.pi/2; s.ray(cx, cy, 10, 21, t, DARK, 3.2); s.ray(cx, cy, 10, 22, t, k, 1.2); s.gem(cx+20*np.cos(t), cy+20*np.sin(t), 2.6, k if lit else PALE)
        s.disc(cx, cy, 9.5, DARK); s.disc(cx, cy, 8, k if lit else COPPER); s.disc(cx, cy, 6, NAVY)
        if name == 'move': s.box(cx-3, cy-3, cx+3, cy+3, WHITE if lit else PALE)
        if name == 'force': s.gem(cx, cy, 5, WHITE if lit else PALE); s.box(cx-1, cy, cx+1, cy+6, NAVY)
        if name == 'reveal': s.a[((s.x-cx)/6)**2+((s.y-cy)/3.2)**2 <= 1] = WHITE if lit else PALE; s.disc(cx, cy, 2, NAVY)
    def rail(s, a, b, hot=0):
        """the light conduit: 0 cold, 1 carrying, 2 where the pulse stands"""
        c = (COPPER, VIOLET, LILAC)[hot]; s.box(a, 276, b, 285, DARK); s.box(a, 277, b, 279, c); s.box(a, 282, b, 284, c); s.box(a, 279, b, 282, (NAVY, NAVY, WHITE)[hot])
        for x in range(392, 640, 64):
            if a <= x-3 and x+3 <= b: s.box(x-3, 274, x+3, 287, DARK); s.box(x-2, 275, x+2, 286, (GOLD, LILAC, WHITE)[hot])
    def duct(s, x, y0, y1): s.box(x-4, y0, x+4, y1, DARK); s.box(x-3, y0, x-1, y1, COPPER); s.box(x+1, y0, x+3, y1, COPPER); s.box(x-1, y0, x+1, y1, NAVY)
    def dial(s, x, z):
        cx, cy = x*16+8, z*16+8; s.box(cx-7, cy-7, cx+7, cy+7, DARK); s.box(cx-6, cy-6, cx+6, cy+6, SLATE); s.ring(cx, cy, 4.6, PALE, 1.4); s.ray(cx, cy, 0, 5, -np.pi/2, WHITE); s.box(cx-4, cy, cx+4, cy+1, GOLD)
    def chart(s, cx, cy):
        s.box(cx-22, cy-13, cx+22, cy+13, DARK); s.box(cx-21, cy-12, cx+21, cy+12, GOLD); s.box(cx-20, cy-11, cx+20, cy+11, BRONZE); s.box(cx-19, cy-10, cx+19, cy+10, NAVY); b = s.a[cy-10:cy+10, cx-19:cx+19].copy(); s.ring(cx, cy, 13, BLUE); s.ring(cx, cy, 8, GOLD, 1.2)
        for i in range(6): s.ray(cx, cy, 4, 8, i*np.pi/3, COPPER)
        s.disc(cx, cy, 3.4, VIOLET); s.disc(cx-1, cy-1, 1.3, LILAC); k = s.a.copy(); s.a[cy-13:cy-10, cx-19:cx+19] = GOLD; s.a[cy-11, cx-19:cx+19] = BRONZE; s.a[cy-13, cx-22:cx+22] = DARK; s.a[cy+10:cy+13, cx-19:cx+19] = BRONZE; s.a[cy+11, cx-21:cx+21] = GOLD; s.a[cy+12, cx-22:cx+22] = DARK
        for x, y in ((-16, -7), (15, -5), (-14, 6), (17, 7), (-10, -9), (11, 8), (9, -8)): s.a[cy+y, cx+x] = WHITE
    def aperture(s, cx, cy, lit=0):
        s.box(cx-23, cy-12, cx+23, cy+13, DARK); s.box(cx-22, cy-11, cx+22, cy+12, COPPER); s.box(cx-20, cy-9, cx+20, cy+10, BRONZE)
        for x in (-18, 12): s.box(cx+x, cy-6, cx+x+6, cy+7, GOLD); s.box(cx+x+1, cy-5, cx+x+5, cy+6, DARK); s.box(cx+x+2, cy-4, cx+x+4, cy+5, SLATE)
        s.disc(cx, cy, 10.5, DARK); s.ring(cx, cy, 8.8, PALE, 2.4); s.disc(cx, cy, 6.8, BLUE); s.disc(cx-2, cy-2, 2, WHITE)
    def shaft(s, n):
        """daylight slanting from the aperture: a dithered beam, stronger with n"""
        for y in range(80, 128):
            w = 9+(y-80)*.22
            for x in range(624, 672):
                if abs(x+.5-648) < w and ((x+y) % 2 == 0 if n == 3 else (x % 2 == 0 and y % 2 == 0) if n == 2 else (x+2*y) % 5 == 0 and y % 2 == 0): s.a[y, x] = BEAM if abs(x+.5-648) < w-4 else HAZE
    def door(s, x0, y0):
        """the archive's shut double door, two squares wide and two high, with a star on each leaf"""
        s.box(x0, y0, x0+32, y0+32, DARK); s.box(x0+1, y0+1, x0+31, y0+32, GOLD); s.box(x0+3, y0+3, x0+29, y0+32, BRONZE)
        for a in (x0+4, x0+17): s.box(a, y0+4, a+11, y0+32, DARK); s.box(a+1, y0+5, a+10, y0+31, SLATE); s.gem(a+5.5, y0+13, 3.6, PALE); s.gem(a+5.5, y0+13, 1.6, NAVY); s.box(a+2, y0+20, a+9, y0+21, HAZE); s.box(a+2, y0+25, a+9, y0+26, HAZE)
        s.box(x0+15, y0+3, x0+17, y0+32, DARK)
    def threshold(s, x0, y0, w, h):
        """daylight from outside lying on the floor at the way out"""
        for y in range(h):
            for x in range(w):
                if (x+y) % 2 == 0 and y >= 4+abs(x+.5-w/2)*.3: s.a[y0+y, x0+x] = BEAM if y > h//2 else HAZE
    def cell(s, x, z): return s.a[z*16:z*16+16, x*16:x*16+16]
def cold():
    s = Sky(); s.wheel(288, 224); s.wheel(512, 432); s.rail(368, 624); s.duct(648, 208, 256); s.duct(648, 320, 368); s.aperture(648, 63); s.chart(520, 368); s.chart(616, 352)
    s.disc(464, 304, 9, DARK); s.disc(464, 304, 7.5, COPPER); s.gem(464, 304, 6.6, PALE); s.gem(464, 304, 3, WHITE)
    for i in range(4): s.ray(464, 304, 9, 15, i*np.pi/2, GOLD); s.gem(464+12*(-1)**(i//2), 304+12*(-1)**i, 2.4, COPPER)
    for n in LENS: s.lens(n)
    for x, z in DIALS: s.dial(x, z)
    s.threshold(17*16, 29*16, 32, 32); s.door(*DOOR); return s
def donors():
    """what the scripts copy in on the middle layer: (donor x, donor row) -> 16 by 16 picture"""
    o = {}
    for x0, n in ((96, 'move'), (105, 'force'), (114, 'reveal')):
        s = Sky(); s.lens(n, LENS[n][2]); cx, cz = LENS[n][0]//16-1, LENS[n][1]//16-1
        for i in range(9): o[x0+i, 0] = s.cell(cx+i % 3, cz+i//3).copy()
    for row in (1, 2):
        s = Sky(); s.rail(368, 624, row)
        for i in range(16): o[96+i, row] = s.cell(23+i, 17).copy()
    for row, n in ((3, 3), (4, 1), (5, 2)):
        s = Sky(); s.shaft(n)
        for i in range(9): o[96+i, row] = s.cell(39+i % 3, 5+i//3).copy()
    return o
def build(P, K, open_=False):
    g = flat(); f = {(x, z) for z in range(H) for x in range(W) if g[z][x][1] != 255}; f = (f | {(x, z+j) for x, z in TALL for j in (0, 1)} | set(SHORT))-CUT
    if open_: f |= R(29, 30, 21, 23)
    m = D.Stone(K, W, H, f); assert open_ or not m.check(), m.check(); m.lay()
    for a in ((8, 14), (40, 9), (40, 26), (17, 13), (18, 14), (31, 26), (32, 27), (29, 18), (17, 5)): m.light(a[0], a[1], a[0], a[1])
    m.done()
    for x, z in TALL: m.put(x, z-1, N.HALL, 29, 19, (0,)); m.put(x, z, N.HALL, 29, 20, (0,)); m.put(x, z+1, N.HALL, 29, 21, (0,)); m.B[z-1:z+2, x] = 255
    for x, z in SHORT: m.put(x, z-1, N.HALL, 29, 19, (0,)); m.put(x, z, N.HALL, 29, 21, (0,)); m.B[z-1:z+1, x] = 255
    if open_: m.arch(17, 3); m.B[3, 17] = 2
    else: m.take(16, 1, N.PIPES, (8, 9, 10), (6, 7, 8))
    for z in range(H):
        for x in range(W):
            b = g[z][x][1]
            if 0 < b < 255 and m.B[z, x] == 0 and b != 2: m.B[z, x], m.S[z, x] = b, g[z][x][2]
    m.B[18:20, 28:30] = 54                                                                            # the relay star answers from all four of its squares
    return m
def show(K, m, sky, lit=()):
    im = np.array(N.draw(K, m)); ink = np.array(INKS, np.uint8); a = sky.a.copy()
    for (x, z), c in lit: a[z*16:z*16+16, x*16:x*16+16] = c
    im[a > 0] = ink[a[a > 0]]; return Image.fromarray(im)
def kit(): P = viewer.Project(str(ROOT)); K = N.Kit(P); K.d[N.HALL]['palette'] = [night(c) for c in np.array(P.load(0x9f)['palette']).reshape(-1, 3)]; return P, K
def placed():
    o = donors(); q = []
    for x0, n in ((96, 'move'), (105, 'force'), (114, 'reveal')): q += [((LENS[n][0]//16-1+i % 3, LENS[n][1]//16-1+i//3), o[x0+i, 0]) for i in range(9)]
    return q+[((23+i, 17), o[96+i, 2 if i == 6 else 1]) for i in range(16)]+[((39+i % 3, 5+i//3), o[96+i, 3]) for i in range(9)]
FILES = ROOT/DIR; NAME = 'Field_FabObservatoryDesertHall'
def sheet(tiles, path):
    a = np.zeros((128, 256), np.uint8)
    for i, p in enumerate(tiles): a[i//32*8:i//32*8+8, i % 32*8:i % 32*8+8] = p
    old = Image.open(path); n = Image.fromarray(a, 'P'); n.putpalette(old.getpalette()); assert n.size == old.size; n.save(path)
def write(K, m, o, s):
    d = K.d[N.HALL]; A = [np.zeros((8, 8), np.uint8)]; B = [np.zeros((8, 8), np.uint8)]; seen = ({A[0].tobytes(): 0}, {B[0].tobytes(): 0}); mt, ix = [(0, 0, 0, 0)], {(0, 0, 0, 0): 0}; mixed = []
    pal = np.array(d['palette']).reshape(-1, 16, 3).astype(int); pal[INK] = INKS; ink = np.array(INKS)
    def tile(k, p):
        """number of this 8 by 8 picture on sheet k, with its mirror bits"""
        for f, v in ((0, p), (0x400, p[:, ::-1]), (0x800, p[::-1]), (0xc00, p[::-1, ::-1])):
            if v.tobytes() in seen[k]: return seen[k][v.tobytes()] | f
        S = (A, B)[k]; seen[k][p.tobytes()] = len(S); S.append(p); assert len(S) <= 512; return len(S)-1
    def pix(l, e): return np.array(viewer.tile_pixels(d['art'], d['header'][7+l]*512+(e & 1023), 0)).reshape(8, 8).astype(np.uint8)
    def old(l, e):
        if not e & 1023 and not pix(l, e).any(): return 0
        p = pix(l, e); q = tile(l > 0, p); return q ^ (e & 0xc00) | (e & 0xf000) if p.any() else 0
    def meta(q):
        if q not in ix: ix[q] = len(mt); mt.append(q)
        return ix[q]
    def word(l, w): return meta(tuple(old(l, e) for e in K.mt[w]))
    def middle(r, x, z, a):
        """the middle layer's square: the stone's own, with an instrument over it"""
        out = []
        for q, e in enumerate(K.mt[r.L[1, z, x]] if r is not None and z < H and x < W else (0,)*4):
            p = a[q//2*8:q//2*8+8, q % 2*8:q % 2*8+8]; k = old(1, e)
            if not p.any(): out.append(k); continue
            if k and not p.all():                                                                      # stone shows beside it: redraw that stone in the instrument's colours
                b = np.array(viewer.tile_pixels(d['art'], d['header'][8]*512+(e & 1023), e)).reshape(8, 8); c = pal[e >> 12][b]; near = ((c[:, :, None]-ink[None, None, 1:])**2).sum(-1).argmin(-1)+1; p = np.where(p > 0, p, np.where(b > 0, near, 0)).astype(np.uint8); mixed.append((x, z))
            out.append(tile(1, p) | INK << 12)
        return meta(tuple(out))
    none = np.zeros((16, 16), np.uint8); g = [[(0, 255, 0)]*128 for _ in range(128)]; low = lambda r, x, z: (int(r.pri[z, x]) << 14 | word(0, r.L[0, z, x]), int(r.B[z, x]), int(r.S[z, x]))
    s2 = Sky(); s2.a = s.a.copy(); s2.a[DOOR[1]:DOOR[1]+32, DOOR[0]:DOOR[0]+32] = 0
    for z in range(H):
        for x in range(W): g[z][x] = low(m, x, z); g[z][W+x] = (middle(m, x, z, s.cell(x, z)), 0, 0); g[H+z][x] = (word(2, m.L[2, z, x]), 0, 0)
    for (x, z), a in donors().items(): g[z][x] = (middle(None, x, z, a), 0, 0)
    df = [(x, z) for z in range(H) for x in range(W) if (m.L[:, z, x] != o.L[:, z, x]).any() or m.B[z, x] != o.B[z, x] or (s.cell(x, z) != s2.cell(x, z)).any()]; sx = 50; lines = {}
    for name, near in (('Gate', lambda x: x < 24), ('Archive', lambda x: x >= 24)):
        q = [c for c in df if near(c[0])]; x0, z0 = min(c[0] for c in q), min(c[1] for c in q); w, h = max(c[0] for c in q)-x0+1, max(c[1] for c in q)-z0+1; print(name, x0, z0, w, h)
        for l in (0, 1):
            for j in range(h):
                for i in range(w): g[33+j][sx+i] = low(o, x0+i, z0+j) if l == 0 else (middle(o, x0+i, z0+j, s2.cell(x0+i, z0+j)), 0, 0)
            lines.setdefault(name, []).append('  MapGrid_CopyCells(%d,33,%d,%d,%d,%d);\n' % (sx, w, h, x0+l*W, z0)); sx += w+1
        assert not (o.L[2, z0:z0+h, x0:x0+w] != m.L[2, z0:z0+h, x0:x0+w]).any()
    st = (FILES/'map.s').read_text(); st = re.sub(r'map_header .*', f'map_header 0, 0, {W*2}, {H*2}, 3, 2, 1, 1, 2, 2, 0, 0', st); st = re.sub(r'@ Generated by .*', '@ Generated by tools/ashfall_devkit/map_factory/observatory_hall.py: the lighthouses\' stone (tileset 43) and instruments of its own.', st); (FILES/'map.s').write_text(st)
    (FILES/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in q)+'\n' for q in mt)); (FILES/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % c for c in r)+'\n' for r in g))
    im = Image.fromarray(np.arange(224, dtype=np.uint8).reshape(14, 16), 'P'); im.putpalette([int(v) for v in pal.ravel()]+[0]*96); assert im.size == Image.open(FILES/'palette.png').size; im.save(FILES/'palette.png'); sheet(A, FILES/'tiles_a.png'); sheet(B, FILES/'tiles_b.png'); sheet([], FILES/'tiles_c.png'); sheet([], FILES/'tiles_d.png')
    print('tiles', len(A), len(B), 'squares', len(mt), 'mixed', sorted(set(mixed)))
    rows = []
    for z in range(H): rows.append('  {'+','.join('0x%02x' % sum(int(o.B[z, x] != 255) << (x & 7) for x in range(k*8, k*8+8)) for k in range(W//8))+'},\n')
    (ROOT/'games/tbs/src/scene/observatory_hall_gates.inc').write_text('/* Generated by observatory_hall.py: what opens, and where a kept position may stand. Grid cells. */\nstatic void Observatory_OpenGate(void) {\n'+''.join(lines['Gate'])+'}\nstatic void Observatory_OpenArchive(void) {\n'+''.join(lines['Archive'])+'}\nstatic const u8 sObservatoryHallWalkable[%d][%d]={\n' % (H, W//8)+''.join(rows)+'};\n')
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); P, K = kit(); s = cold(); m, o = build(P, K), build(P, K, True)
    if a.png: show(K, m, s).save(a.png+'/hall.png'); show(K, o, s, placed()+[((29+i, 22+j), np.zeros((16, 16), np.uint8)) for i in (0, 1) for j in (0, 1)]).save(a.png+'/hall_open.png')
    if a.write: write(K, m, o, s)
