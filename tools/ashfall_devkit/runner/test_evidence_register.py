import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidence_register as er  # noqa: E402


def write(p, d):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d)); return p


def test_index_links_labels_and_keeps_failures():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        tracker = write(t / 'tracker.json', {'entries': [{'id': 'alderwatch'}, {'id': 'vale'}]})
        sc = write(t / 'sc.json', {'name': 'x', 'assignments': ['vale', 'nowhere']})
        write(t / 'runs/a/report.json', {'scenario': 'x', 'scenario_file': str(sc), 'status': 'passed', 'ok': True,
                                          'start': {'mode': 'natural'}, 'evidence': {'start': 'natural new game'}})
        write(t / 'runs/b/report.json', {'scenario': 'alderwatch-rest', 'status': 'passed', 'ok': True,
                                          'start': {'mode': 'diagnostic'}, 'evidence': {'start': 'DIAGNOSTIC patched save'}})
        write(t / 'runs/c/report.json', {'scenario': 'alderwatch-shop', 'status': 'failed', 'error': 'walk_to', 'start': {'mode': 'natural'}})
        write(t / 'runs/d/report.json', {'scenario': 'x', 'scenario_file': str(sc), 'status': 'passed', 'ok': True,
                                          'replay': {'route_sha256': 'r'}, 'start': {'mode': 'natural'}, 'evidence': {'start': 'natural'}})
        write(t / 'runs/ch/chain-report.json', {'name': 'storm', 'status': 'passed', 'segments': [{'scenario': 's0', 'status': 'passed', 'checkpoint': 'lib/000'}]})
        write(t / 'runs/ch/000/report.json', {'scenario': 's0', 'status': 'passed'})
        index, md = er.build(t / 'runs', tracker)
        recs = {r['report']: r for r in index['records']}
        assert 'ch/000/report.json' not in recs                       # held by its chain record
        assert recs['a/report.json']['assignments'] == ['vale'] and recs['a/report.json']['natural_evidence']
        assert recs['b/report.json']['assignments'] == ['alderwatch'] and not recs['b/report.json']['natural_evidence']
        assert recs['c/report.json']['status'] == 'failed' and recs['c/report.json']['error'] == 'walk_to'
        assert recs['d/report.json']['inputs'] == 'replayed route'
        assert recs['ch/chain-report.json']['segments'][0]['checkpoint'] == 'lib/000'
        assert 'no assignment is closed' in index['note'] and '(unlinked)' in index['by_assignment']
        assert tracker.read_text() == json.dumps({'entries': [{'id': 'alderwatch'}, {'id': 'vale'}]})   # untouched


def test_link_prefixes_for_unedited_scenarios():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        tracker = write(t / 'tracker.json', {'entries': [{'id': 'vale'}]})
        write(t / 'runs/a/report.json', {'scenario': 'natural-storm-exit', 'status': 'passed', 'start': {'mode': 'natural'}})
        write(t / 'runs/b/chain-report.json', {'name': 'Blank cartridge through Garet recruitment', 'status': 'passed', 'segments': []})
        index, _ = er.build(t / 'runs', tracker, [('natural-storm', 'vale'), ('Blank cartridge', 'vale'), ('x', 'nowhere')])
        assert all(r['assignments'] == ['vale'] for r in index['records'])


def test_save_and_diagnostic_claims_do_not_prove_natural_start(tmp_path):
    for name, mode, extra in [('continue','existing-save',{}),('seed','natural',{'diagnostic_build_stamp':{}}),('label','natural',{'evidence':{'start':'diagnostic fixture'}})]:
        p=write(tmp_path/name/'report.json',dict(status='passed',start={'mode':mode},**extra))
        assert not er.run_record(p,tmp_path)['natural_evidence']


def test_chain_rechecks_segment_hash_and_save_lineage(tmp_path):
    import hashlib
    build=dict(rom_sha256='r',elf_sha256='e')
    segments=[]
    for i,mode in enumerate(('natural','existing-save')):
        prior='save' if i else None
        p=write(tmp_path/str(i)/'report.json',dict(build,status='passed',ok=True,start={'mode':mode},scenario_sha256=str(i),source_save_sha256=prior))
        segments.append(dict(status='passed',report=str(p.relative_to(tmp_path)),report_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),scenario_sha256=str(i),input_save_sha256=prior,output_save_sha256='save' if not i else None))
    path=write(tmp_path/'chain-report.json',dict(build,status='passed',segments=segments))
    assert er.chain_record(path,tmp_path)['natural_evidence']
    (tmp_path/'1/report.json').write_text('{}')
    assert not er.chain_record(path,tmp_path)['natural_evidence']
    path=write(path,dict(build,status='passed',segments=[]))
    assert not er.chain_record(path,tmp_path)['natural_evidence']


def test_legacy_replay_without_step_coverage_not_natural_evidence(tmp_path):
    p=write(tmp_path/'report.json',dict(status='passed',start={'mode':'natural'},replay={'route_sha256':'test'}))
    assert not er.run_record(p,tmp_path)['natural_evidence']
    p=write(p,dict(status='passed',start={'mode':'natural'},replay={'coverage':{'required':1,'verified':1}},steps=[{'index':0}],visual_status='review-required'))
    rec=er.run_record(p,tmp_path)
    assert rec['natural_evidence'] and rec['visual_status']=='review-required'
