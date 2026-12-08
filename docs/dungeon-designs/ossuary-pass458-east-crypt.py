"""Hand-pinned native burial court, preserving original event cells and coordinates.
Run from repository root on 4b73097b48. No tile imports or new scene allocations.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
import assetforge as af
s=m.Source.get('map_editor_ossuaryvault'); w,h=s.W,s.H; nw=34
assert (w,h)==(24,20)
root=Path('games/tbs/src/map')/s.dir
old=[{(x,y):s.cell(li,x,y) for y in range(h) for x in range(w)} for li in range(3)]
layers=[{(x,y):old[li].get((x,y),(0,255,0)) for y in range(h) for x in range(nw)} for li in range(3)]
def copy(sx,sy,dx,dy):
 for li in range(3):layers[li][dx,dy]=old[li][sx,sy]
# Continuous perimeter; keep the former east wall as the dividing wall.
for y in (2,3):
 for x in range(21,31):copy(5+x%2,y,x,y)
for y in range(4,17):
 copy(21,y,31,y)
 for x in range(22,31):
  # Native stone court, with unbroken paving edges and a restrained
  # alternating interior texture rather than repeated rubble fragments.
  if x==22:copy(9,14,x,y)
  elif x==23:copy(5,15,x,y)
  elif x==30:copy(8,15,x,y)
  elif y in (6,11,12,16):copy(6,14,x,y)
  else:copy(6+(x+y)%2,15,x,y)
for x in range(21,31):copy(9+x%2,17,x,17)
copy(20,17,31,17)
# Intact north sarcophagus, including overlays. Flank it with the original
# native pillar sections and give it a dedicated processional approach.
for y in (4,5):
 for x in range(25,28):copy(5+x-25,y,x,y)
for y in (4,5,6):
 for x in (24,29):copy(10,y,x,y)
# Two-cell doorway linking the existing east aisle to the new court.
for y in (11,12):
 for x in (21,22):copy(9,14,x,y)
# Preserve the tomb as a solid object; give its lower central cell an
# examine trigger using the existing native 16px raised shape.
c=layers[0][26,5];assert c[1]==255
assert s.d['shapes'][2]==[0,2,0,0]
layers[0][26,5]=(c[0],55,2)
original={(x,y) for (x,y),c in old[0].items() if c[1]==0}
walk={(x,y) for (x,y),c in layers[0].items() if c[1]==0}
assert original<=walk
seen={next(iter(original))}; q=list(seen)
for x,y in q:
 for pt in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
  if pt in walk and pt not in seen:seen.add(pt);q.append(pt)
print('disconnected',sorted(walk-seen)) if seen!=walk else None
assert af._connected(walk), 'flat floor disconnected'
assert all(layers[0][xy]==c for xy,c in old[0].items() if c[1] not in (0,255))
header=root/'map.s';t=header.read_text();assert 'map_header 0, 0, 48, 40,' in t and 'map_layer 48, 0,' in t
header.write_text(t.replace('map_header 0, 0, 48, 40,','map_header 0, 0, 68, 40,').replace('map_layer 48, 0,','map_layer 68, 0,'))
(root/'map.txt').write_text(m.grid_text(SimpleNamespace(W=nw,H=h,layers=[[l[x,y] for y in range(h) for x in range(nw)] for l in layers]),(0,255,0)))
print(json.dumps({'before':[w,h],'after':[nw,h],'old_walkable':len(original),'new_walkable':len(walk),'old_walkable_retained':True,'special_cells_retained':True},indent=2))
