#!/usr/bin/env python3
"""Round226 localized Dunforge room graph + native Map Factory expansion.
Preserve all authored traversable cells and every prior packed gate donor.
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
 f=df.Floor.__new__(df.Floor);f.rooms=[(3,23,5,6),(10,23,3,6)];f.edges=[(0,1)]
 rects=f.rooms+f.corridors()+[(6,19,2,6)]
 # The gate is across the one approach from the workshop, never an old path.
 ops=[dict(op='fill',terrain='void'),dict(op='slice',autotile='hall',rects=rects,strict_wall=True)]
 for name,x,y in [('shelves',3,23),('crate_pair',10,23),('torch',3,22),('torch',12,22)]:
  ops.append(dict(op='place',prefab=name,at=[x,y],replace_upper=True))
 spec=dict(id='gaol_supply_wing',label='GaolSupplyWing',library='gaol',size=[36,32],seed=226,sections=[dict(name='supply_wing',ops=ops)])
 (Path(__file__).parent/'specs/gaol_supply_wing.json').write_text(json.dumps(spec,indent=2)+'\n')
 b=m.Builder(spec,existing_tables=(s.d['mt'],s.d['shapes']));b.build()
 floor={(x,y) for rx,ry,rw,rh in rects for x in range(rx,rx+rw) for y in range(ry,ry+rh)}
 band={(x+dx,y+dy) for x,y in floor for dx in range(-2,3) for dy in range(-2,3)}
 targets={(x,y) for x,y in band if 0<=x<14 and 20<=y<32 and s.cell(0,x,y)[1]==255}
 lines=(p/'map.txt').read_text().splitlines();old=[r.split() for r in lines[1:]];rows=[r[:] for r in old]
 donor=[(s.cell(0,x,6),s.cell(1,x,6)) for x in range(19,25)]
 for x,y in sorted(targets):
  i=y*36+x
  for li,(ox,oy) in enumerate(s.offs):
   c=b.m.layers[li][i]
   if li<2 and c[1]==0 and b.m.layers[0][i][1]==0 and b.m.layers[2][i][0]==0 and b.m.owner[i][2]=='hall':c=donor[(x+3*y)%6][li]
   rows[y+oy][x+ox]=m.hexcell(c)
 gate={(6,21),(7,21)}
 for li,(ox,oy) in enumerate(s.offs):
  for x in (6,7):
   assert rows[32][42+li*2+x-6]=='0:ff:0'
   rows[32][42+li*2+x-6]=rows[21+oy][x+ox]
   rows[21+oy][x+ox]=m.hexcell(s.cell(li,22+x-6,14))
 def walk(grid):return {(x,y) for y in range(32) for x in range(36) if int(grid[y][x].split(':')[1],16)==0}
 before,after=walk(old),walk(rows);assert before<=after
 reach=lambda w:solve.reach({'lower':w},{'start':['lower',18,30]})
 assert ('lower',5,27) not in reach(after)
 assert ('lower',5,27) in reach(after|gate) and ('lower',11,27) in reach(after|gate)
 assert af._connected(after|gate|{(22,14),(23,14),(6,12),(7,12)})
 for y in range(32):
  for x in range(36):
   if (x,y) not in targets:
    for ox,oy in s.offs:assert rows[y+oy][x+ox]==old[y+oy][x+ox]
 (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
 (p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],b.tables.mt,True))
 (p/'shapes.tsv').write_text(m.table_text((p/'shapes.tsv').read_text().splitlines()[0],b.tables.shapes,False))
 print(json.dumps(dict(rooms=f.rooms,edges=f.edges,added_floor=len(after-before),before=len(before),after=len(after),gate=sorted(gate),preserved_old_floor=True),indent=2))
if __name__=='__main__':build()
