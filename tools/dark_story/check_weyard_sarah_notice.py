#!/usr/bin/env python3
"""Pass22 static guards, not gameplay or save acceptance."""
import re
from check_story_contract import function,scene,ROOT
from check_weyard_altin_supplies import ordered

def verify():
    k=scene('kalay.c');t=scene('tolbi.c');f='FLAG_WEYARD_SARAH_KALAY_NOTICE'
    encounter=function(k,'Kalay_TalkToSarah')
    ordered(encounter,'MsgDarkSarahGreet','MsgWeyardSarahKalayChecked',f'!GameFlag_Get({f})','!GameFlag_Get(FLAG_COLOSSO_OVER)','Actor_GetById(ACTOR_ITEM_MERCHANT)','MsgWeyardSarahKalayNotice','MsgWeyardKalayMerchantNotice','MsgWeyardSarahKalayOthers',f'GameFlag_Set({f})','MsgDarkSarahIsaac','MsgDarkSarahChallenge','GameFlag_Set(FLAG_DARK_SARAH_PENDING)','Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 1)','Event_End();')
    shop=function(k,'Kalay_TalkToItemMerchant');ordered(shop,'if (relativeFacing > 0xC0000000)','Shop_Run(24, ACTOR_ITEM_MERCHANT)','} else {','MsgKalayLadyLayanaSharedInLord',f'GameFlag_Get({f})','MsgWeyardKalayMerchantNoticeRepeat','Event_End();')
    ordered(k,f'ACTOR_ITEM_MERCHANT, IF_FLAG_SET({f}), MSGNO(MsgWeyardKalayMerchantNoticeThought)','ACTOR_ITEM_MERCHANT, CONDITION_ALWAYS, MSGNO(MsgKalayPalaceWaterSupply)')
    tolbi=function(t,'Tolbi_TalkToSarah');assert re.search(r'if \(GameFlag_Get\('+f+r'\)\)\s*\{[^{}]*MsgWeyardSarahTolbiNotice[^{}]*\}',tolbi);ordered(tolbi,'MsgWeyardSarahTolbiApology','MsgWeyardSarahTolbiNotice','MsgDarkSarahTolbiChallenge','SARAH_START_BATTLE(2, SceneId_Tolbi)')
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'^#define\s+(\w+)\s+0x[aA]25\b',flags,re.M)==[f]
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,n in enumerate(('SarahKalayNotice','KalayMerchantNotice','SarahKalayOthers','KalayMerchantNoticeRepeat','KalayMerchantNoticeThought','SarahTolbiNotice'),11506):
        assert len(re.findall(r'msgctxt "MsgWeyard'+n+r'"\s+msgid "'+str(i)+r'"',po))==1,n
    print('Pass22 optional gate, independent completion, shop preservation, conditional Mind Read/Tolbi callback, original battle and six message bindings verified (static).')
if __name__=='__main__':verify()
