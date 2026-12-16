"""Installed Gaol annex: preserved original floor and stateful shortcut."""
from pathlib import Path
import sys, subprocess,json
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest'),str(ROOT/'tools/ashfall_devkit/scene')]
import mapfab,solve,eventforge
BASE='3738a7da50a9efa41b60d21098875e62af6dd0fb'
REF='fab_gaol_service_lower'

def test_original_floor_and_gate_donors():
 s=mapfab.Source.get(REF)
 old=mapfab.viewer.grid(subprocess.check_output(['git','show',BASE+':games/tbs/src/map/'+REF+'/map.txt'],cwd=ROOT,text=True))[1]
 for y in range(s.H):
  for x in range(s.W):
   if old[y*128+x][1]!=255 and (x,y) not in {(3,14),(4,14),(5,14),(6,14)}:
    for i,(ox,oy) in enumerate(s.offs): assert s.cell(i,x,y)==old[(oy+y)*128+ox+x]
 for i,(ox,oy) in enumerate(s.offs):
  for dx in (0,1):
   assert s.cell(i,6+dx,12)==s.cell(i,22+dx,14)
   if i==0:assert s.d['cells'][32*128+36+dx][1]==0
 assert not s.d['issues']

def test_two_gate_order_and_departure():
 s=mapfab.Source.get(REF); floor={(x,y) for x in range(s.W) for y in range(s.H) if s.cell(0,x,y)[1]==0}
 assert len(floor)==355
 plan=dict(start=['lower',18,30],goal=['lower',6,12],puzzles=[dict(key='weight',floor='lower',at=[20,24],opens={'lower':[[22,14,2,1]]}),dict(key='release',floor='lower',at=[13,7],requires=['weight'],opens={'lower':[[6,12,2,1]]})])
 assert solve.solve(plan,{'lower':floor})['order']==['weight','release']
 open_floor=floor|{(6,12),(7,12),(22,14),(23,14)}
 ev=json.loads((ROOT/'tools/ashfall_devkit/scene/plans/round204-gaol-departure.json').read_text())
 assert not eventforge.check(ev,walkable=lambda x,z:(x//16,z//16) in open_floor)
 pts=[(88,104)]+[tuple(b['to']) for b in ev['beats'] if 'walk' in b]
 for (x,z),(u,v) in zip(pts,pts[1:]):
  assert x==u or z==v
  assert all((a//16,b//16) in open_floor for a in range(min(x,u),max(x,u)+1) for b in range(min(z,v),max(z,v)+1))
