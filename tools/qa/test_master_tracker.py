import copy
import json
from master_tracker import audit, ROOT, REQUIRED

def load(): return json.loads((ROOT/'docs/ashfall-master-tracker.json').read_text())
def test_coverage():
    data=load(); errors,warnings=audit(data)
    assert not errors
    assert REQUIRED <= {r['id'] for r in data['entries']}
    assert any('observatory' in w for w in warnings)
def test_missing_assignment():
    data=load();data['entries']=[r for r in data['entries'] if r['id']!='waystation'];assert any('waystation' in x for x in audit(data)[0])
def test_false_acceptance():
    data=load();row=data['entries'][0];row['status']='accepted';assert any('unsupported acceptance' in x for x in audit(data)[0])
def test_duplicate():
    data=load();data['entries'].append(copy.deepcopy(data['entries'][0]));assert audit(data)[0]

def test_location_quality_gate():
    data=load();row=next(r for r in data['entries'] if r['id']=='aqueduct');row['status']='accepted';row['evidence_level']='natural';row['acceptance_evidence']='test';assert any('quality acceptance incomplete' in x for x in audit(data)[0])
    data=load();row=next(r for r in data['entries'] if r['id']=='aqueduct');del row['quality_gate']['visual_presentation'];assert any('missing location quality criteria' in x for x in audit(data)[0])
