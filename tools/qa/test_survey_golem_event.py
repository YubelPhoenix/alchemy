#!/usr/bin/env python3
"""Host engine-double regression of voluntary guardian and victory routing."""
from pathlib import Path
import subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[2]
class SurveyGolem(unittest.TestCase):
    def test_guardian_tactics_are_isolated(self):
        rows=(ROOT/'games/tbs/src/game/enemies.c').read_text()
        guardian=rows.split('// Row 172: Rift Golem,',1)[1].split('// Row 173:',1)[0]
        for field in ('.hp = 1500,','.pp = 100,','.atk = 155,','.def = 70,',
                      '.agi = 53,','.turns = 2,','.actionStrategy = ACTION_STRATEGY_IN_ORDER,',
                      '.abilities = {106, 4, 108, ABILITY_ATTACK, 2, 165, ABILITY_ATTACK, 4}'):
            self.assertIn(field,guardian)
        formations=(ROOT/'games/tbs/src/battle/formations.c').read_text()
        self.assertEqual(formations.count('.memberIds = {ENEMY_ROW_SURVEY_GOLEM}'),1)
        formation=formations.split('// 396: Rift Golem,',1)[1].split('// 397:',1)[0]
        self.assertIn('.minimumCounts = {1}',formation)
        self.assertIn('.maximumCounts = {1}',formation)
        self.assertIn('.memberIds = {ENEMY_ROW_SURVEY_GOLEM}',formation)
    def test_request_decline_retry_and_reward(self):
        src=(ROOT/'games/tbs/src/scene/survey_golem_event.inc').read_text()
        pre=r'''
#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef short s16;typedef unsigned short u16;
enum{FLAG_KEEP_PARTY_POSITION=1,FLAG_LINK_BATTLE,ACTOR_SYSTEM_MAP=7,ENCOUNTER_ZONE_SURVEY_GOLEM=110,FORMATION_SURVEY_GOLEM=396,BATTLE_TYPE_SCRIPTED=1,ACTOR_PARTY_LEADER=0,MsgWeyardSurveyGolemWarning=1,MsgWeyardSurveyGolemChoice,MsgWeyardSurveyGolemDormant,MsgWeyardSurveyGolemDecline};
static char ResourceId_SolSanctumBackdrop;
static struct{int sceneId,entrance,sequenceResult; s16 special,battleMusic;}gSaveBlock;
static struct{int encounter,mode;}work,*gFieldWork=&work;
static int flags[4096],request_ok,answer,requests,starts,ends,message,last,after_scene,after_ent,def_scene,def_ent;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==110&&i==0);requests++;work.encounter=request_ok?396:44;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Battle_SetType(int t){assert(t==1);}
static void Event_SetAfterBattleDestination(int s,int e){after_scene=s;after_ent=e;}
static void Event_SetDefeatDestination(int s,int e){def_scene=s;def_ent=e;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){message=m;}
static void Event_ShowMessageAndWait(int a,int f){(void)a;(void)f;last=message;}
static void FieldMessage_ShowAtActor(int a,int f){(void)a;(void)f;}
static int Event_AskYesNoWithActorAnimation(int a,int f){(void)a;(void)f;return answer;}
'''
        tests=r'''
int main(void){
 struct SurveyGolemConfig cfg={225,3,0xa51,0xa52};
 gSaveBlock.sceneId=225;gSaveBlock.entrance=1;gSaveBlock.special=12;gSaveBlock.battleMusic=15;work.mode=ACTOR_SYSTEM_MAP;
 answer=1;SurveyGolem_Start(&cfg);assert(requests==0&&!flags[cfg.pendingFlag]&&last==MsgWeyardSurveyGolemDecline);
 answer=0;request_ok=0;SurveyGolem_Start(&cfg);assert(requests==1&&!flags[cfg.pendingFlag]&&work.encounter==0&&last==MsgWeyardSurveyGolemDormant&&gSaveBlock.special==12&&gSaveBlock.battleMusic==15);
 gSaveBlock.sequenceResult=1;request_ok=1;SurveyGolem_Start(&cfg);assert(gSaveBlock.sequenceResult==0);assert(requests==2&&flags[cfg.pendingFlag]&&work.encounter==396&&after_scene==225&&after_ent==3&&def_scene==-1&&def_ent==-1);
 SurveyGolem_Start(&cfg);assert(requests==2&&starts==ends);
 work.encounter=0;gSaveBlock.sequenceResult=1;assert(!SurveyGolem_RewardAvailable(&cfg));assert(!SurveyGolem_Initialize(&cfg)&&!flags[cfg.pendingFlag]);
 SurveyGolem_Start(&cfg);assert(requests==3&&flags[cfg.pendingFlag]);work.encounter=0;
 gSaveBlock.entrance=3;assert(!SurveyGolem_IsVictoryReturn(&cfg));gSaveBlock.sequenceResult=1;flags[FLAG_KEEP_PARTY_POSITION]=1;assert(!SurveyGolem_RewardAvailable(&cfg));flags[FLAG_KEEP_PARTY_POSITION]=0;
 assert(SurveyGolem_IsVictoryReturn(&cfg)&&SurveyGolem_RewardAvailable(&cfg));assert(SurveyGolem_Initialize(&cfg));assert(flags[cfg.beatenFlag]&&!flags[cfg.pendingFlag]);
 gSaveBlock.entrance=1;assert(SurveyGolem_RewardAvailable(&cfg));SurveyGolem_Start(&cfg);assert(requests==3&&starts==ends);
 gSaveBlock.sceneId=1;assert(!SurveyGolem_RewardAvailable(&cfg));return 0;
}
'''
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.c'; exe=Path(td)/'test';p.write_text(pre+src+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(p),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__':unittest.main()
