#!/usr/bin/env python3
"""R471: a torn Vale gallery and earned western return bridge.
Only map-local native art and previously solid positions; append-only statepack.
"""
import json, subprocess
import mapfab as m
import statepack as sp
import assetforge as af
REF='fab_rift_fractured'
BASE='f760d892314b1aa964d872f0687a6a4570ba9fd8'

def build():
    s=m.Source.get(REF); W,H=s.W,s.H
    p=m.ROOT/m.MAPDIR/REF/'map.txt'
    assert p.read_bytes()==subprocess.check_output(['git','show',BASE+':'+str(p.relative_to(m.ROOT))],cwd=m.ROOT)
    assert (W,H,s.offs)==(44,42,[(0,0),(44,0),(0,42)])
    old=[[s.cell(l,x,y) for y in range(H) for x in range(W)] for l in range(3)]
    base=[a[:] for a in old]
    # The ripped wooden platform has an asymmetrical silhouette and a stone threshold.
    footprint={y:range(a,b+1) for y,a,b in [(32,10,13),(33,9,15),(34,8,15),(35,8,16),(36,9,18),(37,10,18),(38,12,16)]}
    new={(x,y) for y,xs in footprint.items() for x in xs}
    def setcell(state,x,y,art):
        assert old[0][y*W+x][1]==255,(x,y)
        state[0][y*W+x]=(art,0,0)
        for l in (1,2):state[l][y*W+x]=(0,0,0)
    # Repeat the original native Vale two-by-two floor; blend via intact Rift stone.
    for x,y in new:
        art=9 if x>=16 or (y==38 and x==16) else (59,60,72,74)[(y%2)*2+x%2]
        setcell(base,x,y,art)
    # Native broken masonry lip only where a floor meets actual void. Do not
    # overwrite existing walls, actors, trigger cells or donor storage.
    rim=set()
    for x,y in new:
        for dx,dy in ((-1,0),(1,0),(0,1)):
            a,b=x+dx,y+dy
            if (a,b) in new or not (0<=a<W and 0<=b<H):continue
            if all(old[l][b*W+a]==((0,255,0) if l==0 else (0,0,0)) for l in range(3)):
                base[0][b*W+a]=(4 if dy else 3,255,0)
                rim.add((a,b))
    opened=[a[:] for a in base]
    bridge={(x,y) for x in (10,11) for y in range(27,32)}
    for x,y in bridge:
        setcell(opened,x,y,(59,60,72,74)[(y%2)*2+x%2] if y<=29 else 9)
    assert af._connected(new|{(19,36),(19,37)})
    assert af._connected(bridge|{(10,26),(11,26),(10,32),(11,32)})
    for state in (base,opened):
        assert all(v[1]==255 or state[0][i]==v for i,v in enumerate(old[0]))
    spare,groups=sp.pack([base,opened],W,H)
    spare={(x,y+12):v for (x,y),v in spare.items()}
    groups=[[(x,y+12,w,dx,dy) for x,y,w,dx,dy in g] for g in groups]
    assert not sp.verify([base,opened],spare,groups,W,H)
    lines=p.read_text().splitlines();rows=[r.split() for r in lines[1:]]
    def put(x,y,v):
        while len(rows)<=y:rows.append([])
        while len(rows[y])<=x:rows[y].append('0:0:0')
        rows[y][x]=m.hexcell(v)
    for l,(ox,oy) in enumerate(s.offs):
        for i,(a,b) in enumerate(zip(old[l],base[l])):
            if a!=b:put(ox+i%W,oy+i//W,b)
    for (x,y),v in spare.items():
        assert s.d['cells'][y*128+x]==(0,0,0)
        put(x,y,v)
    p.write_text(lines[0]+'\n'+'\n'.join(' '.join(row) for row in rows)+'\n')
    q=m.ROOT/'games/tbs/src/scene/rift_fractured_strips.inc'
    q.write_text(q.read_text()+'\n'+sp.strips_c(['sFracturedWestReturn'],groups,'R471 Vale gallery return bridge.').replace('struct GaolStrip','struct RiftStrip'))
    print(json.dumps({'map':REF,'base':BASE,'new_floor':sorted(new),'rim':sorted(rim),'bridge':sorted(bridge),'strips':groups,'spare_cells':len(spare)},indent=2))
if __name__=='__main__':build()
