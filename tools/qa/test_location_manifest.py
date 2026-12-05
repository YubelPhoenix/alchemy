"""Location manifests: open items block acceptance, never development."""
import copy, json
import location_manifest as lm

DATA = json.loads(lm.TRACKER.read_text())


def row(ident):
    return copy.deepcopy(next(r for r in DATA['entries'] if r['id'] == ident))


def manifest(ident):
    return json.loads((lm.DIR / f'{ident}.json').read_text())


def complete(ident):
    m = manifest(ident)
    for f in lm.FIELDS:
        m[f] = 'answered'
    m['native_tests'] = [dict(test='natural run', kind='natural', status='passed', evidence='evidence/run')]
    m['visual_findings'] = [dict(finding='x', status='resolved', evidence='y')]
    return m


def test_every_location_has_a_valid_manifest():
    errors, open_items = lm.audit(DATA)
    assert not errors and open_items


def test_open_items_do_not_fail_development():
    assert lm.check_one(manifest('aqueduct'), row('aqueduct'))[0] == []


def test_acceptance_with_open_items_is_an_error():
    r = row('aqueduct'); r['status'] = 'accepted'
    assert any('accepted with' in e for e in lm.check_one(manifest('aqueduct'), r)[0])
    r = row('aqueduct'); r['quality_gate']['visual_presentation']['status'] = 'accepted'
    assert any('visual_presentation accepted' in e for e in lm.check_one(manifest('aqueduct'), r)[0])


def test_complete_manifest_allows_acceptance():
    r = row('parish'); r['status'] = 'accepted'
    errors, open_items, _ = lm.check_one(complete('parish'), r)
    assert not errors and not open_items


def test_passed_test_needs_evidence_and_natural_run_needed():
    m = complete('parish'); m['native_tests'] = [dict(test='t', kind='diagnostic', status='passed', evidence='')]
    errors, open_items, _ = lm.check_one(m, row('parish'))
    assert any('no evidence' in e for e in errors)
    assert any('no natural playthrough' in o for o in open_items)


def test_missing_manifest_is_an_error(tmp_path, monkeypatch):
    monkeypatch.setattr(lm, 'DIR', tmp_path)
    assert any('no location manifest' in e for e in lm.audit(DATA)[0])
