import pytest
import json
from atmosphere.shaft_transition import author
from atmosphereforge import m


@pytest.mark.skip(reason="The hall was rebuilt in R664 (observatory_hall.py); tools/qa/test_observatory_hall.py holds these promises for the new map.")
def test_installed_states(tmp_path):
    out=tmp_path/'authored';r=author(out)
    assert r['changed_pixels']==[527,838,1334]
    assert r['grade_sums']==[527,1365,2699]
    assert r['new_metatiles']==0
    for n in ('map.txt','metatiles.tsv'):
        assert (out/n).read_bytes()==(m.ROOT/m.MAPDIR/'fab_observatory_desert_hall'/n).read_bytes()
    assert (out/'observatory_shaft.inc').read_bytes()==(m.ROOT/'games/tbs/src/scene/observatory_shaft.inc').read_bytes()
