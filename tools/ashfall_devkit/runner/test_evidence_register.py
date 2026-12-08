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
