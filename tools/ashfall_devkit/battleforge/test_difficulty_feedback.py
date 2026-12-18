import copy
import json
from pathlib import Path
import pytest
import difficulty_feedback as df

@pytest.fixture(scope='module')
def contract():
    p=Path(__file__).resolve().parents[3]/'docs/round459-evidence'
    return dict(schema=1,cases=[dict(label=n,report=json.loads((p/n/'report.json').read_text())) for n in ('physical','mixed')])

def test_exact_diagnostic_outcomes(contract):
    result=df.review(contract); a,b=result['results']
    assert (a['additional_rounds'],b['additional_rounds'])==(3,2)
    assert a['survivors']==[1,2,3] and b['survivors']==[0,1,2,3]
    assert a['party_xp_gained']['0']==0 and b['party_xp_gained']['0']==240
    assert sum(x['pp_deficit_change'] for x in a['resources'])==0
    assert sum(x['pp_deficit_change'] for x in b['resources'])==20
    assert a['coins_gained']==b['coins_gained']==110
    assert result['balance_acceptance']=='not_evaluated'

@pytest.mark.parametrize('mutate',[
    lambda r:r.update(rom_sha256='0'*64),
    lambda r:r.update(difficulty_fixture_sha256='0'*64),
    lambda r:r['finish_start'].update(phase=0),
    lambda r:r.update(ok=False),
    lambda r:r['finish']['commands'][0].update(queued=False),
    lambda r:r['finish']['commands'][0].update(round=3),
    lambda r:r['finish']['commands'][0].update(actions=[]),
    lambda r:r['reward_after'].update(coins=231),
    lambda r:r['finish']['final']['enemies'][0].update(hp=1),
    lambda r:r['finish']['commands'][2].update(ability=9999),
])
def test_reject_inconsistent_receipts(contract,mutate):
    c=copy.deepcopy(contract);mutate(c['cases'][1]['report'])
    with pytest.raises(ValueError):df.review(c)


def test_historical_receipts_do_not_certify_current_build(contract):
    result = df.review(contract)
    assert result['current_build_native_verified'] is False
    assert result['balance_acceptance'] == 'not_evaluated'
    assert result['native_status'] == 'historical_diagnostic_reports_sources_changed'
    assert all(case['sources_changed_since'] for case in result['results'])
