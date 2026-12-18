"""Round 380 exact-source receipt; never silently alter controls or protected text."""
import json,sys,subprocess,re
from round_source_scope import ROOT,at
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import validate,CONTROL_RE
PO='games/tbs/text/en.po'
BASE='3faee59056'
def test_round380_exact_scope_and_preservation():
    p=(ROOT/PO).read_text(); old=at(BASE,PO)
    rows=json.loads((ROOT/'docs/round380-evidence/dialogue-diff.json').read_text())
    protected={int(x['id']) for x in json.loads((ROOT/'tools/dark_story/heart_canon_pass14.json').read_text())['messages'].values()}
    assert len(rows)==len({r['id'] for r in rows})==94
    for r in rows:
        assert r['id'] not in protected
        assert p.count(r['after_block'])==1 and old.count(r['before_block'])==1
        p=p.replace(r['after_block'],r['before_block'],1)
        validate(f'{r["id"]:05d}',r['before'],r['after'])
        assert CONTROL_RE.findall(r['before'])==CONTROL_RE.findall(r['after'])
    assert p==old
    assert subprocess.check_output(['git','diff','--name-only',BASE,'--','games'],cwd=ROOT,text=True).splitlines()==[PO]
