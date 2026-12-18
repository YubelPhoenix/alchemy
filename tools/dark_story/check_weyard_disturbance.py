#!/usr/bin/env python3
"""Pass27: actual extracted branch execution, static sequence/effect/flag checks."""
import re
from check_story_contract import ROOT,function,scene
from check_weyard_altin_supplies import ordered
from check_weyard_payoff import run,block

def verify():
    k=scene('kalay.c');f=function(k,'Kalay_TalkToTunnelPair')
    ordered(f,'MsgWeyardTunnelOrder','Sound_PlaySong(SE_RUMBLE)','MapGrid_SetShake(PIXELS(2), PIXELS(2), Q16_ONE)','Event_WaitFrames(12)','MapGrid_SetShake(-1, -1, 9 * Q16_ONE / 10)','MapGrid_WaitForShakeToSettle','MsgWeyardDisturbanceGuard','MsgWeyardDisturbanceHeart','MsgWeyardDisturbanceMystery','Actor_SetPosition(ACTOR_TUNNEL_HEART, PIXELS(-64), PIXELS(-64))','MsgWeyardTunnelDeparture','GameFlag_Set(FLAG_WEYARD_TUNNEL_SURVEY)','GameFlag_Set(FLAG_WEYARD_TUNNEL_DISTURBANCE)','Event_End();')
    assert re.findall(r'GameFlag_Set\((\w+)\)',f)==['FLAG_WEYARD_FRAGMENT_WITNESSED','FLAG_WEYARD_TUNNEL_SURVEY','FLAG_WEYARD_TUNNEL_DISTURBANCE']
    assert not any(x in f for x in ('GameFlag_Clear','MapGrid_Copy','PartyInventory_','Field_RequestBattle','Actor_WalkToAndWait'))
    guard=function(k,'Kalay_AskAboutCaveAccess')
    code=guard[guard.index('    if (GameFlag_Get(FLAG_WEYARD_TUNNEL_SURVEY))'):guard.index('    Event_End();')].replace('Event_ShowMessageAndWait(ACTOR_TUNNEL_GUARD, 0);','')
    cases=run(code,['FLAG_WEYARD_TUNNEL_SURVEY','FLAG_WEYARD_TUNNEL_DISTURBANCE','FLAG_WEYARD_HEART_RETURN'],lambda s,d,r: (['MsgWeyardTunnelGuardAfter']+(['MsgWeyardDisturbanceGuardAfter'] if d else [])+(['MsgWeyardHeartReturnAfter'] if r else [])) if s else [])
    ordered(k,'ACTOR_TUNNEL_GUARD, IF_FLAG_SET(FLAG_WEYARD_TUNNEL_DISTURBANCE), MSGNO(MsgWeyardDisturbanceGuardMind)','ACTOR_TUNNEL_GUARD, IF_FLAG_SET(FLAG_WEYARD_TUNNEL_SURVEY), MSGNO(MsgWeyardTunnelGuardThought)','ACTOR_TUNNEL_GUARD, CONDITION_ALWAYS, MSGNO(MsgKalayPassageClosedByOrders)')
    h=function(scene('suhalla_desert.c'),'SuhallaDesert_TalkToHeart')
    code=block(h,'  if (GameFlag_Get(FLAG_WEYARD_TUNNEL_DISTURBANCE))','  if (GameFlag_Get(FLAG_WEYARD_HEART_RETURN))').replace('SuhallaDesert_HeartSays(SPEAKER_WINDOW_BOTTOM_BAND);','').replace(' | SPEAKER_WINDOW_BOTTOM_BAND','')
    cases+=run(code,['FLAG_WEYARD_TUNNEL_DISTURBANCE'],lambda d:['MsgWeyardDisturbanceIsaac','MsgWeyardDisturbanceHeartAnswer'] if d else [])
    ordered(h,'MsgWeyardDisturbanceIsaac','MsgWeyardDisturbanceHeartAnswer','MsgWeyardHeartSearch','Field_RequestBattleFromEncounterTable','FLAG_DARK_HEART_FOUGHT')
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'^#define\s+(\w+)\s+0x[aA]29\b',flags,re.M)==['FLAG_WEYARD_TUNNEL_DISTURBANCE']
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,n in enumerate(('Guard','Heart','Mystery','GuardAfter','GuardMind','Isaac','HeartAnswer'),11554):
        assert len(re.findall(r'msgctxt "MsgWeyardDisturbance'+n+r'"\s+msgid "'+str(i)+r'"',po))==1
        assert len(re.findall(r'msgid "'+str(i)+r'"',po))==1
    print(f'Pass27: {cases} host-executed callback cases; distinct witness, native rumble/shake sequence, original tunnel/encounter guards and seven message bindings checked. Not emulator acceptance.')
if __name__=='__main__':verify()
