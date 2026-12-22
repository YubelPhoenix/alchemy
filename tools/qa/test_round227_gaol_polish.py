"""Round227 exact geometry correction; do not reintroduce foreground floor art."""
import pytest
from pathlib import Path
import sys, subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
from gaol_masonry_gaps import PATCH as MASONRY_232
MAP='games/tbs/src/map/fab_gaol_service_lower/map.txt'
def test_exact_collision_and_layer_scope():
    s=mapfab.Source.get('fab_gaol_service_lower')
    prev=mapfab.viewer.grid(subprocess.check_output(['git','show','d3e8011f99:'+MAP],cwd=ROOT,text=True))[1]
    corrected={(13,4),(4,14)}
    decorations={(7,9),(13,9),(8,19),(22,23),(21,24),(22,25),(5,26),(11,27)}
    assert {(x,y) for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]==0 and s.cell(2,x,y)[0] in (12,19)}==set()
    expected=list(prev)
    for x,y in corrected:
        i=y*128+x; a,b,c=expected[i]; assert b==0; expected[i]=(a,255,c)
    for x,y in decorations:
        i=(y+32)*128+x; assert expected[i][0] in (12,19); expected[i]=(0,0,0)
    # Round228 bakes native floor art into exactly these eight ground cells.
    for x,y in decorations:
        i=y*128+x
        assert s.d['cells'][i][1:]==expected[i][1:]
        expected[i]=s.d['cells'][i]
    # Round229 fills eleven blocked divider voids with native masonry only.
    for (x,y),tile in {(4,20):1,(2,21):2,(3,21):1,(4,21):1,(5,21):1,(9,22):1,(8,23):2,(8,24):2,(9,24):2,(8,29):1,(9,29):1}.items():
        i=(y+32)*128+x; assert expected[i][0]==0
        expected[i]=(tile,*expected[i][1:])
    for (x,y),tile in MASONRY_232.items():
        i=(y+32)*128+x; assert expected[i][0]==0
        expected[i]=(tile,*expected[i][1:])
    assert list(s.d['cells'])==expected

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_signpost_placement():
    s=mapfab.Source.get('fab_gaol_service_lower')
    assert s.cell(0,4,28)[1]==0
    assert s.cell(2,4,28)[0]==0
    text=(ROOT/'games/tbs/src/scene/gaol_service_lower.inc').read_text()
    assert 'SPRITE_SIGNPOST,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(72),0,PIXELS(456)' in text
