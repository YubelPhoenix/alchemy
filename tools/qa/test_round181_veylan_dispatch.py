"""Courier flags cannot alias the existing byte-wide maritime save data."""
import json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='6f4bcae022368e1d40a138dac00ab7a57776b939'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/quest'))
import quest_gen

def test_flags_and_reserved_bytes():
    p=ROOT/'games/tbs/include/flags.h'; text=p.read_text()
    ids={k:int(v,16) for k,v in re.findall(r'#define\s+(FLAG_\w+)\s+(0x[0-9a-f]+)',text)}
    vals=[ids['FLAG_VEYLAN_DISPATCH_'+k] for k in ('ACCEPTED','RECEIVED','REWARDED')]
    banned=set(range(0xb48,0xb60))|set(range(0xb60,0xb68))
    assert len(set(vals))==3 and not set(vals)&banned
    assert banned<=quest_gen.reserved_in_flags_h(ROOT)
    assert all(list(ids.values()).count(v)==1 for v in vals)
    lo,hi=quest_gen.owner_ranges(ROOT)['gpt']; assert all(lo<=v<=hi for v in vals)

def test_quest_and_delivery_gates():
    q=json.loads((ROOT/'docs/quests/veylan_dispatch.json').read_text()); rules=q['npcs'][0]['when']
    assert rules[0]['if']=={'flag':'rewarded'}
    assert rules[1]['script'][0]=={'give_coins':60,'once_flag':'rewarded'}
    assert {x['flag'] for x in rules[1]['if']['all']}=={'FLAG_ASHFALL_NAVAL_TRIAL','FLAG_ASHFALL_NAVAL_OWNED','FLAG_ASHFALL_NAVAL_EAST_DOCK','FLAG_VEYLAN_SIGNAL_SUPPLIED','accepted','FLAG_VEYLAN_DISPATCH_RECEIVED'}
    assert rules[3]['script'][0]['yes'][0]=={'set':'accepted'}
    assert rules[3]['script'][0]['no']==[{'say':'declined'}]
    p=ROOT/'games/tbs/src/scene/lalivero.c'; s=p.read_text().split('/* A dispatch carried from Veylan',1)[1].split('} else if (GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL))',1)[0]
    for gate in ('GameFlag_Get(FLAG_VEYLAN_DISPATCH_ACCEPTED)','!GameFlag_Get(FLAG_VEYLAN_DISPATCH_RECEIVED)','GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL)','!GameFlag_Get(FLAG_ASHFALL_NAVAL_EAST_DOCK)','!GameFlag_Get(FLAG_ASHFALL_NAVAL_BEACH)'):assert gate in s
    assert s.index('MsgVeylanDispatchMainland')<s.index('GameFlag_Set(FLAG_VEYLAN_DISPATCH_RECEIVED)')
    assert 'QuestVeylanSignal_TalkDockhand(actor)' in (ROOT/'games/tbs/src/scene/quest_veylan_dispatch.inc').read_text()

def test_no_terrain_or_ship_engine_edits():
    paths=subprocess.check_output(['git','diff','--name-only',BASE,'735eb80b9208a832fbaff45d8b70c831ee17ac81','--','games/tbs'],cwd=ROOT,text=True).splitlines()
    assert set(paths)<={'games/tbs/include/flags.h','games/tbs/src/scene/lalivero.c','games/tbs/src/scene/northroad.c','games/tbs/src/scene/northroad_scene_tables.inc','games/tbs/src/scene/quest_veylan_dispatch.inc','games/tbs/text/en.po'}
    p='games/tbs/text/en.po'; assert subprocess.check_output(['git','show','735eb80b9208a832fbaff45d8b70c831ee17ac81:'+p],cwd=ROOT).startswith(subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT))
