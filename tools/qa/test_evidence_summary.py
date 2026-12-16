"""A run that collected evidence but whose gameplay failed must summarize as FAIL."""
import json, subprocess, sys
from pathlib import Path

TOOL = Path(__file__).resolve().parent / 'evidence_summary.py'


def run(root):
    r = subprocess.run([sys.executable, str(TOOL), str(root)], capture_output=True, text=True)
    return r.returncode, json.loads((root / 'results.json').read_text())


def field(root, case, passed, after=None, checks=None, error=None):
    d = root / f'field-{case}'; d.mkdir(parents=True)
    (d / 'report.json').write_text(json.dumps(dict(case=case, passed=passed, error=error, after=after or {},
                                                   checks=checks or {}, expect=dict(entrance=99, flags={}))))


def test_failed_case_fails_the_summary(tmp_path):
    field(tmp_path, 'a', True, checks=dict(entrance=True))
    field(tmp_path, 'b', False, after=dict(entrance=96, sequence_result=2), checks=dict(entrance=False))
    code, res = run(tmp_path)
    assert code == 1 and res['verdict'] == 'FAIL' and res['passed'] == 1
    assert 'entrance 96 (expected 99)' in next(r['why'] for r in res['results'] if r['name'] == 'b')


def test_capture_exit_and_verdict(tmp_path):
    (tmp_path / 'summary.txt').write_text('heart-reference capture exit 0\naja capture exit 1\nverdict exit 1\n')
    (tmp_path / 'verdict.md').write_text('**FAIL**: 3 of 4 checks\n| Attack: grounded | FAIL | lift 9 px |\n')
    code, res = run(tmp_path)
    assert code == 1 and res['total'] == 3 and res['passed'] == 1


def test_all_passing(tmp_path):
    field(tmp_path, 'a', True, checks=dict(entrance=True))
    assert run(tmp_path)[0] == 0


def test_nothing_found_is_a_failure(tmp_path):
    assert run(tmp_path)[0] == 1
