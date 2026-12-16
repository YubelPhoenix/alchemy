#!/usr/bin/env python3
"""Extend the southern court with a sandstone fragment, using local native art.
Keep both bridge state strips, old collision, discovery triggers, and all old floor.
"""
import mapfab as m
import assetforge as af
REF='fab_rift_fractured'

def build():
    s=m.Source.get(REF); assert (s.W,s.H,s.offs)==(44,42,[(0,0),(44,0),(0,42)])
    p=m.ROOT/m.MAPDIR/REF
    lines=(p/'map.txt').read_text().splitlines(); rows=[r.split() for r in lines[1:]]; old=[r[:] for r in rows]
    def put(x,y,cell):
        assert s.cell(0,x,y)[1]==255,(x,y)
        assert s.cell(1,x,y)==s.cell(2,x,y)==(0,0,0),(x,y)
        rows[y][x]=m.hexcell(cell)
    # Interior stone from the native Ankohl donor already installed in Round165.
    for y in range(32,39):
        for x in range(29,37):
            put(x,y,s.cell(0,20+(x-29)%6,36+(y-32)%2))
    # Two wide thresholds connect the fragment around the existing statue bases.
    for y in (32,33,37,38):
        for x in (27,28):put(x,y,s.cell(0,20+(x-27),36+(y%2)))
    # Side and southern edge reuse the Hall's existing masonry silhouette.
    for y in range(32,39):
        for x in (37,38):put(x,y,s.cell(0,x-10,y))
    for x in range(29,39):put(x,39,s.cell(0,27,39))
    # The north edge is a continuous wall, not another exit.
    for y in (29,30,31):
        for x in range(29,39):put(x,y,s.cell(0,26 if x==38 else 27 if y!=29 else 25,y))
    # Reuse the two-cell pillar and cap from the native Hall as a physical
    # focal point.  Its bottom is a solid inspectable tile, not a treasure.
    for y,dy in ((33,33),(34,34),(35,35)):
        x=33;v,_,h=s.cell(0,25,dy)
        rows[y][x]=m.hexcell((v | (0x8000 if y==35 else 0),41 if y==35 else 255,h))
    def floor(grid):return {(x,y) for y in range(42) for x in range(44) if int(grid[y][x].split(':')[1],16)!=255}
    a,b=floor(old),floor(rows);assert a<=b
    # The old room has disconnected bridge islands, so check only the added
    # cells plus the existing south court, not the complete pre-bridge map.
    assert af._connected((b-a)|{(x,y) for x in range(21,27) for y in range(36,39)}|{(26,y) for y in range(32,36)})
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    print('floor',len(a),'->',len(b))
if __name__=='__main__':build()
