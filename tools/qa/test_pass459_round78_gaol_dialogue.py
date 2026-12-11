"""Round 78: exact optional-dialogue ledger and preserved evidence gates."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'tools/dark_story')]
from verify_effective_catalogue import parse_catalogue
from dark_story_rewrite import validate
from check_weyard_layout import audit
BASE = '00cf098d1900266608f8c89c6c7403e86ed32418'
ROUND78 = "b534c358cf88598fef73d2124e0a5dc8bb1832c2"
PO = 'games/tbs/text/en.po'
def previous(path):
    return subprocess.check_output(['git', 'show', BASE+':'+path], cwd=ROOT, text=True)

def test_exact_existing_dialogue_revisions():
    base,_ = parse_catalogue(previous(PO))
    live,_ = parse_catalogue(subprocess.check_output(["git", "show", ROUND78+":"+PO],cwd=ROOT,text=True))
    current,_ = parse_catalogue((ROOT/PO).read_text())
    log = json.loads((ROOT/'docs/ashfall-pass459-round78-dialogue.json').read_text())
    rows = log['revisions']
    assert log['base'] == BASE and log['new_ids'] == log['vanilla_replacements'] == 0
    assert base.keys() == live.keys()
    assert {i for i in base if base[i] != live[i]} == {int(r['id']) for r in rows}
    for r in rows:
        i = int(r['id']); assert base[i] == (r['context'],r['original'])
        assert live[i] == current[i] == (r['context'],r['revised'])
        validate(r['id'],r['original'],r['revised'])
    assert not audit((ROOT/PO).read_text())[3]

def test_physical_clues_and_anonymous_report_preserved():
    live,_ = parse_catalogue((ROOT/PO).read_text())
    assert 'locker number' in live[12174][1]
    assert 'locker code' in live[12175][1]
    assert 'southeast of Blackmere' in live[12244][1]
    assert 'clerk' in live[12590][1] and 'names' in live[12590][1]
    assert 'decide whether' in live[12591][1]
    for path in ('games/tbs/src/scene/gaol.c','games/tbs/src/scene/lalivero.c','games/tbs/src/scene/gaol_strips.inc'):
        assert subprocess.check_output(["git","show",ROUND78+":"+path],cwd=ROOT,text=True) == previous(path)
        if path.endswith("/gaol_strips.inc"): assert (ROOT/path).read_text() == previous(path).replace('{90, 34, 6, 10, 25}','{90, 34, 6, 10, 26}')
