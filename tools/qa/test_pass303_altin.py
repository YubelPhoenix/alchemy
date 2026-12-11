"""Exact-source host tests: new mandatory Altin guardian encounter."""
import unittest
from test_pass295_continuity import section, run_c, SC, ROOT

class AltinRemnants(unittest.TestCase):
 def test_victory_matrix_and_request(self):
  funcs=section('altin_peak.c','static s32 AltinPeak_RemnantsActive(void) {','// This new obligation is armed')
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_AltinPeakHydrosStatue;
enum{FLAG_WEYARD_ALTIN_REMNANTS_PENDING,FLAG_WEYARD_ALTIN_REMNANTS_CLEARED,FLAG_ALTIN_PEAK_LIFTING_GEM,FLAG_WEYARD_ALTIN_REMNANTS_FIGHT,FLAG_KEEP_PARTY_POSITION,FLAG_LINK_BATTLE,FLAG_NOTHING_HAPPENS};
enum{ENTRANCE_AFTER_REMNANTS=97,ACTOR_SYSTEM_MAP=8,ACTOR_FIRST_PLACED=8,ENCOUNTER_ZONE_ALTIN_REMNANTS=112,FORMATION_ALTIN_REMNANTS=398,BATTLE_TYPE_SCRIPTED=1,MsgWeyardAltinRemnantsChallenge,MsgWeyardAltinRemnantsChoice,ACTOR_PARTY_LEADER};
static int flags[7],requests,starts,ends,valid,after,defeat,btype,choice,asks;
static struct{int entrance,sequenceResult;s16 special,battleMusic;}gSaveBlock;
static struct{int encounter,mode;}field,*gFieldWork=&field;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){assert(m==MsgWeyardAltinRemnantsChallenge||m==MsgWeyardAltinRemnantsChoice);}
static void Event_ShowMessageAndWait(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f);}
static void Event_OpenMessage(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f);}
static int Event_AskYesNoWithActorAnimation(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f);asks++;return choice;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==112&&!i);requests++;field.encounter=valid?398:44;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_AltinPeakHydrosStatue&&e==97);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);btype++;}
'''+funcs+'''
int main(void){int results[]={-1,0,1,2,999};
for(int p=0;p<2;p++)for(int c=0;c<2;c++)for(int g=0;g<2;g++)for(int f=0;f<2;f++)for(int k=0;k<2;k++)for(int e=0;e<2;e++)for(int r=0;r<5;r++){
flags[0]=p;flags[1]=c;flags[2]=g;flags[3]=f;flags[4]=k;gSaveBlock.entrance=e?97:1;gSaveBlock.sequenceResult=results[r];assert(!!AltinPeak_RemnantsActive()==(p&&!c&&!g));assert(!!AltinPeak_RemnantsVictory()==(p&&!c&&!g&&f&&!k&&e&&results[r]==2));}
memset(flags,0,sizeof(flags));flags[0]=1;field.mode=ACTOR_SYSTEM_MAP;field.encounter=0;gSaveBlock.special=12;gSaveBlock.battleMusic=15;
flags[FLAG_NOTHING_HAPPENS]=1;choice=1;AltinPeak_ChallengeRemnants();assert(!flags[FLAG_NOTHING_HAPPENS]&&!requests&&!flags[3]&&!field.encounter&&gSaveBlock.special==12&&gSaveBlock.battleMusic==15&&starts==ends&&asks==1);choice=0;
AltinPeak_ChallengeRemnants();assert(!flags[3]&&!field.encounter&&gSaveBlock.special==12&&gSaveBlock.battleMusic==15&&!after&&!defeat&&!btype);valid=1;AltinPeak_ChallengeRemnants();assert(flags[3]&&field.encounter==398&&after==1&&defeat==1&&btype==1&&requests==2&&starts==ends);AltinPeak_ChallengeRemnants();assert(requests==2);return 0;}
''')
 def test_fresh_arm_legacy_and_reward(self):
  arm=section('altin_peak.c','  if (!GameFlag_Get(FLAG_HYDROS_STATUES_DEFEATED) &&','  GameFlag_Set(FLAG_HYDROS_STATUES_DEFEATED);')
  run_c('''#include <assert.h>
enum{FLAG_HYDROS_STATUES_DEFEATED,FLAG_ALTIN_PEAK_LIFTING_GEM,FLAG_WEYARD_ALTIN_REMNANTS_CLEARED,FLAG_WEYARD_ALTIN_REMNANTS_PENDING};
static int flags[4],sets; static struct{int sequenceResult;}gSaveBlock;static int sAltinPeak_RemnantsTriggers;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_SetTriggers(int x){assert(x==sAltinPeak_RemnantsTriggers);sets++;}
static void arm(void){'''+arm+'''}
int main(void){int results[]={-1,0,1,2,999};for(int d=0;d<2;d++)for(int g=0;g<2;g++)for(int c=0;c<2;c++)for(int r=0;r<5;r++){flags[0]=d;flags[1]=g;flags[2]=c;flags[3]=sets=0;gSaveBlock.sequenceResult=results[r];arm();assert(flags[3]==(!d&&!g&&!c&&results[r]==1));assert(sets==flags[3]);}return 0;}
''')
  t=(SC/'altin_peak.c').read_text();self.assertIn('AltinPeak_RemnantsActive() && !AltinPeak_RemnantsVictory() ?',t)
  self.assertIn('FIND_ITEM(ITEM_LIFTING_GEM)',t);self.assertIn('EVENT(AltinPeak_ChallengeRemnants)',t)
  self.assertIn('GameFlag_Clear(FLAG_WEYARD_ALTIN_REMNANTS_PENDING)',t)
  self.assertIn('.memberIds = {122, 55}',(ROOT/'games/tbs/src/battle/formations.c').read_text())
  self.assertIn('.enemies = {FORMATION_ALTIN_REMNANTS}',(ROOT/'games/tbs/src/overworld/encounter_zones.c').read_text())
 def test_altin_choice_terminators(self):
  import re
  catalogue=(ROOT/'games/tbs/text/en.po').read_text()
  for name in ('MsgWeyardAltinMedicineAsk','MsgWeyardAltinFloodGuard','MsgWeyardAltinRemnantsChoice','MsgWeyardCampaignHydrosChoice','MsgWeyardAltinFoodChoice'):
   with self.subTest(name=name):
    m=re.search(r'msgctxt "'+name+r'"\nmsgid "\d+"\nmsgstr "([^\n]+)"',catalogue)
    self.assertIsNotNone(m)
    self.assertTrue(m[1].endswith('{end_now}'),name)
  self.assertIn('Fight both\\ncreatures now?',catalogue)
if __name__=='__main__':unittest.main()
