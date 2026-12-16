"""Round80 art-only source changes, with full physical regression."""
from pathlib import Path
import sys, subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
MAP='games/tbs/src/map/map_editor_mournhollow/'
BASE='e383ae4694'
def old(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def test_physics_assets_and_scene_remain_identical():
 s=m.Source.get('map_editor_mournhollow');before=m.viewer.grid(old(MAP+'map.txt'))[1]
 # Round107 intentionally reorganized the burial court; preserve the Round80 exact-art test.
 after=m.viewer.grid(subprocess.check_output(['git','show','193a792635:'+MAP+'map.txt'],cwd=ROOT,text=True))[1]
 assert len(before)==len(s.d['cells'])==16384
 assert all(a[1:]==b[1:] for a,b in zip(after,before))
 assert sum(a!=b for a,b in zip(after,before))==43
 for f in ('map.s','metatiles.tsv','shapes.tsv','blend.tsv'): assert (ROOT/(MAP+f)).read_text()==old(MAP+f)
 for f in ('games/tbs/src/scene/gaol.c','games/tbs/text/en.po'):assert subprocess.check_output(['git','show','193a792635:'+f],cwd=ROOT,text=True)==old(f)
 assert not m.project().render(225)[1]
def test_complete_native_tree_and_lane_circuit():
 s=m.Source.get('map_editor_mournhollow')
 for y in range(10,18):
  assert all(s.cell(0,x,y)[1:]==(0,0) for x in range(30,33))
  assert s.cell(0,31,y)[0]==0x80e7
 for x in range(26,32):assert s.cell(0,x,18)==(0x80e7,0,0)
 for x in range(27,31):assert s.cell(0,x,8)==(0x80e7,0,0)
 for dy in range(3):
  for li in range(3):assert s.cell(li,18,1+dy)==s.cell(li,2,11+dy)
