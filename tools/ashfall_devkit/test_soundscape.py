import json
import pytest
from atmosphere.soundscape import author
from atmosphereforge import m
PLAN=m.ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_soundscape.json'

def test_source_header(tmp_path):
    r=author(json.loads(PLAN.read_text()),tmp_path/'out')
    assert (r['map_row'],r['song_id'],r['player'],r['cadence'])==(280,106,7,256)
    assert (tmp_path/'out/caer_vareth_sound.inc').read_bytes()==(m.ROOT/'games/tbs/src/scene/caer_vareth_sound.inc').read_bytes()

@pytest.mark.parametrize('key,value',[('map','fab_nythera_access'),('policy','interior'),('soundscape',{'cadence':64}),('id','another-region')])
def test_fail_closed(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p[key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')

@pytest.mark.parametrize('key,value',[('song','SE_AMBIENT_WATER'),('at',[320,320]),('radius',120),('layer','ground')])
def test_effect_guard(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p['effects'][0][key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')
