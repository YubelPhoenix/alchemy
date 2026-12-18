import json
from pathlib import Path
import pytest
from quest_binding import review

ROOT=Path(__file__).resolve().parents[3]

def battle(**changes):
    b=dict(zone='ENCOUNTER_ZONE_GOMA_BRIDGE_GUARD',slot=0,formation='FORMATION_GOMA_BRIDGE_GUARD',enemies=3)
    b.update(changes); return {'patrol':b}

def test_exact_binding():
    r=review(battle(),ROOT); v=r['bindings'][0]
    assert (v['zone'],v['formation'],v['defeated_count'])==(114,400,3)
    assert v['members']==[dict(row=22,count=1),dict(row=110,count=1),dict(row=112,count=1)]
    assert len(r['inputs'])==8 and r['native_status']=='unverified'

@pytest.mark.parametrize('changes,match',[
    ({'formation':'FORMATION_SURVEY_ALCOVE'},'does not select'),
    ({'slot':1},'does not select'),({'slot':8},'outside native'),
    ({'enemies':2},'does not equal'),({'slot':True},'outside native'),
    ({'zone':'ENCOUNTER_ZONE_FAKE'},'unresolved')])
def test_reject(changes,match):
    with pytest.raises(ValueError,match=match):review(battle(**changes),ROOT)

def test_numeric_formation():
    assert review(battle(formation=400),ROOT)['bindings'][0]['formation']==400

def test_variable_count_refused():
    import battleforge as bf
    data=bf.load(); zones=data['zones']; fs=data['formations']
    import re
    source=(ROOT/'games/tbs/include/unit/overworld/overworld.h').read_text()
    for key,z in re.findall(r'\b(ENCOUNTER_ZONE_\w+)\s*=\s*(\d+)\s*[,}]',source):
        if int(z)>=len(zones): continue
        for i,f in enumerate(zones[int(z)]['fields'].get('enemies',[])):
            if not isinstance(f,int) or f<=0:continue
            v=fs[f]['fields'];lo=v.get('minimumCounts',[]);hi=v.get('maximumCounts',[])
            if lo!=hi and sum(hi)>0:
                with pytest.raises(ValueError,match='variable formation'): review(battle(zone=key,slot=i,formation=f,enemies=sum(hi)),ROOT)
                return
    pytest.fail('no variable encounter in source')
