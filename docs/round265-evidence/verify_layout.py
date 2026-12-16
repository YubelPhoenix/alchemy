"""Rebuild the detached capital using the real Map Factory and Ashcol model.
Run from anywhere. This is a static preflight, not native or public-route acceptance.
"""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,sim,ashcol
p=Path(__file__).resolve().parent
s=json.loads((p/'candidate.json').read_text());s['library']=str(p/'capital.tsv')
b=mapfab.Builder(s);b.build();w,h=s['size'];fm=mapfab.FabMap(b)
allowed={(5,37),(6,37)}
edge={(x,y) for x in range(w) for y in range(h) if x in (0,w-1) or y in (0,h-1)}
assert all(b.m.layers[0][y*w+x][1]==255 for x,y in edge-allowed)
assert all(b.m.layers[0][y*w+x][1]==1 for x,y in allowed)
seen,_=sim.reach(fm,[(5,36)])
assert seen&edge==allowed
assert all((e['x'],e['y']) in seen for e in s['entrances'])
assert all(any((n['x']+dx,n['y']+dy) in seen for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]) for n in s['npcs'])
source,cells=b.lib.prefab_cells('full_palm');art=[(dx,dy,c) for dx,dy,li,c in cells if li==2 and not source.transparent(2,c[0]&4095)]
count=0
for sec in s['sections']:
 for op in sec['ops']:
  if op['op'] not in ('place','overlay'):continue
  x,y=op['at'];n=op['prefab'];pw,ph=b.lib.prefabs[n]['rect'][2:];assert 0<=x and 0<=y and x+pw<=w and y+ph<=h,(n,x,y)
  if n!='full_palm':continue
  assert op['op']=='overlay' and op['layers']==[2]
  for dx,dy,c in art:assert b.m.layers[2][(y+dy)*w+x+dx][0]==b.tables.adopt(source,c,2)[0]
  assert b.m.layers[0][(y+3)*w+x+1][1]==255
  count+=1
assert count==21
f,_=ashcol.audit(fm)
print(json.dumps(dict(evidence='STATIC ONLY',whole_palms=count,foreground_metatiles=len(art),solid_edges=len(edge-allowed),reachable_edge=sorted(seen&edge),static_ashcol_candidates=len(f),world_route='NOT INSTALLED'),indent=2))
