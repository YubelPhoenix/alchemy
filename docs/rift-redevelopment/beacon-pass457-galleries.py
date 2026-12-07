from pathlib import Path
import sys, json, subprocess
from types import SimpleNamespace
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
s=mapfab.Source.get('map_190');p=Path('games/tbs/src/map/map_190/map.txt')
assert (s.W,s.H)==(17,27)
assert p.read_bytes()==subprocess.check_output(['git','show','2108e804a7:'+str(p)])
layers=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
old=[l[:] for l in layers]
# Two deliberately asymmetrical suspended galleries. Use real native Set43
# lower court floor and existing balcony edge, not artificial cave cliffs.
# Retain the upper sight line, central altar, west portal and lower doorway.
changes={}
def put(x,y,srcx,srcy,behavior):
 i=y*s.W+x
 assert old[0][i][1] in (0,255) and old[0][i][2]==0 and old[0][i][0]&0xf000==0,(x,y,old[0][i])
 for li in range(3):
  src=s.cell(li,srcx,srcy); assert src[2]==0
  layers[li][i]=(src[0]&4095,behavior if li==0 else old[li][i][1],old[li][i][2])
 changes[(x,y)]=behavior
# West gallery: a broken end to the old temple's side court. Two walkable
# rows connected only below the sight trigger; southern lip prevents water walk.
for y in range(11,13):
 for x in (3,4): put(x,y,4+x-3,23+y-11,0)
for x in (3,4):
 put(x,13,6+x-3,16,255)
# Existing water in the north remains visible; make the northern boundary solid.
put(3,10,6,16,255)
# East gallery extends further south, so the two platforms aren't mirror copies.
for y in range(12,15):
 for x in (12,13): put(x,y,8+(x-12),23+(y%2),0)
for x in (12,13):
 put(x,15,10+(x-12),16,255)
put(12,11,10,16,255);put(13,11,11,16,255)
# Add a lower approach rest terrace, set into the original water. The existing
# north/south walkway and its high bits remain untouched. Outer edges stay blocked.
for y in (17,18):
 for x in (6,7,9,10): put(x,y,8+(x%2),23+(y%2),0)
# y19 has original walls; close the remaining water immediately beside terraces.
for y in (17,18):
 put(5,y,6,16,255);put(11,y,10,16,255)
# Retain all original nonordinary event cells and scene markers.
for li in range(3):
 for i,(a,b) in enumerate(zip(old[li],layers[li])):
  if a[1] not in (0,255):assert a==b
  if a[0]&0xf000:assert a==b
header=p.read_text().splitlines()[0]
fill=mapfab.viewer.hexcell(header.split('fill:')[1],True)
out=mapfab.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill)
p.write_text(header+'\n'+out.split('\n',1)[1])
print(json.dumps({'changed_cells':len(changes),'walkable_added':sum(v==0 for v in changes.values()),'blocked_edges':sum(v==255 for v in changes.values()),'trigger_cells_preserved':True,'native_tileset_unchanged':True},indent=2))
