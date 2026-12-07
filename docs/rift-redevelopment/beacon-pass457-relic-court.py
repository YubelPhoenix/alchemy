"""Recompose the Beacon's lower approach with recognizable native ruin relics.
Preserve geometry, all event/exit cells, the beacon and all existing tile IDs.
Run from repository root against the pre-relic-court map only.
"""
from pathlib import Path
import sys, json, hashlib
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
s=mapfab.Source.get('map_190'); v=mapfab.Source.get('map_163'); f=mapfab.Source.get('map_181')
assert s.d['header'][7:10]==v.d['header'][7:10]==f.d['header'][7:10]
p=Path('games/tbs/src/map/map_190'); raw=(p/'map.txt').read_text(); grid=[r.split() for r in raw.splitlines()[1:]]
assert len(grid)==2*s.H and all(len(r)==2*s.W for r in grid)
t=mapfab.Tables(s,full=True); changes=[]
def art(src,x,y,sx,sy):
 for li in range(3):
  old=s.cell(li,x,y); c=src.cell(li,sx,sy)
  assert old[0]&0xf000==0 and old[1] in (0,255) and old[2]==0,(x,y,li,old)
  for e in src.d['mt'][c[0]&4095]:
   absolute=s.d['header'][7+li]*512+(e&1023)
   assert mapfab.viewer.tile_pixels(src.d['art'],absolute,e)==mapfab.viewer.tile_pixels(s.d['art'],absolute,e),(src.ref,x,y,li,hex(absolute))
  new=t.adopt(src,c,li)
  ox,oy=s.offs[li]; grid[y+oy][x+ox]=':'.join(f'{a:x}' for a in ((old[0]&0xf000)|(new[0]&4095),old[1],old[2]))
 changes.append([x,y])
# Recover the entire Venus seal and its surrounding masonry. It occupies the
# left court, away from the real arch, return trigger and central aisle.
for dy in range(2):
 for dx in range(5):
  assert s.cell(0,3+dx,23+dy)[1]==0
  art(v,3+dx,23+dy,18+dx,11+dy)
# Preserve recognizable Fountain stone border along the western and eastern
# upper galleries. These are dry surfaces, not new water or false doorways.
for y in (11,12):
 for x in (3,4): art(f,x,y,2,11)
for y in (12,13,14):
 for x in (12,13): art(f,x,y,14,11)
(p/'map.txt').write_text(raw.splitlines()[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')
(p/'metatiles.tsv').write_text(mapfab.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
print(json.dumps({'art_cells':len(changes),'changes':changes,'native_collision_unchanged':True}))
