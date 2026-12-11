"""Reorganize the Parish shelter as a two-bed refuge, using its own native art."""
from pathlib import Path
import sys, subprocess, json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
p=Path('games/tbs/src/map/map_editor_parishshelter/map.txt')
assert p.read_bytes()==subprocess.check_output(['git','show','9b9e2702de:'+str(p)])
s=mapfab.Source.get('map_editor_parishshelter'); old=list(s.d['cells']); cells=list(old)
def pos(l,x,y):
 ox,oy=s.offs[l];return (y+oy)*128+x+ox
def orig(l,x,y):return old[pos(l,x,y)]
def write(l,x,y,art,behavior=None):
 i=pos(l,x,y);c=cells[i];cells[i]=(art,c[1] if behavior is None else behavior,c[2])
def floor(x,y):return (0x4af if y%2==0 else 0x4b7)+(x%2)
# Remove the large ornamental carpet in favor of a functional, clear central aisle.
for y in range(4,9):
 for x in range(5,11):
  if orig(0,x,y)[1]==0:write(0,x,y,floor(x,y))
# Relocate the entire fireplace module to the center of the north wall.
for y in (2,3):
 for x in range(4,8):write(0,x,y,orig(0,8,y)[0])
 for x in range(4,8):write(0,x+3,y,orig(0,x,y)[0])
# An identical spare bed occupies the west wall; all three rows retain the native solid footprint.
for y in range(4,7):
 for x in range(4,7):
  assert orig(2,x,y)[0]==0x12
  write(0,x,y,floor(x,y),orig(0,x+7,y)[1])
  write(2,x,y,orig(2,x+7,y)[0])
# Move the small table one row south to leave access to the foot of the west bed.
for y in (8,9):
 for x in (4,5):
  write(0,x,y,floor(x,y),0);write(2,x,y,0x12)
for y in (8,9):
 for x in (4,5):
  write(0,x,y+1,floor(x,y+1),orig(0,x,y)[1]);write(2,x,y+1,orig(2,x,y)[0])
# Two complete bedside mats, with clear lanes to both beds and the central hearth.
for x in (5,6):
 write(2,x,7,orig(2,x+7,7)[0])
# All shapes and door/actor coordinates are untouched.
lines=p.read_text().splitlines();rows=[r.split() for r in lines[1:]];changes=[]
for i,(a,b) in enumerate(zip(old,cells)):
 if a!=b:
  yy,xx=divmod(i,128);assert rows[yy][xx]==mapfab.hexcell(a);rows[yy][xx]=mapfab.hexcell(b);changes.append([xx,yy,list(a),list(b)])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
assert mapfab.viewer.grid(p.read_text())[1]==cells
assert all(a[2]==b[2] for a,b in zip(old,cells))
print(json.dumps({'changed_cells':len(changes),'changes':changes,'new_blocked_cells':[[i%128,i//128] for i,(a,b) in enumerate(zip(old,cells)) if a[1]==0 and b[1]==255],'new_walkable_cells':[[i%128,i//128] for i,(a,b) in enumerate(zip(old,cells)) if a[1]==255 and b[1]==0],'unchanged_shapes':len(cells)},indent=2))
