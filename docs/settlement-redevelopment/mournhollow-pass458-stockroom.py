"""Expand Mournhollow's provisioner into a dedicated stock/dispatch room.
Run once on ff329d6471. Native local art only; retain existing walkable cells,
entrances, clue, old actor-free positions, scene and reward code. A family home
gets a distinct packing area instead of the second copied bed.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
import assetforge as af
ROOT=Path('games/tbs/src/map')
results={}
def redesign(name, nw, clear_rects, props, expand=False):
 s=m.Source.get(name); w,h=s.W,s.H; assert w==20
 p=ROOT/name/'map.txt'; old=[{(x,y):s.cell(li,x,y) for y in range(h) for x in range(w)} for li in range(3)]
 layers=[dict(l) for l in old];
 def floor(x,y):
  # Native repeating floor pattern, same parity on both axes.
  return tuple(s.cell(li,8+x%2,4+y%2) for li in range(3))
 def setfloor(x,y):
  for li,c in enumerate(floor(x,y)): layers[li][x,y]=c
 def copy(sx,sy,dx,dy):
  for li in range(3):layers[li][dx,dy]=old[li][sx,sy]
 if expand:
  # Move east wall/corner band and its stock with it; fill the former wall
  # with the original room's own north wall, floor and southern edge.
  assert (w,h,nw)==(20,17,26)
  for y in range(h):
   for x in range(16,20):copy(x,y,x+6,y)
   for x in range(16,22):
    if 4<=y<=13:setfloor(x,y)
    else:copy(12+x%2 if y==14 else (6+x%2 if y in (2,3) else 0),y,x,y)
  # Old stock in the upper-right corner is partly relocated by the wall
  # move. Clear the rest and reconstruct its full uncut footprint below.
  for y in range(4,7):
   for x in range(13,17):setfloor(x,y)
   for x in range(19,23):copy(x-6,y,x,y)
  # South stock pair was split by the expansion: restore complete donor
  # footprint against the moved east wall and clear old single column.
  for y in range(11,13):
   setfloor(15,y);copy(15,y,21,y);copy(16,y,22,y)
 for x0,y0,ww,hh in clear_rects:
  for y in range(y0,y0+hh):
   for x in range(x0,x0+ww):
    assert old[0][x,y][1] in (0,255);setfloor(x,y)
 def mask():return {(x,y) for (x,y),c in layers[0].items() if c[1]==0}
 assert af._connected(mask()),'before placing props'
 original_walk={xy for xy,c in old[0].items() if c[1]==0}
 reserved={(x,y) for (x,y),c in old[0].items() if c[1] not in (0,255)}
 reserved|={(x+dx,y+dy) for x,y in tuple(reserved) for dx in (-1,0,1) for dy in (-1,0,1)}
 placed=[]
 for label,sx,sy,ww,hh,dx,dy in props:
  blocked=[(a,b) for a in range(ww) for b in range(hh) if old[0][sx+a,sy+b][1]==255]
  prop=dict(cells=blocked,overhead=[],w=ww,h=hh)
  assert (dx,dy) in af.sites(prop,mask(),reserved),(name,label,(dx,dy))
  # Only whole original props. Preserve all old walkable ground positions;
  # new blocked footprints must be inside old blocked space or the annex.
  assert not ({(dx+a,dy+b) for a,b in blocked}&original_walk)
  for b in range(hh):
   for a in range(ww):copy(sx+a,sy+b,dx+a,dy+b)
  assert af._connected(mask());placed.append(dict(prop=label,source=[sx,sy,ww,hh],at=[dx,dy]))
 # The new stock pile can be inspected, but is not a fifth clue.
 if expand:
  x,y=18,9; c=layers[0][x,y];assert c[1]==255
  assert s.d["shapes"][1]==[0,2,0,0]
  layers[0][x,y]=(c[0],51,1)
 assert original_walk<=mask(),original_walk-mask()
 assert all(layers[0][xy]==c for xy,c in old[0].items() if c[1] not in (0,255))
 # Existing header and scene dimensions change only in the horizontal bound
 # and the second layer window; original X/Z coordinates never translate.
 if expand:
  hdr=ROOT/name/'map.s';t=hdr.read_text();assert 'map_header 0, 0, 40, 34,' in t and 'map_layer 40, 0,' in t
  hdr.write_text(t.replace('map_header 0, 0, 40, 34,','map_header 0, 0, 52, 34,').replace('map_layer 40, 0,','map_layer 52, 0,'))
 flat=[[l[x,y] for y in range(h) for x in range(nw)] for l in layers]
 p.write_text(m.grid_text(SimpleNamespace(W=nw,H=h,layers=flat),(0,255,0)))
 results[name]={'bounds_before':[w,h],'bounds_after':[nw,h],'old_walkable':len(original_walk),'new_walkable':len(mask()),'all_old_walkable_preserved':True,'props':placed,'special_triggers_preserved':True}
redesign('map_editor_mournhollowprovisioner',26,[(4,4,3,5),(4,9,2,1),(7,8,1,1)], [
 ('west dispatch supplies',15,11,2,2,4,5),
 ('central annex stock',15,11,2,2,18,8),
 ('north annex crate',7,8,1,1,17,5),
 ('south annex sack',4,9,2,1,17,12)],expand=True)
redesign('map_editor_mournhollowhome',20,[(13,5,3,4),(15,4,1,1)], [
 ('family packed possessions',14,10,2,2,13,5)])
print(json.dumps(results,indent=2))
