"""Exact-source engine doubles; native gameplay evidence is reported separately."""
import unittest,re
from test_pass295_continuity import section,run_c,SC
class Pass320(unittest.TestCase):
 def test_cargo(self):
  code=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_ManifestLedger(void)','static void KalayTolbiDocks_ManifestWitness(void)')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_DOCK_MANIFEST_WORKER,ACTOR_PARTY_LEADER,MsgWeyardDockCargoLedger,MsgWeyardDockCargoRoutine};
static int active,f,msg,starts,ends;
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static int KalayTolbiDocks_ManifestInvestigationOpen(void){return active;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);}
static void GameFlag_Set(int x){assert(x==FLAG_WEYARD_DOCK_MANIFEST_WORKER);f=1;}
'''+code+'''
int main(void){KalayTolbiDocks_ManifestLedger();assert(!f&&msg==MsgWeyardDockCargoRoutine);active=1;KalayTolbiDocks_ManifestLedger();assert(f&&msg==MsgWeyardDockCargoLedger&&starts==ends);return 0;}
''')
 def test_wood_delivery(self):
  code=section('northroad_winter.inc','static void Northroad_TalkWoodkeeper(void)','static const struct Trigger sNorthroadHomeDeliveryTriggers[]')
  syms=sorted(set(re.findall(r'(?:FLAG_WEYARD_NORTHROAD_\w+|Msg\w+)',code)) | {'FLAG_WEYARD_NORTHROAD_DECIDED','FLAG_WEYARD_NORTHROAD_ROAD_PACKS'})
  run_c('''#include <assert.h>
enum{ACTOR_FIRST_PLACED=8,ACTOR_PARTY_LEADER=0,ITEM_NUT=1};
'''+ 'enum{'+','.join(syms)+'};\n'+'''
static int f[32],msg,full,adds,choice,starts,ends;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void Northroad_Say(int a,int m){assert(a==8);msg=m;}
static int PartyInventory_Add(int i){assert(i==1);if(full)return -1;adds++;return 0;}
static void Event_SetMessageId(int m){msg=m;}static void Event_OpenMessage(int a,int v){assert(a==8&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(!a&&!v);return choice;}
'''+code+'''
int main(void){for(int decided=0;decided<2;decided++)for(int packs=0;packs<=decided;packs++){
 for(int i=0;i<32;i++){f[i]=0;}full=adds=starts=ends=0;
 f[FLAG_WEYARD_NORTHROAD_DECIDED]=decided;f[FLAG_WEYARD_NORTHROAD_ROAD_PACKS]=packs;
 Northroad_TalkHearthDelivery();assert(!f[FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED]);
 choice=1;Northroad_TalkWoodkeeper();assert(!f[FLAG_WEYARD_NORTHROAD_WOOD_ACCEPTED]);
 choice=0;Northroad_TalkWoodkeeper();assert(f[FLAG_WEYARD_NORTHROAD_WOOD_ACCEPTED]);
 Northroad_TalkHearthDelivery();assert(f[FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED]);
 Northroad_TalkHearthDelivery();full=1;Northroad_TalkWoodkeeper();assert(!adds&&!f[FLAG_WEYARD_NORTHROAD_WOOD_REWARDED]);
 full=0;Northroad_TalkWoodkeeper();assert(adds==1&&f[FLAG_WEYARD_NORTHROAD_WOOD_REWARDED]);
 Northroad_TalkWoodkeeper();assert(adds==1&&starts==ends);
 assert(f[FLAG_WEYARD_NORTHROAD_DECIDED]==decided&&f[FLAG_WEYARD_NORTHROAD_ROAD_PACKS]==packs);
 }return 0;}
''')
 def test_alcove(self):
  code=section('survey_cavern.c','static void SurveyAncient_AlcoveReturn(void)','static void SurveyAncient_ReadWarning(void)')
  syms=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef short s16;typedef unsigned short u16;
static char ResourceId_SolSanctumBackdrop,SceneId_SurveyCavernAncient;
enum{ACTOR_SYSTEM_MAP=0,ACTOR_PARTY_LEADER=0,ITEM_PSY_CRYSTAL=1,ITEM_SILT_BOOTS=2,ENCOUNTER_ZONE_SURVEY_ALCOVE=115,FORMATION_SURVEY_ALCOVE=401,BATTLE_TYPE_SCRIPTED=3};
'''+ 'enum{'+','.join(syms)+'};\n'+'''
static int f[32],msg,full,adds,choice,requests,ok,after,defeat,type,last_item;
static struct{int entrance,sequenceResult,special,battleMusic;}gSaveBlock;
static struct{int encounter,mode;}field,*gFieldWork=&field;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}static void GameFlag_Clear(int x){f[x]=0;}
static int PartyInventory_Add(int i){assert(i==1||i==2);if(full)return -1;adds++;last_item=i;return 0;}
static void FieldMessage_Show(int m,int v){assert(v==1);msg=m;}
static void Event_SetMessageId(int m){msg=m;}static void Event_OpenMessage(int a,int v){assert(!a&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(!a&&!v);return choice;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==115&&!i);requests++;field.encounter=ok?401:1;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_SurveyCavernAncient&&e==3);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==3);type++;}
'''+code+'''
int main(void){for(int pending=0;pending<2;pending++)for(int keep=0;keep<2;keep++)for(int ent=0;ent<2;ent++)for(int r=-1;r<=4;r++){memset(f,0,sizeof(f));f[FLAG_SURVEY_ALCOVE_PENDING]=pending;f[FLAG_KEEP_PARTY_POSITION]=keep;gSaveBlock.entrance=ent?3:1;gSaveBlock.sequenceResult=r;SurveyAncient_AlcoveReturn();assert(!f[FLAG_SURVEY_ALCOVE_PENDING]);assert(f[FLAG_SURVEY_ALCOVE_CLEARED]==(pending&&!keep&&ent&&r==3));}
memset(f,0,sizeof(f));choice=1;SurveyAncient_Alcove();assert(!requests);choice=0;gSaveBlock.special=7;gSaveBlock.battleMusic=8;SurveyAncient_Alcove();assert(requests==1&&!field.encounter&&gSaveBlock.special==7&&gSaveBlock.battleMusic==8);ok=1;gSaveBlock.sequenceResult=3;SurveyAncient_Alcove();assert(gSaveBlock.sequenceResult==0&&requests==2&&after==1&&defeat==1&&type==1&&f[FLAG_SURVEY_ALCOVE_PENDING]);gSaveBlock.entrance=3;gSaveBlock.sequenceResult=3;SurveyAncient_AlcoveReturn();full=1;SurveyAncient_Alcove();assert(!adds&&!f[FLAG_SURVEY_ALCOVE_BOOTS]&&!f[FLAG_SURVEY_ALCOVE_REWARD]);full=0;SurveyAncient_Alcove();assert(adds==1&&last_item==ITEM_SILT_BOOTS&&f[FLAG_SURVEY_ALCOVE_BOOTS]&&!f[FLAG_SURVEY_ALCOVE_REWARD]);full=1;SurveyAncient_Alcove();assert(adds==1&&!f[FLAG_SURVEY_ALCOVE_REWARD]);full=0;SurveyAncient_Alcove();assert(adds==2&&last_item==ITEM_PSY_CRYSTAL&&f[FLAG_SURVEY_ALCOVE_REWARD]);SurveyAncient_Alcove();assert(adds==2);/* Existing Psy Crystal claim remains valid, boots independently recoverable. */ f[FLAG_SURVEY_ALCOVE_BOOTS]=0;SurveyAncient_Alcove();assert(adds==3&&last_item==ITEM_SILT_BOOTS&&f[FLAG_SURVEY_ALCOVE_REWARD]);SurveyAncient_Alcove();assert(adds==3);return 0;}
''')
 def test_goma_gate_order(self):
  arm=section('goma_cave_entrance.c','    // Arm only at the new rejoin','    Event_End();');self.assertIn('GameFlag_Set(FLAG_WEYARD_GOMA_DEBRIS_PENDING)',arm)
  s=(SC/'goma_cave_stream.c').read_text();self.assertLess(s.index('TRIGGER_STEP, 2, IF_FLAG_SET(FLAG_WEYARD_GOMA_DEBRIS_PENDING)'),s.index('TRIGGER_STEP, 2, IF_FLAG_SET(FLAG_WEYARD_GOMA_BRIDGE_PENDING)'))
  self.assertIn('TRIGGER_EXIT, 1, CONDITION_ALWAYS, GOMA_CAVE_BRIDGE_TO_GOMA_CAVE_STREAM',s)
if __name__=='__main__':unittest.main()
