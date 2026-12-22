"""The Forgotten Gaol, rebuilt in the original game's jail. Usage: gaol_rebuild.py [--png DIR] [--write]"""
import argparse, io, re, subprocess, sys
import numpy as np
from PIL import Image
import jail_dress as J
from jail_dress import ROOT, viewer
import worldscan
S = lambda *c: [('shelf', x, z, 1, 1) for x, z in c]; D = lambda *c: [('desk', x, z, 1, 1) for x, z in c]; C = lambda *c: [('crate', x, z, 1, 1) for x, z in c]; B = lambda *c: [('bed', x, z, 1, 2) for x, z in c]
MAPS = {
 'GaolIntake': dict(props=S((5, 5), (6, 5), (8, 5), (3, 11), (4, 11))+D((6, 7), (7, 7), (3, 13), (4, 13))+C((3, 10), (11, 3), (16, 3), (10, 15), (17, 15), (23, 13), (24, 13), (24, 10))+B((19, 5), (23, 5)), gates=[('open', 12, 8, 4, 1), ('bars', 18, 7, 7, 1)], cells=[], lever=(11, 9), wall=[(x, 4) for x in range(3, 11)]+[(x, 4) for x in range(18, 25)]),
 'GaolWard': dict(props=S((3, 5), (4, 5), (6, 5), (7, 5), (3, 17), (4, 17), (6, 17), (7, 17), (38, 16), (39, 16))+D((4, 8), (5, 8), (4, 15), (5, 15), (24, 16), (11, 3))+C((2, 15), (3, 15), (19, 10), (25, 15), (24, 17), (25, 17), (11, 17), (16, 17), (12, 20), (15, 20), (31, 17), (32, 17), (16, 3))+B((20, 5), (24, 5))+[('gone', x, z, 1, 1) for x, z in ((31, 4), (31, 5), (39, 4), (39, 5), (31, 6), (32, 6), (39, 6), (40, 6))], gates=[('release', 11, 5, 6, 1), ('bars', 19, 7, 7, 1), ('west', 9, 12, 1, 3), ('east', 18, 12, 1, 3)], cells=[(5, 2, 8), (3, 30, 40)]),
 'GaolArchive': dict(props=S(*[(x, z) for z, xs in ((5, (4, 5, 8, 9, 17, 18, 21, 22)), (8, (4, 5, 8, 9, 17, 18, 21, 22)), (11, (4, 5, 8, 9, 17, 18, 21, 22)), (14, (3, 4, 7, 8, 19, 20)), (15, (17, 18)), (18, (3, 4, 7, 8, 17, 18, 21, 22))) for x in xs])+D((6, 5), (12, 1), (19, 11), (6, 16), (7, 16), (20, 17))+C((15, 1), (3, 17), (5, 17), (20, 16), (22, 16), (22, 17)), gates=[('open', 10, 3, 6, 1)], cells=[]),
 'GaolDetention': dict(props=B((4, 7), (12, 7), (4, 11), (30, 6), (38, 6), (30, 29), (38, 29))+S((3, 28), (4, 28), (10, 28), (11, 28))+D((35, 6), (36, 6), (6, 28), (7, 28), (34, 28), (35, 28))+C((30, 15), (31, 15), (17, 17), (18, 17), (23, 17), (24, 17), (4, 33), (5, 33), (34, 33), (35, 33), (23, 35), (24, 35)), gates=[('gate', 20, 26, 2, 1), ('rescue', 31, 18, 2, 1), ('rescue2', 9, 5, 2, 1), ('return', 36, 22, 2, 1)], cells=[(3, 9, 35), (16, 16, 25)], wall=[(30, 4)]),
 'GaolServiceLower': dict(props=B((3, 4), (8, 4), (14, 22))+D((12, 4), (13, 4), (3, 14), (4, 14))+S((19, 5), (20, 5), (8, 14), (9, 14), (3, 23), (4, 23))+C((15, 5), (27, 5), (28, 5), (28, 8), (4, 17), (5, 17), (10, 23), (11, 23), (29, 24), (30, 24)), gates=[('infirmary', 6, 12, 2, 1), ('service', 22, 14, 2, 1), ('supply', 6, 21, 2, 1), ('east', 28, 12, 2, 1), ('east2', 30, 29, 2, 1)], cells=[(4, 3, 9), (4, 18, 30)])}
MAPS['GaolIntake'].update(ways=[(13, 0), (14, 0)], folder='map_editor_gaolintake'); MAPS['GaolWard'].update(ways=[(x, 0) for x in range(12, 16)], folder='map_editor_gaolward'); MAPS['GaolArchive'].update(folder='map_editor_gaolarchive')
MAPS['GaolDetention'].update(folder='fab_gaol_detention'); MAPS['GaolServiceLower'].update(folder='fab_gaol_service_lower', keep=[(19, 24, 3, 1), (29, 17, 2, 1), (13, 6, 1, 3), (20, 5, 1, 1)])
MOVED = {('GaolIntake', 11, 9): (10, 9)}                                                               # the lever stands in the office now, not inside a wall
ART = {'shelf': ((3, 5), (4, 5)), 'desk': ((4, 8), (5, 8)), 'crate': ((2, 15),), 'bed': ((20, 5), (20, 6)), 'lever': ((16, 7),), 'marks': ((37, 5),)}; LEVERS = {('GaolIntake', 52), ('GaolWard', 52), ('GaolWard', 53), ('GaolWard', 56), ('GaolArchive', 52), ('GaolDetention', 52)}
ROW = {'GaolIntake': 214, 'GaolWard': 215, 'GaolArchive': 219, 'GaolDetention': 297, 'GaolServiceLower': 272}; PROP_PAL = 6

def plan(P, name):
    """the old floor with every gate open and every piece of furniture lifted, read from the committed map"""
    m = MAPS[name]; W, H, cells = old(name); skip = set(m.get('wall', ())) | ({m['lever']} if 'lever' in m else set())
    floor = {(x, z) for (x, z), (b, s) in cells.items() if b != 255}-skip
    for n, x, z, w, h in m['props']+m['gates']: floor |= {(x+i, z+j) for i in range(w) for j in range(h)}
    return J.Plan(W, H, floor, m['props'], m['gates'], m['cells'], keep=m.get('keep', ()), ways=m.get('ways', ())), cells
BASE = '006a323c'                                                                                       # the last commit with the flat floors
def git(path): return subprocess.run(['git', 'show', f'{BASE}:games/tbs/src/map/{path}'], cwd=ROOT, capture_output=True, check=True).stdout
def old(name):
    f = MAPS[name]['folder']; s = git(f+'/map.s').decode(); w, h = map(int, re.search(r'map_header 0, 0, (\d+), (\d+)', s).groups()); L = git(f+'/map.txt').decode().split('\n'); g = next(i for i, r in enumerate(L) if r.startswith('grid:'))+1
    c = {}
    for z in range(h//2):
        for x, q in enumerate(L[g+z].split()[:w//2]): a, b, t = (int(v, 16) for v in q.split(':')); c[x, z] = (b, t)
    return w//2, h//2, c

class Sheet:
    """the jail's sheets with the old furniture put into tiles nothing uses"""
    def __init__(self, P, kit):
        self.kit = kit; d = kit.d; self.mt = [tuple(r) for r in d['mt']]; self.C = np.array(d['art'][2][1]).reshape(-1, 256).copy(); live = {d['cells'][i][0] & 4095 for i in range(128*128)}; used = {1024+(e & 1023) for r in self.mt for e in r}
        inv = d['animationInventory']; used |= {512+t for t in inv['destinationTiles']} | {t for t in inv['destinationTiles']} | {512+t for t in inv.get('sourceTiles', [])}; self.free = [t for t in range(1023, 512, -1) if 1024+t not in used and 1024+t >= 1536]; self.keys = {}
        w = Image.open(io.BytesIO(git('map_editor_gaolward/tiles_c.png'))); self.old = {'c': np.array(w) & 15, 'b': np.array(Image.open(io.BytesIO(git('map_editor_gaolward/tiles_b.png')))) & 15}
        pp = Image.open(io.BytesIO(git('map_editor_gaolward/palette.png'))); self.oldpal = [pp.getpalette()[pp.getpixel((i, 6 if False else 6))*3:pp.getpixel((i, 6))*3+3] for i in range(16)] if pp.size[1] > 6 else None
        mt = [tuple(int(v, 0) for v in r.split()) for r in git('map_editor_gaolward/metatiles.tsv').decode().splitlines()[1:]]; g = git('map_editor_gaolward/map.txt').decode().split('\n')[1:]; self.art = {}; self.pals = set()
        for n, cs in ART.items():
            self.art[n] = []
            for x, z in cs:
                e4 = mt[int(g[z+24].split()[x].split(':')[0], 16) & 4095]; self.art[n].append(self.meta([self.pull(e) for e in e4]))
        e = [e for q in (9, 10) for e in d['mt'][kit.n(2, q, 9) & 4095] if e & 1023]; self.barpal = e[0] >> 12; pl = np.array(d['palette']).reshape(-1, 16, 3)[self.barpal].astype(int).sum(1); ink = sorted(set(np.concatenate([np.array(viewer.tile_pixels(d['art'], d['header'][9]*512+(v & 1023), v)) for v in e]))-{0}, key=lambda i: pl[i]); ink = [ink[0], ink[len(ink)//3], ink[2*len(ink)//3]]
        t = np.zeros((16, 16), np.uint8)                                                               # a grate seen end on, for the two gates that cross a passage
        for x, v in ((5, 1), (6, 2), (7, 3), (8, 3), (9, 2), (10, 1)): t[:, x] = ink[v-1]
        t[::8, 4:12] = ink[0]; t[1::8, 4:12] = ink[2]; t[2::8, 4:12] = ink[1]; self.grate = t; self.gratemeta = None
    def pull(self, e):
        t = 1024+(e & 1023); A = self.old['b' if t < 1536 else 'c']; k = (t-1024) % 512; q = A[k//32*8:k//32*8+8, k % 32*8:k % 32*8+8]
        if e & 1024: q = q[:, ::-1]
        if e & 2048: q = q[::-1]
        if q.any(): self.pals.add(e >> 12)
        return q
    def tile(self, q, pal):
        if not q.any(): return self.mt[0][0]
        key = q.tobytes()
        if key not in self.keys: t = self.free.pop(0); self.keys[key] = t; k = (1024+t) % 512; self.C[k//32*8:k//32*8+8, k % 32*8:k % 32*8+8] = q
        return self.keys[key] | pal << 12
    def meta(self, qs, pal=PROP_PAL): self.mt.append(tuple(self.tile(np.ascontiguousarray(q, np.uint8), pal) for q in qs)); return len(self.mt)-1

def make(P, kit, sh, name):
    m = MAPS[name]; p, cells = plan(P, name); L, bars, k = J.dress(p, kit); W, H = p.W, p.H; B = np.full((H, W), 255); B[p.G == J.FLOOR] = 0; S = np.zeros((H, W), int); pri = np.zeros((H, W), int)
    for x, z in p.cellrooms: B[z:z+4, x:x+3] = 255
    for n, x, z, w, h in m['props']:
        if n == 'gone': continue
        X, Z = p.at(x, z); i = 0
        if n in ('shelf', 'desk'): i = sum(1 for j in range(1, 9) if all((n, x-q, z, 1, 1) in m['props'] for q in range(1, j+1))) % 2
        caged = any(gn != 'open' and gx <= x < gx+gw and gz-2 <= z < gz for gn, gx, gz, gw, gh in m['gates'] if gh == 1)
        if n == 'bed' and caged:                                                                        # behind bars there is only straw
            for j in range(2):
                for i in range(2): L[0][Z+j, X+i-(x % 2)] = kit.n(0, 10+i, 7+j)
            B[Z:Z+2, X] = 255; continue
        for j in range(h): L[2][Z+j, X] = sh.art[n][j if n == 'bed' else i]; B[Z+j, X] = 255
    for (x, z), (b, t) in cells.items():
        if 1 <= b <= 239:
            X, Z = p.at(*MOVED.get((name, x, z), (x, z))); B[Z, X] = b
            if b >= 50:
                S[Z, X] = 1; gate = any(gx <= x < gx+w and gz <= z < gz+h for n, gx, gz, w, h in m['gates'])
                if (name, b) in LEVERS: L[2][Z, X] = sh.art['lever'][0]
                elif not L[2][Z, X] and not gate: L[2][Z, X] = sh.art['marks'][0]
    gates = {}
    for n, x, z, w, h in m['gates']:
        X, Z = p.at(x, z); X1, Z1 = p.at(x+w-1, z+h-1); gates[n] = (X, Z, X1-X+1, Z1-Z+1)
        if h == 1: bars(X, Z, X1-X+1); pri[Z-2:Z+1, X:X1+1] = 3; pri[Z+1, X:X1+1] = 2
        else:
            sh.gratemeta = sh.gratemeta or sh.meta([sh.grate[:8, :8], sh.grate[:8, 8:], sh.grate[8:, :8], sh.grate[8:, 8:]], sh.barpal)
            for j in range(Z, Z1+1): L[2][j, X] = sh.gratemeta
        for i in range(X, X1+1):
            for j in range(Z, Z1+1):
                if B[j, i] == 0: B[j, i] = 255
    if name == 'GaolWard': X, Z = p.at(11, 4); B[Z, X:p.at(16, 4)[0]+1] = 0x21                       # the captain's post, behind the release gate
    lit = (L[1] & 4095) > 0; pri[(pri == 0) & lit] = 2
    return p, L, B, S, pri, gates
def strips(stage):
    """gaol_strips.inc: a row of cells to copy, then the three rows of bars to clear above it"""
    def go(n, g, state='open', only=None):
        x, z, w, h, sx, sz = stage[n]['gates'][g]; bx, bz = stage[n]['blank']; H = stage[n]['H']
        if h > 1: return [(sx if state == 'open' else sx+8, sz+j, 1, x, z+j) for j in range(h)]+[(bx, bz, 1, x, H+z+j) if state == 'open' else (sx+9, sz+j, 1, x, H+z+j) for j in range(h)]
        if only is not None: return [(sx+only, sz, 1, x+only, z)]+[(bx, bz, 1, x+only, H+z-2+j) for j in range(3)]
        return [(sx, sz, w, x, z)]+[(bx, bz, w+2, x-1, H+z-2+j) for j in range(3)]
    W = 'GaolWard'; T = {'sIntakeOpen': go('GaolIntake', 'open'), 'sWardEast': go(W, 'west', 'shut')+go(W, 'east'), 'sWardWest': go(W, 'west')+go(W, 'east', 'shut'), 'sWardBoth': go(W, 'west')+go(W, 'east'), 'sWardRelease': go(W, 'release')+go(W, 'bars', only=3), 'sArchiveOpen': go('GaolArchive', 'open')}
    note = {'sWardBoth': '/* Both side wings stay available after the evidence-based release. */\n'}
    (ROOT/'games/tbs/src/scene/gaol_strips.inc').write_text('/* Generated by gaol_rebuild.py: gates of the rebuilt Gaol. Coordinates are packed grid cells. */\n'+''.join(note.get(k, '')+'static const struct GaolStrip %s[] = {\n' % k+''.join('  {%d, %d, %d, %d, %d},\n' % r for r in v)+'  {-1, 0, 0, 0, 0}\n};\n' for k, v in T.items()))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--only'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); P = viewer.Project(str(ROOT)); kit = J.Kit(P); d = kit.d; sh = Sheet(P, kit); pal = np.array(d['palette']).reshape(-1, 16, 3).astype(np.uint8)
    print('furniture palettes', sh.pals, 'new tiles', len(sh.keys), 'free', len(sh.free)); src = Image.open(io.BytesIO(git('map_editor_gaolward/palette.png'))); op = np.array(src.getpalette()).reshape(-1, 3); q = min(sh.pals); pal[PROP_PAL] = [op[src.getpixel((i, q))] for i in range(16)]
    art = [None, np.array(d['art'][0][1]).reshape(-1, 256), np.array(d['art'][1][1]).reshape(-1, 256), sh.C]; done = {n: make(P, kit, sh, n) for n in MAPS}
    def cell(n, l):
        o = np.zeros((16, 16, 4), np.uint8)
        for q, e in enumerate(sh.mt[n & 4095]):
            s = (d['header'][7+l]*512+(e & 1023)); s = s if s >= 512 else None
            if s is None: t = np.array(viewer.tile_pixels(d['art'], d['header'][7+l]*512+(e & 1023), e)).reshape(8, 8)
            else:
                A = art[s//512]; k = s % 512; t = A[k//32*8:k//32*8+8, k % 32*8:k % 32*8+8]
                if e & 1024: t = t[:, ::-1]
                if e & 2048: t = t[::-1]
            o[q//2*8:q//2*8+8, q % 2*8:q % 2*8+8] = np.dstack([pal[e >> 12][t], (t > 0)*255])
        return o
    for name, (p, L, B, S, pri, gates) in done.items():
        im = Image.new('RGBA', (p.W*16, p.H*16), (0, 0, 0, 255))
        for l in (0, 2, 1):
            for z in range(p.H):
                for x in range(p.W):
                    if L[l][z, x] & 4095:
                        t = cell(L[l][z, x], l)
                        if l == 1: t[..., 3] = (t[..., 3] > 0)*90
                        im.alpha_composite(Image.fromarray(t, 'RGBA'), (x*16, z*16))
        print(name, p.W, p.H, 'cells', len(p.cellrooms), gates, 'x', [int(v) for v in np.flatnonzero(np.diff(p.mx) != 1)], 'z', [int(v) for v in np.flatnonzero(np.diff(p.mz) != 1)]); a.png and im.convert('RGB').save(f'{a.png}/{name}.png')
    if a.write:
        base = ROOT/'games/tbs/src/map'; I = base/'map_editor_gaolintake'; o = Image.open(base.parent/'graphics/tileset/set_16/tiles_c.png'); r0 = np.array(o); hi = r0 & 0xf0 if r0.max() > 15 else 0; n = np.where((r0 & 15) == sh.C, r0, sh.C).astype(np.uint8); i = Image.fromarray(n, 'P'); i.putpalette(o.getpalette()); i.save(I/'tiles_c.png')
        o = Image.open(base.parent/'graphics/tileset/set_16/palette.png'); c = o.getpalette(); 
        for i in range(16): v = o.getpixel((i, PROP_PAL)); c[v*3:v*3+3] = [int(q) for q in pal[PROP_PAL][i]]
        o.putpalette(c); o.save(I/'palette.png'); stage = {}
        for name, (p, L, B, S, pri, gates) in done.items():
            f = base/MAPS[name]['folder']; used = sorted({int(v) & 4095 for l in L for v in l.ravel()} | {0}); idx = {v: i for i, v in enumerate(used)}; W, H = p.W, p.H; grid = [[(0, 255, 0)]*128 for _ in range(128)]
            for z in range(H):
                for x in range(W):
                    grid[z][x] = (int(pri[z, x]) << 14 | idx[int(L[0][z, x]) & 4095], int(B[z, x]), int(S[z, x])); grid[z][W+x] = (idx[int(L[1][z, x]) & 4095], 0, 0); grid[H+z][x] = (idx[int(L[2][z, x]) & 4095], 0, 0)
            SX, SZ = W+1, H+1; g2 = {}
            for q, (n, (X, Z, w, h)) in enumerate(gates.items()):                                     # each gate's open floor waits here; the blank square beside them clears any bars
                for j in range(h):
                    for i in range(w): a_, b_, c_ = grid[Z+j][X+i]; grid[SZ+q*3+j][SX+i] = (a_, 0, 0)
                if h > 1:                                                                               # the ward's two grates swap: keep both states of each
                    for j in range(h): grid[SZ+q*3+j][SX+8] = grid[Z+j][X]; grid[SZ+q*3+j][SX+9] = grid[H+Z+j][X]
                    if n == 'west':
                        for j in range(h): grid[Z+j][X] = grid[SZ+q*3+j][SX]; grid[H+Z+j][X] = (0, 0, 0)
                g2[n] = (X, Z, w, h, SX, SZ+q*3)
            for j in range(3):
                for i in range(10): grid[SZ+j][SX+12+i] = (0, 0, 0)
            stage[name] = dict(W=W, H=H, gates=g2, blank=(SX+12, SZ), plan=p)
            m = f/'map.s'; s = m.read_text(); s = re.sub(r'map_header 0, 0, \d+, \d+, .*', f'map_header 0, 0, {W*2}, {H*2}, 3, 1, 2, 0, 2, 2, 0, 0', s); ly = iter([(0, 0), (W*2, 0), (0, H*2)]); s = re.sub(r'map_layer \d+, \d+,', lambda _: 'map_layer %d, %d,' % next(ly), s); m.write_text(s)
            (f/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in sh.mt[u])+'\n' for u in used)); (f/'shapes.tsv').write_text((f/'shapes.tsv').read_text().splitlines()[0]+'\n0\t0\t0\t0\n0\t2\t0\t0\n')
            (f/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % q for q in r)+'\n' for r in grid))
            for k_, n_ in (('tileset_anims.tsv',)*2, ('blend.tsv',)*2): (f/n_).write_text({'tileset_anims.tsv': d['animText'], 'blend.tsv': d['blendText']}[n_])
        strips(stage); import pickle; pickle.dump(stage, open('/tmp/gaol_stage.pkl', 'wb'))
