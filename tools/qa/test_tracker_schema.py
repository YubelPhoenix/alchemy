"""Tests for schema 2 of the master tracker, STATUS.md generation and the beat ledger validator."""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat_validator as bv  # noqa: E402
import tracker_report as tr  # noqa: E402
import tracker_schema as ts  # noqa: E402


def entry(**over):
    e = {'id': 'waystation', 'owner': 'Claude', 'contributors': ['GPT'],
         'development': {'state': 'active', 'since': '2026-12-10', 'round': 125, 'commit': 'abc'},
         'release': {'state': 'pending', 'since': '2026-12-10', 'evidence': [], 'signoff': None},
         'requirements': [{'id': 'waystation-02', 'text': 'collision sweep', 'kind': 'D', 'status': 'open',
                           'checklist': 'waystation-02', 'evidence': []},
                          {'id': 'waystation-native', 'text': 'native run', 'kind': 'N', 'status': 'open',
                           'evidence': []}],
         'history': [{'date': '2026-12-10', 'round': 125, 'who': 'GPT', 'commit': 'abc', 'change': 'converted'}],
         'regressions': []}
    e.update(over)
    return e


def errs(e):
    return ts.entry_errors(e)


def test_valid_entry():
    assert errs(entry()) == []


def test_owner_and_contributors():
    assert errs(entry(owner='Ayre'))
    assert errs(entry(contributors=['Claude']))


def test_complete_with_open_development_requirement():
    e = entry()
    e['development']['state'] = 'complete'
    assert any('development (D) requirements' in x for x in errs(e))
    e['requirements'][0].update(status='met', evidence=['round 125 sweep'])
    assert errs(e) == []


def test_deferred_keeps_requirements_deferred():
    e = entry()
    e['development']['state'] = 'deferred'
    assert errs(e)
    for r in e['requirements']:
        r['status'] = 'deferred'
    assert errs(e) == []


def test_accepted_needs_author_signoff_and_evidence():
    e = entry()
    e['development']['state'] = 'complete'
    for r in e['requirements']:
        r.update(status='met', evidence=['x'])
    e['release'].update(state='accepted', evidence=['native run'], signoff=None)
    assert errs(e)
    e['release']['signoff'] = 'Author'
    assert errs(e) == []


def test_met_needs_evidence():
    e = entry()
    e['requirements'][0]['status'] = 'met'
    assert errs(e)


def closed():
    e = entry()
    e['development']['state'] = 'complete'
    e['requirements'][0].update(status='met', evidence=['sweep'])
    return e


def test_reopen_needs_regression_naming_ids():
    old = closed()
    new = copy.deepcopy(old)
    new['development']['state'] = 'active'
    new['requirements'][0]['status'] = 'open'
    out = ts.change_errors(old, new)
    assert any('complete to active' in x for x in out) and any('waystation-02' in x for x in out)
    new['regressions'].append({'date': '2026-12-11', 'commit': 'def', 'symptom': 'player clips the wall',
                               'evidence': ['native run 12'], 'reopens': ['development', 'waystation-02']})
    assert ts.change_errors(old, new) == []


def test_history_and_evidence_append_only():
    old = closed()
    new = copy.deepcopy(old)
    new['history'] = []
    new['requirements'][0]['evidence'] = []
    out = ts.change_errors(old, new)
    assert any('history is append-only' in x for x in out) and any('evidence is append-only' in x for x in out)


def test_requirement_removal_refused():
    old = entry()
    new = copy.deepcopy(old)
    new['requirements'].pop()
    assert any('requirement removed' in x for x in ts.change_errors(old, new))


def test_owner_change_needs_history():
    old = entry()
    new = copy.deepcopy(old)
    new['owner'] = 'GPT'
    new['contributors'] = []
    assert ts.change_errors(old, new)
    new['history'].append({'date': '2026-12-11', 'round': 126, 'who': 'Author', 'commit': 'x',
                           'change': 'owner moved to GPT'})
    assert ts.change_errors(old, new) == []


def test_permissive_and_strict():
    data = {'entries': [entry(), {'id': 'legacy', 'status': 'open'}]}
    e, w = ts.audit(data)
    assert e == [] and w
    e, w = ts.audit(data, strict=True)
    assert e


def test_converted_cannot_go_back_to_legacy():
    old = {'entries': [entry()]}
    new = {'entries': [{'id': 'waystation', 'status': 'open'}]}
    assert any('legacy' in x for x in ts.audit(new, old)[0])


def test_pr_body():
    files = ['games/tbs/src/scene/x.c']
    assert ts.pr_body_errors('', files)
    assert ts.pr_body_errors('tracker: no change', files)
    assert ts.pr_body_errors('tracker: no change: comment-only fix, no behaviour change', files) == []
    assert ts.pr_body_errors('', files + ['docs/ashfall-master-tracker.json']) == []
    assert ts.pr_body_errors('', ['tools/qa/x.py']) == []


def forge_fixture():
    row = {'id': 'clock-coverage', 'tracker_id': 'clock', 'state': 'accepted_scoped',
           'accepted_contract': {'scope': 'Registered scenes', 'evidence': ['native report']},
           'delivery': {'queue': 'scoped_followup', 'status': 'open', 'target': 'One new scene'}}
    blocker = {'id': 'battle-rendering', 'tracker_id': 'battle', 'state': 'open',
               'delivery': {'queue': 'blocker', 'status': 'open', 'target': '600 frames'}}
    data = {'working_pass': 512, 'entries': [entry(requirements=[
        {'id': 'clock', 'status': 'open'}, {'id': 'clock-proven', 'status': 'met', 'evidence': ['native']},
        {'id': 'battle', 'status': 'open'}])]}
    register = {'as_of_round': 511, 'forges': {'Lightingforge': [row, blocker]}}
    return data, register


def test_forge_status_distinguishes_contracts_and_delivery():
    data, register = forge_fixture()
    assert tr.forge_errors(data, register) == []
    text = '\n'.join(tr.forge_status_md(register))
    assert '| Lightingforge | 1 | 0 | 1 |' in text
    assert 'blocker 1' in text and 'scoped followup 1' in text
    assert '600 frames' in text and 'Last contract review: R511' in text


def test_forge_status_rejects_drift_and_missing_evidence():
    data, register = forge_fixture()
    data['entries'][0]['requirements'][1]['evidence'] = []
    register['forges']['Lightingforge'][1]['delivery']['status'] = 'met'
    errors = tr.forge_errors(data, register)
    assert any('lacks met tracker contract' in error for error in errors)
    assert any('delivery and tracker status disagree' in error for error in errors)


def test_forge_status_rejects_duplicate_and_unbounded_work():
    data, register = forge_fixture()
    rows = register['forges']['Lightingforge']
    rows.append(copy.deepcopy(rows[1]))
    rows[1]['delivery']['target'] = ''
    errors = tr.forge_errors(data, register)
    assert any('duplicate tracker ID' in error for error in errors)
    assert any('finite delivery target' in error for error in errors)


def test_status_md_groups():
    deferred = entry(id='old')
    deferred['development']['state'] = 'deferred'
    for r in deferred['requirements']:
        r['status'] = 'deferred'
    text = tr.status_md({'checkpoint': 1, 'entries': [entry(), deferred, {'id': 'legacy', 'status': 'open'}]})
    active, rest = text.split('## Development complete', 1)
    assert '`waystation`' in active and 'waystation-02' in active and '`old`' not in active
    assert '`old`' in rest.split('## Deferred', 1)[1] and '`legacy`' in rest


def ledger(**over):
    led = {'protected': [], 'invariants': [{'id': 'isaac-pursuit-gap', 'text': 't'}],
           'concealed': [{'subject': 'masanari', 'terms': ['Masanari'], 'reveal_beat': None, 'approved_by': None}],
           'threads': [{'id': 't', 'name': 'T', 'beats': [
               {'id': 'a', 'status': 'approved', 'route': 'mandatory', 'summary': 's'},
               {'id': 'b', 'status': 'proposed', 'route': 'optional', 'summary': 's'}]}]}
    led.update(over)
    return led


def test_ledger_valid():
    assert bv.audit(ledger(), {}) == []


def test_mandatory_cannot_require_optional():
    led = ledger()
    led['threads'][0]['beats'][0]['requires'] = ['b']
    assert any('optional discoveries' in x for x in bv.audit(led, {}))


def test_conditional_needs_condition_and_cycles():
    led = ledger()
    led['threads'][0]['beats'][1].update(route='conditional', requires=['a'], must_precede=['a'])
    out = bv.audit(led, {})
    assert any('condition' in x for x in out) and any('cycle' in x for x in out)


def test_reveal_needs_author():
    led = ledger()
    led['threads'][0]['beats'][0]['reveals'] = ['masanari']
    assert bv.audit(led, {})
    led['concealed'][0].update(reveal_beat='a', approved_by='Author')
    assert bv.audit(led, {}) == []


def test_implemented_messages_and_concealed_terms():
    led = ledger()
    led['threads'][0]['beats'][0].update(status='implemented', messages=[5])
    assert any('not in' in x for x in bv.audit(led, {}))
    assert any('concealed term' in x for x in bv.audit(led, {5: 'I am Masanari.'}))
    assert bv.audit(led, {5: 'Hello.'}) == []
    led['threads'][0]['beats'][0]['status'] = 'verified'
    assert any('native evidence' in x for x in bv.audit(led, {5: 'Hello.'}))


def test_protected_hash(tmp_path):
    (tmp_path / 'f.txt').write_text('approved')
    led = ledger(protected=[{'path': 'f.txt', 'sha256': '0' * 64}])
    assert any('changed' in x for x in bv.audit(led, {}, tmp_path))


def test_ledger_history():
    old = ledger()
    old['threads'][0]['beats'][0]['status'] = 'verified'
    new = copy.deepcopy(old)
    new['threads'][0]['beats'][0]['status'] = 'approved'
    new['threads'][0]['beats'].pop()
    new['invariants'] = []
    out = bv.change_errors(old, new)
    assert any('without a new regression' in x for x in out)
    assert any('beat removed' in x for x in out) and any('invariants removed' in x for x in out)


def test_repository_ledger_and_status_are_current():
    assert bv.main([]) == 0
    assert tr.main(['--check']) == 0


def test_retired_beat_kept_with_decision(tmp_path):
    old = ledger()
    new = copy.deepcopy(old)
    beat = new['threads'][0]['beats'][1]
    beat.update(status='retired', retirement={'reason': 'Approved cut', 'decision': 'cut.md'})
    assert any('decision does not exist' in x for x in bv.audit(new, {}, tmp_path))
    (tmp_path / 'cut.md').write_text('Approved cut')
    assert bv.audit(new, {}, tmp_path) == []
    assert bv.change_errors(old, new) == []
    assert any('cannot silently return' in x for x in bv.change_errors(new, old))
    revived = copy.deepcopy(new)
    revived['threads'][0]['beats'][0]['requires'] = ['b']
    assert any('references retired beat' in x for x in bv.audit(revived, {}, tmp_path))
    revised = copy.deepcopy(new)
    revised['threads'][0]['beats'][1]['retirement']['reason'] = 'Different cut'
    assert any('decision changed' in x for x in bv.change_errors(new, revised))
