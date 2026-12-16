"""Expand the cramped arrival seal into a lateral forecourt, using existing native Rift art.
Run once against 21eb5b17cd. No changes to triggers, actors, scene IDs or existing open floor.
Map Factory serializes the original layer windows; the Assetforge connected mask
check guards the new court, but no uncurated prop is installed.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
import assetforge as af
s=m.Source.get('map_180'); p=Path('games/tbs/src/map/map_180/map.txt')
assert (s.W,s.H)==(50,45) and s.cell(0,27,36)==(1,0,0)
layers=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
old=[l[:] for l in layers]; changed=set(); floor=set()
def copy(x,y,sx,sy,solid=False):
 i=y*s.W+x
 assert old[0][i][1] in (0,255), (x,y,old[0][i])
 for li in range(3):
  a=s.cell(li,sx,sy); layers[li][i]=(a[0],255 if li==0 and solid else 0,a[2])
 changed.add((x,y))
 if not solid:floor.add((x,y))
# North wall: one complete three-row native gallery wall, with a central sconce.
# Retain the former lower east gallery above and the original portal below.
for y in range(33,36):
 for x in range(23,31):
  sx=26+(x-23 if x<30 else 6)
  if x==29:sx=31
  copy(x,y,sx,y-10,True)
# Remove only the arrival corridor's east wall in this span, widening the entry.
# The southern seal and its five exit cells are outside the edited region.
for y in range(36,40):
 for x in range(22,31):
  if x==30:copy(x,y,32,26+(y-36),True)
  else:copy(x,y,16+(x%2),16+(y%2))
for x in range(23,31):copy(x,40,26+(x-23)%6,32,True)
# Use a complete native ceremonial inlay as the eastern floor's visual focus;
# remains walkable, no new portal or scripted function.
for dy in range(2):
 for dx in range(2):copy(26+dx,37+dy,23+dx,14+dy)
assert af._connected(floor|{(21,y) for y in range(36,40)})
for li in range(3):
 for i,(a,b) in enumerate(zip(old[li],layers[li])):
  if (i%s.W,i//s.W) not in changed or a[1] not in (0,255):assert a==b
header=p.read_text().splitlines()[0];fill=m.viewer.hexcell(header.split('fill:')[1],True)
p.write_text(header+'\n'+m.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill).split('\n',1)[1])
print(json.dumps({'map':'map_180','edited':len(changed),'new_court_floor':len(floor),'unchanged_exit':True,'assetforge_connected_mask':True},indent=2))
