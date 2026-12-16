#!/usr/bin/env python3
"""Pass24 static scene contracts and host-executed native availability predicate."""
import re, subprocess, tempfile
from pathlib import Path
from check_story_contract import function, scene, ROOT
from check_weyard_altin_supplies import ordered

def verify():
    k=scene('kalay.c'); gate=function(k,'Kalay_TunnelSurveyAvailable')
    flags=['FLAG_WEYARD_PAIR_SURVEY','FLAG_IVAN_REPORTED_TO_LAYANA','FLAG_COLOSSO_OVER','FLAG_KALAY_TUNNEL_OPEN','FLAG_DODONPA_LOCKED_UP','FLAG_WEYARD_TUNNEL_SURVEY']
    code='#include <stdlib.h>\n#include <stdio.h>\nint state; struct { int entrance; } gSaveBlock;\n#define GameFlag_Get(x) ((state>>(x))&1)\n#define KALAY_TUNNEL_ENTRANCE_FROM_WORLD_MAP_SOUTH 10\n'+''.join('#define '+n+' '+str(i)+'\n' for i,n in enumerate(flags))+'int gate(void){'+gate+'}\nint main(int argc,char **argv){state=atoi(argv[1]); gSaveBlock.entrance=atoi(argv[2]);printf("%d\\n",gate());return 0;}\n'
    count=0
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'gate.c';src.write_text(code);exe=src.with_suffix('');subprocess.run(['cc',str(src),'-o',str(exe)],check=True)
        for i in range(64):
            for entrance in (0,2,10):
                want=i==3 and entrance!=10
                assert bool(int(subprocess.check_output([str(exe),str(i),str(entrance)])))==want,(i,entrance)
                count+=1
    f=function(k,'Kalay_TalkToTunnelPair')
    ordered(f,'!Kalay_TunnelSurveyAvailable()','Actor_GetById(ACTOR_TUNNEL_HEART)','Actor_GetById(ACTOR_TUNNEL_MYSTERY)','Actor_GetById(ACTOR_TUNNEL_GUARD)','Event_Start();','MsgWeyardTunnelRequest','MsgWeyardTunnelRefusal','MsgWeyardTunnelTest','SE_PSYNERGY_SPARKLE','MsgWeyardTunnelResult','MsgWeyardTunnelHeartChoice','MsgWeyardTunnelOrder','Actor_SetPosition(ACTOR_TUNNEL_HEART, PIXELS(-64), PIXELS(-64))','MsgWeyardTunnelGuardAlarm','MsgWeyardTunnelAlternative','MsgWeyardTunnelGuardMark','MsgWeyardTunnelDeparture','GameFlag_Set(FLAG_WEYARD_TUNNEL_SURVEY)','Actor_SetPosition(ACTOR_TUNNEL_MYSTERY, PIXELS(-64), PIXELS(-64))','Event_End();')
    assert re.findall(r'GameFlag_Set\((\w+)\)',f)==['FLAG_WEYARD_FRAGMENT_WITNESSED','FLAG_WEYARD_TUNNEL_SURVEY','FLAG_WEYARD_TUNNEL_DISTURBANCE']
    assert not any(x in f for x in ('PartyInventory_', 'Field_RequestBattle','MapGrid_Copy','Event_SetExitRequest','Actor_WalkToAndWait'))
    guard=function(k,'Kalay_AskAboutCaveAccess');ordered(guard,'MsgKalayDoWantGoCaveUp','Event_AskYesNoWithActorAnimation','ANIM_SHAKE_HEAD','ANIM_NOD','if (GameFlag_Get(FLAG_WEYARD_TUNNEL_SURVEY))','MsgWeyardTunnelGuardAfter','Event_End();')
    ordered(k,'ACTOR_TUNNEL_GUARD, IF_FLAG_SET(FLAG_WEYARD_TUNNEL_SURVEY), MSGNO(MsgWeyardTunnelGuardThought)','ACTOR_TUNNEL_GUARD, CONDITION_ALWAYS, MSGNO(MsgKalayPassageClosedByOrders)')
    ordered(k,'ACTOR_TUNNEL_ENTRANCE_NUT,\n  ACTOR_TUNNEL_HEART,\n  ACTOR_TUNNEL_MYSTERY')
    ordered(function(k,'Kalay_PrepareTunnelEntrance'),'Kalay_TunnelSurveyAvailable()','Actor_ConfigureSpriteColor(ACTOR_TUNNEL_HEART','Actor_ConfigureSpriteColor(ACTOR_TUNNEL_MYSTERY','Scene_FloatNut','FLAG_KALAY_TUNNEL_OPEN','KALAY_TUNNEL_ENTRANCE_FROM_WORLD_MAP_SOUTH','Kalay_HammetReturnsToPalace()')
    u=function(scene('suhalla_desert.c'),'SuhallaDesert_TalkToHeart')
    assert re.search(r'if \(GameFlag_Get\(FLAG_WEYARD_TUNNEL_SURVEY\)\)\s*\{[^{}]*MsgWeyardTunnelDesertHeart[^{}]*\}\s*else if \(GameFlag_Get\(FLAG_WEYARD_PAIR_SURVEY\)\)\s*\{[^{}]*MsgWeyardSurveyDesertHeart[^{}]*\}',u)
    ordered(u,'MsgWeyardTunnelDesertHeart','MsgWeyardSurveyDesertHeart','MsgWeyardHeartSearch','Field_RequestBattleFromEncounterTable','FLAG_DARK_HEART_FOUGHT')
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'^#define\s+(\w+)\s+0x[aA]27\b',flags,re.M)==['FLAG_WEYARD_TUNNEL_SURVEY']
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,name in enumerate(('Request','Refusal','Test','Result','HeartChoice','Order','GuardAlarm','Alternative','GuardMark','Departure','GuardThought','GuardAfter','DesertHeart'),11525):
        assert len(re.findall(r'msgctxt "MsgWeyardTunnel'+name+r'"\s+msgid "'+str(i)+r'"',po))==1,name
    print(f'Pass24: {count} host-executed availability combinations, append-only actor/flag, 13 message IDs, guard and mutually exclusive desert callback contracts passed. Not natural-playthrough acceptance.')
if __name__=='__main__':verify()
