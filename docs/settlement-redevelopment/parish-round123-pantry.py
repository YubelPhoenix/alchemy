from pathlib import Path
import sys, subprocess, json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
p=Path('games/tbs/src/map/map_editor_parishpantry/map.txt'); base='743fc1c643'
assert p.read_bytes()==subprocess.check_output(['git','show',base+':'+str(p)])
s=mapfab.Source.get('map_editor_parishpantry'); old=list(s.d['cells']); cells=list(old)
def pos(l,x,y):
 ox,oy=s.offs[l];return (y+oy)*128+x+ox
def orig(l,x,y):return old[pos(l,x,y)]
def write(l,x,y,art,behavior=None):
 i=pos(l,x,y);c=cells[i];cells[i]=(art,c[1] if behavior is None else behavior,c[2])
# Replace lower seating with the room's complete crate bank, moving it right.
# Retain the floor's physical shapes, and open the old crate footprint only.
for y in (8,9):
 for x in range(5,8):
  write(1,x,y,0)
  # Existing floor stripe at the same row, clear foreground priority for traffic.
  floor=orig(0,4 if x%2==0 else 5,y)[0] & 0x3fff
  write(0,x,y,floor,0)
  write(1,x+3,y,orig(1,x,y)[0])
# Remove the left lamp glow; keep the relocated bank's right lamp lit.
for y in (8,9):
 for x in range(6,9):write(2,x,y,0)
# Existing seating footprint stays solid; retain exact ground art/behaviors on the right.
lines=p.read_text().splitlines();rows=[r.split() for r in lines[1:]];changes=[]
for i,(a,b) in enumerate(zip(old,cells)):
 if a!=b:
  yy,xx=divmod(i,128);assert rows[yy][xx]==mapfab.hexcell(a);rows[yy][xx]=mapfab.hexcell(b);changes.append([xx,yy,list(a),list(b)])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
assert mapfab.viewer.grid(p.read_text())[1]==cells
assert all(a[2]==b[2] for a,b in zip(old,cells))
assert all(a[1]!=0 or b[1]==0 for a,b in zip(old,cells))
print(json.dumps({'base':base,'changes':changes,'new_walkable_cells':[[i%128,i//128] for i,(a,b) in enumerate(zip(old,cells)) if a[1]==255 and b[1]==0]},indent=2))
