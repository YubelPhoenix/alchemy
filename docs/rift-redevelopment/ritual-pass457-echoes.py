"""Restore recognizable lighthouse floor/column fragments in Ritual Room.
Keep its ritual, entrance, all native behaviors, shapes and animation tables.
Only copy tiles with proven identical character memory, under the Rift palette.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
s=mapfab.Source.get('map_192'); v=mapfab.Source.get('map_163'); f=mapfab.Source.get('map_181')
assert s.d['header'][7:10]==v.d['header'][7:10]==f.d['header'][7:10]
t=mapfab.Tables(s,full=True)
p=Path('games/tbs/src/map/map_192'); grid=[r.split() for r in (p/'map.txt').read_text().splitlines()[1:129]]; assert len(grid)==128 and all(len(r)==128 for r in grid)
changes=[]
def art(src, x,y,sx,sy, layers=(0,1,2)):
 for li in layers:
  old=s.cell(li,x,y); c=src.cell(li,sx,sy)
  for e in src.d['mt'][c[0]&4095]:
   absolute=s.d['header'][7+li]*512+(e&1023)
   assert mapfab.viewer.tile_pixels(src.d['art'],absolute,e)==mapfab.viewer.tile_pixels(s.d['art'],absolute,e),(src.ref,x,y,li,hex(absolute))
  new=t.adopt(src,c,li)
  ox,oy=s.offs[li]; grid[y+oy][x+ox]=':'.join(f'{a:x}' for a in ((old[0]&0xf000)|(new[0]&4095),old[1],old[2]))
 changes.append([x,y])
# Venus lighthouse floor seal: a recognizable relic, not a second ritual or puzzle.
# The ground-floor original seal is 3x2 at (20,11); the native palette here is Rift grey.
for dy in range(3):
 for dx in range(3):
  assert s.cell(0,2+dx,7+dy)[1]==0
  art(v,2+dx,7+dy,20+dx,11+dy)
# Fountain-hall masonry replacing the two false doorway recesses; retain central real exit.
for x,sx in [(2,4),(3,5),(4,6),(12,10),(13,11),(14,12)]:
 for y in range(1,4):art(f,x,y,sx,y)
header=(p/'map.txt').read_text().splitlines()[0]; (p/'map.txt').write_text(header+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')
(p/'metatiles.tsv').write_text(mapfab.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
print(json.dumps({'art_cells':len(changes),'changes':changes,'native_collision_unchanged':True}))
