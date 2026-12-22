"""Extend Blackmere east to the black mere it is named for. The old town keeps every cell; its east wall opens, the streets run on to the shore,
and a lake road leads to the gaol gate. New ground, buildings and walls are the town's own cells; only water, bank, dock and two small signs are
new drawings. Run once on the 30-wide map. Usage: blackmere_shore.py [--write] [--png FILE]"""
import argparse, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics'), str(ROOT/'tools/qa/collision')]
import viewer
BASE = ROOT/'games/tbs/src/map/map_editor_blackmere'; ROW, VALE = 216, 3; OW, W, H, L1 = 30, 48, 24, 48; STAGE = 120       # strips wait on grid row 120
WATER, WOOD = 10, 7                                                                                  # palettes: cold blue-blacks with browns at 11-15; timber
NONE = 0x01a                                                                                         # the town's empty upper cell
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--write', action='store_true'); ap.add_argument('--png'); a = ap.parse_args(); P = viewer.Project(str(ROOT)); d = P.load(ROW); hd = d['header']
    if hd[2] != OW*2: raise SystemExit('already extended')
    C = [d['cells'][i*128:(i+1)*128] for i in range(128)]; mt = [tuple(r) for r in d['mt']]; pal = np.array(d['palette']).reshape(-1, 16, 3); art = [np.array(p).reshape(-1, w) for w, p in d['art']]
    lay = [[[list(C[z+oz][x+ox]) for x in range(OW)] for z in range(H)] for ox, oz in ((0, 0), (40, 0), (0, 40))]
    G = [[list(lay[l][1][4]) for l in range(3)]][0]; new = [[[list(G[l]) for x in range(W)] for z in range(H)] for l in range(3)]
    for l in range(3):
        for z in range(H):
            for x in range(OW): new[l][z][x] = list(lay[l][z][x])
    open_ = lambda x, z: new[0][z].__setitem__(x, [new[0][z][x][0], 0, 0]); shut = lambda x, z: new[0][z].__setitem__(x, [new[0][z][x][0], 255, 0])
    def copy(sx, sz, w, h, tx, tz):
        for l in range(3):
            for z in range(h):
                for x in range(w): new[l][tz+z][tx+x] = list(lay[l][sz+z][sx+x])
    def ground(x, z, src=None):
        for l in range(3): new[l][z][x] = list(G[l]) if src is None else list(lay[l][src[1]][src[0]])
        open_(x, z)
    for z in range(1, H-1):                                                                          # the east wall comes down
        for x in range(29, W): ground(x, z)
    for x in range(OW-1, 40): copy(4+(x % 2), 0, 1, 1, x, 0); shut(x, 0)
    for x in range(OW-1, 40): copy(4+(x % 2), H-1, 1, 1, x, H-1); shut(x, H-1)
    stone = [(14, 21), (15, 21), (16, 22), (17, 22), (14, 20), (15, 19)]; pave = lambda x, z: ground(x, z, (14+(x*7+z*3) % 3, 17+(x+z*5) % 4))
    for x in range(26, 39): pave(x, 7)                                                              # north of the guarded yard, to the dock
    for x in range(29, 39): pave(x, 8)
    for x in range(27, 37): pave(x, 21); pave(x, 22)                                                 # from the south street
    for z in range(9, 21): pave(35, z); pave(36, z)                                                 # the lake road
    copy(13, H-2, 4, 2, 34, H-2)                                                                     # the gaol gate: the town gate again, farther east
    for x in (35, 36): pave(x, H-2); new[0][H-1][x][1] = 7
    copy(20, 1, 7, 6, 29, 1); copy(2, 2, 6, 7, 29, 12)                                               # the shut inn, the emptied house
    for z in range(1, 7):
        for x in range(29, 37):
            if new[0][z][x][1] in (4, 6): new[0][z][x][1:] = [54, 17]; inn = (x, z)
    for z in range(12, 19):
        for x in range(29, 35):
            if new[0][z][x][1] == 3: new[0][z][x][1:] = [55, 17]; empty = (x, z)
    pave(32, empty[1]+1); pave(33, empty[1]+1); [pave(x, empty[1]+1) for x in (34,)]
    # ------------------------------------------------ drawings
    rng = np.random.default_rng(4); py, px = np.mgrid[0:H*16, 0:W*16]; wob = 9*np.sin(py/31.)+5*np.sin(py/13.+1.7)+2*np.sin(py/5.3); shore = 636+wob*.9-10*np.exp(-((py-128)/40.)**2); depth = px-shore
    v = P.load(VALE); va = [np.array(p).reshape(-1, w) for w, p in v['art']]; vp = np.array(v['palette']).reshape(-1, 16, 3); vx, vz = 13, 73; tex = np.zeros((32, 32))
    im, _ = P.render(VALE); src = np.asarray(im.convert('RGB')).astype(float)[72*16:72*16+32, 13*16:13*16+32]; lum = src.sum(-1); lo, hi = np.percentile(lum, 2), np.percentile(lum, 97); tex = np.clip((lum-lo)/(hi-lo), 0, 1.6)
    t = tex[py % 32, px % 32]; idx = np.select([t < .3, t < .62, t < .95, t < 1.2], [1, 2, 3, 4], 6)
    idx = np.where((depth > 3) & (depth <= 9), np.where((px+py) % 2, 1, 2), idx); line = depth-3*np.sin(py/9.); idx = np.where((line > 8) & (line < 9.6), 6, idx)
    bank = np.select([depth < -3, depth < -1, depth < 1.5], [14, 13, 12], 11); idx = np.where(depth <= 3, bank, idx); water = depth > -14                                          # layer 0
    g0 = np.zeros((16, 16), int); gp = 0
    for k, e in enumerate(d['mt'][G[0][0] & 4095]): g0[k//2*8:k//2*8+8, k % 2*8:k % 2*8+8] = np.array(viewer.tile_pixels(d['art'], hd[7]*512+(e & 1023), e)).reshape(8, 8); gp = e >> 12
    fringe = rng.integers(0, 4, H*16); fringe = np.convolve(fringe, [.25, .5, .25], 'same'); grass = (depth < -4+fringe[:, None]*1.2)
    up = np.where(grass, g0[py % 16, px % 16], 0); upal = np.full((H*2, W*2), gp)
    # dock: planks over the water, a darker face below, posts
    DX0, DX1, DZ = 38*16+2, 44*16, 7*16; deck = (px >= DX0) & (px < DX1) & (py >= DZ) & (py < DZ+32); board = (px-DX0) % 8; grain = (np.sin(px*1.9+((px-DX0)//8)*5)+np.sin(py/6.+((px-DX0)//8)*2.3)); wood = np.where(board == 0, 7, np.where(board == 7, 8, np.where(grain > .9, 10, np.where(grain < -.9, 8, 9)))); wood = np.where((py-DZ < 2) | (py-DZ > 29), 10, wood); wood = np.where(py-DZ == 31, 7, wood)
    face = (px >= DX0+14) & (px < DX1) & (py >= DZ+32) & (py < DZ+38); post = np.zeros_like(deck)
    for qx in (DX0+30, DX0+62, DX1-6): post |= (px >= qx) & (px < qx+6) & (py >= DZ+30) & (py < DZ+47)
    up = np.where(deck, wood, up); up = np.where(face, np.where(board == 0, 7, 8), up); up = np.where(post, np.where(px % 6 == 0, 7, np.where(py < DZ+33, 11, 9)), up)
    for z in range(H*2):
        for x in range(W*2):
            s = np.s_[z*8:z*8+8, x*8:x*8+8]
            if (deck | face | post)[s].any(): up[s] = np.where((deck | face | post)[s], up[s], 0); upal[z, x] = WOOD
    # ------------------------------------------------ tiles and metatiles, only in what nothing uses
    keep = {}; live = [set(), set()]
    for z in range(128):
        for x in range(128):
            n = C[z][x][0] & 4095
            if n: 
                for e in mt[n]: 
                    if x < 40 and z < 40 or x >= 80: live[0].add(e & 1023)
                    if not (x < 40 and z < 40): live[1].add(e & 1023)
    base = (hd[7], hd[8]); lo1 = [t for t in range(512, 1024) if t not in live[0] and base[0]*512+t-1024 not in live[1]]; hi1 = [t for t in range(1023, 0, -1) if t not in live[1] and base[1]*512+t < 2048]; bank_ = [{}, {}]; metas = {tuple(r): i for i, r in enumerate(mt)}
    def tile(b, q):
        if not q.any() and b: return 0 if False else empty8
        for f, qq in ((0, q), (1024, q[:, ::-1]), (2048, q[::-1]), (3072, q[::-1, ::-1])):
            if qq.tobytes() in bank_[b]: return bank_[b][qq.tobytes()] | f
        n = (lo1 if b == 0 else hi1).pop(0); bank_[b][q.tobytes()] = n; ab = base[b]*512+n; A = art[ab//512-1]; k = ab % 512; c = A.shape[1]//8; A[k//c*8:k//c*8+8, k % c*8:k % c*8+8] = q; return n
    e0 = mt[NONE][0]; empty8 = e0 & 0xfff
    def meta(r):
        r = tuple(int(q) for q in r)
        if r not in metas: metas[r] = len(mt); mt.append(r)
        return metas[r]
    for z in range(H):
        for x in range(30, W):
            s = np.s_[z*16:z*16+16, x*16:x*16+16]
            if water[s].any():
                ents = [tile(0, np.where(True, idx[z*16+j*8:z*16+j*8+8, x*16+i*8:x*16+i*8+8], 0).astype(np.uint8)) | WATER << 12 for j in (0, 1) for i in (0, 1)]; f = 0x8000
                new[0][z][x] = [f | meta(ents), 255 if (depth[s] > -9).mean() > .22 else 0, 0]
                ents = [(tile(1, up[z*16+j*8:z*16+j*8+8, x*16+i*8:x*16+i*8+8].astype(np.uint8)) | int(upal[z*2+j, x*2+i]) << 12) if up[z*16+j*8:z*16+j*8+8, x*16+i*8:x*16+i*8+8].any() else e0 for j in (0, 1) for i in (0, 1)]
                new[1][z][x] = [G[1][0] & 0xf000 | meta(ents), *G[1][1:]]; new[2][z][x] = list(G[2])
    for x in range(38, 44):
        for z in (7, 8): new[0][z][x][1:] = [0, 0]
    for x in range(44, W): shut(x, 7); shut(x, 8)
    for x in range(W):                                                                               # nobody walks off the picture
        if new[0][H-1][x][1] == 0: shut(x, H-1)
    # an INN board on the shut house, and boards across the empty one
    font = {'I': ('111', '010', '010', '010', '111'), 'N': ('1001', '1101', '1011', '1001', '1001')}; sign = np.zeros((16, 16), np.uint8); sign[3:13, 0:16] = 9; sign[3, :] = sign[12, :] = 7; sign[4, 1:15] = 10; sign[3:13, 0] = sign[3:13, 15] = 7
    for n, ch in enumerate('INN'):
        for j, r in enumerate(font[ch]):
            for i, b in enumerate(r):
                if b == '1': sign[6+j, (2, 5, 10)[n]+i] = 15
    nail = np.zeros((32, 16), np.uint8); q = np.arange(16)
    for i in q:
        for w_ in (0, 1, 2): 
            for j, c in ((11+i//4+w_, (10, 9, 7)[w_]), (22-i//4+w_, (10, 9, 7)[w_])):
                if 0 <= j < 32: nail[j, i] = c
    def put(x, z, a_):
        old = mt[new[2][z][x][0] & 4095]; ents = []
        for k in range(4):
            q_ = a_[k//2*8:k//2*8+8, k % 2*8:k % 2*8+8]; ents.append(tile(1, q_) | WOOD << 12 if q_.any() else old[k])
        new[2][z][x] = [G[2][0] & 0xf000 | meta(ents), *G[2][1:]]
    new[2][inn[1]-2][inn[0]] = list(G[2]); put(inn[0], inn[1]-2, sign); put(empty[0], empty[1]-1, nail[:16]); put(empty[0], empty[1], nail[16:])
    # ------------------------------------------------ write
    grid = [[[0, 255, 0] for _ in range(128)] for _ in range(128)]
    for l, (ox, oz) in enumerate(((0, 0), (L1, 0), (0, 40))):
        for z in range(H):
            for x in range(W): grid[z+oz][x+ox] = new[l][z][x]
    for x in range(12): grid[STAGE][100+x] = list(C[0][80+x])
    print('shut inn door', inn, 'emptied house door', empty, 'new tiles', len(bank_[0]), len(bank_[1]), 'metatiles', len(mt)-len(d['mt']), 'left', len(lo1), len(hi1))
    for z in range(H): print('%2d ' % z+''.join('#' if new[0][z][x][1] == 255 else '.' if new[0][z][x][1] == 0 else '*' for x in range(W)))
    if a.write or a.png:
        for k, A in enumerate(art):
            f = BASE/f'tiles_{"abc"[k]}.png'; o = Image.open(f); r = np.array(o); n = np.where((r & 15) == A, r, A).astype(np.uint8)
            if a.write and not np.array_equal(r, n): i = Image.fromarray(n, 'P'); i.putpalette(o.getpalette()); i.save(f)
    if a.write:
        f = BASE/'palette.png'; o = Image.open(f); c = o.getpalette(); [c.__setitem__(slice(o.getpixel(q)*3, o.getpixel(q)*3+3), v_) for q, v_ in (((1, 6), [40, 56, 40]), ((15, 6), [72, 80, 56]))]; o.putpalette(c); o.save(f)                      # the stray bright green beside the barrels
        (BASE/'metatiles.tsv').write_text((BASE/'metatiles.tsv').read_text().rstrip('\n')+'\n'+''.join('\t'.join('0x%x' % q for q in r)+'\n' for r in mt[len(d['mt']):]))
        (BASE/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % tuple(c) for c in r)+'\n' for r in grid))
        s = (BASE/'map.s').read_text(); s = s.replace(f'map_header 0, 0, {OW*2}, {H*2},', f'map_header 0, 0, {W*2}, {H*2},').replace('map_layer 80, 0,', f'map_layer {L1*2}, 0,'); (BASE/'map.s').write_text(s)
        f = ROOT/'games/tbs/src/scene/blackmere_ration_strips.inc'; s = f.read_text()
        s = re.sub(r'\{(\d+), 0, 1, (\d+), (\d+)\}', lambda m: '{%d, %d, 1, %d, %s}' % (int(m[1])+20, STAGE, int(m[2])+(L1-40 if int(m[2]) >= 40 else 0), m[3]), s); f.write_text(s)
if __name__ == '__main__': main()
