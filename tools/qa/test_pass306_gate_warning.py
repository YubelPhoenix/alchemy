"""Exact-source engine-double test for fresh Suhalla warning branch, not gameplay."""
import unittest
from test_pass295_continuity import section,run_c,SC

class GateWarning(unittest.TestCase):
 def test_fresh_arm_and_legacy_exit(self):
  pred=section('suhalla_gate.c','static s32 SuhallaGate_WarningPending(void) {','/* Gateway Cave is the other eastbound route.')
  arm=section('suhalla_gate.c','  if (!GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) &&\n      !GameFlag_Get(FLAG_SUHALLA_GATE_SOLDIER_VANISHED)) {','  GameFlag_Set(FLAG_SUHALLA_GATE_ATTACK_SEEN);\n  // After the report')
  resolve=section('suhalla_gate.c','  GameFlag_Set(FLAG_SUHALLA_GATE_SOLDIER_VANISHED);','\n#if TBS_PATCH_3\n  MapGrid_CopyCellAttributes(29, 19')
  run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_SUHALLA_GATE_ATTACK_SEEN,FLAG_SUHALLA_GATE_SOLDIER_VANISHED,FLAG_WEYARD_GATE_WARNING_PENDING,FLAG_WEYARD_GATE_WARNING_RECORDED,ACTOR_PARTY_LEADER,MsgWeyardGateWarningPlan,MsgWeyardGateWarningRecorded};
#define SUHALLA_GATE_CHECKPOINT_TO_WORLD_MAP_EAST 5
static int f[4],m,n;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void GameFlag_Clear(int x){f[x]=0;}
static void Event_SetMessageId(int x){m=x;}
static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);n++;}
'''+pred+'''\nstatic void arm(void){'''+arm+'''}\nstatic void resolve(void){'''+resolve+'''}
int main(void){for(int a=0;a<2;a++)for(int s=0;s<2;s++){
 f[0]=a;f[1]=s;f[2]=f[3]=n=0;arm();assert(f[2]==(!a&&!s));assert(n==f[2]);
 for(int e=1;e<=5;e++)assert(!!SuhallaGate_WarningRequired(e)==(e==5&&!a&&!s));
 int armed=f[2];resolve();assert(f[1]&&!f[2]&&f[3]==armed);assert(!SuhallaGate_WarningRequired(5));resolve();assert(f[3]==armed&&n==2*armed);
 }return 0;}
''')
 def test_callback_and_safe_return_source(self):
  t=(SC/'suhalla_gate.c').read_text();self.assertIn('Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 664, 424);',t)
  self.assertIn('Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 664, 616);',t)
  self.assertIn('TRIGGER_STEP, 4, IF_FLAG_SET(FLAG_WEYARD_GATE_WARNING_PENDING)',t)
  self.assertIn('TRIGGER_TALK, ACTOR_VANISHING_SOLDIER',t);self.assertIn('PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), TRIGGER_SUBJECT_OWN_EFFECT | ACTOR_VANISHING_SOLDIER',t)
  s=(SC/'venus_lighthouse.c').read_text();self.assertIn('if (GameFlag_Get(FLAG_WEYARD_GATE_WARNING_RECORDED))',s)
if __name__=='__main__':unittest.main()
