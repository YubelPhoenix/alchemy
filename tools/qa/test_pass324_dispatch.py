"""Compile actual extracted dispatch functions with engine doubles. No runtime claims."""
import re,unittest
from test_pass295_continuity import section,run_c,SC
class Pass324(unittest.TestCase):
 def test_dispatch_states(self):
  code=section('gondowan_cave.c','static s32 GondowanCave_DispatchPending(void) {','/// Leaving GondowanCave by GONDOWAN_CAVE_TO_WORLD_MAP_EAST')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_PARTY_LEADER,ACTOR_FIRST_SOLDIER,ACTOR_SECOND_SOLDIER,ACTOR_THIRD_SOLDIER,GONDOWAN_PASSAGE_TO_WORLD_MAP_SOUTH,ITEM_COURIER_BOOTS};
#define PIXELS(x) ((x)*65536)
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[256],msg,choice,asks,exit_requests,walks,depth,full,adds;
static int PartyInventory_Add(int i){assert(i==ITEM_COURIER_BOOTS);if(full)return -1;adds++;return 0;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}static void GameFlag_Clear(int x){f[x]=0;}
static void Event_Start(void){assert(!depth++);}static void Event_End(void){assert(depth--==1);}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v&&a>=0&&a<=3);}
static void FieldMessage_ShowAtActor(int a,int v){assert(a==1&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(!a&&!v);asks++;return choice;}
static void Actor_SetSpeed(int a,int x,int y){assert(!a&&x==65536&&y==32768);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(!a&&x==152&&z==440);walks++;}
static void Import_EventSetExitRequest(int e){assert(e==GONDOWAN_PASSAGE_TO_WORLD_MAP_SOUTH);exit_requests++;}
static void Event_FinishScreenTransition(void){}static void Event_WaitTransitionFrames(void){}
'''+code+'''
int main(void){
for(int pending=0;pending<2;pending++)for(int sent=0;sent<2;sent++)for(int arrived=0;arrived<2;arrived++)for(int tracks=0;tracks<2;tracks++)for(int seal=0;seal<2;seal++)for(choice=0;choice<2;choice++){
memset(f,0,sizeof(f));asks=exit_requests=walks=depth=adds=0;full=1;
f[FLAG_WEYARD_GONDOWAN_DISPATCH_PENDING]=pending;f[FLAG_WEYARD_GONDOWAN_DISPATCH_SENT]=sent;f[FLAG_BABI_LIGHTHOUSE_IODEM_ARRIVED]=arrived;f[FLAG_WEYARD_GONDOWAN_TRACKS]=tracks;f[FLAG_WEYARD_GONDOWAN_SEAL]=seal;
int active=pending&&!sent&&!arrived;assert(!!GondowanCave_DispatchPending()==active);
GondowanCave_DispatchGate();assert(walks==active&&exit_requests==!active);
GondowanCave_DispatchCaptain();assert(asks==(active&&tracks&&seal));if(asks){assert(f[FLAG_WEYARD_GONDOWAN_DISPATCH_SENT]&&!f[FLAG_WEYARD_GONDOWAN_DISPATCH_PENDING]);assert(f[FLAG_WEYARD_GONDOWAN_WARN_NORTH]==!choice);assert(!f[FLAG_WEYARD_GONDOWAN_BOOTS]&&!adds);full=0;GondowanCave_DispatchCaptain();assert(asks==1&&adds==1&&f[FLAG_WEYARD_GONDOWAN_BOOTS]);GondowanCave_DispatchCaptain();assert(adds==1);}
if(!asks&&sent){assert(!adds&&!f[FLAG_WEYARD_GONDOWAN_BOOTS]);full=0;GondowanCave_DispatchCaptain();assert(adds==1&&f[FLAG_WEYARD_GONDOWAN_BOOTS]);}
}
memset(f,0,sizeof(f));GondowanCave_DispatchTracks();GondowanCave_DispatchSealMind();assert(!f[FLAG_WEYARD_GONDOWAN_TRACKS]&&!f[FLAG_WEYARD_GONDOWAN_SEAL]);f[FLAG_WEYARD_GONDOWAN_DISPATCH_PENDING]=1;GondowanCave_DispatchTracksMind();assert(f[FLAG_WEYARD_GONDOWAN_TRACKS]&&!f[FLAG_WEYARD_GONDOWAN_SEAL]);GondowanCave_DispatchSeal();assert(f[FLAG_WEYARD_GONDOWAN_SEAL]);return 0;}
''')
 def test_arming_and_exit_order(self):
  p=(SC/'babi_palace.c').read_text();self.assertEqual(p.count('GameFlag_Set(FLAG_WEYARD_GONDOWAN_DISPATCH_PENDING)'),1)
  s=section('gondowan_cave.c','struct Trigger gGondowanPassageTriggersWithIodem[] = {','struct Trigger gGondowanCaveRiverTriggers[] = {')
  self.assertLess(s.index('EVENT(GondowanCave_DispatchGate)'),s.index('GONDOWAN_PASSAGE_TO_WORLD_MAP_SOUTH'))
  self.assertIn('EVENT(GondowanCave_DispatchTracksMind)',s);self.assertIn('EVENT(GondowanCave_DispatchSealMind)',s)
  s=(SC/'suhalla_gate.c').read_text();self.assertIn('MsgWeyardGondowanGateNorth : MsgWeyardGondowanGateSouth',s)
if __name__=='__main__':unittest.main()
