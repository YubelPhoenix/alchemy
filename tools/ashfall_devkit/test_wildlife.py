import json
from pathlib import Path
import pytest
from atmosphere import wildlife
ROOT=Path(__file__).resolve().parents[2]
SPEC=ROOT/'tools/ashfall_devkit/map_factory/specs/observatory_desert_bird.json'

def test_rejected_profile_cannot_author(tmp_path):
    with pytest.raises(ValueError,match="habitat mismatch"):
        wildlife.author(json.loads(SPEC.read_text()),tmp_path/"rejected")
    assert not (tmp_path/"rejected").exists()

def test_no_desert_runtime_registration():
    scene=(ROOT/"games/tbs/src/scene/observatory_desert.inc").read_text()
    assert "Observatory_UpdateBird" not in scene and "observatory_bird.inc" not in scene

def test_exact_header(tmp_path):
    report=wildlife.author(json.loads(SPEC.read_text()),tmp_path/'flight',reproduce_rejected=True)
    assert report['constants']['OBS_BIRD_X']+report['constants']['OBS_BIRD_LIFE']*2==456
    assert report['status']=='rejected_historical_diagnostic'
    assert report['constants']['OBS_BIRD_SPRITE']==155
    assert (tmp_path/'flight/observatory_bird.inc').is_file()

@pytest.mark.parametrize('field,value',[('phases',['night']),('count',2),('at',[490,504]),('transition_frames',250)])
def test_reject_unreviewed_flight(tmp_path,field,value):
    plan=json.loads(SPEC.read_text());plan['effects'][0][field]=value
    with pytest.raises(ValueError):wildlife.author(plan,tmp_path/'invalid',reproduce_rejected=True)

CAT=ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_garden_cat.json'

def test_cat_exact_header(tmp_path):
    report=wildlife.author(json.loads(CAT.read_text()),tmp_path/'cat')
    assert report['constants']['CV_CAT_SPRITE']==136
    assert report['constants']['CV_CAT_EAST']-report['constants']['CV_CAT_WEST']==64
    assert (tmp_path/'cat/caer_vareth_cat.inc').read_bytes()==(ROOT/'games/tbs/src/scene/caer_vareth_cat.inc').read_bytes()

@pytest.mark.parametrize('field,value',[('at',[490,392]),('count',2),('kind','bird'),('phases',['day']),('trigger','walk'),('radius',100)])
def test_cat_unreviewed_route(field,value,tmp_path):
    plan=json.loads(CAT.read_text());plan['effects'][0][field]=value
    with pytest.raises(ValueError):wildlife.author(plan,tmp_path/'invalid')

def test_cat_reject_desert(tmp_path):
    plan=json.loads(CAT.read_text());plan['map']='fab_observatory_exterior'
    with pytest.raises(ValueError):wildlife.author(plan,tmp_path/'invalid')
