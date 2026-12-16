"""Exact-source host checks, not emulator acceptance."""
import unittest,re
from test_pass295_continuity import section,run_c,SC
class Pass327(unittest.TestCase):
 def test_channel_order(self):
  code=section('mercury_lighthouse.c','static s32 MercuryLighthouse_ChannelCanJoin','static void MercuryLighthouse_PushChannelPipes')
  run_c('''#include <assert.h>
typedef int s32; enum { ACTOR_FIRST_PIPE=1, ACTOR_SECOND_PIPE, ACTOR_THIRD_PIPE, FLAG_PIPE_1_JOINED, FLAG_PIPE_2_JOINED };
static int f[8];static int GameFlag_Get(int flag){return f[flag];}
'''+code+'''
int main(void){for(int a=0;a<2;a++)for(int b=0;b<2;b++){f[FLAG_PIPE_1_JOINED]=a;f[FLAG_PIPE_2_JOINED]=b;assert(MercuryLighthouse_ChannelCanJoin(ACTOR_FIRST_PIPE));assert(!!MercuryLighthouse_ChannelCanJoin(ACTOR_SECOND_PIPE)==a);assert(!!MercuryLighthouse_ChannelCanJoin(ACTOR_THIRD_PIPE)==(a&&b));}return 0;}
''')
  code=section('mercury_lighthouse.c','static void MercuryLighthouse_PushChannelPipes(void) {','/// MercuryLighthouseMiddle, touching')
  for actor,msg,flag in [('SECOND','First','2'),('THIRD','Final','3')]:
   branch=code.split('case ACTOR_'+actor+'_PIPE:')[1]
   self.assertLess(branch.index('ChannelCanJoin'),branch.index('Actor_MoveAndRedraw'))
   self.assertLess(branch.index('FieldMessage_Show(MsgWeyardMercuryChannel'+msg),branch.index('break;'))
   self.assertIn('FLAG_PIPE_'+flag+'_JOINED',branch)
  self.assertIn('if (GameFlag_Get(FLAG_PIPE_2_JOINED))\n          MapGrid_CopyCellsTo(118, 9, 104, 13, 1, 1);',code)
  self.assertIn('MercuryLighthouse_ExitWhenChannelsOpen();',code)
 def test_gaol_mindread(self):
  s=(SC/'gaol.c').read_text()
  for name in ('Intake','Ward'):
   u=name.upper();self.assertIn(f'Witness(FLAG_GAOL_{u}_WITNESS,MsgWeyardGaol{name}Thought)',s)
   self.assertIn(f'ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT({name}Thought)',s)
   self.assertIn(f'!GameFlag_Get(FLAG_GAOL_{u}_LEDGER)',s)
 def test_survey_after_golem(self):
  s=section('survey_cavern.c','static void SurveyAncient_ReadWarning(void)','static const struct ActorTemplate sSurveyAncientActors')
  self.assertIn('GameFlag_Get(FLAG_SURVEY_GOLEM_BEATEN)',s)
  self.assertIn('\n  SurveyAncient_Alcove();\n  Event_End();',s)
  self.assertNotIn('if (!GameFlag_Get(FLAG_SURVEY_GOLEM_BEATEN)',s)
 def test_heart_conditional(self):
  s=section('kalay.c','static void Kalay_TalkToTunnelHeart(void) {','// A written report')
  cond=s.split('if (GameFlag_Get(FLAG_WEYARD_HEART_MAP_WITNESSED)) {')[1].split('}')[0]
  self.assertIn('MsgWeyardHeartMapQuestion, ACTOR_PARTY_LEADER',cond)
  self.assertIn('MsgWeyardHeartMapDeflection, ACTOR_TUNNEL_HEART',cond)
  self.assertLess(s.index('MsgWeyardHeartReturnChoice'),s.index('GameFlag_Set(FLAG_WEYARD_HEART_RETURN)'))
if __name__=='__main__':unittest.main()
