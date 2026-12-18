"""Exact-source engine-double regression; not a native gameplay test."""
import unittest
from test_pass295_continuity import section,run_c,SC

class GomaGuard(unittest.TestCase):
 def test_return_and_request(self):
  body=section('goma_cave_stream.c','enum { GOMA_BRIDGE_AFTER_GUARD = 97 };','/* Move the abandoned crate off the main trail.')
  run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_GomaCaveBridge;
enum{FLAG_WEYARD_GOMA_BRIDGE_FIGHT,FLAG_WEYARD_GOMA_BRIDGE_PENDING,FLAG_WEYARD_GOMA_BRIDGE_CLEARED,FLAG_KEEP_PARTY_POSITION,FLAG_LINK_BATTLE};
enum{ACTOR_PARTY_LEADER,ACTOR_SYSTEM_MAP,MsgWeyardGomaBridgeGuard,MsgWeyardGomaBridgeChoice,MsgWeyardGomaBridgeRetreat,ENCOUNTER_ZONE_GOMA_BRIDGE_GUARD=114,FORMATION_GOMA_BRIDGE_GUARD=400,BATTLE_TYPE_SCRIPTED=1};
static int f[5],request,starts,ends,ok,after,defeat,type,no,retreat,choices;
enum { SPEAKER_WINDOW_ABOVE=0x4000, SPEAKER_PORTRAIT_LEFT=0x1000 };
#define GOMA_SPEAKER (ACTOR_PARTY_LEADER | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT)
#define PIXELS(x) ((x)*65536)
static struct{int encounter,mode;}field,*gFieldWork=&field;
static struct{int entrance,sequenceResult,special,battleMusic;}gSaveBlock;
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Set(int a){f[a]=1;}
static void GameFlag_Clear(int a){f[a]=0;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int speed){assert(x==PIXELS(480)&&y==-1&&z==PIXELS(320)&&speed==1);}
static void FieldCamera_WaitForArrival(void){}
static void Event_SetMessageId(int m){assert(m==MsgWeyardGomaBridgeGuard||m==MsgWeyardGomaBridgeChoice||m==MsgWeyardGomaBridgeRetreat);}
static void Event_ShowMessageAndWait(int a,int v){assert(a==GOMA_SPEAKER&&!v);}
static void Event_OpenMessage(int a,int v){assert(a==GOMA_SPEAKER&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(!a&&!v);choices++;return no;}
static void Actor_SetSpeed(int a,int x,int y){assert(!a&&x==PIXELS(1)&&y==PIXELS(1)/2);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(!a&&x==552&&z==312);retreat++;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==114&&!i);request++;field.encounter=ok?400:1;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_GomaCaveBridge&&e==97);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);type++;}
'''+body+'''
int main(void){for(int bits=0;bits<16;bits++)for(int entry=0;entry<2;entry++)for(int r=-1;r<5;r++){
 for(int i=0;i<4;i++)f[i]=(bits>>i)&1;
 int win=(bits&3)==3&&!(bits&8)&&entry&&r==3;
 gSaveBlock.entrance=entry?97:1;gSaveBlock.sequenceResult=r;GomaCaveBridge_GuardReturn();
 assert(!f[0]);assert(f[1]==(!!(bits&2)&&!win));assert(f[2]==(!!(bits&4)||win));
 }
 for(int pending=0;pending<2;pending++)for(ok=0;ok<2;ok++)for(int busy=0;busy<2;busy++)for(no=0;no<2;no++){
 f[0]=f[2]=f[3]=f[4]=0;f[1]=pending;field.mode=ACTOR_SYSTEM_MAP;field.encounter=busy;gSaveBlock.special=7;gSaveBlock.battleMusic=8;gSaveBlock.sequenceResult=3;request=starts=ends=after=defeat=type=retreat=choices=0;
 GomaCaveBridge_Guard();int ask=pending&&!busy,run=ask&&!no;assert(request==run&&starts==ends&&starts==ask&&choices==ask&&retreat==(ask&&no));assert(f[1]==pending&&!f[2]);assert(f[0]==(run&&ok));assert(gSaveBlock.sequenceResult==((run&&ok)?0:3));assert(after==f[0]&&defeat==f[0]&&type==f[0]);if(run&&!ok)assert(!field.encounter&&gSaveBlock.special==7&&gSaveBlock.battleMusic==8);
 }return 0;}
''')
 def test_gate_scope(self):
  arm=section('goma_cave_entrance.c','    // Arm only at the new rejoin','    Event_End();')
  self.assertIn('!GameFlag_Get(FLAG_GOMA_CAVE_IVAN_JOINED)',arm)
  self.assertIn('GameFlag_Set(FLAG_WEYARD_GOMA_BRIDGE_PENDING)',arm)
  src=(SC/'goma_cave_stream.c').read_text();self.assertIn('TRIGGER_STEP, 2, IF_FLAG_SET(FLAG_WEYARD_GOMA_BRIDGE_PENDING)',src)
  self.assertIn('TRIGGER_EXIT, 1, CONDITION_ALWAYS, GOMA_CAVE_BRIDGE_TO_GOMA_CAVE_STREAM',src)
if __name__=='__main__':unittest.main()
