import pytest
from pathlib import Path
import sys, subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
from gaol_masonry_gaps import PATCH as MASONRY_232
P='games/tbs/src/map/fab_gaol_service_lower/map.txt'
PATCH={(4,20):1,(2,21):2,(3,21):1,(4,21):1,(5,21):1,(9,22):1,(8,23):2,(8,24):2,(9,24):2,(8,29):1,(9,29):1}
def test_blocked_void_art_only():
 s=m.Source.get('fab_gaol_service_lower');before=m.viewer.grid(subprocess.check_output(['git','show','9b1c47c998:'+P],cwd=ROOT,text=True))[1];expected=list(before)
 for (x,y),tile in (PATCH|MASONRY_232).items():
  i=(y+32)*128+x;assert before[i][0]==0 and s.cell(0,x,y)==(0,255,0)
  expected[i]=(tile,*before[i][1:])
 assert list(s.d['cells'])==expected

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_sign_clearance():
 s=m.Source.get('fab_gaol_service_lower'); text=(ROOT/'games/tbs/src/scene/gaol_service_lower.inc').read_text()
 assert 'SPRITE_SIGNPOST,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(72),0,PIXELS(456)' in text
 for y in range(25,29):
  for x in range(4,7):
   assert s.cell(0,x,y)[1]==0 and s.cell(2,x,y)[0]==0
