"""Exact R372 editorial exception, not permission to rewrite historical dialogue."""
import json,re,subprocess
from round_source_scope import ROOT,at,before_round372,before_round373
BASE='94823c967f3ce35584035173206adb3cb858af2b'
PO='games/tbs/text/en.po'
def test_exact_receipt_and_layout():
    old=at(BASE,PO);new=before_round373(at("de3536b330",PO))
    rows=json.loads((ROOT/'docs/round372-evidence/dialogue-diff.json').read_text())
    assert {r['id'] for r in rows}=={11594,13221,13222,13223,13224,11600,11613,12183}
    assert len(rows)==8 and before_round372(at("de3536b330",PO))==old
    for row in rows:
        prefix=f'msgctxt "{row["context"]}"\nmsgid "{row["id"]}"\nmsgstr "'
        assert old.count(prefix+row['before']+'"')==1
        assert new.count(prefix+row['after']+'"')==1
        assert re.findall(r'\{[^}]+\}',row['before'])==re.findall(r'\{[^}]+\}',row['after'])
        for page in row['after'].split('{page_break}'):
            lines=re.sub(r'\{[^}]+\}','',page).split(r'\n')
            assert len(lines)<=3 and max(map(len,lines))<=27

def test_runtime_scope():
    assert subprocess.check_output(['git','diff','--name-only',BASE,'19ad6005c12f8707a057326e55b44fc6722fdfa0','--','games'],cwd=ROOT,text=True).splitlines()==[PO]
