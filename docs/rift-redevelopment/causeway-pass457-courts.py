"""Expand the Causeway's two charge courts using its native Set43 architecture.
Run on the Vault Trust checkpoint. Preserve every pre-existing traversable cell,
all trigger words, and actor/entry locations. No new flags or scenes.
"""
from pathlib import Path
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
s=mapfab.Source.get('map_184'); v=mapfab.Source.get('map_163'); f=mapfab.Source.get('map_181')
assert s.W==16 and s.H==18
assert s.d['header'][7:10]==v.d['header'][7:10]==f.d['header'][7:10]
p=Path('games/tbs/src/map/map_184');raw=(p/'map.txt').read_text();grid=[r.split() for r in raw.splitlines()[1:]]
t=mapfab.Tables(s,full=True); edits={}
def put(src,x,y,sx,sy,behavior=None):
 for li in range(3):
  old=s.cell(li,x,y); c=src.cell(li,sx,sy)
  assert old[0]&0xf000==0 and old[1] in (0,255) and old[2]==0,(x,y,li,old)
  for e in src.d['mt'][c[0]&4095]:
   absolute=s.d['header'][7+li]*512+(e&1023)
   assert mapfab.viewer.tile_pixels(src.d['art'],absolute,e)==mapfab.viewer.tile_pixels(s.d['art'],absolute,e)
  new=t.adopt(src,c,li)
  ox,oy=s.offs[li];grid[y+oy][x+ox]=':'.join(f'{a:x}' for a in ((old[0]&0xf000)|(new[0]&4095),behavior if li==0 and behavior is not None else old[1],old[2]))
 edits[x,y]=behavior
# West: Mercury masonry framed by the original fountain structure; lower
# charge trigger at (3,12) and both original circulation routes untouched.
for y in range(8,14):
 for x in (1,2): put(s,x,y,3 if x==1 else 6,y if y!=11 and y!=12 else 10,0)
for y in range(8,14):
 if y!=12: put(s,3,y,6,10,0)
for x in (1,2):
 put(f,x,7,3+x,3,255);put(s,x,14,4+x%2,14,255)
# East: larger platform around the existing east seal, with native Venus
# emblem south of the charge point and a complete surrounding walking edge.
for y in range(8,15):
 for x in (12,13,14): put(s,x,y,11 if x==14 else 8,14 if y==14 else 12,0)
for y in (8,10,11,12,13,14):put(s,11,y,8,14 if y==14 else 12,0)
for x in (12,13,14):
 put(s,x,7,9+x%3,3,255);put(s,x,15,9+x%3,15,255)
for dy in range(2):
 for dx in range(3):put(v,11+dx,12+dy,20+dx,11+dy,0)
# Compare the complete packed grid: only registered local cells can differ.
for li in range(3):
 ox,oy=s.offs[li]
 for y in range(s.H):
  for x in range(s.W):
   a=s.cell(li,x,y); b=tuple(int(z,16) for z in grid[y+oy][x+ox].split(':'))
   if (x,y) not in edits: assert a==b
   if a[0]&0xf000 or a[1] not in (0,255) or a[2]:assert a==b
   if li==0 and a[1]==0:assert b[1]==0
(p/'map.txt').write_text(raw.splitlines()[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')
(p/'metatiles.tsv').write_text(mapfab.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
print(json.dumps({'edited_positions':len(edits),'new_floor':sum(s.cell(0,x,y)[1]==255 and b==0 for (x,y),b in edits.items()),'metatiles':len(t.mt),'all_original_floor_and_triggers_preserved':True},indent=2))
