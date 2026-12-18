import json
from pathlib import Path
import pytest
from atmosphere.weather import author,velocity,KNOTS,SEGMENT
from atmosphereforge import m
PLAN=m.ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_wind.json'

def test_exact_header(tmp_path):
    r=author(json.loads(PLAN.read_text()),tmp_path/'out')
    assert r['map_row']==280 and r['period']==1200
    assert (tmp_path/'out/caer_vareth_wind.inc').read_bytes()==(m.ROOT/'games/tbs/src/scene/caer_vareth_wind.inc').read_bytes()

def test_bounds_and_continuity():
    values=[velocity(t) for t in range(1201)]
    assert [velocity(i*SEGMENT) for i in range(9)]==list(KNOTS)
    assert min(values)==-40960 and max(values)==40960
    assert max(abs(a-b) for a,b in zip(values,values[1:]))<=164
    assert abs(velocity(107999)-velocity(0))<=164
    assert all(velocity(t)==velocity(t+1200) for t in range(1200))

@pytest.mark.parametrize('key,value',[('map','fab_nythera_access'),('policy','interior'),('wind',{'period':1000}),('id','another-region')])
def test_fail_closed(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p[key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')
