"""The Sepulcher of Kings, in the original palace's stone (castle_dress.py) with its carved tombs, like Hollow Crown but older: above, the hall of the later kings, in pale
stone and blue; below, the first ones, in black stone with hardly a lamp, and the wall that was opened. The epitaphs, the weight, the seals and the guardian stand where
they always stood. Each gate is a plan with and without its floor; the open one waits beside the map. Usage: sepulcher.py [--png DIR] [--write]"""
import argparse, colorsys
import numpy as np
from PIL import Image
import castle_dress as C
from castle_dress import ROOT, viewer
from dunrath_castle import furnish, URN
from hollow_crown import tomb as carve, flowers, HUES, R, FLOOR
SIZE = {1: (48, 40), 2: (64, 40)}
def pale(c, row, i):
    """the later kings: moon-coloured stone, blue carpets, lamps that are still lit"""
    r, g, b = (int(v)/255 for v in c); h, l, q = colorsys.rgb_to_hls(r, g, b)
    if row in (3, 6, 7, 8, 9): h, l, q = (.60, FLOOR[i-9]*{3: 1.12, 6: 1.2, 7: 1, 8: .9, 9: .8}[row], .16) if 9 <= i <= 14 else (.13, l*.86, min(.16, q*.3+.03))
    elif row in (2, 10) and 7 <= i <= 11: h, l, q = .62, l*.66, .62
    elif row in (4, 11): h, l, q = .13, l*1.0, q*.5
    elif row == 5 and i < 9: h, l, q = .10, .30+l*.30, .26
    return [min(248, int(round(v*255/8))*8) for v in colorsys.hls_to_rgb(h, min(1, l), q)]
def black(c, row, i):
    """the first ones: wet black stone and rust, cold as the bottom of a well"""
    r, g, b = (int(v)/255 for v in c); h, l, q = colorsys.rgb_to_hls(r, g, b)
    if row in (3, 6, 7, 8, 9): h, l, q = (.52, FLOOR[i-9]*{3: .92, 6: 1, 7: .84, 8: .74, 9: .64}[row], .20) if 9 <= i <= 14 else (.50, l*.68 if l > .4 else l*.74, min(.26, q*.5+.05))
    elif row in (2, 10) and 7 <= i <= 11: h, l, q = .05, l*.42, .38
    elif row in (4, 11): l, q = l*.72, q*.7
    elif row == 5 and i < 9: h, l, q = .07, .18+l*.24, .30
    return [min(248, int(round(v*255/8))*8) for v in colorsys.hls_to_rgb(h, l, q)]
FL = {1: R(37, 38, 32, 38) | R(32, 43, 26, 31) | R(13, 31, 27, 30) | R(8, 28, 23, 30) | R(41, 42, 13, 25) | R(36, 44, 7, 12) | R(17, 42, 16, 19) | R(21, 32, 13, 15) | R(27, 28, 20, 22) | R(11, 15, 12, 22) | R(7, 16, 6, 11) | R(11, 12, 0, 5),
      2: R(20, 21, 34, 39) | R(16, 37, 30, 33) | R(5, 16, 28, 33) | R(6, 7, 25, 27) | R(14, 15, 25, 27) | R(5, 17, 19, 24) | R(18, 27, 21, 23) | R(28, 41, 20, 26) | R(36, 37, 27, 29) | R(40, 41, 13, 19) | R(13, 14, 13, 18) | R(6, 19, 7, 12) | R(20, 23, 9, 11) | R(24, 45, 7, 12)
         | R(46, 48, 9, 11) | R(49, 60, 8, 16) | R(52, 58, 4, 19)}
GATES = {1: {'DESCENT': R(11, 12, 3, 5)}, 2: {'BURIAL': R(13, 14, 14, 16), 'GALLERY': R(21, 23, 9, 11)}}
BOX = {'DESCENT': (10, 2, 4, 5), 'BURIAL': (12, 13, 4, 5), 'GALLERY': (20, 6, 5, 7)}
NAMED = {1: {(23, 13): 52, (29, 13): 53, (37, 8): 54, (42, 8): 55, (17, 24): 56}, 2: {(26, 8): 52, (34, 8): 53, (42, 8): 54, (9, 29): 55}}      # what the scene tables answer
def tomb(m, x, z, n):
    carve(m, x, z); v = NAMED[n].get((x, z))
    if v: m.B[z:z+3, x:x+2] = v; m.S[z:z+3, x:x+2] = 1
def plan(K, n, shut):
    f = set(FL[n])
    for g in shut: f -= GATES[n][g]
    m = C.Castle(K, *SIZE[n], f); assert not m.check(), (n, shut, sorted(m.check())); return m.lay()
def f1(K, shut=('DESCENT',)):
    m = plan(K, 1, shut)
    m.rug(36, 27, 39, 31); m.rug(16, 27, 30, 29); m.rug(25, 14, 28, 18); m.rug(39, 9, 41, 12); m.rug(10, 8, 13, 10)
    for c in ((23, 13), (29, 13), (37, 8), (42, 8), (17, 24), (20, 24), (23, 24), (8, 8), (14, 8)): tomb(m, *c, 1)
    for x, z in ((22, 12), (31, 12), (38, 6), (41, 6), (35, 25), (39, 25), (19, 22), (22, 22), (9, 22), (18, 15), (8, 5), (14, 5)): m.lamp(x, z)
    for c in ((33, 27), (43, 27), (9, 26)): m.vase(*c)
    for c in ((25, 15), (28, 15), (39, 10), (41, 10)): flowers(m, *c)
    furnish(m, *((URN, x, z) for x, z in ((8, 30), (43, 31), (16, 11), (7, 11), (21, 15), (32, 15), (36, 12), (44, 12), (19, 24), (22, 24))))      # what the living bring; below, nobody has for a long time
    m.B[0, 11:13] = 2
    return m
def f2(K, shut=('BURIAL', 'GALLERY')):
    m = plan(K, 2, shut)
    for c in ((26, 8), (30, 8), (34, 8), (38, 8), (42, 8), (6, 29), (9, 29), (12, 29), (24, 30), (28, 30), (32, 30), (29, 20), (34, 20), (38, 20), (50, 9), (59, 9), (16, 8)): tomb(m, *c, 2)
    for x, z in ((28, 6), (36, 6), (15, 6), (31, 19), (8, 27), (19, 29), (30, 29), (54, 3), (56, 3)): m.lamp(x, z)
    m.rug(12, 8, 14, 12); m.rug(50, 14, 52, 16); m.rug(58, 14, 60, 16); m.rug(54, 7, 56, 12); m.bed(7, 8); m.barrel(9, 8); m.vase(9, 10)                                   # he sleeps here
    m.B[39, 20:22] = 1
    return m
FLOORS = {1: f1, 2: f2}
def write(K):
    base = ROOT/'games/tbs/src/map'; code = []
    for n, f in FLOORS.items():
        W, H = SIZE[n]; m = f(K); g = [[(0, 255, 0)]*128 for _ in range(128)]; stages = []; X = W+1
        for k, cells in GATES[n].items():                                                              # the opened gate waits beside the map, two layers of it
            o = f(K, tuple(q for q in GATES[n] if q != k)); x0, z0, w, h = BOX[k]
            for l in range(3): d = np.argwhere(o.L[l] != m.L[l]); assert all(z0 <= z < z0+h and x0 <= x < x0+w for z, x in d), (k, l, d.tolist())
            assert (o.L[2] == m.L[2]).all(); stages.append((k, x0, z0, w, h, o, X)); X += 2*w+2
        assert X <= 128; used = sorted({int(v) for v in m.L.ravel()} | {int(v) for s in stages for l in (0, 1) for v in s[5].L[l].ravel()} | {0}); ix = {v: i for i, v in enumerate(used)}
        for z in range(H):
            for x in range(W): g[z][x] = (int(m.pri[z, x]) << 14 | ix[int(m.L[0, z, x])], int(m.B[z, x]), int(m.S[z, x])); g[z][W+x] = (ix[int(m.L[1, z, x])], 0, 0); g[H+z][x] = (ix[int(m.L[2, z, x])], 0, 0)
        for k, x0, z0, w, h, o, X in stages:
            c = ''
            for l in (0, 1):
                for j in range(h):
                    for i in range(w): g[H+1+j][X+l*(w+1)+i] = (ix[int(o.L[l, z0+j, x0+i])], int(o.B[z0+j, x0+i]) if l == 0 else 0, 0)
                c += '    MapGrid_CopyCells(%d, %d, %d, %d, %d, %d);\n' % (X+l*(w+1), H+1, w, h, x0+l*W, z0)
            code.append('static void Sepulcher_Open%s(void) {\n%s}\n' % (k.capitalize(), c))
        d = base/f'fab_sepulcher_f{n}'; N = f'Field_FabSepulcherF{n}'; q = f'games/tbs/src/map/fab_sepulcher_f{n}'; blob = lambda tag, file: f'.L{N}_{tag}:\n\t.incbin "{q}/{file}"\n\t.balign 4, 0\n'
        (d/'map.s').write_text('\t.include "games/tbs/src/map/map.inc"\n\t.section .rodata\n\t.balign 4\n@ Generated by tools/ashfall_devkit/map_factory/sepulcher.py; the palace\'s tiles (set 28) in colours of their own.\n'+f'\t.global {N}\n{N}:\n\tmap_header 0, 0, {W*2}, {H*2}, 3, 1, 2, 1, 1, 2, 0, 0\n'
            +''.join(f'\tmap_layer {a}, {b}, 16, 16, 0, 0, 255, 255\n' for a, b in ((0, 0), (W*2, 0), (0, H*2)))+''.join(f'\tmap_offset {N}, .L{N}_{k}\n' for k in ('METATILES', 'SHAPES', 'GRID', 'ANIMATION', 'BLEND', 'MARKERS'))
            +blob('METATILES', 'metatiles.delta1.lz')+blob('SHAPES', 'shapes.table.lz')+blob('GRID', 'map.grid.lz')+blob('ANIMATION', 'tileset_anims.script.lz')+blob('BLEND', 'blend.script.lz')+f'.L{N}_MARKERS:\n\ttreasure_spots_end\n\t.balign 4, 0\n'
            +f'\t.global {N}_Palette\n{N}_Palette:\n\t.incbin "{q}/palette.gbapal.lz"\n\t.balign 4, 0\n')
        (d/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in K.mt[u])+'\n' for u in used))
        (d/'shapes.tsv').write_text((base/'fab_hollow_crown_f1/shapes.tsv').read_text()); (d/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % c for c in r)+'\n' for r in g))
        (d/'tileset_anims.tsv').write_text(K.d['animText']); (d/'blend.tsv').write_text(K.d['blendText'])
        im = Image.fromarray(np.arange(224, dtype=np.uint8).reshape(14, 16), 'P'); im.putpalette([int(v) for c in K.hues[n] for v in c]+[0]*96); im.save(d/'palette.png')
    (ROOT/'games/tbs/src/scene/sepulcher_gates.inc').write_text('/* Generated by sepulcher.py: the stair, the way to the first king, and the gallery. Grid cells. */\n'+''.join(code))
def kit(P):
    K = C.Kit(P); src = np.array(P.load(HUES)['palette']).reshape(-1, 3); K.hues = {n: [f(c, i//16, i % 16) for i, c in enumerate(src)] for n, f in ((1, pale), (2, black))}; return K
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); K = kit(viewer.Project(str(ROOT)))
    for n, f in FLOORS.items():
        if a.png: K.d['palette'] = K.hues[n]; f(K).draw().convert('RGB').save(f'{a.png}/sep{n}.png'); f(K, ()).draw().convert('RGB').save(f'{a.png}/sep{n}_open.png')
    if a.write: write(K)
