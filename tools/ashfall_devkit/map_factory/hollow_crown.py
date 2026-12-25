"""Hollow Crown, the royal burial halls, in the original palace's stone (castle_dress.py) with its carved tombs and its empty throne.
People, puzzles and scripted positions are those of the flat plans. Usage: hollow_crown.py [--png DIR] [--write]"""
import argparse, colorsys, re, subprocess
import numpy as np
from PIL import Image
import castle_dress as C
from castle_dress import ROOT, viewer
from dunrath_castle import furnish, WIDE, STOOL, URN, BARREL, WOOD
BASE = 'f989423c'; HUES = 0x63                                                                         # the last commit with the flat floors; the palace's second colours
R = lambda x0, x1, z0, z1: {(x, z) for x in range(x0, x1+1) for z in range(z0, z1+1)}
FLOOR = (.40, .35, .28, .22, .43, .33)                                                                  # the six floor colours, light to dark as the palace has them
def dusk(c, row, i):
    """a tomb by torchlight: slate floors, cold violet stone, carpets the colour of old wine"""
    r, g, b = (int(v)/255 for v in c); h, l, q = colorsys.rgb_to_hls(r, g, b)
    if row in (3, 6, 7, 8, 9): h, l, q = (.72, FLOOR[i-9]*{3: 1, 6: 1.06, 7: .9, 8: .8, 9: .7}[row], .14) if 9 <= i <= 14 else (.70, l*.74 if l > .4 else l*.80, min(.30, q*.6+.04))
    elif row in (2, 10) and 7 <= i <= 11: h, l, q = .965, l*.62, .72
    elif row in (4, 11): l *= .92
    elif row == 5 and i < 9: h, l, q = .05, .26+l*.28, .34                                                  # stone lit by its torch; the fire itself (9-14) keeps its colours
    return [min(248, int(round(v*255/8))*8) for v in colorsys.hls_to_rgb(h, l, q)]
def git(p): return subprocess.run(['git', 'show', f'{BASE}:games/tbs/src/map/{p}'], cwd=ROOT, capture_output=True, check=True, text=True).stdout
def flat(n):
    g = [[int(q.split(':')[1], 16) for q in r.split()] for r in git(f'fab_hollow_crown_f{n}/map.txt').split('\n')[1:] if r]
    return {(x, z) for z in range(40) for x in range(48) if g[z][x] != 255}, {(x, z): g[z][x] for z in range(40) for x in range(48) if 0 < g[z][x] < 255}
def plan(K, n, fill=(), cut=()):
    f, b = flat(n); f = (f | set(fill))-set(cut); m = C.Castle(K, 48, 40, f); assert not m.check(), (n, sorted(m.check())); m.lay()
    for (x, z), v in b.items():
        if (x, z) in f: m.B[z, x] = v
    return m
NAMED = {1: {(19, 21): 50, (22, 21): 51, (3, 8): 52, (11, 8): 53, (19, 8): 54, (42, 13): 55}, 2: {(21, 17): 52, (25, 17): 53}}      # what the scene tables answer
def mark(m, x0, x1, z0, z1, v): m.B[z0:z1, x0:x1] = v; m.S[z0:z1, x0:x1] = 1                            # examined, and too high to step on
def tomb(m, x, z, n=0):
    m.put(x, z, 9, 47, 2, 3, (2,)); m.B[z:z+3, x:x+2] = 255; v = NAMED[n].get((x, z)) if n else None
    if v: mark(m, x, x+2, z, z+3, v)
def throne(m, x, z): m.put(x, z-1, 12, 41, 2, 2, (2,)); m.B[z, x:x+2] = 255
def arch(m, x, z): m.L[1:, z-2:z+1, x-1:x+2] = 0; m.L[0, z-1, x] = 0; m.put(x-1, z-2, 9, 55, 3, 3, (0,)); m.put(x, z-1, 10, 56, 1, 1, (1,)); m.B[z, x] = 0                              # a dark way through the wall, foot on row z
def flowers(m, x, z): m.put(x, z, 10, 45, 1, 1, (2,), (0,))
def f1(K, open_=False):
    m = plan(K, 1, fill=R(2, 13, 7, 11) | R(12, 23, 21, 25) | R(9, 11, 21, 22) | R(16, 17, 20, 20) | R(19, 25, 8, 14) | R(35, 43, 12, 16) | R(32, 41, 25, 29), cut=R(7, 8, 0, 4) | R(24, 25, 20, 26) | R(12, 15, 20, 20) | R(18, 23, 20, 20))
    for r in ((6, 7, 8, 11), (39, 13, 40, 24)): m.rug(*r)
    m.rug(20, 11, 24, 14); m.rug(33, 26, 37, 28)
    for c in ((3, 8), (11, 8), (19, 8), (24, 8), (36, 13), (42, 13), (19, 21), (22, 21)): tomb(m, *c, n=1)
    m.banner(7, 6)
    for c in ((4, 6), (10, 6), (21, 7), (37, 11), (41, 11), (13, 20), (20, 20), (33, 24), (36, 24)): m.lamp(*c)
    m.vase(32, 26); m.vase(41, 26)
    for c in ((38, 14), (41, 14), (5, 10), (9, 10)): flowers(m, *c)
    furnish(m, (WIDE, 12, 21), (STOOL, 15, 23), (BARREL, 12, 25), (WOOD, 13, 25),                               # the stonecarver's bench
            (URN, 25, 11), (URN, 32, 29), (URN, 41, 29), (URN, 2, 11), (URN, 13, 7), (URN, 35, 16), (URN, 43, 16))
    if open_: arch(m, 7, 6); m.B[6, 7] = 2
    return m
def f2(K):
    m = plan(K, 2, fill=R(9, 13, 13, 16) | R(4, 9, 24, 30) | R(10, 13, 27, 30) | R(14, 35, 27, 31) | R(20, 27, 17, 21) | R(29, 38, 8, 12), cut=R(20, 27, 15, 16) | R(20, 27, 22, 22) | R(14, 14, 13, 16) | R(15, 21, 26, 26) | R(4, 6, 30, 30) | {(14, 31)})
    m.rug(18, 27, 19, 38); m.rug(23, 17, 24, 21); m.rug(33, 9, 35, 12); throne(m, 18, 27); mark(m, 18, 20, 27, 28, 61); m.B[32, 18:20] = 60
    for c in ((15, 27), (21, 27), (24, 27), (27, 27), (30, 27), (5, 25), (8, 25), (21, 17), (25, 17), (30, 9), (37, 9), (10, 13)): tomb(m, *c, n=2)
    for c in ((16, 26), (20, 26), (28, 26), (6, 23), (23, 16), (31, 7), (36, 7), (15, 11), (25, 11)): m.lamp(*c)
    for c in ((32, 11), (36, 11), (17, 29), (20, 29)): flowers(m, *c)
    furnish(m, (URN, 35, 31), (URN, 14, 28), (URN, 4, 29), (URN, 38, 12), (URN, 29, 12), (URN, 27, 21), (URN, 20, 21), (WOOD, 33, 27))
    return m
FLOORS = {1: f1, 2: f2}
def write(K):
    base = ROOT/'games/tbs/src/map'; T = {k: (base/f'fab_dunrath_citadel_f1/{k}').read_text() for k in ('shapes.tsv',)}
    for n, f in FLOORS.items():
        m = f(K); W, H = m.W, m.H; o = f1(K, True) if n == 1 else m; box = (6, 4, 3, 3); x0, z0, w, h = box; stage = [o.L[l, z0:z0+h, x0:x0+w] for l in range(3)] if n == 1 else []
        if n == 1: assert all((o.L[l] != m.L[l]).nonzero()[0].size == (stage[l] != m.L[l, z0:z0+h, x0:x0+w]).sum() for l in range(3))
        used = sorted({int(v) for v in m.L.ravel()} | {int(v) for q in stage for v in q.ravel()} | {0}); ix = {v: i for i, v in enumerate(used)}; g = [[(0, 255, 0)]*128 for _ in range(128)]
        for z in range(H):
            for x in range(W): g[z][x] = (int(m.pri[z, x]) << 14 | ix[int(m.L[0, z, x])], int(m.B[z, x]), int(m.S[z, x])); g[z][W+x] = (ix[int(m.L[1, z, x])], 0, 0); g[H+z][x] = (ix[int(m.L[2, z, x])], 0, 0)
        code = []
        for l, q in enumerate(stage[:2]):                                                              # the opened arch waits beside the map, two layers of it
            for j in range(h):
                for i in range(w): g[H+1+j][W+1+l*4+i] = (ix[int(q[j, i])], int(o.B[z0+j, x0+i]) if l == 0 else 0, 0)
            code.append('    MapGrid_CopyCells(%d, %d, %d, %d, %d, %d);\n' % (W+1+l*4, H+1, w, h, x0+l*W, z0))
        if code: (ROOT/'games/tbs/src/scene/hollow_crown_gate.inc').write_text('/* Generated by hollow_crown.py: the arch behind the royal crest. Grid cells. */\nstatic void HollowCrown_OpenArch(void) {\n'+''.join(code)+'}\n')
        d = base/f'fab_hollow_crown_f{n}'; N = f'Field_FabHollowCrownF{n}'; q = f'games/tbs/src/map/fab_hollow_crown_f{n}'; blob = lambda tag, file: f'.L{N}_{tag}:\n\t.incbin "{q}/{file}"\n\t.balign 4, 0\n'
        (d/'map.s').write_text('\t.include "games/tbs/src/map/map.inc"\n\t.section .rodata\n\t.balign 4\n@ Generated by tools/ashfall_devkit/map_factory/hollow_crown.py; the palace\'s tiles (set 28) in colours of their own.\n'+f'\t.global {N}\n{N}:\n\tmap_header 0, 0, {W*2}, {H*2}, 3, 1, 2, 1, 1, 2, 0, 0\n'
            +''.join(f'\tmap_layer {a}, {b}, 16, 16, 0, 0, 255, 255\n' for a, b in ((0, 0), (W*2, 0), (0, H*2)))+''.join(f'\tmap_offset {N}, .L{N}_{k}\n' for k in ('METATILES', 'SHAPES', 'GRID', 'ANIMATION', 'BLEND', 'MARKERS'))
            +blob('METATILES', 'metatiles.delta1.lz')+blob('SHAPES', 'shapes.table.lz')+blob('GRID', 'map.grid.lz')+blob('ANIMATION', 'tileset_anims.script.lz')+blob('BLEND', 'blend.script.lz')+f'.L{N}_MARKERS:\n\ttreasure_spots_end\n\t.balign 4, 0\n'
            +(f'\t.global Field_FabHollowCrown_Palette\nField_FabHollowCrown_Palette:\n\t.incbin "{q}/palette.gbapal.lz"\n\t.balign 4, 0\n' if n == 1 else ''))
        (d/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in K.mt[u])+'\n' for u in used)); (d/'shapes.tsv').write_text(T['shapes.tsv'].splitlines()[0]+'\n0\t0\t0\t0\n0\t4\t0\t0\n')
        (d/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % c for c in r)+'\n' for r in g)); (d/'tileset_anims.tsv').write_text(K.d['animText']); (d/'blend.tsv').write_text(K.d['blendText'])
    im = Image.fromarray(np.arange(224, dtype=np.uint8).reshape(14, 16), 'P'); im.putpalette([int(v) for c in K.d['palette'] for v in c]+[0]*96); im.save(base/'fab_hollow_crown_f1/palette.png')
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); P = viewer.Project(str(ROOT)); K = C.Kit(P); K.d['palette'] = [dusk(c, i//16, i % 16) for i, c in enumerate(np.array(P.load(HUES)['palette']).reshape(-1, 3))]
    for n, f in FLOORS.items(): a.png and f(K).draw().convert('RGB').save(f'{a.png}/crown{n}.png')
    if a.png: f1(K, True).draw().convert('RGB').save(f'{a.png}/crown1_open.png')
    if a.write: write(K)
