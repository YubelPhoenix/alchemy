"""Expand Harmel's native chapel without moving existing altar/actor coordinates.
Uses Claude's Map Factory Source/grid writer. Run against parent 00ac68760a only.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
s=m.Source.get('map_harmel_chapel'); assert (s.W,s.H)==(16,18)
p=Path('games/tbs/src/map/map_harmel_chapel'); W,H=16,26
# Retain the altar, stained glass and first two damaged rows. Extend nave south.
rows=list(range(13))+[8,7,8,11,12,8,9,8]+list(range(13,18))
assert len(rows)==H
layers=[[s.cell(li,x,y) for y in rows for x in range(W)] for li in range(3)]
def copy(x,y,sx,sy,blocked=None):
 for li in range(3):
  a=s.cell(li,sx,sy)
  if li==0 and blocked is not None: a=(a[0],255 if blocked else 0,a[2])
  layers[li][y*W+x]=a
# Restore a clean central carpet across the expanded hall, removing copied scorch marks on axis.
for y in range(13,21):
 for x in (7,8):copy(x,y,x,8)
 for x,sx in [(6,5),(9,12)]:copy(x,y,sx,8,False)
# Put a pair of damaged benches in the rear, with one missing half on the east.
for x in (3,4):copy(x,19,x,7,True)
for x in (10,11):copy(x,19,x,10,True)
# Keep memorial scorch marks on either side of the nave, and remove duplicated pews
# from the entrance lane. Preserve the native damaged flooring and border tiles.
for x in (3,4,10,11):copy(x,20,x,8,False)
# Two small side memorials: candles and stone slabs from the original altar,
# not additional statues or new lore. Reuse local palette/tiles; solid furniture.
for x,sx in [(3,5),(4,6),(11,9),(12,10)]:copy(x,16,sx,5,True)
# Preserve both original exit trigger cells, relocated down the extended nave.
assert [(x,y) for y in range(H) for x in range(W) if layers[0][y*W+x][1]==1]==[(7,24),(8,24)]
assert all(layers[0][y*W+7][1]==0 for y in range(7,24))
# Independent collision flood check from new entrance. Actor approach and both aisles.
from collections import deque
start=(7,23); reached={start}; q=deque([start])
while q:
 x,y=q.popleft()
 for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
  if 0<=a<W and 0<=b<H and (a,b) not in reached and layers[0][b*W+a][1] in (0,1): reached.add((a,b));q.append((a,b))
assert all(v in reached for v in [(7,9),(8,9),(3,11),(12,11),(7,24),(8,24),(2,18),(13,18)])
fill=m.viewer.hexcell((p/'map.txt').read_text().splitlines()[0].split('fill:')[1],True)
(p/'map.txt').write_text(m.grid_text(SimpleNamespace(W=W,H=H,layers=layers),fill))
asm=p/'map.s'; t=asm.read_text().replace('map_header 0, 0, 32, 36,','map_header 0, 0, 32, 52,').replace('map_layer 64, 0,','map_layer 0, 52,');asm.write_text(t)
f=Path('games/tbs/src/scene/editor_exporttrial_tables.h');t=f.read_text();assert '120, 0, 248, FACING_NORTH' in t;f.write_text(t.replace('120, 0, 248, FACING_NORTH','120, 0, 376, FACING_NORTH'))
print(json.dumps({'size':[W,H],'reachable':len(reached),'actor':[128,120],'postbattle':[128,152],'arrival':[120,376],'exit_cells':[[7,24],[8,24]],'tileset':'original Harmel chapel, no imported graphics'},indent=2))
