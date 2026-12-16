import copy
import json
import encounter_ledger as ledger

DATA = json.loads(ledger.LEDGER.read_text())

def test_source_and_flag_anchors():
    assert ledger.audit(DATA) == []

def test_changed_source_requires_review():
    d = copy.deepcopy(DATA)
    d['meetings'][0]['source'][0]['sha256'] = '0' * 64
    assert any('review changed source' in e for e in ledger.audit(d))

def test_changed_flag_requires_review():
    d = copy.deepcopy(DATA)
    d['meetings'][0]['state_flags']['FLAG_WEYARD_PAIR_EARLY'] = '0x1'
    assert any('review changed flag' in e for e in ledger.audit(d))

def test_survey_correction_remains_open():
    row = next(x for x in DATA['meetings'] if x['id'] == 'sarah-heart-survey')
    assert row['review'] == 'open'
    assert set(row['participants']) == {'heart', 'sarah', 'isaac'}
    assert 'FLAG_WEYARD_HEART_RETURN' in row['state_flags']
    assert 'hostile recognition' in row['issue']
