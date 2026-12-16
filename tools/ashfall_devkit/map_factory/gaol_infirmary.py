#!/usr/bin/env python3
"""Round204: add northern infirmary and pump room to the installed lower floor.
Dunforge authored room graph, Map Factory native slice/prefabs and Assetforge
connectivity. Preserve original actors, existing packed gate and floor art.
"""
import json,sys
from pathlib import Path
import mapfab as m
import dunforge as df
import assetforge as af
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'quest'))
import solve
REF='fab_gaol_service_lower'

def build():
 s=m.Source.get(REF);assert (s.W,s.H,s.offs)==(36,32,[(0,0),(36,0),(0,32)])
 p=m.ROOT/m.MAPDIR/REF
 original=json.loads((Path(__file__).parent/'specs/gaol_service_lower.json').read_text())
 f=df.Floor.__new__(df.Floor);f.rooms=[(3,4,7,6),(12,4,4,6),(18,4,13,8)];f.edges=[(0,1),(1,2)]
 # Narrow two-cell passages lead east into the existing storage and south
 # into the previously isolated workshop. The latter is gated at row 12.
 added=f.rooms[:2]+[(9,7,4,2),(15,7,4,2),(6,9,2,5)]
 spec=original;spec['id']='gaol_infirmary';spec['seed']=204;ops=spec['sections'][0]['ops'];ops[1]['rects']+=added
 for name,x,y in [('bed',3,4),('bed',8,4),('desk',12,4),('crate',15,5),('grate',7,9),('grate',13,9),('torch',3,3),('torch',9,3),('torch',12,3),('torch',15,3)]:
  ops.append(dict(op='place',prefab=name,at=[x,y],replace_upper=True))
 b=m.Builder(spec,existing_tables=(s.d['mt'],s.d['shapes']));b.build()
 # Keep new architecture localized: old floor and props are untouched. Only
 # the northwestern void and two explicit existing doorway thresholds change.
 newfloor={(x,y) for x0,y0,w,h in added for x in range(x0,x0+w) for y in range(y0,y0+h)}
 band={(x+dx,y+dy) for x,y in newfloor for dx in range(-2,3) for dy in range(-2,3)}
 targets={(x,y) for x,y in band if 0<=x<18 and 0<=y<13 and s.cell(0,x,y)[1]==255}
 # Do not replace the two old workshop torches or any of its walkable floor.
 targets-={(4,12),(10,12)}
 # Only a one-cell approach joins the existing east room; make both wall
 # courses match the generated slice and keep the original floor beyond.
 lines=(p/'map.txt').read_text().splitlines();old=[r.split() for r in lines[1:]];rows=[r[:] for r in old]
 assert len(rows)==64 and all(len(r)==72 for r in rows)
 donor=[(s.cell(0,x,6),s.cell(1,x,6)) for x in range(19,25)]
 assert all(a[1]==0 for a,_ in donor)
 for x,y in sorted(targets):
  i=y*36+x
  for li,(ox,oy) in enumerate(s.offs):
   c=b.m.layers[li][i]
   if li<2 and c[1]==0 and b.m.layers[0][i][1]==0 and b.m.layers[2][i][0]==0 and b.m.owner[i][2]=='hall':c=donor[(x+3*y)%6][li]
   rows[y+oy][x+ox]=m.hexcell(c)
 # Preserve actual open shortcut cells in a reserved unused strip, then use
 # the exact native storeroom gate art/collision at the new southern mouth.
 for li,(ox,oy) in enumerate(s.offs):
  for x in (6,7):
   # unused fourth quadrant, three adjacent independent two-cell donors
   assert rows[32][36+li*2+x-6]=='0:ff:0'
   rows[32][36+li*2+x-6]=rows[12+oy][x+ox]
   rows[12+oy][x+ox]=m.hexcell(s.cell(li,22+x-6,14))
 # Independent graph and two-gate solver on exact installed base collision.
 def walk(grid):return {(x,y) for y in range(32) for x in range(36) if int(grid[y][x].split(':')[1],16)==0}
 before,after=walk(old),walk(rows);assert before<=after
 gate1={(22,14),(23,14)};gate2={(6,12),(7,12)}
 plan=dict(start=['lower',18,30],goal=['lower',6,11],puzzles=[dict(key='weight',floor='lower',at=[20,24],opens={'lower':[[22,14,2,1]]}),dict(key='release',floor='lower',at=[13,7],requires=['weight'],opens={'lower':[[6,12,2,1]]})])
 # Goal is accessible from east after weight, but not from workshop until
 # release. Prove the shortcut with a separate start/goal and gate-state graph.
 r=solve.solve(plan,{'lower':after});assert r['solvable'] and r['order']==['weight'],r
 for opened in (gate1,gate1|gate2):assert af._connected(after|opened)
 assert ('lower',6,11) not in solve.reach({'lower':after},plan)
 assert ('lower',6,11) in solve.reach({'lower':after|gate1},plan)
 assert not (gate1|gate2)&after
 shortcut_plan=dict(plan,goal=['lower',6,12]); assert solve.solve(shortcut_plan,{'lower':after})['order']==['weight','release']
 (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
 (p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],b.tables.mt,True))
 (p/'shapes.tsv').write_text(m.table_text((p/'shapes.tsv').read_text().splitlines()[0],b.tables.shapes,False))
 print(json.dumps(dict(rooms=f.rooms,edges=f.edges,added_floor=len(after-before),before=len(before),after=len(after),solver=r),indent=2))
if __name__=='__main__':build()
