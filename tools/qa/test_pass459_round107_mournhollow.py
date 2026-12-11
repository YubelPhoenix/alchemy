"""Live burial court architecture, collision, original clue access and scope."""
from round_anchor import anchored
from pathlib import Path
from collections import deque
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
MAP='games/tbs/src/map/map_editor_mournhollow/'
BASE='e7eed6012c'
def old(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def reach(c):
 q=deque([(14,21)]);seen=set(q)
 while q:
  x,y=q.popleft()
  for a,b in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
   if 0<=a<38 and 0<=b<24 and (a,b) not in seen and c[b*128+a][1:]==(0,0):seen.add((a,b));q.append((a,b))
 return seen
@anchored('16e38cf04b')  # round guard: checked at its own round
def test_scoped_grid_and_assets():
 s=m.Source.get('map_editor_mournhollow');before=m.viewer.grid(old(MAP+'map.txt'))[1];after=s.d['cells']
 changed=[i for i,(a,b) in enumerate(zip(before,after)) if a!=b];assert len(changed)==51
 assert sum(a[1:]!=b[1:] for a,b in zip(before,after))==18
 assert all(a[2]==b[2] for a,b in zip(before,after))
 assert all(13<=i//128<=20 and (2<=i%128<=10 or 42<=i%128<=50) for i in changed)
 for f in ('map.s','metatiles.tsv','shapes.tsv','blend.tsv'):assert (ROOT/(MAP+f)).read_text()==old(MAP+f)
 for f in ('games/tbs/src/scene/gaol.c','games/tbs/text/en.po'):assert (ROOT/f).read_text()==old(f)
 assert not m.project().render(225)[1]
def test_complete_masonry_markers_and_connected_routes():
 s=m.Source.get('map_editor_mournhollow');before=m.viewer.grid(old(MAP+'map.txt'))[1];A,B=reach(before),reach(s.d['cells'])
 assert len(A)==455 and len(B)==456
 assert all(s.cell(0,*xy)[1]==255 for xy in A-B)
 assert {(5,8),(15,7),(25,18),(25,7),(12,14),(20,19),(14,22),(15,22),(28,8),(29,8),(34,8),(29,18),(32,18),(4,15),(4,17),(10,15),(10,13)}<=B
 for x in (3,5):
  assert s.cell(1,x,13)[0]==0x32b and s.cell(1,x,14)[0]==0x327
 assert s.cell(1,4,13)[0]==0x325
 for x,y,t in [(3,15,0x3a0),(5,15,0x3a1),(3,17,0x3a1),(5,17,0x3a0),(9,16,0x3a0)]:
  assert s.cell(1,x,y)[0]==t and s.cell(0,x,y)[1]==255
 assert {(x,y):s.cell(0,x,y)[1] for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1] not in (0,255)}=={(15,6):3,(25,6):5,(5,7):2,(34,7):6,(12,13):50,(25,17):4,(20,20):51,(14,23):1,(15,23):1}
