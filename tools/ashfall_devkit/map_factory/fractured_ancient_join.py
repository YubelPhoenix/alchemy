#!/usr/bin/env python3
"""R349: join the cold ancient court to the Kalay fragment after both memories.
Use existing native metatiles, no new palette or shared resources. Statepack
stores the join outside the visible three layers; original route stays open.
"""
from pathlib import Path
import json
import mapfab as m
import statepack as sp
import assetforge as af
REF='fab_rift_fractured'

def build():
    s=m.Source.get(REF); W,H=s.W,s.H
    assert (W,H,s.offs)==(44,42,[(0,0),(44,0),(0,42)])
    base=[[s.cell(l,x,y) for y in range(H) for x in range(W)] for l in range(3)]
    opened=[a[:] for a in base]
    # The stone tongue grows from the cold sandstone court toward Kalay.
    # Lower two rows reuse that court; upper two use the blue Kalay floor;
    # the middle row visibly interleaves the two source materials.
    donors={27:((35,23),(36,23)),28:((35,24),(36,32)),29:((35,32),(36,32)),30:((35,34),(36,34)),31:((35,33),(36,33))}
    for y,pair in donors.items():
        for x,(dx,dy) in zip((35,36),pair):
            assert s.cell(0,x,y)[1]==255
            assert s.cell(0,dx,dy)[1:]==(0,0)
            assert all(s.cell(l,dx,dy)==(0,0,0) for l in (1,2))
            for l in range(3):opened[l][y*W+x]=s.cell(l,dx,dy)
    assert af._connected({(x,y) for x in (35,36) for y in range(26,33)})
    spare,groups=sp.pack([base,opened],W,H)
    # Original R336 bridge donors occupy rows 0 and 1. Reserve row 8.
    spare={(x,y+8):v for (x,y),v in spare.items()}
    groups=[[(x,y+8,w,dx,dy) for x,y,w,dx,dy in g] for g in groups]
    assert not sp.verify([base,opened],spare,groups,W,H)
    p=m.ROOT/m.MAPDIR/REF/'map.txt'; lines=p.read_text().splitlines(); rows=[r.split() for r in lines[1:]]
    for (x,y),v in spare.items():
        assert s.d['cells'][y*128+x]==(0,0,0)
        while len(rows[y])<=x:rows[y].append('0:0:0')
        rows[y][x]=m.hexcell(v)
    p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    q=m.ROOT/'games/tbs/src/scene/rift_fractured_strips.inc'
    q.write_text(q.read_text()+'\n'+sp.strips_c(['sFracturedAncientJoin'],groups,'R349 ancient court convergence.').replace('struct GaolStrip','struct RiftStrip'))
    print(json.dumps({'map':REF,'donors':donors,'strips':groups,'spare_cells':len(spare),'new_walkable':10},indent=2))
if __name__=='__main__':build()
