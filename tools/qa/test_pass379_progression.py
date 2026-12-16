"""Source-level progression guards: no native gameplay claim."""
import unittest
from test_pass295_continuity import section, run_c, SC

class Pass379(unittest.TestCase):
 def test_return_visit_optional_trace(self):
  pred=section('lamakan_desert.c','static s32 LamakanDesert_UpperTracePending','static void LamakanDesert_UpdateSurveyMarker')
  run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED,FLAG_LAMAKAN_UPPER_TRACE_RECORDED};
static int f[2];static int GameFlag_Get(int x){return f[x];}
'''+pred+'''
int main(void){for(f[0]=0;f[0]<2;f[0]++)for(f[1]=0;f[1]<2;f[1]++)assert(LamakanDesert_UpperTracePending()==(f[0]&&!f[1]));return 0;}
''')
  record=section('lamakan_desert.c','static void LamakanDesert_RecordSurvey(void) {','/// Lamakan Desert, step trigger 9')
  self.assertLess(record.index('GameFlag_Set(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED);'),record.index('FieldMessage_Show(MsgWeyardLamakanUpperTraceHint, 1);'))
  self.assertLess(record.index('FLAG_WEYARD_LAMAKAN_TRAIL_FIGHT'),record.index('GameFlag_Set(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED);'))
 def test_altmiller_failure_resets_round(self):
  body=section('altmiller_cave.c','static void AltmillerCave_TurnRock(s32 rock) {','/// Divides the nonnegative')
  first=body[body.index('if (state == PUZZLE_START)'):body.index('} else if (state == PUZZLE_LEFT_ROCK_TURNED)')]
  self.assertIn('MsgWeyardAltmillerActivationRetry',first)
  self.assertIn('if (state == PUZZLE_START) puzzleState[-1] = 0;',body)
  self.assertLess(body.index('MsgWeyardAltmillerRetryReflect'),body.index('if (state == PUZZLE_START) puzzleState[-1] = 0;'))
