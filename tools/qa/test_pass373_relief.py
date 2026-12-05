"""Exercise the actual new route-dependent callbacks and guard messages."""
import re, unittest
from test_pass295_continuity import section, run_c, SC

class Pass373(unittest.TestCase):
 def test_lalivero_dressings_callback(self):
  code=section('lalivero.c','  // The actual handover,','  // A separate act of aid:')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)',code)))
  run_c('#include <assert.h>\nenum{'+','.join(ids)+'''};
static int f[32],msg,n;
static int GameFlag_Get(int x){return f[x];}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int v,int t){
 assert(!v&&t==20);if(n==0){assert(a==ACTOR_PARTY_LEADER);assert(msg==(f[FLAG_WEYARD_GATE_COURIER_DRESSINGS]?MsgWeyardAshCourierClothIsaac:MsgWeyardAshVillageClothIsaac));}
 else if(n==1){assert(a==ACTOR_LALIVERO_ASH_JENNA&&msg==MsgWeyardAshClothReply);}
 else {assert(n==2&&a==ACTOR_PARTY_LEADER&&msg==MsgWeyardAshClothResolve);}n++;
}
static void callback(void){'''+code+'''}
int main(void){for(int delivered=0;delivered<2;delivered++)for(int courier=0;courier<2;courier++){
 f[FLAG_WEYARD_GATE_DRESSINGS_DELIVERED]=delivered;f[FLAG_WEYARD_GATE_COURIER_DRESSINGS]=courier;n=0;callback();assert(n==3*delivered);}return 0;}
''')
 def test_guard_thanks_source(self):
  code=section('suhalla_gate.c','static void SuhallaGate_RequestDressings(void) {','static void SuhallaGate_DeliverDressings(void) {')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)',code)))
  run_c('#include <assert.h>\nenum{'+','.join(ids)+'''};
static int f[32],msg;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_WEST_GUARD&&!v);}
static void FieldMessage_ShowAtActor(int a,int v){}static int Event_AskYesNoWithActorAnimation(int a,int v){return 1;}
'''+code+'''
int main(void){f[FLAG_WEYARD_GATE_DRESSINGS_DELIVERED]=1;SuhallaGate_RequestDressings();assert(msg==MsgWeyardGateDressingsWestThanks);f[FLAG_WEYARD_GATE_COURIER_DRESSINGS]=1;SuhallaGate_RequestDressings();assert(msg==MsgWeyardGondowanCourierWestThanks);return 0;}
''')
if __name__=='__main__':unittest.main()
