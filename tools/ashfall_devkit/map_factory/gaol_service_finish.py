#!/usr/bin/env python3
"""Round192 lower-floor finishing pass after Map Factory integration.
Only the new floor is edited. Reuses all six native masonry patterns from
Ward, and removes translucent furniture blending locally. The original Ward
lighting, authored geometry, other areas, tile sheets and collision stay intact.
"""
from pathlib import Path
import mapfab as m
import assetforge as af

def finish():
    p=m.ROOT/m.MAPDIR/'fab_gaol_service_lower'
    s=m.Source.get('fab_gaol_service_lower');w=m.Source.get('map_editor_gaolward')
    assert (s.W,s.H,s.offs)==(36,32,[(0,0),(36,0),(0,32)])
    tables=m.Tables(w,existing=(s.d['mt'],s.d['shapes']))
    donor=[tables.adopt(w,w.cell(0,x,8),0) for x in range(19,25)]
    assert all(c[1]==0 for c in donor)
    t=(p/'map.txt').read_text().splitlines();rows=[r.split() for r in t[1:]]
    base=tuple(w.d['mt'][w.cell(0,19,8)[0]&4095]); native=set(tuple(w.d['mt'][n]) for n in (101,434,435,436,437,438))
    count=0
    for y in range(32):
        for x in range(36):
            c=s.cell(0,x,y)
            if c[1]==0 and tuple(s.d['mt'][c[0]&4095]) in native:
                d=donor[(x*13+y*7+(x*y)%5)%len(donor)]
                rows[y][x]=m.hexcell(((c[0]&0xf000)|(d[0]&4095),c[1],c[2]));count+=1
    assert count>150
    (p/'map.txt').write_text(t[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],tables.mt,True))
    (p/'blend.tsv').write_text('control\t0x3f42\nlevel\t0x0010\t43210\njump\t0\nend\n')
    print('native varied floor cells',count)
if __name__=='__main__':finish()
