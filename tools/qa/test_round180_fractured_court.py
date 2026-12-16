"""New optional court never changes old traversal, art or bridge state strips."""
import subprocess,sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
import statepack as sp
BASE='7e3cc81edf266226d39269ffff5f2756c35768b0'
P='games/tbs/src/map/fab_rift_fractured/'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT)
def test_exact_scope():
 s=m.Source.get('fab_rift_fractured'); before=m.viewer.grid(old(P+'map.txt').decode())[1]
 diff={ (i%128,i//128):(a,b) for i,(a,b) in enumerate(zip(before,s.d['cells'])) if a!=b}
 allowed={(x,y) for x in range(29,39) for y in range(29,40)}|{(x,y) for x in (27,28) for y in (32,33,37,38)}
 assert set(diff)<=allowed and len(diff)>60
 assert all(a[1]==255 for a,b in diff.values())
 assert sum(b[1]!=255 for a,b in diff.values())==62
 assert s.cell(0,33,35)[1]==41
 for n in ('map.s','metatiles.tsv','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png'):
  assert (ROOT/(P+n)).read_bytes()==old(P+n)
 p='games/tbs/src/scene/umbral_rift.c';a=old(p).decode();b=(ROOT/p).read_text()
 fn='// A third fragment is optional: it cannot unlock or alter the two bridges.\nstatic void UmbralRift_FracturedAncientMemory(void) {\n  Event_Start();\n  FieldMessage_Show(MsgRiftFracturedAncientMemory, 1);\n  Event_End();\n}\n'
 trigger='    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, EVENT(UmbralRift_FracturedAncientMemory)},\n'
 assert fn in b and trigger in b and a==b.replace(fn,'').replace(trigger,'')
 p='games/tbs/src/scene/rift_fractured_strips.inc';assert (ROOT/p).read_bytes()==old(p)
 p='games/tbs/text/en.po';assert (ROOT/p).read_bytes().startswith(old(p))
def test_bridge_states_and_optional_route():
 s=m.Source.get('fab_rift_fractured');w,h=s.W,s.H; before=m.viewer.grid(old(P+'map.txt').decode())[1]
 a=[[before[(oy+y)*128+ox+x] for y in range(h) for x in range(w)] for ox,oy in s.offs];b=[[s.cell(l,x,y) for y in range(h) for x in range(w)] for l in range(3)]
 spare={(x,y):s.d['cells'][y*128+x] for y in range(2) for x in range(88,128)}
 assert all(v==before[y*128+x] for (x,y),v in spare.items())
 body=(ROOT/'games/tbs/src/scene/rift_fractured_strips.inc').read_text();strips=[[tuple(map(int,t)) for t in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}',body.split('sFractured'+side+'Bridge[] = {',1)[1].split('};',1)[0])] for side in ('West','East')]
 delta={ (x,y):s.cell(0,x,y) for y in range(h) for x in range(w) if a[0][y*w+x]!=b[0][y*w+x] }
 for order in ([],strips[:1],strips[1:],strips,strips[::-1]):
  for i,(aa,bb) in enumerate(zip(sp.replay(a,spare,order,w,h),sp.replay(b,spare,order,w,h))):
   assert all(bb[k]==delta.get(k,v) for k,v in aa.items())
 # A route around the statue joins two thresholds without the inspect tile.
 route=[(23,37),(24,37),(25,37),(26,37),(27,37),(28,37),(29,37),(30,37),(31,37),(32,37),(33,37),(34,37),(35,37),(35,36),(35,35),(35,34),(35,33),(35,32),(34,32),(33,32),(32,32),(31,32),(30,32),(29,32),(28,32),(27,32),(26,32),(25,32),(24,32),(23,32)]
 assert all(s.cell(0,x,y)[1]==0 for x,y in route)
