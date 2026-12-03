#!/usr/bin/env python3
"""Pass21 static guards; not gameplay or save acceptance."""
import re
from pathlib import Path
from check_story_contract import function, scene, template, ROOT

def ordered(body,*tokens):
    pos=-1
    for token in tokens:
        pos=body.find(token,pos+1);assert pos>=0,'Missing/out-of-order: '+token

def verify():
    alt=scene('altin.c');gate=function(alt,'Altin_ShouldMeetKegare');event=function(alt,'Altin_KegareSupplies')
    ordered(gate,*['GameFlag_Get('+f+')' for f in ('FLAG_ALTIN_MINE_FIRST_DRAIN','FLAG_ALTIN_MINE_SECOND_DRAIN','FLAG_ALTIN_MINE_THIRD_DRAIN','FLAG_HYDROS_STATUES_DEFEATED','FLAG_DARK_MIA_REUNITED','FLAG_IN_PARTY(MIA)','FLAG_WEYARD_KEGARE_EARLY')],*[f'!GameFlag_Get({f})' for f in ('FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES','FLAG_DARK_KEGARE_MET','FLAG_COLOSSO_OVER')])
    ordered(event,'!Altin_ShouldMeetKegare()','!Actor_GetById(ACTOR_WEYARD_KEGARE_ALTIN)','!Actor_GetById(ACTOR_MAN_WATERS_SUBSIDED)','Event_Start();','MsgWeyardAltinKegareSupplies','MsgWeyardAltinMinerGives','MsgWeyardAltinMiaStop','MsgWeyardAltinKegareLeave','SPRITE_COLOR_HIDDEN','PIXELS(-64), PIXELS(-64)','MsgWeyardAltinMinerLoss','GameFlag_Set(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES)','Event_End();')
    t=template(alt,'gAltin_ActorTemplates');ordered(t,'SPRITE_MYSTERY_LEADER','SPRITE_KEGARE','PIXELS(152), 0, PIXELS(296)','SCENE_TABLE_END');assert t.count('SPRITE_KEGARE')==1
    assert re.search(r'ACTOR_WEYARD_MYSTERY_ALTIN,\s*ACTOR_WEYARD_KEGARE_ALTIN\s*\n\};',alt)
    ordered(alt,'ACTOR_MAN_WATERS_SUBSIDED, IF_FLAG_SET(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES), EVENT(Altin_ReplaceMedicine)','ACTOR_MAN_WATERS_SUBSIDED, CONDITION_ALWAYS, MSGNO(MsgAltinTheVillageWentRightBackTo)')
    intro=function(alt,'Altin_TalkToRecoveredMiner');ordered(intro,'Altin_ShouldMeetKegare()','Actor_GetById(ACTOR_WEYARD_KEGARE_ALTIN)','Actor_GetById(ACTOR_MAN_WATERS_SUBSIDED)','Altin_KegareSupplies();','return;','MsgAltinTheVillageWentRightBackTo','Event_End();')
    ordered(alt,'ACTOR_MAN_WATERS_SUBSIDED, FLAG_HYDROS_STATUES_DEFEATED, MSGNO','ACTOR_MAN_WATERS_SUBSIDED, IF_FLAG_SET(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES), EVENT(Altin_ReplaceMedicine)','ACTOR_MAN_WATERS_SUBSIDED, IF_FLAG_SET(FLAG_WEYARD_KEGARE_EARLY), EVENT(Altin_TalkToRecoveredMiner)','ACTOR_MAN_WATERS_SUBSIDED, CONDITION_ALWAYS, MSGNO')
    follow=function(alt,'Altin_ReplaceMedicine');ordered(follow,'MsgWeyardAltinMinerRepeat','PartyInventory_FindMember(ITEM_VIAL)','MsgWeyardAltinMedicineAsk','PartyInventory_Remove(ITEM_VIAL)','GameFlag_Set(FLAG_WEYARD_ALTIN_MEDICINE_REPLACED)')
    ordered(alt,'ACTOR_MAN_WATERS_SUBSIDED, IF_FLAG_SET(FLAG_WEYARD_ALTIN_MEDICINE_REPLACED), MSGNO(MsgWeyardAltinMedicineThought)','ACTOR_MAN_WATERS_SUBSIDED, IF_FLAG_SET(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES), MSGNO(MsgWeyardAltinMinerThought)','ACTOR_MAN_WATERS_SUBSIDED, CONDITION_ALWAYS,\n        MSGNO(MsgAltinThatMineIsFullOfHoles)')
    kalay=function(scene('kalay.c'),'Kalay_WitnessMiaDouble');assert re.search(r'if \(GameFlag_Get\(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES\)\)\s*\{[^{}]*MsgWeyardKalayMiaMedicine[^{}]*\}',kalay);ordered(kalay,'MsgWeyardKalayMiaMedicine','MsgWeyardKalayMiaProtect','GameFlag_Set(FLAG_WEYARD_MIA_DOUBLE_WITNESSED)')
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'^#define\s+(\w+)\s+0x[aA]24\b',flags,re.M)==['FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES']
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,n in enumerate(('AltinKegareSupplies','AltinMinerGives','AltinMiaStop','AltinKegareLeave','AltinMinerLoss','AltinMinerRepeat','AltinMinerThought','KalayMiaMedicine'),11498):
        assert len(re.findall(r'msgctxt "MsgWeyard'+n+r'"\s+msgid "'+str(i)+r'"',po))==1,n
    print('Pass21 gate, encounter ordering, appended actor, repeat/Mind Read priority, conditional Kalay callback, unique flag and eight message bindings verified.')
if __name__=='__main__':verify()
