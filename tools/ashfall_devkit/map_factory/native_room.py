"""Move one room of an original interior map, whole, into an Ashfall interior: artwork, window light, animation, floor heights and the
jars and crates that can be searched. Only the used metatiles are kept. Usage: native_room.py [--write] [--png FILE] [NAME ...]"""
import argparse, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics'), str(ROOT/'tools/qa/collision')]
import viewer, worldscan
MB_EXAMINE = 50
# name: folder, label, donor map row, donor rectangle in cells (x, z, w, h), examine cells in donor cells, donor behaviours that mean nothing here
ROOMS = {
 'BlackmereHome': ('blackmerehome', 'EditorBlackmereHome', 0x22, (35, 0, 13, 19), ((39, 11), (40, 11), (41, 11))),
 'BlackmereFamilyHome': ('blackmere_familyhome', 'EditorBlackmereFamilyHome', 0x22, (25, 19, 16, 17), ((28, 27),)),
 'BlackmereWorkshop': ('blackmere_workshop', 'EditorBlackmereWorkshop', 0x22, (5, 21, 15, 13), ()),
 'BlackmereDepot': ('blackmeredepot', 'EditorBlackmereDepot', 0x68, (20, 3, 15, 14), ((24, 8), (25, 8)))}
WIDE, TALL = 20, 18                                                                                 # never smaller than the screen, room centred

def source(P, label, kind):
    """repository path of a donor's data, followed through its map.s"""
    rel, s = P.headers[label]; m = re.search(r'^\.L'+label+'_'+kind+r':\s*\n\s*\.incbin\s+"([^"]+)"', s, re.M); return Path(P.path(P.source(m[1], kind))) if m else None

def build(P, name):
    folder, label, row, (x0, z0, w, h), ledger = ROOMS[name]; d = P.load(row); W, H = max(WIDE, w+4), max(TALL, h+2); ox, oz = (W-w)//2, (H-h)//2
    pri = d['header'][4:7]; at = [(l[0]//2, l[1]//2) for l in d['layers']]; side = [(0, 0) if a == (0, 0) else (W, 0) if a[1] == 0 else (0, H) for a in at]; grid = {}; used = {0: 0}; shapes = [list(s) for s in d['shapes']]; doors = []
    flat = next(i for i, s in enumerate(shapes) if s == [0, 0, 0, 0]); solid = next((i for i, s in enumerate(shapes) if s == [0, 2, 0, 0]), None)
    if solid is None: solid = len(shapes); shapes.append([0, 2, 0, 0])
    for l in range(3):
        for z in range(h):
            for x in range(w):
                p, b, s = d['cells'][(at[l][1]+z0+z)*128+at[l][0]+x0+x]; n = used.setdefault(p & 4095, len(used))
                if l == 0:
                    if (x0+x, z0+z) in ledger: b, s = MB_EXAMINE, solid
                    elif 1 <= b <= 9: b = 1; doors.append((ox+x, oz+z))
                    elif 10 <= b <= 239: b = 255
                    if b == 0 and not (0 < x < w-1 and 0 < z < h-1): b = 255
                grid[side[l][0]+ox+x, side[l][1]+oz+z] = (p & ~4095 | n, b, s)
    # what the donor leaves open outside its walls is closed here: only ground joined to the door stays
    start = [(x, z-1) for x, z in doors]; seen = set(start); q = list(start)
    while q:
        x, z = q.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (x+a, z+b)
            if c not in seen and c in grid and c[0] < W and c[1] < H and grid[c][1] == 0: seen.add(c); q.append(c)
    for (x, z), (p, b, s) in list(grid.items()):
        if x < W and z < H and b == 0 and (x, z) not in seen: grid[x, z] = (p, 255, s)
    return dict(W=W, H=H, off=(ox-x0, oz-z0), pri=pri, chars=d['header'][7:10], side=side, grid=grid, mt=[d['mt'][k] for k in used], shapes=shapes, doors=doors, seen=seen, d=d, row=row, folder=folder, label=label)

def write(P, name, r):
    base = ROOT/'games/tbs/src/map'/('map_editor_'+r['folder']); L = 'Field_'+r['label']; donor = P.rows[r['row']][0]; f = lambda b: 'blend' if b == 'BLEND' else 'anim'
    s = f'\t.include "games/tbs/src/map/map.inc"\n\t.section .rodata\n\t.balign 4\n\t.global {L}\n{L}:\n\tmap_header 0, 0, {r["W"]*2}, {r["H"]*2}, '+', '.join(map(str, [*r['pri'], *r['chars'], 0, 0]))+'\n'
    s += ''.join(f'\tmap_layer {a*2}, {b*2}, 16, 16, 0, 0, 255, 255\n' for a, b in r['side'])
    parts = (('METATILES', 'metatiles.delta1.lz'), ('SHAPES', 'shapes.table.lz'), ('GRID', 'map.grid.lz'), ('ANIMATION', 'tileset_anims.script.lz'), ('BLEND', 'blend.script.lz'))
    s += ''.join(f'\tmap_offset {L}, .L{L}_{k}\n' for k, _ in parts)+f'\tmap_offset {L}, .L{L}_MARKERS\n'+''.join(f'.L{L}_{k}:\n\t.incbin "games/tbs/src/map/map_editor_{r["folder"]}/{n}"\n\t.balign 4, 0\n' for k, n in parts)
    s += f'.L{L}_MARKERS:\n\ttreasure_spots_end\n\t.balign 4, 0\n\t.global Tileset_{r["label"]}Palette\nTileset_{r["label"]}Palette:\n\t.incbin "games/tbs/src/map/map_editor_{r["folder"]}/palette.gbapal.lz"\n\t.balign 4, 0\n'
    (base/'map.s').write_text(s); (base/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in q)+'\n' for q in r['mt']))
    old = (base/'shapes.tsv').read_text().splitlines()[0]; (base/'shapes.tsv').write_text(old+'\n'+''.join('\t'.join(map(str, q))+'\n' for q in r['shapes']))
    (base/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % r['grid'][x, z] if (x, z) in r['grid'] else '0:ff:0' for x in range(r['W']*2))+'\n' for z in range(r['H']*2)))
    for k, n in (('ANIMATION', 'tileset_anims.tsv'), ('BLEND', 'blend.tsv')): (base/n).write_text(source(P, donor, k).read_text())
    pal = Path(P.path(P.source(P.labels[P.rows[r['row']][1]], 'PALETTE'))); (base/'palette.png').write_bytes(pal.read_bytes())
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('names', nargs='*'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); P = viewer.Project(str(ROOT))
    for n in a.names or ROOMS:
        r = build(P, n); print(n, (r['W'], r['H']), 'donor cell + ', r['off'], 'doors', r['doors'], 'open', len(r['seen']), 'metatiles', len(r['mt']))
        for z in range(r['H']): print('%3d ' % z+''.join('D' if (x, z) in r['doors'] else '.' if (x, z) in r['seen'] else 'L' if r['grid'].get((x, z), (0, 0, 0))[1] == MB_EXAMINE else 'j' if r['grid'].get((x, z), (0, 255, 0))[1] >= 240 and r['grid'].get((x, z), (0, 255, 0))[1] != 255 else '#' for x in range(r['W'])))
        if a.write: write(P, n, r)
