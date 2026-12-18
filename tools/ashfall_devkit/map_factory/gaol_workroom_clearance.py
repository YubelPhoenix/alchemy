#!/usr/bin/env python3
"""Round 215: relocate the existing workroom desk, preserving all gate donors.
Map Factory native source-cell transfer, no new tiles or collision shapes.
"""
import mapfab as m
import assetforge as af

def apply():
    s=m.Source.get('fab_gaol_service_lower'); p=m.ROOT/m.MAPDIR/s.dir/'map.txt'
    assert (s.W,s.H,s.offs)==(36,32,[(0,0),(36,0),(0,32)])
    assert [s.cell(0,x,14)[1] for x in (3,4,5,6)]==[0,0,255,0]
    assert [s.cell(2,x,14)[0] for x in (3,4,5,6)]==[0,0,5,5]
    lines=p.read_text().splitlines(); rows=[r.split() for r in lines[1:]]
    for i,(ox,oy) in enumerate(s.offs):
        for dest,src in ((3,5),(4,6),(5,3),(6,4)):
            rows[14+oy][dest+ox]=m.hexcell(s.cell(i,src,14))
    walk={(x,y) for x in range(s.W) for y in range(s.H) if int(rows[y][x].split(':')[1],16)==0}
    assert af._connected(walk|{(6,12),(7,12),(22,14),(23,14)})
    assert {(6,13),(6,14),(6,15),(7,13),(7,14),(7,15)}<=walk
    p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
if __name__=='__main__':apply()
