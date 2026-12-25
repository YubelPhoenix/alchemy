"""Dunrath Citadel in the original palace's stone (castle_dress.py). Rooms, people, scripted walks and coordinates are those of the flat plans.
Usage: dunrath_castle.py [--png DIR] [--write]"""
import argparse, re, subprocess
import castle_dress as C
from castle_dress import ROOT, viewer
BASE = 'cab5fd7d'                                                                                       # the last commit with the flat floors
def git(p): return subprocess.run(['git', 'show', f'{BASE}:games/tbs/src/map/{p}'], cwd=ROOT, capture_output=True, check=True, text=True).stdout
def flat(n):
    f = f'fab_dunrath_citadel_f{n}/'; W, H = (int(v)//2 for v in re.search(r'map_header 0, 0, (\d+), (\d+)', git(f+'map.s')).groups()); g = [[tuple(int(v, 16) for v in q.split(':')) for q in r.split()] for r in git(f+'map.txt').split('\n')[1:] if r]
    props = {(x, z) for z in range(H) for x in range(W) if g[z][x][1] == 255 and g[z][x][0] & 4095}; return W, H, {(x, z) for z in range(H) for x in range(W) if g[z][x][1] != 255} | props, {(x, z): g[z][x][1] for z in range(H) for x in range(W) if 0 < g[z][x][1] < 255}
def plan(K, n, fill=(), cut=()):
    W, H, f, b = flat(n); f = (f | set(fill))-set(cut); m = C.Castle(K, W, H, f); assert not m.check(), (n, sorted(m.check())); m.lay()
    for (x, z), v in b.items():
        if (x, z) in f: m.B[z, x] = v
    return m
# the palace's own furniture, where it stands there: x, z, width, height
TALL, LAID, WIDE, BIGBED = (11, 4, 1, 3), (19, 4, 1, 3), (24, 9, 3, 2), (39, 44, 3, 3); STOOL, URN, BARREL, WOOD = (25, 11, 1, 1), (29, 5, 1, 1), (29, 9, 1, 1), (3, 61, 1, 1)
SHELF = (6, 1, 2, 3)
def furnish(m, *things):
    """(piece, x, z of its top left square): on open floor only, and nobody walks through it (nothing here is drawn over people, so no row of it can be stood behind)"""
    for (sx, sz, w, h), x, z in things:
        foot = [(x+i, z+j) for j in range(h) for i in range(w)]; assert all(c in m.f and m.B[c[1], c[0]] == 0 for c in foot), ((sx, sz), x, z, [c for c in foot if c not in m.f or m.B[c[1], c[0]]])
        m.put(x, z, sx, sz, w, h, (2,))
        for a, b in foot: m.B[b, a] = 255
row = lambda z, a, b: [(x, z) for x in range(a, b+1)]
def f1(K):
    m = plan(K, 1, fill=row(34, 30, 32), cut=[c for z in range(4) for c in row(z, 26, 27)]+[(33, 32), (34, 32), (37, 32), (38, 32)]); m.door(26, 3); m.B[3, 26] = m.B[3, 27] = 2
    m.shelf(20, 18); m.shelf(32, 27); m.shelf(28, 31); m.cabinet(36, 27); m.desk(17, 20); m.desk(32, 30, 3); m.bed(46, 15); m.bed(39, 15); m.bed(42, 26)
    for c in ((28, 6), (23, 7), (23, 8), (3, 24), (8, 24), (9, 24), (3, 27), (4, 27), (19, 32), (20, 32)): m.barrel(*c)
    m.rug(20, 35, 28, 38); m.rug(16, 21, 20, 23)
    for c in ((23, 30), (32, 7), (37, 7), (42, 7), (8, 20), (12, 20), (10, 34), (14, 34), (41, 34), (39, 14)): m.banner(*c)
    for c in ((35, 7), (40, 7), (10, 20), (12, 34), (26, 30), (34, 26), (41, 14)): m.lamp(*c)
    furnish(m, (BARREL, 3, 23), (BARREL, 3, 25), (URN, 4, 23), (WOOD, 3, 26), (BARREL, 9, 23), (BARREL, 9, 25), (URN, 9, 26), (WOOD, 9, 27), (WOOD, 8, 27),            # the stores
            (TALL, 15, 18), (STOOL, 19, 20), (URN, 21, 20), (WIDE, 22, 31), (STOOL, 23, 33), (URN, 19, 38), (URN, 29, 38), (URN, 32, 31),                              # the clerk of the gate; the gate guard's table
            (TALL, 38, 27), (STOOL, 33, 31), (STOOL, 35, 30), (URN, 35, 27),                                                                                         # who is off duty
            (TALL, 41, 15), (LAID, 44, 26), (STOOL, 42, 18), (URN, 38, 19), (BARREL, 47, 19), (BARREL, 47, 26), (URN, 47, 27),                                        # bunks and their lockers
            (WOOD, 29, 6), (URN, 23, 9), (BARREL, 23, 10), (URN, 44, 9))
    return m
def f2(K):
    m = plan(K, 2, cut=[c for z in range(4) for c in row(z, 39, 40)]+[(x, 18) for x in (16, 17, 19, 20, 21, 22)]); m.door(39, 3); m.B[3, 39] = m.B[3, 40] = 2
    for c in ((36, 7), (16, 14), (21, 14), (16, 21), (20, 21), (4, 29), (8, 29)): m.shelf(*c)
    for c in ((38, 10), (18, 24), (5, 36), (42, 31), (41, 34)): m.desk(*c)
    m.bed(25, 21); m.bed(28, 21); m.rug(9, 11, 12, 14); m.rug(22, 34, 28, 37); m.desk(20, 16); m.B[16, 20] = m.B[16, 21] = 200; m.S[16, 20] = m.S[16, 21] = 1
    for c in ((18, 13), (26, 20), (31, 23), (36, 23), (15, 34), (18, 34), (31, 32)): m.banner(*c)
    for c in ((10, 9), (33, 23), (13, 23), (6, 28), (24, 31), (33, 32)): m.lamp(*c)
    furnish(m, (SHELF, 4, 31), (SHELF, 6, 31), (SHELF, 9, 31), (STOOL, 7, 36), (STOOL, 10, 35), (URN, 4, 36),                                                       # the rolls stand in rows
            (STOOL, 17, 24), (URN, 21, 22), (TALL, 16, 15), (STOOL, 19, 16), (STOOL, 24, 26), (URN, 29, 26), (TALL, 36, 9), (STOOL, 37, 10), (BARREL, 41, 7), (URN, 41, 12),
            (LAID, 8, 12), (STOOL, 9, 10), (URN, 13, 10), (URN, 13, 15),                                                                                             # where the clerk hides
            (BARREL, 36, 30), (BARREL, 36, 31), (WOOD, 37, 30), (STOOL, 43, 34), (URN, 22, 38), (URN, 28, 38))
    return m
def f3(K, passage=False):
    m = plan(K, 3, fill=[(35, 30), (35, 31), (35, 32)]+([(x, z) for z in range(22, 27) for x in (32, 33)] if passage else []), cut=row(33, 30, 34)+row(33, 36, 39))
    m.shelf(17, 18); m.shelf(11, 31); m.desk(19, 20); m.desk(9, 35); m.bed(34, 16); m.bed(30, 27); m.bed(37, 27); m.rug(4, 19, 10, 23); m.rug(21, 34, 28, 37)
    for c in ((4, 17), (9, 17), (21, 17), (13, 21), (26, 19), (15, 35), (24, 32)): m.banner(*c)
    for c in ((6, 17), (29, 19), (17, 35), (26, 32), (36, 26)): m.lamp(*c)
    furnish(m, (BIGBED, 3, 23), (LAID, 3, 19), (TALL, 11, 18), (URN, 11, 25), (URN, 10, 18), (STOOL, 21, 20), (URN, 23, 18), (TALL, 36, 16), (BARREL, 31, 16), (URN, 31, 17),      # the captain sleeps where he works
            (URN, 34, 27), (WIDE, 42, 27), (STOOL, 43, 29), (BARREL, 44, 32), (BARREL, 44, 33), (WOOD, 44, 31),                                                      # a pot of water in the cell; the warder's table
            (BARREL, 7, 38), (BARREL, 8, 38), (LAID, 13, 33), (STOOL, 11, 35), (WOOD, 7, 31), (URN, 21, 38))      # none by 28,38: the freed man walks there
    return m
FLOORS = {1: f1, 2: f2, 3: f3}
GATES = {'Cell': (35, 30, 1, 3), 'Passage': (30, 21, 6, 7)}                                            # what the scripts open: x, z, width, height
def barrier(m): m.put(35, 30, 11, 4, 1, 3, (2,)); m.B[30:33, 35] = 255                                  # stacked timbers across the cell's doorway
def write(K):
    base = ROOT/'games/tbs/src/map'; code = ['/* Generated by dunrath_castle.py: the cell and the service passage of Dunrath, floor 3. Grid cells. */\n']
    for n, f in FLOORS.items():
        m = f(K); o = f3(K, True) if n == 3 else m; W, H = m.W, m.H; stage = {}
        if n == 3:
            for k, (x, z, w, h) in GATES.items(): stage[k] = [(l, x, z, w, h, o.L[l, z:z+h, x:x+w].copy(), o.B[z:z+h, x:x+w].copy()) for l in ((0, 2) if k == 'Cell' else (0, 1))]
            barrier(m)
        used = sorted({int(v) for v in m.L.ravel()} | {int(v) for q in stage.values() for s in q for v in s[5].ravel()} | {0}); ix = {v: i for i, v in enumerate(used)}; g = [[(0, 255, 0)]*128 for _ in range(128)]
        for z in range(H):
            for x in range(W): g[z][x] = (int(m.pri[z, x]) << 14 | ix[int(m.L[0, z, x])], int(m.B[z, x]), int(m.S[z, x])); g[z][W+x] = (ix[int(m.L[1, z, x])], 0, 0); g[H+z][x] = (ix[int(m.L[2, z, x])], 0, 0)
        sx, sz = W+1, H+1
        for k, q in stage.items():
            code.append('static void Northroad_DunrathCopy%s(void) {\n' % k)
            for l, x, z, w, h, a, b in q:
                for j in range(h):
                    for i in range(w): g[sz+j][sx+i] = (ix[int(a[j, i])], int(b[j, i]) if l == 0 else 0, 0)
                code.append('    MapGrid_CopyCells(%d, %d, %d, %d, %d, %d);\n' % (sx, sz, w, h, x+(W if l == 1 else 0), z+(H if l == 2 else 0))); sz += h+1
            code.append('}\n')
        d = base/f'fab_dunrath_citadel_f{n}'; old = git(f'fab_dunrath_citadel_f{n}/map.s'); N = re.search(r'\.global (Field_FabDunrath\w+?)\n', old).group(1); L = '.L'+N; q = f'games/tbs/src/map/fab_dunrath_citadel_f{n}'; blob = lambda tag, file: f'{L}_{tag}:\n\t.incbin "{q}/{file}"\n\t.balign 4, 0\n'; tail = old[old.index(f'\t.global {N}_Palette'):] if f'{N}_Palette' in old else ''
        (d/'map.s').write_text('\t.include "games/tbs/src/map/map.inc"\n\t.section .rodata\n\t.balign 4\n@ Generated by tools/ashfall_devkit/map_factory/dunrath_castle.py; tileset 28 (maps.c).\n'+f'\t.global {N}\n{N}:\n\tmap_header 0, 0, {W*2}, {H*2}, 3, 1, 2, 1, 1, 2, 0, 0\n'
            +''.join(f'\tmap_layer {a}, {b}, 16, 16, 0, 0, 255, 255\n' for a, b in ((0, 0), (W*2, 0), (0, H*2)))+''.join(f'\tmap_offset {N}, {L}_{k}\n' for k in ('METATILES', 'SHAPES', 'GRID', 'ANIMATION', 'BLEND', 'MARKERS'))
            +blob('METATILES', 'metatiles.delta1.lz')+blob('SHAPES', 'shapes.table.lz')+blob('GRID', 'map.grid.lz')+blob('ANIMATION', 'tileset_anims.script.lz')+blob('BLEND', 'blend.script.lz')+f'{L}_MARKERS:\n\ttreasure_spots_end\n\t.balign 4, 0\n'+tail)
        (d/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in K.mt[u])+'\n' for u in used)); (d/'shapes.tsv').write_text((d/'shapes.tsv').read_text().splitlines()[0]+'\n0\t0\t0\t0\n'+('0\t4\t0\t0\n' if n == 2 else ''))
        (d/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % c for c in r)+'\n' for r in g)); (d/'tileset_anims.tsv').write_text(K.d['animText']); (d/'blend.tsv').write_text(K.d['blendText'])
    (ROOT/'games/tbs/src/scene/dunrath_gates.inc').write_text(''.join(code))
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); K = C.Kit(viewer.Project(str(ROOT)))
    for n, f in FLOORS.items():
        m = f(K); n == 3 and barrier(m); a.png and m.draw().convert('RGB').save(f'{a.png}/dunrath{n}.png'); print(n, m.W, m.H, int((m.B == 0).sum()))
    if a.png: f3(K, True).draw().convert('RGB').save(f'{a.png}/dunrath3_open.png')
    if a.write: write(K)
