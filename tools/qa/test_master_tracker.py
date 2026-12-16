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


# History, rotation and evidence checks (the tracker's memory across checkpoints)
import master_tracker as mt


def with_history(monkeypatch, old, changed=('games/tbs/src/x.c',)):
    files = {'docs/ashfall-master-tracker.json': json.dumps(old), mt.WORKLIST: ''}
    monkeypatch.setattr(mt, 'at', lambda rev, path: files.get(path))
    monkeypatch.setattr(mt, 'git', lambda *a: '\n'.join(changed) if a[0] == 'diff' else '')


def test_assignment_disappearing(monkeypatch):
    old = load(); new = load(); new['entries'] = [r for r in new['entries'] if r['id'] != 'tret']
    with_history(monkeypatch, old)
    assert any('tret: assignment disappeared' in e for e in mt.history_audit(new, 'prev')[0])


def test_accepted_regression(monkeypatch):
    old = load(); row = old['entries'][0]; row['status'] = 'accepted'
    with_history(monkeypatch, old)
    assert any('regressed' in e for e in mt.history_audit(load(), 'prev')[0])
    new = load(); new['entries'][0]['reopened'] = 'user rejected the layout'
    assert not any('regressed' in e for e in mt.history_audit(new, 'prev')[0])


def test_documentation_only_progress(monkeypatch):
    old = load(); new = load(); new['entries'][0]['last_known_pass'] = new['checkpoint']
    old['entries'][0]['last_known_pass'] = new['checkpoint'] - 3
    with_history(monkeypatch, old, changed=('docs/ashfall-master-tracker.json', 'docs/notes.md'))
    assert any('only documentation changed' in w for w in mt.history_audit(new, 'prev')[1])
    with_history(monkeypatch, old, changed=('docs/notes.md', 'games/tbs/src/scene/alderwatch.c'))
    assert not any('only documentation' in w for w in mt.history_audit(new, 'prev')[1])


def test_pass_going_backwards(monkeypatch):
    old = load(); new = load(); old['entries'][0]['last_known_pass'] = 370; new['entries'][0]['last_known_pass'] = 360
    with_history(monkeypatch, old)
    assert any('went back' in e for e in mt.history_audit(new, 'prev')[0])


def test_historical_requirement_removed(monkeypatch):
    old_list = '1. Flag registry.\n2. Tracked .pyc.\n'
    files = {'docs/ashfall-master-tracker.json': json.dumps(load()), mt.WORKLIST: old_list}
    monkeypatch.setattr(mt, 'at', lambda rev, path: files.get(path))
    monkeypatch.setattr(mt, 'git', lambda *a: 'games/x.c')
    current = (mt.ROOT / mt.WORKLIST).read_text()
    lost = [i for i in mt.worklist_items(old_list) if i not in mt.worklist_items(current)]
    errors = mt.history_audit(load(), 'prev')[0]
    assert all(any(i[:40] in e for e in errors) for i in lost)


def test_native_gate_needs_natural_evidence():
    data = load(); row = next(r for r in data['entries'] if r['id'] == 'aqueduct')
    row['quality_gate']['native_verification']['status'] = 'accepted'
    assert any('without natural evidence' in e for e in mt.evidence_audit(data, False)[0])


def test_consecutive_passes_and_allocation():
    data = load(); data['policy']['max_consecutive_passes'] = 3
    data['passes'] = [{'pass': 360 + i, 'entries': ['aqueduct']} for i in range(6)]
    warnings = mt.rotation_audit(data)[1]
    assert any('6 consecutive passes on original_world_expansion' in w for w in warnings)
    assert any('allocation: original_world_expansion 100%' in w for w in warnings)


def test_release_mode_blocks_open_work():
    assert any('open at release' in e for e in mt.evidence_audit(load(), True)[0])
    assert not any('open at release' in e for e in mt.evidence_audit(load(), False)[0])


def test_every_group_has_a_workstream():
    data = load()
    assert not mt.rotation_audit(data)[0]
    assert {mt.workstream(r) for r in data['entries']} <= set(data['policy']['allocation'])


def test_checkpoint_generator(tmp_path):
    errors = mt.checkpoint(load(), None, [], tmp_path)
    record = json.loads((tmp_path / 'checkpoint.json').read_text())
    assert record['tree']
    assert {r['id'] for r in record['outstanding']} == {r['id'] for r in load()['entries'] if r['status'] != 'accepted'}
    assert set(record['allocation']['target']) == set(load()['policy']['allocation'])
    assert (tmp_path / 'CHECKPOINT.md').read_text().startswith('# Ashfall checkpoint')
    assert not errors


def test_open_pass_preserves_official_checkpoint():
    data = load()
    current = data['checkpoint']
    data.pop('working_pass', None)
    for r in data['entries']:
        if r['last_known_pass'] is not None and r['last_known_pass'] > current + 1:
            r['last_known_pass'] = current + 1
        for k in ('last_implementation_pass', 'last_evidence_pass', 'last_text_pass'):
            if r.get('audit', {}).get(k) is not None and r['audit'][k] > current + 1:
                r['audit'][k] = current + 1
    data['open_pass'] = current + 1
    row = data['entries'][0]
    row['last_known_pass'] = current + 1
    row['audit']['last_implementation_pass'] = current + 1
    assert not mt.audit(data)[0]
    assert not mt.neglect_audit(data)[0]
    assert data['checkpoint'] == current
    assert any('remains open' in w for w in mt.audit(data)[1])
    assert any('open development pass' in e for e in mt.evidence_audit(data, True)[0])


def test_open_pass_rejects_future_dates_and_skipped_pass():
    data = load()
    current = data['checkpoint']
    data.pop('working_pass', None)
    for r in data['entries']:
        if r['last_known_pass'] is not None and r['last_known_pass'] > current + 1:
            r['last_known_pass'] = current + 1
        for k in ('last_implementation_pass', 'last_evidence_pass', 'last_text_pass'):
            if r.get('audit', {}).get(k) is not None and r['audit'][k] > current + 1:
                r['audit'][k] = current + 1
    data['open_pass'] = current + 2
    assert any('open_pass must' in e for e in mt.audit(data)[0])
    data['open_pass'] = current + 1
    row = data['entries'][0]
    row['last_known_pass'] = current + 2
    row['audit']['last_evidence_pass'] = current + 2
    assert any('invalid pass' in e for e in mt.audit(data)[0])
    assert any('last_evidence_pass invalid' in e for e in mt.neglect_audit(data)[0])


def test_working_pass_does_not_close_official_pass():
    data = load()
    current = data['checkpoint']
    data['open_pass'] = current + 1
    # Keep real historical evidence valid even when the working round is far ahead.
    working = max(current + 3, mt.active_pass(data))
    data['working_pass'] = working
    assert mt.active_pass(data) == working
    assert not mt.audit(data)[0]
    assert any('open development pass' in e for e in mt.evidence_audit(data, True)[0])
    data['working_pass'] = current
    assert any('working_pass' in e for e in mt.audit(data)[0])


def test_finite_acceptance_guard():
    data = load()
    row = next(r for r in data['entries'] if r['id'] == 'vale')
    assert not mt.finite_acceptance_audit(data)
    row['status'] = 'accepted'
    assert any('accepted before' in e for e in mt.finite_acceptance_audit(data))
    row['status'] = 'open'
    row['acceptance_progress']['passed'] += 1
    assert any('differs' in e for e in mt.finite_acceptance_audit(data))
