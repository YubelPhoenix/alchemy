import json
import pytest
from atmosphere.particles import author
from atmosphereforge import m
PLAN=m.ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_smoke.json'

def test_exact_header(tmp_path):
    r=author(json.loads(PLAN.read_text()),tmp_path/'out')
    assert r['map_row']==280 and r['constants']['CV_SMOKE_X']==616
    assert (tmp_path/'out/caer_vareth_smoke.inc').read_bytes()==(m.ROOT/'games/tbs/src/scene/caer_vareth_smoke.inc').read_bytes()

@pytest.mark.parametrize('key,value',[('count',2),('phases',['day']),('at',[608,216]),('layer','ground'),('transition_frames',80),('trigger','walk'),('kind','firefly')])
def test_fail_closed(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p['effects'][0][key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')

@pytest.mark.parametrize('bad',[None,{'frames_per_stage':4,'scale_knots':[24576,40960,32768,16384]},{'frames_per_stage':5,'scale_knots':[24576,65536,32768,16384]}])
def test_lifecycle_rejects_unreviewed_envelope(tmp_path,bad):
    p=json.loads(PLAN.read_text());p['lifecycle']=bad
    with pytest.raises(ValueError):author(p,tmp_path/'out')
