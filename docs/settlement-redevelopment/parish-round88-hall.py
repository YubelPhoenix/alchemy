"""Recompose the hearing hall with complete native bench modules and an entry runner.
No external assets, actors, flags or entrances; collision moves with each bench.
Run from repository root; the source must be the exact Round 86 hall.
"""
from pathlib import Path
import sys,json,subprocess
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
p=Path('games/tbs/src/map/map_editor_parishhall/map.txt')
assert p.read_bytes()==subprocess.check_output(['git','show','021ad1daaf:'+str(p)])
s=mapfab.Source.get('map_editor_parishhall');old=list(s.d['cells']);cells=list(old)
def pos(li,x,y):
 ox,oy=s.offs[li];return (y+oy)*128+x+ox
def stamp(x,y,sx,sy,w,h):
 for li in range(3):
  for dy in range(h):
   for dx in range(w):cells[pos(li,x+dx,y+dy)]=old[pos(li,sx+dx,sy+dy)]
# Remove the staggered right bench and rebuild a symmetric three-row outer seating plan.
stamp(16,11,2,11,2,2)
for x,y in [(16,10),(4,13),(16,13)]:stamp(x,y,4,7,2,2)
# The entrance has its own vertical runner, leaving the rear cross-aisle at y14 open.
# Retain the exit behavior and every upper-layer record.
for y in range(15,18):
 for x in (15,16):
  i=pos(0,x,y);assert old[i]==(0x804c,0,0)
  cells[i]=(s.cell(0,10+x-15,7+(y-15)%2)[0],*old[i][1:])
lines=p.read_text().splitlines();rows=[r.split() for r in lines[1:]]
changes=[]
for i,(a,b) in enumerate(zip(old,cells)):
 if a!=b:
  y,x=divmod(i,128);assert rows[y][x]==mapfab.hexcell(a);rows[y][x]=mapfab.hexcell(b);changes.append([x,y,list(a),list(b)])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
assert mapfab.viewer.grid(p.read_text())[1]==cells
print(json.dumps({'changed_cells':len(changes),'changes':changes,'new_blocked':sum(a[1]!=255 and b[1]==255 for a,b in zip(old,cells)),'new_open':sum(a[1]==255 and b[1]!=255 for a,b in zip(old,cells))},indent=2))
