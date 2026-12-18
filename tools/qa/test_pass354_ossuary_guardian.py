"""Exact-source guardian contracts: no native gameplay claim."""
import re,unittest,sys
from test_pass295_continuity import ROOT,SC,section,run_c
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'))
import viewer
class OssuaryGuardian(unittest.TestCase):
 def test_return_and_reward(self):
  code=section('gaol.c','static void OssuaryGuardianReturn(void)','/* The two revealed marks are sufficient. Retain compared saves. */')
  symbols=sorted(set(re.findall(r'(?:FLAG_\w+|MsgWeyardOssuary\w+)',code)))
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef uint16_t u16;typedef int16_t s16;
static char SceneId_OssuaryVault,ResourceId_SolSanctumBackdrop;
enum{ITEM_SPIRIT_ARMLET,ACTOR_PARTY_LEADER,ACTOR_GARET,ACTOR_IVAN,ACTOR_MIA,ACTOR_SYSTEM_MAP,ENCOUNTER_ZONE_OSSUARY_GUARDIAN=119,FORMATION_OSSUARY_GUARDIAN=405,BATTLE_TYPE_SCRIPTED=3};
'''+ 'enum{'+','.join(symbols)+',N};\n'+'''
#define FLAG_IN_PARTY(c) (N + (c))
enum {GARET,IVAN,MIA};
static int f[N+3],starts,ends,full,adds,attempts,msg,choice,asked,request,ok,after,defeat,type;
static struct{int encounter,mode;}fw,*gFieldWork=&fw;
static struct{int entrance,sequenceResult,special,battleMusic;}gSaveBlock;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}static void GameFlag_Clear(int x){f[x]=0;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void FieldMessage_Show(int m,int a){assert(a==1);msg=m;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v);}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v&&msg==MsgWeyardOssuaryGuardianChoice);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asked++;return choice;}
static int PartyInventory_Add(int i){assert(i==ITEM_SPIRIT_ARMLET);attempts++;if(full)return -1;adds++;return 0;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==119&&!i);request++;fw.encounter=ok?405:99;gSaveBlock.special=55;gSaveBlock.battleMusic=66;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_OssuaryVault&&e==2);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==3);type++;}
'''+code+'''
int main(void){
for(int p=0;p<2;p++)for(int k=0;k<2;k++)for(int e=0;e<2;e++)for(int r=-1;r<5;r++){
 memset(f,0,sizeof(f)); f[FLAG_OSSUARY_GUARDIAN_PENDING]=p;f[FLAG_KEEP_PARTY_POSITION]=k;gSaveBlock.entrance=e?2:1;gSaveBlock.sequenceResult=r;OssuaryGuardianReturn();assert(!f[FLAG_OSSUARY_GUARDIAN_PENDING]);assert(f[FLAG_OSSUARY_GUARDIAN_CLEARED]==(p&&!k&&e&&r==3));}
memset(f,0,sizeof(f));fw.mode=ACTOR_SYSTEM_MAP;OssuaryGuardian();assert(!request&&msg==MsgWeyardOssuaryGuardianNeed);OssuaryRegister();assert(f[FLAG_OSSUARY_REGISTER_READ]);OssuaryRegister();assert(msg==MsgWeyardOssuaryRegisterRepeat);f[FLAG_OSSUARY_WEST_READ]=f[FLAG_OSSUARY_EAST_READ]=1;
choice=1;OssuaryGuardian();assert(!request);choice=0;gSaveBlock.sequenceResult=3;gSaveBlock.special=7;gSaveBlock.battleMusic=8;OssuaryGuardian();assert(request==1&&!fw.encounter&&gSaveBlock.sequenceResult==3&&gSaveBlock.special==7&&gSaveBlock.battleMusic==8&&!f[FLAG_OSSUARY_GUARDIAN_PENDING]);ok=1;OssuaryGuardian();assert(request==2&&fw.encounter==405&&gSaveBlock.sequenceResult==0&&f[FLAG_OSSUARY_GUARDIAN_PENDING]&&after==1&&defeat==1&&type==1);gSaveBlock.entrance=2;gSaveBlock.sequenceResult=3;OssuaryGuardianReturn();full=1;OssuaryGuardian();assert(!adds&&!f[FLAG_OSSUARY_GUARDIAN_REWARD]);full=0;OssuaryGuardian();OssuaryGuardian();assert(adds==1&&attempts==2&&f[FLAG_OSSUARY_GUARDIAN_REWARD]&&msg==MsgWeyardOssuaryGuardianQuiet&&starts==ends);return 0;}
''')
 def test_markers_and_existing_exits(self):
  d=viewer.Project(ROOT).load(221);c=lambda x,y:d['cells'][128*y+x][1:]
  self.assertEqual(c(6,9),(54,0));self.assertEqual(c(18,11),(53,0));self.assertEqual(c(11,16),(52,0));self.assertEqual(c(6,19),(1,0));self.assertEqual(c(18,12),(0,0));self.assertEqual(c(6,10),(0,0))
