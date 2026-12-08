#!/usr/bin/env python3
"""Static guards for Pass 16–18 dialogue and optional progression; not runtime QA."""
import re
from pathlib import Path
from check_story_contract import function, scene

def verify():
    def ordered(body,*tokens):
        pos=-1
        for token in tokens:
            pos=body.find(token,pos+1)
            if pos<0:raise AssertionError('Missing/out-of-order token: '+token)
    def block(body, pattern, required):
        m=re.search(pattern+r'\s*\{([^{}]*)\}',body,re.S)
        if not m or any(x not in m[1] for x in required):raise AssertionError('Missing branch: '+pattern)
    sarah=function(scene('tolbi.c'),'Tolbi_TalkToSarah')
    ordered(sarah,'Event_Start();','MsgWeyardSarahTolbiSearch','MsgWeyardSarahTolbiApology','FLAG_WEYARD_MIA_DOUBLE_WITNESSED','MsgWeyardSarahIsaacDouble','MsgWeyardSarahTolbiResolve','SARAH_START_BATTLE(2, SceneId_Tolbi)','Event_End();')
    block(sarah,r'if\s*\(GameFlag_Get\(FLAG_WEYARD_MIA_DOUBLE_WITNESSED\)\)',('MsgWeyardSarahIsaacDouble','MsgWeyardSarahTolbiResolve'))
    pair=function(scene('kalay.c'),'Kalay_TalkToPair')
    ordered(pair,'!GameFlag_Get(FLAG_WEYARD_PAIR_EARLY)','!GameFlag_Get(FLAG_IVAN_REPORTED_TO_LAYANA)','GameFlag_Get(FLAG_COLOSSO_OVER)','return;','Event_Start();','GameFlag_Get(FLAG_WEYARD_PAIR_KALAY)','MsgWeyardPairKalayRepeat','return;','MsgWeyardPairKalayHeart','MsgWeyardPairKalayDecision','GameFlag_Set(FLAG_WEYARD_PAIR_KALAY)','Event_End();')
    heart=function(scene('suhalla_desert.c'),'SuhallaDesert_TalkToHeart')
    ordered(heart,'SceneId_SuhallaDesertSouth','!GameFlag_Get(FLAG_COLOSSO_OVER)','FLAG_DARK_HEART_BEATEN','Event_Start();','FLAG_WEYARD_PAIR_KALAY','MsgWeyardPairKalayDesertRecall','FLAG_WEYARD_HEART_MAP_WITNESSED','MsgWeyardHeartIsaacMap','Field_RequestBattleFromEncounterTable','GameFlag_Set(FLAG_DARK_HEART_FOUGHT)')
    block(heart,r'if\s*\(GameFlag_Get\(FLAG_WEYARD_PAIR_KALAY\)\)',('MsgWeyardPairKalayDesertRecall',))
    block(heart,r'else if\s*\(GameFlag_Get\(FLAG_WEYARD_HEART_MAP_WITNESSED\)\)',('MsgWeyardHeartIsaacMap',))
    ash=function(scene('lamakan_desert.c'),'LamakanDesert_AshJennaFinale')
    ordered(ash,'MsgWeyardAshLeaveJenna','LamakanDesert_AshJennaSays','MsgWeyardAshIsaacRefuses','ACTOR_PARTY_LEADER','AshWarp_Out','GameFlag_Set(FLAG_DARK_FINALE_DONE)','Event_End();')
    gate=function(scene('suhalla_gate.c'),'SuhallaGate_TalkToAshJenna')
    ordered(gate,'FLAG_SUHALLA_GATE_ATTACK_SEEN','SuhallaGate_IodemQuestionsGuards','return;','Event_Start();','FLAG_DARK_FINALE_DONE','MsgWeyardAshGateRecall','MsgWeyardAshGateDelay','GameFlag_Set(FLAG_DARK_ASH_GATE_PENDING)','Field_RequestBattleFromEncounterTable')
    block(gate,r'if\s*\(GameFlag_Get\(FLAG_DARK_FINALE_DONE\)\)',('MsgWeyardAshGateRecall','MsgWeyardAshGateDelay'))
    text=(Path(__file__).resolve().parents[2]/'games/tbs/text/en.po').read_text()
    for context,mid in [('MsgWeyardSarahTolbiApology',11481),('MsgWeyardSarahIsaacDouble',11482),('MsgWeyardSarahTolbiResolve',11483),('MsgWeyardPairKalayDesertRecall',11493),('MsgWeyardAshLeaveJenna',11494),('MsgWeyardAshIsaacRefuses',11495),('MsgWeyardAshGateRecall',11496),('MsgWeyardAshGateDelay',11497)]:
        assert len(re.findall(r'msgctxt "'+context+r'"\s+msgid "'+str(mid)+r'"',text))==1,context
    print('Five event families and eight message-ID bindings verified; static only.')
if __name__=='__main__':verify()
