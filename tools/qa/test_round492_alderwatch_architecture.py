from pathlib import Path
import collections,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim,townforge
BASE='a97573f202';REL='games/tbs/src/map/alderwatch/exterior/map.txt'
def test_terrace_and_gate():
 s=mapfab.Source.get('alderwatch/exterior'); old=mapfab.viewer.grid(subprocess.check_output(['git','show',BASE+':'+REL],cwd=ROOT,text=True))[1];new=s.d['cells']
 assert collections.Counter(c[1] for c in new if 1<=c[1]<=239)==collections.Counter(c[1] for c in old if 1<=c[1]<=239)
 edge={(x,y) for x in range(s.W) for y in range(s.H) if x in (0,s.W-1) or y in (0,s.H-1)}
 assert {(x,y) for x,y in edge if s.cell(0,x,y)[1]!=255}=={(19,40),(20,40)}
 m=core.Map(ROOT,'Field_Alderwatch_Exterior');seen,_=sim.reach(m,[(19,39)],strict=True)
 assert len(seen)==441
 assert collections.Counter(m.cell(x,y)['shape_def'][1]*8 for x,y in seen if m.cell(x,y)['shape_def'][0]&15==0)=={0:418,32:19}
 assert all(p in seen for p in [(19,39),(21,17),(21,18),(10,16),(17,14),(28,16),(6,25),(15,26),(29,24),(12,35)])
 assert townforge.connected_public_ground(seen,set(),{(19,39)})
def test_guard_templates_and_reassignment():
 p='games/tbs/src/scene/alderwatch_actor_tables.inc'; old=subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
 assert (ROOT/p).read_text()==old.replace('PIXELS(344), 0, PIXELS(552), FACING_WEST','PIXELS(344), 0, PIXELS(552), FACING_SOUTH').replace('PIXELS(296), 0, PIXELS(552), FACING_EAST','PIXELS(296), 0, PIXELS(552), FACING_SOUTH')
 p='games/tbs/src/scene/scene-dispatch.inc'; old=subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
 assert (ROOT/p).read_text()==old.replace('reported ? FACING_WEST : FACING_EAST','reported ? FACING_WEST : FACING_SOUTH')
