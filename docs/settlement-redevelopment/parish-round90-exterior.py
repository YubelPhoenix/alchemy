"""Round90: build a coherent entry avenue and upper well court with local native art.
Use complete previously imported TLA tree modules and native lantern modules.
Preserve terrain heights, doors, scripts and all collision except the two new lantern bases.
"""
from pathlib import Path
import sys, subprocess, json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
p=Path('games/tbs/src/map/map_editor_parishexterior/map.txt')
assert p.read_bytes()==subprocess.check_output(['git','show','61afc39455:'+str(p)])
s=mapfab.Source.get('map_editor_parishexterior');old=list(s.d['cells']);cells=list(old)
def pos(l,x,y):
 ox,oy=s.offs[l];return (y+oy)*128+x+ox
def cell(l,x,y):return old[pos(l,x,y)]
def art(l,x,y,word):
 i=pos(l,x,y);cells[i]=(word,*cells[i][1:])
def stamp_art(x,y,sx,sy,w,h):
 for l in range(3):
  for dy in range(h):
   for dx in range(w):art(l,x+dx,y+dy,cell(l,sx+dx,sy+dy)[0])
# Complete deciduous modules make the southern perimeter read as a grove instead of alternating
# fragments. The full 3x4 destination footprints are already blocked and flat.
for x,y,sx,sy in [(3,28,6,28),(26,28,0,28)]:
 assert all(cell(0,x+dx,y+dy)[1:]==(255,0) for dx in range(3) for dy in range(4))
 stamp_art(x,y,sx,sy,3,4)
# A pair of stone lanterns frames the entrance road. Copy the full two-layer object,
# preserving the four-cell-wide central road; only the two base cells become solid.
for x in (15,20):
 for y in (28,29):
  assert cell(0,x,y)==(0x8183,0,0) and cell(1,x,y)[0]==20 and cell(2,x,y)[0]==160
 for l in (1,2):
  for dy in (0,1):art(l,x,28+dy,cell(l,21,15+dy)[0])
 i=pos(0,x,29);cells[i]=(cells[i][0],255,0)
# Well courtyard: approach from both sides of the well without changing the existing blocked
# well/house/terrace footprints. Join western stair landing to the main upper court.
for x,y,w in [(4,11,0x4337),(5,11,0x419e),(6,11,0x419e),(7,11,0x419e),(8,12,0x419e),(9,12,0x419e),(11,12,0x8359),(12,12,0x8359),(13,12,0x8359)]:
 assert cell(0,x,y)[1:]==(0,1)
 art(0,x,y,w)
# A continuous paved apron links the lower memorial court to the orchard approach; retain
# existing flower/lantern overlays and all walking lanes. Correct isolated interior edge tiles.
for x,y,w in [(6,15,0x4337),(7,16,0x419e),(9,16,0x419e),(10,16,0x833a),(8,17,0x419e),(9,17,0x419e),(10,17,0x419e),(11,17,0x419e),(7,18,0x8359),(9,18,0x8359),(10,18,0x8359),(12,19,0x8359),(13,19,0x8359),(14,21,0x4337),(15,21,0x419e),(14,23,0x419e),(15,23,0x419e),(20,23,0x419e)]:
 assert cell(0,x,y)[2]==0 and cell(0,x,y)[1] in (0,255)
 art(0,x,y,w)
lines=p.read_text().splitlines();rows=[r.split() for r in lines[1:]];changes=[]
for i,(a,b) in enumerate(zip(old,cells)):
 if a!=b:
  yy,xx=divmod(i,128);assert rows[yy][xx]==mapfab.hexcell(a);rows[yy][xx]=mapfab.hexcell(b);changes.append([xx,yy,list(a),list(b)])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
assert mapfab.viewer.grid(p.read_text())[1]==cells
assert all(a[2]==b[2] for a,b in zip(old,cells))
assert [(i%128,i//128) for i,(a,b) in enumerate(zip(old,cells)) if a[1]!=b[1]]==[(15,29),(20,29)]
print(json.dumps({'changed_cells':len(changes),'changes':changes,'new_blocked_cells':[[15,29],[20,29]],'unchanged_shapes':len(cells)},indent=2))
