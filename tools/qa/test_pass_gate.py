"""Regression tests built from the defects the Pass 456 tracker audit found."""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import master_tracker as mt  # noqa: E402
import native_results  # noqa: E402
import pass_gate as pg  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / 'docs/ashfall-master-tracker.json').read_text())
# Historical regression inputs, pinned to Claude's 17bbbd0bb7 tracker.
# The live tracker changes as assignments progress; do not make those changes
# invalidate the deliberately historical failure/recovery cases.
PASS456 = json.loads((Path(__file__).parent / 'fixtures/pass456-tracker.json').read_text())


def write_run(d, name, ok, exit_code, error=None, mode='diagnostic'):
    (d / name).mkdir(parents=True)
    rep = dict(scenario=name, ok=ok, status='passed' if ok else 'failed', start=dict(mode=mode))
    if error:
        rep['error'] = error
    (d / name / 'report.json').write_text(json.dumps(rep))
    if exit_code is not None:
        (d / f'{name}.exit').write_text(f'{exit_code}\n')


# Defect 1: the Pass 456 checkpoint read only summary.txt/verdict.md and printed "none given or none failed"
# while 7 of 19 native runs had failed (report.json ok false, exit 1).
def test_checkpoint_lists_native_failures_without_summary_files(tmp_path):
    write_run(tmp_path, 'gaol-report-decline-explicit', False, 1, 'expect: leader facing 53248 != 49152')
    write_run(tmp_path, 'aqueduct-continuous-party', True, 0)
    mt.checkpoint(DATA, None, [str(tmp_path)], tmp_path / 'cp')
    md = (tmp_path / 'cp' / 'CHECKPOINT.md').read_text()
    assert 'none given or none failed' not in md
    assert 'FAILED gaol-report-decline-explicit (gaol)' in md
    rec = json.loads((tmp_path / 'cp' / 'checkpoint.json').read_text())
    assert [f['run'] for f in rec['native']['failed']] == ['gaol-report-decline-explicit']


def test_checkpoint_without_evidence_says_unknown(tmp_path):
    mt.checkpoint(DATA, None, [], tmp_path / 'cp')
    assert 'failures are UNKNOWN, not absent' in (tmp_path / 'cp' / 'CHECKPOINT.md').read_text()


# Defect 2: the archived Pass 455 checkpoint named the Pass 454 commit (generated before committing).
def test_checkpoint_records_uncommitted_state(tmp_path):
    mt.checkpoint(DATA, None, [], tmp_path / 'cp')
    rec = json.loads((tmp_path / 'cp' / 'checkpoint.json').read_text())
    assert set(rec['worktree']) >= {'clean', 'tracker_committed', 'uncommitted'}
    if not rec['worktree']['clean']:
        assert 'UNCOMMITTED' in (tmp_path / 'cp' / 'CHECKPOINT.md').read_text()


# Pass 455: tolbi-docks-seasick-retry had a passing report and no exit code; it is not a confirmed pass.
def test_report_without_exit_code_is_incomplete(tmp_path):
    write_run(tmp_path, 'tolbi-docks-seasick-retry', True, None)
    runs, _ = native_results.collect([str(tmp_path)])
    assert runs['tolbi-docks-seasick-retry']['outcome'] == 'incomplete'


def test_exit_code_overrides_passing_report(tmp_path):
    write_run(tmp_path, 'x', True, 1)
    assert native_results.collect([str(tmp_path)])[0]['x']['outcome'] == 'failed'


def test_run_names_reach_their_rows():
    ids = {r['id'] for r in DATA['entries']}
    assert mt.run_owner('nyunpa-trial-accept', ids) == 'fuchin'
    assert mt.run_owner('revised-gaol-report-decline-explicit', ids) == 'gaol'
    assert mt.run_owner('final-v4/tolbi-docks-seasick', ids) == 'tolbi'


# Defect 3: Pass 456 failures were never written to the rows; a gate must refuse that.
def test_unrecorded_failure_blocks_post_gate(tmp_path):
    write_run(tmp_path, 'babi-first-opening', False, 1, "flag 0x989 != 1")
    data = copy.deepcopy(DATA)
    errors, _, _ = pg.native_check(data, data, [str(tmp_path)])
    assert not any('babi-first-opening' in e for e in errors)  # recorded by the audit
    next(r for r in data['entries'] if r['id'] == 'babi')['audit']['open_native_failures'] = []
    data_known = next(r for r in data['entries'] if r['id'] == 'babi')
    data_known['known'] = data_known['known'].replace('babi-first-opening', '')
    errors, _, _ = pg.native_check(data, DATA, [str(tmp_path)])
    assert any('babi-first-opening' in e and 'not recorded' in e for e in errors)


def test_failure_cleared_only_by_passing_rerun(tmp_path):
    data = copy.deepcopy(PASS456)
    next(r for r in data['entries'] if r['id'] == 'gaol')['audit']['open_native_failures'] = []
    errors, _, _ = pg.native_check(data, PASS456, [str(tmp_path)])
    assert any('gaol' in e and 'cleared without a passing run' in e for e in errors)
    write_run(tmp_path, 'gaol-report-decline-explicit-v3', True, 0)
    write_run(tmp_path, 'revised-gaol-report-decline-explicit-retry', True, 0)
    errors, _, _ = pg.native_check(data, PASS456, [str(tmp_path)])
    assert any('not kept in audit.resolved_native_failures' in e for e in errors)   # history must survive the fix
    g = next(r for r in data['entries'] if r['id'] == 'gaol')
    g['audit']['resolved_native_failures'] = [dict(f, resolved_by='retry', resolved_pass=457) for f in
                                              next(r for r in PASS456['entries'] if r['id'] == 'gaol')['audit']['open_native_failures']]
    errors, _, _ = pg.native_check(data, PASS456, [str(tmp_path)])
    assert not any('gaol' in e and 'cleared' in e for e in errors)


# Defect 4: Sol and Bilibin showed Pass 443 from dialogue-only edits; Lamakan 426 from a rerun;
# legacy-audit 456 from a catalogue registry edit. Such changes may not advance implementation.
def test_dialogue_only_pass_cannot_advance_implementation():
    base = copy.deepcopy(PASS456)
    data = copy.deepcopy(PASS456)
    data['checkpoint'] = 457
    sol = next(r for r in data['entries'] if r['id'] == 'sol')
    sol['audit']['last_implementation_pass'] = 457
    data['passes'].append(dict(pass_=457, entries=['sol'], substantive=True))
    data['passes'][-1]['pass'] = data['passes'][-1].pop('pass_')
    errors, advanced = pg.claims_check(data, base, impl_files=[], natural=set(), n=457)
    assert advanced == ['sol'] and any('only documentation, dialogue' in e for e in errors)
    errors, _ = pg.claims_check(data, base, impl_files=['games/tbs/src/scene/sol_sanctum.c'], natural=set(), n=457)
    assert not errors


def test_last_known_cannot_move_without_implementation():
    base = copy.deepcopy(PASS456)
    data = copy.deepcopy(PASS456)
    next(r for r in data['entries'] if r['id'] == 'lamakan')['last_known_pass'] = 456
    errors, _ = pg.claims_check(data, base, impl_files=['x.c'], natural=set(), n=456)
    assert any('lamakan' in e and 'without an implementation pass' in e for e in errors)


def test_catalogue_and_scenarios_are_not_implementation():
    for f in ['tools/dark_story/effective_catalogue.json', 'games/tbs/text/en.po', 'docs/x.md',
              'tools/ashfall_devkit/runner/scenarios/pass456/babi-witness.json', 'tools/qa/test_x.py']:
        assert any(p.search(f) for p in pg.NON_IMPLEMENTATION), f
    for f in ['games/tbs/src/scene/vale.c', 'tools/qa/master_tracker.py', 'games/tbs/src/map/map_191/map.txt']:
        assert not any(p.search(f) for p in pg.NON_IMPLEMENTATION), f


# Diagnostic evidence is never natural acceptance.
def test_promotion_needs_natural_pass():
    base = copy.deepcopy(DATA)
    data = copy.deepcopy(DATA)
    w = next(r for r in data['entries'] if r['id'] == 'waystation')
    w['evidence_level'] = 'natural'
    errors, _ = pg.claims_check(data, base, impl_files=['x.c'], natural=set(), n=456)
    assert any('waystation' in e and 'natural native pass' in e for e in errors)
    errors, _ = pg.claims_check(data, base, impl_files=['x.c'], natural={'waystation'}, n=456)
    assert not any('waystation' in e for e in errors)


# Defect 5: maritime E1-E7 lived only in handoff prose; passes 406-424 and 428 were missing from the log.
def test_maritime_rows_and_pass_log_complete():
    ids = {r['id'] for r in DATA['entries']}
    assert pg.MARITIME <= ids and mt.REQUIRED <= ids and {"nythera", "imported-enemies"} <= ids
    assert len(ids) >= 64  # append-only tracker: preserve historical 62 plus both new Claude assignments
    e, w = mt.neglect_audit(DATA)
    assert not e and not any('pass log has no record' in x for x in w)
    gapped = copy.deepcopy(DATA)
    gapped['passes'] = [p for p in gapped['passes'] if not 406 <= p['pass'] <= 424]
    _, w = mt.neglect_audit(gapped)
    assert any('406-424' in x for x in w)


def test_unaudited_date_mismatch_warns():
    data = copy.deepcopy(PASS456)
    sol = next(r for r in data['entries'] if r['id'] == 'sol')
    del sol['audit']['date_finding']
    _, w = mt.neglect_audit(data)
    assert any('sol: last_known_pass 443 disagrees' in x for x in w)


# Neglect tiers.
def test_neglect_tiers():
    t = pg.tiers(PASS456)
    # The Aqueduct waited on a design decision (deferred) until the author approved its redesign on 2026-12-06;
    # since then its neglect counts like any other row's.
    assert t['tret'] == 'block' and t['aqueduct'] == 'block'
    assert t['observatory'] == 'review'                              # unknown history
    data = copy.deepcopy(PASS456)
    for age, expect in ((5, None), (6, 'warn'), (10, 'escalate'), (15, 'review'), (20, 'block')):
        r = next(r for r in data['entries'] if r['id'] == 'kalay')
        r['audit']['last_implementation_pass'] = data['checkpoint'] - age
        assert pg.tier(r, data['checkpoint']) == expect


def test_discretionary_expansion_blocked():
    data = copy.deepcopy(PASS456)
    errors = pg.neglect_check(PASS456, data, advanced=['parish'])
    assert errors and 'discretionary work' in errors[0]
    assert not pg.neglect_check(PASS456, data, advanced=['parish', 'tret'])
    assert not pg.neglect_check(PASS456, data, advanced=[])


# Dialogue: genuine vanilla replacements separately from additions.
def test_dialogue_record_must_match(monkeypatch, tmp_path):
    rec = dict(baseline=None, replacements=[dict(id='05332')], additions=[])
    monkeypatch.setattr(pg, 'load', lambda path, rev=None: rec if 'vanilla' in path else None)
    ok = dict(replacements=['05332'], additions=[], removals=[], new={'05332': 'x'})
    assert pg.dialogue_check(457, 'HEAD', ok, {})[0] == []
    bad = dict(replacements=['05332'], additions=['12700'], removals=[], new={'05332': 'x', '12700': 'Tideglass Queen'})
    errors, reviews = pg.dialogue_check(457, 'HEAD', bad, dict(retired_terms=['Tideglass']))
    assert any('additions recorded' in e for e in errors) and any('Tideglass' in r for r in reviews)


def test_po_parser_reads_multiline():
    po = 'msgctxt "A"\nmsgid "00001"\nmsgstr ""\n"line one\\n"\n"line two"\n\nmsgid "00002"\nmsgstr "x"\n'
    assert pg.parse_po(po) == {'00001': 'line one\\nline two', '00002': 'x'}


# Canon: records may not vanish; gaps go to human review.
def test_canon_registry_protects_records():
    reg = json.loads((ROOT / 'docs/ashfall-canon-registry.json').read_text())
    errors, reviews = pg.canon_check(DATA, reg, reg)
    assert not errors
    # A character without an approved canon entry goes to human review (Aja had one until 2026-12-06).
    gap = copy.deepcopy(reg)
    for c in gap['original_characters']:
        if c['id'] == 'aja':
            c['canon_heading'] = None; c['canon_gap'] = 'needs an author-approved entry'
    errors, reviews = pg.canon_check(DATA, gap, gap)
    assert not errors and any('Aja' in r for r in reviews)
    cut = copy.deepcopy(reg)
    cut['geography'] = [g for g in cut['geography'] if g['id'] != 'namaris']
    errors, _ = pg.canon_check(DATA, cut, reg)
    assert any('geography/namaris removed' in e for e in errors)
    moved = copy.deepcopy(reg)
    moved['geography'][0]['sites']['Port Veylan'] = [1, 1]
    assert any('varethia changed' in e for e in pg.canon_check(DATA, moved, reg)[0])
    moved['geography'][0]['approved_change'] = 'author, 2026-12-07'
    assert not any('varethia' in e for e in pg.canon_check(DATA, moved, reg)[0])


def test_periodic_reviews_required():
    data = copy.deepcopy(DATA)
    assert any('balance review' in x for x in pg.periodic_check(data, 460, True))
    assert any('reconciliation' in x for x in pg.periodic_check(data, 460, True))
    data['reviews'] = [dict(kind='balance', notes=''), dict(kind='reconciliation', notes='')]
    for r in data['reviews']:
        r['pass'] = 460
    for r in data['entries']:
        r['audit']['audited_pass'] = 460
    assert pg.periodic_check(data, 460, True) == []


# Refinements (Pass 456 follow-up).
def test_block_allows_dependencies_and_regression_repairs():
    data = copy.deepcopy(PASS456)
    assert not pg.neglect_check(PASS456, data, advanced=['maritime-e1'])   # maritime-e2 waits on e1: dependency work
    assert not pg.neglect_check(PASS456, data, advanced=['tolbi'])         # tolbi has an open native failure: repair
    assert pg.neglect_check(PASS456, data, advanced=['parish'])            # discretionary: blocked


def test_block_not_satisfied_by_unrelated_source():
    errors = pg.neglect_check(PASS456, copy.deepcopy(PASS456), advanced=['tret', 'parish'], impl_files=['games/tbs/src/scene/vale.c'])
    assert any('tret' in e and 'superficial' in e for e in errors) and any('discretionary' in e for e in errors)
    assert not pg.neglect_check(PASS456, copy.deepcopy(PASS456), advanced=['tret', 'parish'],
                                impl_files=['games/tbs/src/scene/kolima.c'])


def test_vanilla_replacements_required_each_development_pass(monkeypatch):
    monkeypatch.setattr(pg, 'load', lambda path, rev=None: None)
    none = dict(replacements=[], additions=[], removals=[], new={})
    assert any('standing requirement' in e for e in pg.dialogue_check(457, 'HEAD', none, {}, substantive=True)[0])
    assert not pg.dialogue_check(457, 'HEAD', none, {}, substantive=False)[0]


def test_tool_findings_must_reach_the_tracker():
    findings = [dict(id='CAMPAIGN-NEVERSET-FLAG_X', row='lamakan', severity='critical', text='x')]
    errors, notes = pg.findings_check(DATA, findings, strict=True)
    assert errors and notes
    data = copy.deepcopy(DATA)
    next(r for r in data['entries'] if r['id'] == 'lamakan')['audit'].setdefault('tool_findings', []).append('CAMPAIGN-NEVERSET-FLAG_X')
    errors, notes = pg.findings_check(data, findings, strict=True)
    assert not errors


def test_current_validator_findings_are_all_tracked():
    errors, notes = pg.findings_check(DATA, pg.validator_findings(), strict=True)
    assert not errors and not [n for n in notes if not n.startswith('tracker references')]


def test_handoff_comes_from_records(capsys):
    assert pg.main(['handoff']) == 0
    out = capsys.readouterr().out
    assert 'generated from repository records' in out and 'gaol-report-decline-explicit' in out


def test_live_tracker_open_pass_not_a_completed_log_gap():
    errors, warnings = mt.neglect_audit(DATA)
    assert not errors
    assert not any('pass log has no record' in w for w in warnings)
    if DATA.get('open_pass'):
        assert DATA['open_pass'] == DATA['checkpoint'] + 1
        broken = copy.deepcopy(DATA)
        missing = broken['checkpoint']
        broken['passes'] = [p for p in broken['passes'] if p['pass'] != missing]
        assert any('pass log has no record' in w and str(missing) in w
                   for w in mt.neglect_audit(broken)[1])

def test_live_concealed_character_names():
    reg = json.loads((ROOT / 'docs/ashfall-canon-registry.json').read_text())
    mystery = next(c for c in reg['original_characters'] if c['id'] == 'mystery')
    assert mystery['name'] == '???'
    assert next(r for r in DATA['entries'] if r['id'] == 'mystery')['name'] == '???'
    assert next(r for r in DATA['entries'] if r['id'] == 'heart')['name'] == '??? Heart'
