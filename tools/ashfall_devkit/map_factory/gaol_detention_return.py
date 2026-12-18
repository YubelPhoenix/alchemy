#!/usr/bin/env python3
"""R652: map-local rescue-gated return passage, native masonry and gate donors."""
import json
import mapfab as m
import assetforge

REF = 'fab_gaol_detention'
# Original two-lane hall is our native architectural donor.
ROWS = {17:24,18:25,19:27,20:28,21:25,22:26,23:27,24:28,25:25,26:29}

def apply():
    s = m.Source.get(REF)
    p = m.ROOT / m.MAPDIR / REF / 'map.txt'
    assert (s.W,s.H,s.offs) == (44,40,[(0,0),(44,0),(0,40)])
    review = assetforge.donor_review(dict(source=REF,origin=[19,24],w=4,h=6,cells=[],overhead=[]))
    lines = p.read_text().splitlines()
    rows = [r.split() for r in lines[1:]]
    changes = []
    def put(x,y,cell):
        value = m.hexcell(cell)
        if rows[y][x] != value:
            changes.append((x,y,rows[y][x],value))
            rows[y][x] = value
    for y,dy in ROWS.items():
        for x in range(35,39):
            assert s.cell(0,x,y)==(0,255,0), (x,y)
            # Keep existing wall edges and torch at the two room thresholds.
            if y in (17,26) and x in (35,38):
                continue
            for layer,(ox,oy) in enumerate(s.offs):
                source_y = 27 if x in (35,38) and 18 <= y <= 25 else dy
                put(x+ox,y+oy,s.cell(layer,x-16,source_y))
    # Copy the existing open rescue-gate strip into previously unused packed cells.
    for i in range(6):
        assert s.d['cells'][40*128+62+i] == (0,255,0)
        put(62+i,40,s.d['cells'][40*128+50+i])
    p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    print(json.dumps(dict(donor_review=review,changes=changes,gate=[36,22,2,1],open_strip=[62,40,6,1]),indent=2))

if __name__ == '__main__':
    apply()
