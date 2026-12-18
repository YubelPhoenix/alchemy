#!/usr/bin/env python3
"""Round190: extend the installed Ankohl hall, not a generic dungeon demo.
Keep the gate and western chart in place. Move the two east optical mechanisms
as complete native 3x3 statepacks; preserve their flags and all visual cells
outside the explicit architecture edits. Layer windows and stash must not overlap.
"""
import json
from pathlib import Path
import mapfab as m
import dunforge as df
import assetforge as af
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'quest'))
import solve
REF='fab_observatory_desert_hall'

def build():
    s=m.Source.get(REF); assert (s.W,s.H,s.offs)==(36,32,[(0,0),(36,0),(0,32)])
    p=m.ROOT/m.MAPDIR/REF
    lines=(p/'map.txt').read_text().splitlines(); old=[r.split() for r in lines[1:]]
    W,H=48,32; offsets=[(0,0),(W,0),(0,H)]
    blank='0:ff:0';rows=[[blank]*123 for _ in range(64)]
    def put(x,y,src):
        for li,(ox,oy) in enumerate(offsets): rows[y+oy][x+ox]=m.hexcell(s.cell(li,*src))
    for y in range(H):
        for x in range(W):put(x,y,(x,y) if x<36 else (0,0))
    # Authored Dunforge floor graph. A service gallery links the two separate
    # optical rooms. No random rooms, key quest or replacement scene IDs.
    f=df.Floor.__new__(df.Floor);f.rooms=[(36,15,9,5),(36,5,9,8),(36,23,9,7)];f.edges=[(0,1),(0,2)]
    rects=f.rooms+f.corridors()+[(31,16,10,3)]
    newfloor={(x,y) for a,b,w,h in rects for y in range(b,b+h) for x in range(a,a+w)}
    # Preserve the old gallery and join it through the former eastern wall.
    newfloor|={(x,y) for x in range(31,37) for y in range(16,19)}
    donor_floor=[(14,17),(15,17),(16,17),(17,17),(18,17),(19,17),(20,17),(21,17)]
    def ground(x,y):put(x,y,donor_floor[(x+3*y)%len(donor_floor)])
    # Native sandstone cap and face, plus the original hall's side walls.
    walls={(x+dx,y+dy) for x,y in newfloor for dx,dy in ((-1,0),(1,0),(0,1),(0,-1),(0,-2),(-1,-1),(1,-1))}-newfloor
    for x,y in sorted(walls):
        if x<33 or not (0<=x<W and 0<=y<H):continue
        if (x,y+1) in newfloor: donor=(26+x%4,8)
        elif (x,y+2) in newfloor: donor=(26+x%4,7)
        elif (x+1,y) in newfloor:donor=(3,14+y%2)
        elif (x-1,y) in newfloor:donor=(32,14+y%2)
        else:donor=(8,20)
        assert s.cell(0,*donor)[1]==255
        put(x,y,donor)
    for x,y in newfloor:ground(x,y)
    # Enclose the west counterweight chamber while leaving a two-cell door
    # into the main nave; the bronze chart and original Move pad stay intact.
    partition={(13,15),(13,16),(13,19),(13,20),(10,20),(11,20),(12,20)}
    for x,y in partition:put(x,y,(13,12) if x==13 else (8,20))
    # A couple of native sandstone pilasters in each large new room. Each
    # prop is a map-local exact donor copy and never covers cast/door cells.
    props={(37,6):(15,6),(43,6):(20,6),(37,24):(15,20),(43,24):(20,20),(37,19):(15,20),(44,19):(20,20)}
    for pos,src in props.items():
        assert s.cell(0,*src)[1]==255;put(*pos,src)
    # Preserve both optical states exactly, while moving their active pads.
    for sx,sy,dx,dy in [(26,14,39,8),(16,25,39,25)]:
        for j in range(3):
            for i in range(3):put(dx+i,dy+j,(sx+i,sy+j));ground(sx+i,sy+j)
    # Gate template and three 3x3 illuminated strips were outside the old
    # visual windows. Relocate them outside the new windows, byte for byte.
    rows[32][48:52]=old[32][36:40]
    rows[0][96:123]=old[0][72:99]
    for y in range(H):
        for x in range(36):
            if (x,y) in partition or (x,y) in newfloor or (x,y) in walls and x>=33 or (26<=x<=28 and 14<=y<=16) or (16<=x<=18 and 25<=y<=27):continue
            for li,(ox,oy) in enumerate(offsets): assert rows[y+oy][x+ox]==m.hexcell(s.cell(li,x,y)),(x,y,li)
    def walk(g,w):return {(x,y) for y in range(H) for x in range(w) if int(g[y][x].split(':')[1],16)!=255}
    before=walk(old,36); after=walk(rows,W);assert af._connected(after)
    assert before-after==partition,(before-after,partition)
    # Native directional approaches, no fake keeper quest. Solver checks the
    # actual collision set and only opens the north gate after all three casts.
    plan=dict(start=['hall',17,29],goal=['hall',17,3],puzzles=[dict(key='move',floor='hall',at=[6,14]),dict(key='force',floor='hall',at=[40,12]),dict(key='reveal',floor='hall',at=[40,26]),dict(key='dome',floor='hall',at=None,requires=['move','force','reveal'],opens={'hall':[[16,3,4,1]]})])
    result=solve.solve(plan,{'hall':after});assert result['solvable'] and set(result['order'][:3])=={'move','force','reveal'}
    # all orders retain reachability before the gate opens
    assert {(6,14),(7,14),(8,14),(40,12),(40,10),(40,9),(40,26),(17,4),(17,30)}<=after
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (p/'map.s').write_text((p/'map.s').read_text().replace('map_header 0, 0, 72, 64','map_header 0, 0, 96, 64').replace('map_layer 72, 0','map_layer 96, 0'))
    print(json.dumps(dict(old_floor=len(before),new_floor=len(after),additional=len(after-before),partition=sorted(partition),rooms=f.rooms,edges=f.edges,solver=result),indent=2))
if __name__=='__main__':build()
