"""Exact R373 scope, branch consequences and source-backed vanilla restoration."""
import json,re,subprocess,sys
from round_source_scope import ROOT,at,before_round373
BASE='19ad6005c12f8707a057326e55b44fc6722fdfa0'
PO='games/tbs/text/en.po'
INC='games/tbs/src/scene/quest_varethia_hearing.inc'
CFG='docs/quests/varethia_hearing.json'
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tools/ashfall_devkit/quest')]
from dark_story_rewrite import validate,decode_msgstr
import quest_gen as qg
from progression_review import review
import quest_factory as qf

def test_exact_receipt_and_scope():
    p=at("de3536b330",PO);old=at(BASE,PO)
    rows=json.loads((ROOT/'docs/round373-evidence/dialogue-diff.json').read_text())
    assert len(rows)==26 and len({r['id'] for r in rows})==26
    assert before_round373(p)==old
    assert set(subprocess.check_output(['git','diff','--name-only',BASE,'de3536b330','--','games'],cwd=ROOT,text=True).splitlines())=={PO,INC}
    for r in rows:
        assert old.count(r['before_block'])==1 and p.count(r['after_block'])==1
        validate(f'{r["id"]:05d}',r['before'],r['after'])
    van=at('09c1b067e4',PO)
    restored=[r for r in rows if r['kind']=='vanilla restoration'];assert len(restored)==7
    for r in restored:
        b=next(b for b in re.split(r'\n\s*\n',van) if f'msgid "{r["id"]:05d}"' in b)
        assert decode_msgstr(b)==r['after']

def test_quest_generation_and_progression():
    cfg=json.loads((ROOT/CFG).read_text());qg.validate(cfg);res=review(cfg);assert res['status']=='static_pass',res
    g=qg.Gen(cfg,ROOT,'gpt');fl=(ROOT/'games/tbs/include/flags.h').read_text()
    for k in g.flag_keys():
        n=f'FLAG_{g.qid}_{qg.upper(k)}';g.flags[k]=(n,int(re.search(r'#define\s+'+n+r'\s+(0x[0-9a-f]+)',fl)[1],16))
    for k in cfg['messages']:g.msgname[k]=f'Msg{g.P}{qg.pascal(k)}'
    old=(ROOT/INC).read_text();head=old.splitlines()[:2];body=head[:]
    for n,kind,b in g.blocks():body+=g.handler(n,kind,b,[])[1]
    assert '\n'.join(body)+'\n'==old
    # The named witness makes admission immediate; sealed privacy requires archive evidence.
    cases={c['name']:c for c in res['cases']}
    assert 'admitted' in cases['named']['goals_reached'] and 'admitted' in cases['sealed']['goals_reached']
    assert 'admitted' not in cases['unearned']['goals_reached']
