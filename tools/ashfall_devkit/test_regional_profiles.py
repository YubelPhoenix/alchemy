import copy,json
from pathlib import Path
import pytest
from atmosphere.regional import canonical,compile_profiles
from atmosphereforge import m

@pytest.fixture(scope='module')
def compiled():
    return compile_profiles(canonical())

def test_exact_installed_profiles(compiled):
    files,rows=compiled
    assert len(rows)==14
    assert sum(bool(p['tasks']) for p in rows)==4
    assert sum(len(p['tasks']) for p in rows)==12
    assert len({p['map_row'] for p in rows})==14
    for n,body in files.items():assert (m.ROOT/'games/tbs/src/scene'/n).read_text()==body
    assert all(not p['tasks'] for p in rows if p['scene'].startswith('NorthroadCaerVarethIn') or p['scene']=='ObservatoryAscent')

def test_plan_exact():
    assert json.loads((m.ROOT/'tools/ashfall_devkit/map_factory/specs/regional_runtime_profiles.json').read_text())==canonical()

@pytest.mark.parametrize('mutation', ['omit','duplicate','reserved','policy','wrong-map','unknown-callback','reorder','interior-ambient'])
def test_reject_unsafe_profile(mutation):
    p=canonical(); rows=p['profiles']
    if mutation=='omit':rows.pop()
    elif mutation=='duplicate':rows[-1]=copy.deepcopy(rows[0])
    elif mutation=='reserved':rows[0]['scene']='NorthroadMoonlightVillage'
    elif mutation=='policy':rows[0]['lighting']='authored'
    elif mutation=='wrong-map':rows[0]['map']='Field_FabCaerVarethIn01'
    elif mutation=='unknown-callback':rows[0]['tasks'].append('Actor_Release')
    elif mutation=='reorder':rows[0]['tasks'].reverse()
    elif mutation=='interior-ambient':rows[1]['tasks']=rows[0]['tasks'][:1]
    with pytest.raises(ValueError):compile_profiles(p)
