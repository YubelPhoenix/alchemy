"""Nothing the tools find is let stand without a reason, and all of it can be read (the author, 24 December 2026: 169 cut pictures were once filed away)."""
import json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; W = R/'tools/ashfall_devkit/watch'; sys.path.insert(0, str(W)); import waived

def test_no_list_was_changed_by_hand(): assert waived.check() == []

def test_a_new_problem_needs_a_reason(tmp_path, monkeypatch):
    k = tmp_path/'walktest_known.json'; k.write_text('{"Here": ["gap 1,1"]}')
    monkeypatch.setattr(waived, 'LOG', tmp_path/'log.json'); monkeypatch.setattr(waived, 'page', lambda: None); monkeypatch.setattr(waived, 'WHY', None)
    waived.save(k, {'Here': []})                                      # putting one right needs none
    try: waived.save(k, {'Here': ['gap 2,2']}); assert 0, 'let stand without a reason'
    except SystemExit: pass
    assert json.loads(k.read_text()) == {'Here': []}
    monkeypatch.setattr(waived, 'WHY', 'a tree trunk, which should stop you'); waived.save(k, {'Here': ['gap 2,2']})
    assert json.loads((tmp_path/'log.json').read_text())['walktest_known.json']['accepted'][0]['items'] == ['Here: gap 2,2']

def test_every_tool_goes_through_it():
    for p in W.glob('*.py'):
        s = p.read_text()
        if p.name != 'waived.py' and '_known.json' in s: assert 'waived.save(' in s and 'KNOWN.write_text' not in s, p.name
