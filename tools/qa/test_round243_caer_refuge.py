"""Local refuge quest: immutable unrelated runtime, real contribution and safe fallback."""
from pathlib import Path
import json, re, subprocess, sys
ROOT = Path(__file__).resolve().parents[2]
BASE = '4bef9ba1fe'
Q = 'games/tbs/src/scene/quest_caer_refuge.inc'

def old(p):
    return subprocess.check_output(['git', 'show', f'{BASE}:{p}'], cwd=ROOT, text=True)

def read(p): return (ROOT/p).read_text()

def test_scope():
    files = set(subprocess.check_output(['git','diff','--name-only',BASE,'--','games/tbs'], cwd=ROOT, text=True).splitlines())
    assert files <= {Q,'games/tbs/include/flags.h','games/tbs/text/en.po','games/tbs/src/scene/northroad.c','games/tbs/src/scene/northroad_scene_tables.inc'}
    p = 'games/tbs/src/scene/northroad.c'
    assert read(p).replace('#include "quest_caer_refuge.inc"\n','',1) == old(p)
    p = 'games/tbs/src/scene/northroad_scene_tables.inc'
    t = read(p)
    lines=[line for line in t.splitlines(True) if 'FLAG_CAER_REFUGE_SHELTERED' in line or 'QuestCaerRefuge_Talk' in line]
    assert len(lines)==3
    assert all(t.index(line) > t.index('static struct ActorTemplate sNorthroadCaerVarethIn06Actors') and t.index(line) < t.index('/* NorthroadCaerVarethIn07') for line in lines)
    for line in lines: t=t.replace(line,'',1)
    assert t == old(p)
    p = 'games/tbs/text/en.po'
    assert read(p).startswith(old(p).rstrip('\n')+'\n')
    assert len(re.findall(r'^msgctxt "MsgCaerRefuge',read(p),re.M))==10
    p = 'games/tbs/include/flags.h'
    assert '#define FLAG_CAER_REFUGE_SHELTERED' in read(p)
    assert len(re.findall(r'^#define\s+\w+\s+0xbae\b',read(p),re.M)) == 1
    assert '0xbae' not in old(p)

def test_transaction_and_fallback():
    q = read(Q)
    assert q.index('GameFlag_Get(FLAG_CAER_REFUGE_SHELTERED)') < q.index('GameFlag_Get(FLAG_VARETHIA_HEARING_ADMITTED)')
    assert q.count('Party_AdjustCoins(-30);') == q.count('GameFlag_Set(FLAG_CAER_REFUGE_SHELTERED);') == 1
    assert 'if (gSaveBlock.coins >= 30)' in q and 'MsgCaerRefugeDecline' in q and 'MsgCaerRefugeShort' in q
    assert 'MsgCaerVarethCaerVarethIn06' in q
    assert 'FLAG_ELDERMERE_LEVY_NAMED' in q and 'MsgCaerRefugeNamed' in q and 'MsgCaerRefugeSealed' in q
    assert 'SPEAKER_PORTRAIT_LEFT' in q

def test_quest_model():
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/quest'))
    import quest_factory
    cfg=json.loads(read('docs/quests/caer_refuge.json'))
    paths=quest_factory.simulate_paths(cfg)
    for path in ('golden','decline'):
        assert paths[path]['final'].flags=={'sheltered'} and paths[path]['final'].coins==70
    assert paths['decline']['visits'][0]['after'].coins==100
