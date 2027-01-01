#!/usr/bin/env python3
"""Finish the Nythera meeting house after its room spec has been generated.

Derive the rug trim from its existing floor tiles; restore the stone floor
at the doorway, cap the front wall and leave all actor-space collision,
height, priority, furniture, and exit cells alone. Idempotent on the
committed map; refuses unexpected metatile layouts rather than guessing.
"""
from pathlib import Path
import argparse
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
ROOM = ROOT / 'games/tbs/src/map/fab_moonlightmeeting'

def finish(room=ROOM):
    p = room / 'map.txt'
    t = room / 'metatiles.tsv'
    lines = p.read_text().splitlines()
    assert lines[0].startswith('grid:128x128\tat:0,0')
    grid = [row.split() for row in lines[1:]]
    head, *raw = t.read_text().splitlines()
    mt = [tuple(int(v, 0) for v in row.split()) for row in raw if row]
    floor, blue, teal = (mt[i] for i in (9, 26, 27))
    assert floor == (0x3010, 0x3010, 0x3011, 0x3012)
    assert blue == tuple((v & 0xfff) | 0x4000 for v in floor)
    assert teal == tuple((v & 0xfff) | 0x5000 for v in floor)
    assert mt[8] == (0x1002, 0x1001, 0x1004, 0x1003)
    assert mt[2] == (0x1005, 0x1405, 0x1006, 0x1406)

    def tile(entries):
        if entries not in mt:
            mt.append(entries)
        return mt.index(entries)

    def paint(x, z, m, allow):
        w, b, h = grid[z][x].split(':')
        v = int(w, 16)
        if v & 4095 not in {*allow, m}:
            raise ValueError(f'Unexpected room tile at {(x,z)}: {w}')
        grid[z][x] = f'{v & 0xf000 | m:x}:{b}:{h}'

    threshold_entries = tuple((v & 0xfff) | 0x6000 for v in floor)
    # Narrow the existing long blue strip to a rug with one continuous
    # teal border. Its ends stop before the entry and below the statue.
    rug = {}
    for z in range(7, 13):
        for x in range(9, 12):
            entries = tuple(teal[q] if ((x == 9 and q % 2 == 0) or
                                       (x == 11 and q % 2 == 1) or
                                       (z == 7 and q < 2) or
                                       (z == 12 and q >= 2)) else blue[q]
                            for q in range(4))
            rug[x,z] = tile(entries)
    for z in range(7, 18):
        for x in range(8, 13):
            paint(x,z,rug.get((x,z),9),(9,26,27,*rug.values(),*([mt.index(threshold_entries)] if threshold_entries in mt else [])))

    # The front wall's broad dark strip gets the same masonry cap as
    # the back wall. The existing front lip on layer 1 stays in place.
    for x in (*range(1,8),*range(13,19)):
        paint(x,14,8,(4,8))
        paint(x,15,2,(0,2))

    # The same open five-cell doorway gets a floor threshold, framed by
    # the existing side walls and two stone caps at its jambs.
    for x in (7,13):
        paint(x,16,8,(4,11,8))
    # Keep the threshold visibly walkable. A reserved empty palette row
    # recolors the existing floor texture into pale moonlit stone.
    palette_path = room / 'palette.png'
    im = Image.open(palette_path)
    assert im.mode == 'P'
    pal = im.getpalette()
    stone = []
    for i in range(16):
        r,g,b = pal[48*3+i*3:48*3+i*3+3]
        lum = round((r+g+b)/24)*8
        stone.extend((lum,lum,min(248,lum+8)) if i else (r,g,b))
    old_stone = pal[96*3:112*3]
    if any(e >> 12 == 6 for m in mt for e in m) and old_stone != stone:
        raise ValueError('Meeting house palette row 6 is already in use')
    if old_stone != stone and any(old_stone):
        raise ValueError('Meeting house palette row 6 no longer empty')
    pal[96*3:112*3] = stone
    im.putpalette(pal)
    threshold = tile(threshold_entries)
    for x in range(8,13):
        paint(x,15,threshold,(9,threshold))

    p.write_text('\n'.join([lines[0], *(' '.join(r) for r in grid)])+'\n')
    im.save(palette_path)
    t.write_text(head+'\n'+''.join('\t'.join(f'0x{v:x}' for v in m)+'\n' for m in mt))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write', action='store_true', required=True)
    ap.parse_args()
    finish()
