#!/usr/bin/env python3
"""Round208: authored, gated optical archive in the Observatory hall's unused space.
Preserve layer dimensions, earlier optical statepacks and all original collision.
"""
import json,sys
from pathlib import Path
import mapfab as m
import dunforge as df
import assetforge as af
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'quest'))
import solve
REF='fab_observatory_desert_hall'
GATE={(29,21),(30,21)}
RELAY={(28,18),(29,18),(28,19),(29,19)}
ROOMS=[(28,24,7,6),(26,26,2,3)]

def build():
 s=m.Source.get(REF); assert (s.W,s.H,s.offs)==(48,32,[(0,0),(48,0),(0,32)])
 p=m.ROOT/m.MAPDIR/REF
 lines=(p/'map.txt').read_text().splitlines(); old=[r.split() for r in lines[1:]]; rows=[r[:] for r in old]
 f=df.Floor.__new__(df.Floor);f.rooms=ROOMS;f.edges=[(0,1)]
 floor={(x,y) for a,b,w,h in f.rooms+f.corridors()+[(29,22,2,2)] for y in range(b,b+h) for x in range(a,a+w)}
 existing={(x,y) for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]!=255}
 assert not (floor|GATE)&existing
 def put(x,y,src,behavior=None):
  for li,(ox,oy) in enumerate(s.offs):
   v=s.cell(li,*src)
   if li==0 and behavior is not None:v=(v[0],behavior,v[2])
   rows[y+oy][x+ox]=m.hexcell(v)
 walls={(x+dx,y+dy) for x,y in floor|GATE for dx,dy in ((-1,0),(1,0),(0,1),(0,-1),(0,-2),(-1,-1),(1,-1))}-(floor|GATE|existing)
 # Stay in the previously blank inter-wing recess, never overwrite existing masonry.
 for x,y in sorted(walls):
  if not (25<=x<=35 and 21<=y<=30):continue
  if s.cell(0,x,y)[0]!=0x8001:continue
  src=(26+x%4,8) if (x,y+1) in floor else (26+x%4,7) if (x,y+2) in floor else (3,14+y%2) if (x+1,y) in floor else (32,14+y%2) if (x-1,y) in floor else (8,20)
  assert s.cell(0,*src)[1]==255;put(x,y,src)
 for x,y in sorted(floor):put(x,y,(14+(x+3*y)%8,17))
 # Two wall reliefs and a native sandstone pillar. The archive's actual records
 # are floor-mounted bronze chart plaques, with distinct examine behaviors.
 for pos,src in [((28,24),(15,6)),((34,24),(20,6)),((34,29),(20,20))]:
  assert s.cell(0,*src)[1]==255;put(*pos,src);floor.remove(pos)
 for pos,behavior in [((32,24),52),((27,27),53)]:put(*pos,(8,4),behavior)
 # Reuse the hall's native-palette optical art, not generic filler. A wall
 # armillary faces the main chart, and an inlaid observation circle is flush.
 for y in range(22,24):
  for x in range(31,34):
   assert (x,y) not in floor|GATE|existing and s.cell(0,x,y)[1]==255
   put(x,y,(37+x-31,21+y-22))
 for y in range(25,29):
  for x in range(30,34):
   assert (x,y) in floor
   put(x,y,(16+x-30,12+y-25))
 # Finish the isolated dark pockets in the new masonry cap.
 for pos,src in [((27,22),(27,7)),((32,21),(27,7)),((33,21),(28,7)),((34,21),(29,7))]:
  assert pos not in floor|GATE|existing and s.cell(0,*pos)[1]==255
  put(*pos,src)
 # Meridian inlay on the existing gallery floor; it is the Reveal target.
 for x,y in sorted(RELAY):put(x,y,(17+x-28,13+y-18),54 if (x,y)==(29,19) else None)
 for x,y in sorted(GATE):put(x,y,(17+x-29,3))
 # Immutable native cell donors in unused quadrant. No exits or active behaviors.
 for i in range(2):
  v=s.cell(0,14+i,17);rows[32][52+i]=m.hexcell(v)
 # Keep prior walkable collision intact (relay uses ordinary floor).
 closed={(x,y) for y in range(s.H) for x in range(s.W) if int(rows[y][x].split(':')[1],16)!=255}
 assert closed-existing==floor and existing<=closed
 assert af._connected(existing) and af._connected(closed|GATE)
 plan=dict(start=['hall',17,29],goal=['hall',32,24],puzzles=[dict(key='move',floor='hall',at=[6,14]),dict(key='force',floor='hall',at=[40,12]),dict(key='reveal',floor='hall',at=[40,26]),dict(key='relay',floor='hall',at=[29,19],requires=['move','force','reveal'],opens={'hall':[[29,21,2,1]]})])
 assert ('hall',32,24) not in solve.reach({'hall':closed},plan)
 result=solve.solve(plan,{'hall':closed});assert result['solvable'] and result['order'][-1]=='relay'
 assert rows[32][48:52]==old[32][48:52] and rows[0][96:123]==old[0][96:123]
 (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
 print(json.dumps(dict(old_floor=len(existing),added=len(floor),gate=sorted(GATE),rooms=f.rooms,edges=f.edges,solver=result),indent=2))
if __name__=='__main__':build()
