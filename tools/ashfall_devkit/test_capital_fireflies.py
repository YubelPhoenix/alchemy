import json
import pytest
from atmosphere.particles import author
from atmosphereforge import m
PLAN=m.ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_fireflies.json'

def test_exact_header(tmp_path):
    r=author(json.loads(PLAN.read_text()),tmp_path/'out')
    assert r['map_row']==280 and r['anchors']==(552,568,600)
    assert (tmp_path/'out/caer_vareth_fireflies.inc').read_bytes()==(m.ROOT/'games/tbs/src/scene/caer_vareth_fireflies.inc').read_bytes()

@pytest.mark.parametrize('key,value',[('count',2),('phases',['day']),('at',[600,280]),('layer','ground'),('transition_frames',80)])
def test_fail_closed(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p['effects'][0][key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')
