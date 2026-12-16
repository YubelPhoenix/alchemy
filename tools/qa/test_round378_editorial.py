"""Exact R378 catalogue delta and no unrecorded game changes."""
import json,re,sys,subprocess
from round_source_scope import ROOT,at
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import validate,decode_msgstr
PO='games/tbs/text/en.po'
BASE='954129b602'
def test_exact_receipt_and_scope():
    p=(ROOT/PO).read_text();old=at(BASE,PO);van=at('09c1b067e4',PO)
    rows=json.loads((ROOT/'docs/round378-evidence/dialogue-diff.json').read_text())
    assert len(rows)==len({r['id'] for r in rows})==23
    assert sum(r['kind']=='vanilla restoration' for r in rows)==16
    for r in rows:
        assert p.count(r['after_block'])==1 and old.count(r['before_block'])==1
        p=p.replace(r['after_block'],r['before_block'],1)
        validate(f'{r["id"]:05d}',r['before'],r['after'])
        if r['kind']=='vanilla restoration':
            b=next(b for b in re.split(r'\n\s*\n',van) if f'msgid "{r["id"]:05d}"' in b)
            assert decode_msgstr(b)==r['after']
        else:
            for page in re.sub(r'\{end_(?:now|wait)\}','',r['after']).split('{page_break}'):
                lines=page.split(r'\n');assert len(lines)<=3 and max(map(len,lines))<=27,(r['id'],lines)
    assert p==old
    assert subprocess.check_output(['git','diff','--name-only',BASE,'--','games'],cwd=ROOT,text=True).splitlines()==[PO]
