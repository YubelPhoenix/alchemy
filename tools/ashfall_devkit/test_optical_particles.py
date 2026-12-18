import json
from pathlib import Path
import pytest
from atmosphere.particles import author
from atmosphereforge import m

PLAN=m.ROOT/'tools/ashfall_devkit/map_factory/specs/observatory_optical_motes.json'

def test_exact_header(tmp_path):
    r=author(json.loads(PLAN.read_text()),tmp_path/'out');assert r['map_row']==255
    assert (tmp_path/'out/observatory_motes.inc').read_bytes()==(m.ROOT/'games/tbs/src/scene/observatory_motes.inc').read_bytes()

@pytest.mark.parametrize('key,value',[('count',2),('flag','FLAG_OBSERVATORY_MOVE'),('layer','behind_actors'),('at',[600,280])])
def test_fail_closed(key,value,tmp_path):
    p=json.loads(PLAN.read_text());p['effects'][0][key]=value
    with pytest.raises(ValueError):author(p,tmp_path/'out')
