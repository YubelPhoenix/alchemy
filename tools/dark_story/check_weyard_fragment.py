#!/usr/bin/env python3
"""Pass34 fragment witness and guarded callback contracts, not native QA."""
import re
from check_story_contract import ROOT,function,scene
from check_weyard_altin_supplies import ordered
from check_weyard_payoff import run,block

def verify():
    k=function(scene('kalay.c'),'Kalay_TalkToTunnelPair')
    names=['Guard','Request','Consent','Decision','Recall','Result']
    ms=['MsgWeyardFragment'+n for n in names]
    ordered(k,'!Kalay_TunnelSurveyAvailable()','MsgWeyardTunnelGuardMark',ms[0],ms[1],'Actor_SetAnimationAndWait(ACTOR_TUNNEL_GUARD, ANIM_NOD)',ms[2],ms[3],'GameFlag_Set(FLAG_WEYARD_FRAGMENT_WITNESSED)','MsgWeyardTunnelDeparture','GameFlag_Set(FLAG_WEYARD_TUNNEL_SURVEY)','Event_End();')
    assert re.findall(r'Kalay_PairSay\((MsgWeyardFragment\w+), (ACTOR_\w+)\)',k)==list(zip(ms[:4],['ACTOR_TUNNEL_GUARD','ACTOR_TUNNEL_MYSTERY','ACTOR_TUNNEL_GUARD','ACTOR_TUNNEL_MYSTERY']))
    assert not any(x in k for x in ('PartyInventory_', 'MapGrid_Copy','Event_SetExitRequest','Field_RequestBattle'))
    m=function(scene('babi_lighthouse.c'),'BabiLighthouse_TalkToMysteryLeader')
    sc=block(m,'  if (GameFlag_Get(FLAG_WEYARD_TUNNEL_SURVEY))','  othersKnown =')
    cases=run(sc,['FLAG_WEYARD_TUNNEL_SURVEY','FLAG_WEYARD_FRAGMENT_WITNESSED'],lambda survey,fragment: (['MsgWeyardMysterySurveyIsaac','MsgWeyardMysterySurveyAnswer']+(ms[4:] if fragment else [])) if survey else [])
    ordered(m,'FLAG_COLOSSO_OVER','Event_Start();','MsgWeyardMysterySurveyIsaac','FLAG_WEYARD_FRAGMENT_WITNESSED',*ms[4:],'othersKnown =','MsgDarkMystery12','Field_RequestBattleFromEncounterTable','Event_End();')
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,n in enumerate(ms,11586):
        assert len(re.findall(r'msgctxt "'+n+r'"\s+msgid "'+str(i)+r'"',po))==1
        assert po.count(f'msgid "{i}"')==1
    flags=(ROOT/'games/tbs/include/flags.h').read_text()
    assert re.findall(r'^#define\s+(\w+)\s+0x[aA]2[dD]\b',flags,re.M)==['FLAG_WEYARD_FRAGMENT_WITNESSED']
    print(f'Pass34: {cases} host-executed witness branches, four tunnel speaker/order bindings, six unique message IDs and unique witness flag. Native QA pending.')
if __name__=='__main__':verify()
