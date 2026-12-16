import json
import pytest
from atmosphere.fieldfx import author
from atmosphereforge import m
PLAN=m.ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_ripple.json'

def test_exact_header(tmp_path):
    r=author(json.loads(PLAN.read_text()),tmp_path/'out')
    assert r['map_row']==280 and r['constants']['CV_RIPPLE_SPRITE']==24
    assert (tmp_path/'out/caer_vareth_ripple.inc').read_bytes()==(m.ROOT/'games/tbs/src/scene/caer_vareth_ripple.inc').read_bytes()

@pytest.mark.parametrize('key,value',[('count',2),('phases',['day']),('at',[448,72]),('layer','behind_actors'),('transition_frames',80),('trigger','walk'),('kind','firefly')])
def test_fail_closed(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p['effects'][0][key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')
