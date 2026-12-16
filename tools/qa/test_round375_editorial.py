"""Exact recovered editorial receipt, no unrecorded catalogue edits."""
import json, re, sys
from round_source_scope import ROOT, at
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import validate,decode_msgstr
PO='games/tbs/text/en.po'
def test_exact_receipt():
    p=at('0faeddf4ff',PO);old=at('113658d41e',PO);van=at('09c1b067e4',PO)
    rows=json.loads((ROOT/'docs/round375-evidence/dialogue-diff.json').read_text())
    assert len(rows)==len({r['id'] for r in rows})==29
    assert sum(r['kind']=='vanilla restoration' for r in rows)==23
    for r in rows:
        assert p.count(r['after_block'])==1 and old.count(r['before_block'])==1
        p=p.replace(r['after_block'],r['before_block'],1)
        validate(f'{r["id"]:05d}',r['before'],r['after'])
        if r['kind']=='vanilla restoration':
            b=next(b for b in re.split(r'\n\s*\n',van) if f'msgid "{r["id"]:05d}"' in b)
            assert decode_msgstr(b)==r['after']
    assert p==old
