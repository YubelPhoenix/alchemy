"""Local court payoff and uninstalled geography proposal; no world mutation."""
from pathlib import Path
import hashlib, json, re, subprocess
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
BASE='3fbb33238b'
SCENE='games/tbs/src/scene/'

def read(p): return (ROOT/p).read_text()
def old(p): return subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT,text=True)

def test_scope():
    p=SCENE+'northroad.c'
    assert read(p).replace('#include "quest_varethia_return.inc"\n','',1)==old(p)
    p=SCENE+'northroad_scene_tables.inc'
    t=read(p); lines=[l for l in t.splitlines(True) if 'EVENT(QuestVarethiaReturn_' in l]
    assert len(lines)==2
    for l in lines: t=t.replace(l,'',1)
    assert t==old(p)
    p='games/tbs/text/en.po'
    assert read(p).startswith(old(p).rstrip('\n')+'\n')
    assert len(re.findall(r'^msgctxt "MsgVarethiaReturn',read(p),re.M))==9
    p='games/tbs/include/flags.h'
    assert len(re.findall(r'^#define\s+\w+\s+0xbb1\b',read(p),re.M))==1
    assert '0xbb1' not in old(p)
    changes=set(subprocess.check_output(['git','diff','--name-only',BASE,'--','games/tbs'],cwd=ROOT,text=True).splitlines())
    assert changes <= {SCENE+'northroad.c',SCENE+'northroad_scene_tables.inc',SCENE+'quest_varethia_return.inc','games/tbs/include/flags.h','games/tbs/text/en.po'}

def test_earned_payoff():
    q=read(SCENE+'quest_varethia_return.inc')
    assert q.count('GameFlag_Set(FLAG_VARETHIA_RETURN_REPORTED);')==1
    full=q.split('MsgVarethiaReturnReport',1)[0].split('if (',2)[-1]
    for flag in ('FLAG_VARETHIA_HEARING_ADMITTED','FLAG_DUNRATH_RECORDS_RECORD','FLAG_HOLLOW_CROWN_PROOF','FLAG_SEPULCHER_PROOF'):
        assert 'GameFlag_Get('+flag+')' in full
    assert q.index('MsgVarethiaReturnNamed')<q.index('GameFlag_Set(FLAG_VARETHIA_RETURN_REPORTED)')
    assert q.index('MsgVarethiaReturnSealed')<q.index('GameFlag_Set(FLAG_VARETHIA_RETURN_REPORTED)')
    assert 'QuestVarethiaHearing_TalkRegistrar(actor)' in q
    assert 'MsgCaerVarethCaerVarethIn03' in q
    assert 'MsgVarethiaReturnDunrath' in q and 'MsgVarethiaReturnHollow' in q
    assert 'Party_AdjustCoins' not in q and 'PartyInventory_' not in q

def test_pages():
    t=read('games/tbs/text/en.po').split('msgctxt "MsgVarethiaReturnReport"',1)[1]
    lines=re.findall(r'^msgstr "(.*)"$',t,re.M)
    assert len(lines)==9
    for l in lines:
        for page in l.replace('{end_wait}','').split('{page_break}'):
            rows=page.split('\\n'); assert len(rows)<=3 and max(map(len,rows))<=27

def test_site_proposal_not_installation():
    d=json.loads(read('docs/round261-evidence/overworld-sites.json'))
    assert d['status']=='proposal_for_Claude_review_only'
    assert len(d['sites'])==5
    assert len({tuple(s['world_icon_position']) for s in d['sites']})==5
    assert len({s['icon_sha256'] for s in d['sites']})==5
    for s in d['sites']:
        assert s['status']=='proposed_not_installed'
        assert s['conservative_clearance_px']>=32 and s['return_clearance_px']>=24
        assert sum(abs(a-b) for a,b in zip(s['world_icon_position'],s['candidate_return']))==40
        p=ROOT/s['icon']; assert hashlib.sha256(p.read_bytes()).hexdigest()==s['icon_sha256']
        with Image.open(p) as im: assert im.mode=='P' and im.size==(32,32) and im.info.get('transparency')==0
