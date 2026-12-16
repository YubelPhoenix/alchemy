#!/usr/bin/env python3
"""Pass36 host availability test, plus source ordering contracts (not gameplay)."""
import re, subprocess, tempfile
from pathlib import Path
from check_story_contract import function, scene, ROOT
from check_weyard_altin_supplies import ordered

def verify():
    k=scene('kalay.c'); gate=function(k,'Kalay_HeartReturnAvailable')
    names=['FLAG_WEYARD_TUNNEL_SURVEY','FLAG_WEYARD_FRAGMENT_WITNESSED','FLAG_IVAN_REPORTED_TO_LAYANA','FLAG_COLOSSO_OVER','FLAG_KALAY_TUNNEL_OPEN','FLAG_DODONPA_LOCKED_UP','FLAG_DARK_HEART_MET','FLAG_DARK_HEART_BEATEN','FLAG_DARK_RIFT_BEATEN','FLAG_WEYARD_HEART_RETURN']
    code='#include <stdio.h>\nint state; struct { int entrance; } gSaveBlock;\n#define GameFlag_Get(x) ((state>>(x))&1)\n#define KALAY_TUNNEL_ENTRANCE_FROM_WORLD_MAP_SOUTH 10\n'+''.join('#define '+n+' '+str(i)+'\n' for i,n in enumerate(names))+'int gate(void){'+gate+'}\nint main(void){int n=0;for(state=0;state<1024;state++)for(gSaveBlock.entrance=0;gSaveBlock.entrance<=10;gSaveBlock.entrance++){if(!!gate()!=(state==7 && gSaveBlock.entrance!=10))return 1;n++;}printf("%d\\n",n);return 0;}\n'
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'gate.c';src.write_text(code);exe=src.with_suffix('');subprocess.run(['cc',str(src),'-o',str(exe)],check=True);n=int(subprocess.check_output([str(exe)]))
    f=function(k,'Kalay_TalkToTunnelHeart')
    ordered(f,'Kalay_TunnelSurveyAvailable()','Kalay_TalkToTunnelPair();','!Kalay_HeartReturnAvailable()','Actor_GetById(ACTOR_TUNNEL_HEART)','Actor_GetById(ACTOR_TUNNEL_GUARD)','Event_Start();','MsgWeyardHeartReturnAsk','MsgWeyardHeartReturnGuard','MsgWeyardHeartReturnSecret','ANIM_SHAKE_HEAD','MsgWeyardHeartReturnRefusal','MsgWeyardHeartReturnChoice','Actor_SetPosition(ACTOR_TUNNEL_HEART, PIXELS(-64), PIXELS(-64))','GameFlag_Set(FLAG_WEYARD_HEART_RETURN)','Event_End();')
    assert re.findall(r'GameFlag_Set\((\w+)\)',f)==['FLAG_WEYARD_HEART_RETURN']
    assert not any(x in f for x in ('Field_RequestBattle','MapGrid_Copy','Event_SetExitRequest','PartyInventory_','Actor_WalkToAndWait'))
    ordered(function(k,'Kalay_PrepareTunnelEntrance'),'Kalay_TunnelSurveyAvailable()','Kalay_HeartReturnAvailable()','Scene_FloatNut','FLAG_KALAY_TUNNEL_OPEN','Kalay_HammetReturnsToPalace()')
    ordered(function(k,'Kalay_AskAboutCaveAccess'),'MsgKalayDoWantGoCaveUp','Event_AskYesNoWithActorAnimation','MsgWeyardTunnelGuardAfter','MsgWeyardDisturbanceGuardAfter','FLAG_WEYARD_HEART_RETURN','MsgWeyardHeartReturnAfter','Event_End();')
    ordered(k,'ACTOR_TUNNEL_GUARD, IF_FLAG_SET(FLAG_WEYARD_HEART_RETURN), MSGNO(MsgWeyardHeartReturnMind)','ACTOR_TUNNEL_GUARD, IF_FLAG_SET(FLAG_WEYARD_TUNNEL_DISTURBANCE)')
    u=function(scene('suhalla_desert.c'),'SuhallaDesert_TalkToHeart');assert re.search(r'if \(GameFlag_Get\(FLAG_WEYARD_HEART_RETURN\)\)\s*\{[^{}]*MsgWeyardHeartReturnRecall[^{}]*MsgWeyardHeartReturnAnswer[^{}]*\}',u)
    ordered(u,'MsgWeyardHeartReturnRecall','MsgWeyardHeartReturnAnswer','MsgWeyardHeartSearch','Field_RequestBattleFromEncounterTable','FLAG_DARK_HEART_FOUGHT')
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'^#define\s+(\w+)\s+0x[aA]2[eE]\b',flags,re.M)==['FLAG_WEYARD_HEART_RETURN']
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,k in enumerate(('Ask','Guard','Secret','Refusal','Choice','After','Mind','Recall','Answer'),11592):
        assert len(re.findall(r'msgctxt "MsgWeyardHeartReturn'+k+r'"\s+msgid "'+str(i)+r'"',po))==1
        assert len(re.findall(r'^msgid "'+str(i)+r'"$',po,re.M))==1
    print(f'Pass36: {n} host-executed availability cases; ordered scene, guard/Mind Read, conditional Suhalla callback, unique flag and messages verified. No runtime acceptance.')
if __name__=='__main__':verify()
