"""Exact-source engine doubles; they do not substitute for native gameplay."""
import re, unittest
from test_pass295_continuity import section, run_c, SC
class Pass323(unittest.TestCase):
 def test_root_gate_and_retry(self):
  code=section('kolima_forest_tree.c','enum { TRET_ROOT_DEFENSE_RETURN','static void KolimaForestTree_TalkToLaurel(void) {')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_KolimaForestTree;
enum{ACTOR_TRET=8,ACTOR_PARTY_LEADER=0,ACTOR_SYSTEM_MAP=0,ENCOUNTER_ZONE_TRET_ROOT_DEFENSE=116,FORMATION_TRET_ROOT_DEFENSE=402,BATTLE_TYPE_SCRIPTED=3};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[32],msg,choice,requests,ok,after,defeat,type;
static struct{int entrance,sequenceResult,special,battleMusic;}gSaveBlock;
static struct{int encounter,mode;}field,*gFieldWork=&field;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}static void GameFlag_Clear(int x){f[x]=0;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_OpenMessage(int a,int v){assert(a==8&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(!a&&!v);return choice;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==116&&!i);requests++;field.encounter=ok?402:1;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_KolimaForestTree&&e==3);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==3);type++;}
'''+code+'''
int main(void){for(int pending=0;pending<2;pending++)for(int tret=0;tret<2;tret++)for(int cured=0;cured<2;cured++)for(int l=0;l<2;l++)for(int t=0;t<2;t++)for(int fight=0;fight<2;fight++)for(int keep=0;keep<2;keep++)for(int ent=0;ent<2;ent++)for(int r=-1;r<=4;r++){
memset(f,0,sizeof(f));f[FLAG_WEYARD_TRET_ROOTS_PENDING]=pending;f[FLAG_TRET_DEFEATED]=tret;f[FLAG_KOLIMA_CURSE_LIFTED]=cured;f[FLAG_WEYARD_TRET_LAUREL_HEARD]=l;f[FLAG_WEYARD_TRET_ROOTS_HEARD]=t;f[FLAG_WEYARD_TRET_ROOTS_FIGHT]=fight;f[FLAG_KEEP_PARTY_POSITION]=keep;gSaveBlock.entrance=ent?3:1;gSaveBlock.sequenceResult=r;
assert(!!KolimaForestTree_RootsPending()==(pending&&tret&&!cured));assert(KolimaForestTree_RootHint()==(!l?MsgWeyardTretConsultLaurel:!t?MsgWeyardTretConsultRoots:MsgWeyardTretDefendRoots));KolimaForestTree_RootBattleReturn();assert(!f[FLAG_WEYARD_TRET_ROOTS_FIGHT]);assert(f[FLAG_WEYARD_TRET_ROOTS_PENDING]==(pending&&!(tret&&!cured&&l&&t&&fight&&!keep&&ent&&r==3)));}
memset(f,0,sizeof(f));choice=1;KolimaForestTree_DefendRoots();assert(!requests&&msg==MsgWeyardTretBattleChoice);choice=0;gSaveBlock.special=7;gSaveBlock.battleMusic=8;KolimaForestTree_DefendRoots();assert(requests==1&&!field.encounter&&gSaveBlock.special==7&&gSaveBlock.battleMusic==8);ok=1;KolimaForestTree_DefendRoots();assert(requests==2&&after==1&&defeat==1&&type==1&&f[FLAG_WEYARD_TRET_ROOTS_FIGHT]);KolimaForestTree_DefendRoots();assert(requests==2);return 0;}
''')
 def test_water_and_clues(self):
  code=section('kolima_forest_tree.c','static void KolimaForestTree_UseHermesWater(void) {','/// Tret\'s wrathful side repels')
  self.assertLess(code.index('KolimaForestTree_RootsPending()'),code.index('KolimaForestTree_RestoreTret()'))
  self.assertNotIn('KolimaForestTree_ReplaceInventoryItem',code)
  code=section('kolima_forest_tree.c','static void KolimaForestTree_ReadTretThoughts(void) {','/// Kolima Forest')
  self.assertIn('else if (KolimaForestTree_RootsPending())',code)
  self.assertNotIn('FLAG_WEYARD_TRET_LAUREL_HEARD',code)
  self.assertIn('GameFlag_Set(FLAG_WEYARD_TRET_ROOTS_HEARD)',code)
  self.assertIn('GameFlag_Set(FLAG_WEYARD_TRET_LAUREL_HEARD)',(SC/'kolima_forest_tree.c').read_text())
  code=(SC/'tree_rooms.c').read_text();self.assertEqual(code.count('GameFlag_Set(FLAG_WEYARD_TRET_ROOTS_PENDING)'),1)
 def test_pair_callback(self):
  code=(SC/'kalay.c').read_text();i=code.index('FLAG_WEYARD_FUCHIN_APE_RESOLVED');self.assertIn('Kalay_PairSay',code[i:i+700]);self.assertIn('if (GameFlag_Get(',code[i-100:i])
if __name__=='__main__':unittest.main()
