"""Harbour Mercy, Nereth's first island stop: the original Kalay landing (map row 0x67) without its ship, cropped to the bay and given Nereth's own light.
Usage: harbour_mercy.py [--png FILE] [--write]"""
import argparse, colorsys, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics')]
import viewer
SRC, X0, Z0, W, H = 0x67, 3, 70, 23, 24; MASK = 4095; DIR = ROOT/'games/tbs/src/map/fab_harbour_mercy'; DOOR = ((15, 17), (16, 17))
def light(c):
    """no sun: the sea violet, the grass a cold green, wood and stone dim; thatch, pots and windows keep a little warmth"""
    r, g, b = (int(v) for v in c); h, l, s = colorsys.rgb_to_hls(r/255, g/255, b/255); h *= 360
    if s > .25 and 180 <= h < 260: h, l, s = 258+(h-210)*.25, .10+l*.52, s*.58                          # water
    elif s > .2 and 70 <= h < 180: h, l, s = 146+(h-110)*.15, l*.74, s*.46                              # grass, leaves
    elif s > .3 and 38 <= h < 70: h, l, s = 40, l*.80, s*.50                                            # thatch, planks
    elif s > .3 and (h < 20 or h > 330): h, l, s = h, l*.80, s*.62                                     # pots, red leaves
    else: h, l, s = h*.6+240*.4 if s < .12 else h, l*.72, max(s*.55, .06)                              # rock, bark, plaster
    return [int(round(v*255/8))*8 if v < 1 else 248 for v in colorsys.hls_to_rgb((h % 360)/360, min(l, 1), min(s, 1))]
def build(P):
    d = P.load(SRC); mt, ix = [(0, 0, 0, 0)], {}; off = [(l[0]//2, l[1]//2) for l in d['layers']]; L = np.zeros((3, H, W), int); hi = np.zeros((3, H, W), int); B = np.zeros((H, W), int); S = np.zeros((H, W), int)
    def word(l, x, z):
        w = d['cells'][(z+off[l][1])*128+x+off[l][0]][0]; q = tuple(d['mt'][w & MASK]) if w & MASK else None
        if q is None: return 0, w >> 14 & 3
        if q not in ix: ix[q] = len(mt); mt.append(q)
        return ix[q], w >> 14 & 3
    def put(x, z, sx, sz, ls=(0, 1, 2)):
        for l in ls: L[l, z, x], hi[l, z, x] = word(l, sx, sz)
        if 0 in ls: c = d['cells'][sz*128+sx]; B[z, x], S[z, x] = c[1], c[2]
    for z in range(H):
        for x in range(W): put(x, z, X0+x, Z0+z)
    for z in range(7, 15):                                                                             # the ship's gangway goes: open water and a plain pier edge
        for x in range(0, 2): put(x, z, X0+x, Z0+z-4 if z < 11 else Z0+z+7)
        L[1:, z, 2] = 0; B[z, 2] = 0
        if z in (9, 10): L[1:, z, 3] = 0; B[z, 3] = 0
    B[4:17, 1] = 255; B[:4] = 255; B[B == 242] = 255; B[B == 244] = 255
    ground = {(x, z) for z in range(H) for x in range(W) if B[z, x] == 1}; seen = set(ground); q = list(ground)
    B[18, 15:17] = 0
    for x, z in DOOR: B[z, x] = 50; S[z, x] = 1                                                        # the ward's door is looked at, not entered
    while q:
        x, z = q.pop()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if 0 <= c[0] < W and 0 <= c[1] < H and c not in seen and B[c[1], c[0]] == 0: seen.add(c); q.append(c)
    B[(B == 0) & ~np.array([[(x, z) in seen for x in range(W)] for z in range(H)])] = 255              # what cannot be reached is wall
    pal = np.array([light(c) for c in np.array(d['palette']).reshape(-1, 3)], np.uint8); return d, mt, L, hi, B, S, pal
def draw(P, d, mt, L, pal, show=None):
    pal = pal.reshape(-1, 16, 3); im = Image.new('RGBA', (W*16, H*16), (0, 0, 0, 255))
    for l in range(3):
        for z in range(H):
            for x in range(W):
                w = L[l, z, x]
                if not w: continue
                t = np.zeros((16, 16, 4), np.uint8)
                for q, e in enumerate(mt[w]): p = np.array(viewer.tile_pixels(d['art'], d['header'][7+l]*512+(e & 1023), e)).reshape(8, 8); t[q//2*8:q//2*8+8, q % 2*8:q % 2*8+8] = np.dstack([pal[e >> 12][p], (p > 0)*255])
                im.alpha_composite(Image.fromarray(t, 'RGBA'), (x*16, z*16))
    return im.convert('RGB')
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); P = viewer.Project(str(ROOT)); d, mt, L, hi, B, S, pal = build(P)
    if a.png:
        draw(P, d, mt, L, pal).save(a.png)
        for z in range(H): print('%2d ' % z+''.join('#' if v == 255 else '.' if v == 0 else '*' for v in B[z]))
    if a.write:
        DIR.mkdir(exist_ok=True); N = 'Field_FabHarbourMercy'; q = 'games/tbs/src/map/fab_harbour_mercy'; blob = lambda tag, f: f'.L{N}_{tag}:\n\t.incbin "{q}/{f}"\n\t.balign 4, 0\n'; shapes = d['shapes']; g = [[(0, 255, 0)]*128 for _ in range(128)]
        for z in range(H):
            for x in range(W):
                g[z][x] = (int(hi[0, z, x]) << 14 | int(L[0, z, x]), int(B[z, x]), int(S[z, x]) if B[z, x] != 255 else 0); g[z][W+x] = (int(hi[1, z, x]) << 14 | int(L[1, z, x]), 0, 0); g[H+z][x] = (int(hi[2, z, x]) << 14 | int(L[2, z, x]), 0, 0)
        (DIR/'map.s').write_text('\t.include "games/tbs/src/map/map.inc"\n\t.section .rodata\n\t.balign 4\n@ Generated by tools/ashfall_devkit/map_factory/harbour_mercy.py; tiles of map row 0x67.\n'+f'\t.global {N}\n{N}:\n\tmap_header 0, 0, {W*2}, {H*2}, '+', '.join(str(v) for v in d['header'][4:12])+'\n'
            +''.join(f'\tmap_layer {a_}, {b}, 16, 16, 0, 0, 255, 255\n' for a_, b in ((0, 0), (W*2, 0), (0, H*2)))+''.join(f'\tmap_offset {N}, .L{N}_{k}\n' if k != 'BLEND' or d['blendText'] else f'\tmap_offset {N}\n' for k in ('METATILES', 'SHAPES', 'GRID', 'ANIMATION', 'BLEND', 'MARKERS'))
            +blob('METATILES', 'metatiles.delta1.lz')+blob('SHAPES', 'shapes.table.lz')+blob('GRID', 'map.grid.lz')+blob('ANIMATION', 'tileset_anims.script.lz')+(blob('BLEND', 'blend.script.lz') if d['blendText'] else '')+f'.L{N}_MARKERS:\n\ttreasure_spots_end\n\t.balign 4, 0\n\t.global {N}_Palette\n{N}_Palette:\n\t.incbin "{q}/palette.gbapal.lz"\n\t.balign 4, 0\n')
        (DIR/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in q_)+'\n' for q_ in mt)); (DIR/'shapes.tsv').write_text('shape:u8\theight0:u8\theight1:u8\theight2:u8\n'+''.join('\t'.join(str(v) for v in s)+'\n' for s in shapes))
        (DIR/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % c for c in r)+'\n' for r in g)); (DIR/'tileset_anims.tsv').write_text(d['animText']); d['blendText'] and (DIR/'blend.tsv').write_text(d['blendText'])
        o = Image.open(ROOT/'games/tbs/src/map/fab_nythera_access/palette.png'); n = Image.fromarray(np.arange(224, dtype=np.uint8).reshape(14, 16), 'P'); n.putpalette([int(v) for v in pal.ravel()]+[0]*96); assert n.size == o.size; n.save(DIR/'palette.png')
