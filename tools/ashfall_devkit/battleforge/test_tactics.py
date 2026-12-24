import copy
import json
from pathlib import Path
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import battleforge as bf
import tactics

@pytest.fixture(scope='module')
def source():
    return bf.load(), tactics.native_tables()

@pytest.fixture
def contract():
    return json.loads((bf.ROOT/'docs/round280-evidence/Warden-Contract.json').read_text())

def test_all_source_slots_resolved(source):
    r=tactics.audit(*source)
    assert r['problems']==[] and r['resolved_slots']==len(source[0]['enemies'])*8
    assert r['ability_rows']>=540 and r['native_status']=='unverified'

def test_actual_native_warden_cycle(source):
    r=tactics.describe(178,*source)
    assert r['nominal_eight_pick_pp']==79 and r['zero_pp_pressure_slots']==[6]
    assert [s['ability'] for s in r['slots']]==[127,31,102,176,112,165,1,73]

def test_weighted_repeated_ability_aggregated(source):
    r=tactics.describe(173,*source)
    assert r['initial_pick_weight_units']['1']==128
    assert sum(r['initial_pick_weight_units'].values())==256

def test_native_weight_table(source):
    assert source[1][2]==[[32]*8,[53,47,41,35,29,23,17,11],[113,56,31,20,14,10,7,5]]

def test_source_alias_or_numeric_same(source):
    data=copy.deepcopy(source[0]);data['enemies'][178]['fields']['abilities'][6]=1
    assert tactics.describe(178,data,source[1])==tactics.describe(178,*source)

@pytest.mark.parametrize('bad',[4000,-1,True,'UNRESOLVED'])
def test_bad_ability_rejected(source,bad):
    data=copy.deepcopy(source[0]);data['enemies'][178]['fields']['abilities'][6]=bad
    with pytest.raises(ValueError): tactics.describe(178,data,source[1])

def test_proposal_and_party_sensitivity(source,contract):
    r=tactics.review(contract,*source)
    assert r['native_status']=='unverified' and len(r['phase_proposals'])==2
    l35,three,gear,l40=r['party_comparisons']
    assert three['net_attrition_rounds']>l35['net_attrition_rounds']>l40['net_attrition_rounds']
    assert gear['plain_attack_estimate']['focused_burst_share']<l35['plain_attack_estimate']['focused_burst_share']

@pytest.mark.parametrize('change',[{'min_hp_percent':2},{'max_hp_percent':36},{'fallback_slot':1},{'fallback_slot':0},{'slots':[8]},{'slots':[]},{'slots':[True]}])
def test_reject_invalid_phase(source,contract,change):
    contract['phases'][0].update(change)
    with pytest.raises(ValueError): tactics.review(contract,*source)

def test_stale_slot_contract_rejected(source,contract):
    contract['expected_abilities'][0]=1
    with pytest.raises(ValueError,match='current source'): tactics.review(contract,*source)

def test_item_fallback_rejected(source,contract):
    data=copy.deepcopy(source[0]);data['enemies'][178]['fields']['itemActions']=1<<6
    with pytest.raises(ValueError): tactics.review(contract,data,source[1])

def test_regen_stall_not_finite(source,contract):
    data=copy.deepcopy(source[0]);data['enemies'][178]['fields']['hpRegen']=255
    for p in contract['parties']:
        for m in p['members']: m['atk']=1
    r=tactics.review(contract,data,source[1]);assert all(p['net_attrition_rounds'] is None for p in r['party_comparisons'])

def test_optional_unified_adapter(tmp_path,contract):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    import forge_review as f
    p=tmp_path/'contract.json';p.write_text(json.dumps(contract));c=dict(id='warden',kind='battle',contract=str(p))
    assert f.validate(dict(schema=1,name='tactics',checks=[c]))==[c]
    r=f.check_one(c,30,tmp_path)
    assert r['status']=='static_pass' and len(r['results'])==2 and len(r['inputs'])==10
    contract['phases'][0]['fallback_slot']=1;p.write_text(json.dumps(contract))
    r=f.check_one(c,30,tmp_path);assert r['status']=='failed'


def test_nominal_budget_is_a_demand_warning(source):
    data=copy.deepcopy(source[0]);data['enemies'][178]['fields']['pp']=5
    r=tactics.describe(178,data,source[1])
    assert r['nominal_first_cycle_budget'][0]['affordable_if_picked']
    assert 1 in r['nominal_first_cycle_unaffordable_slots']
    assert 6 not in r['nominal_first_cycle_unaffordable_slots']
    assert r['native_status']=='unverified'
