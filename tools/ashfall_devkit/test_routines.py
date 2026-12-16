import json
import pytest
from atmosphere.routines import author
from atmosphereforge import m
PLAN=m.ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_routine.json'

def test_source_header(tmp_path):
    r=author(json.loads(PLAN.read_text()),tmp_path/'out')
    assert r['existing_actor']==8 and r['map_row']==280
    assert (tmp_path/'out/caer_vareth_routine.inc').read_bytes()==(m.ROOT/'games/tbs/src/scene/caer_vareth_routine.inc').read_bytes()

@pytest.mark.parametrize('key,value',[('map','fab_nythera_access'),('policy','interior'),('routine',{'period':64}),('id','another-region')])
def test_fail_closed(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p[key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')

@pytest.mark.parametrize('key,value',[('actor','ACTOR_CAER_CANDLEKEEPER'),('route',[[200,344],[232,344]]),('route',[[200,344],[248,328]]),('phases',['night']),('count',2)])
def test_route_guard(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p['effects'][0][key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')
