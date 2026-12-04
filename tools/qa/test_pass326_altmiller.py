"""Exact response mapping plus state-machine integration checks (host only)."""
import unittest
from test_pass295_continuity import section,run_c,SC
class Pass326(unittest.TestCase):
 def test_reflection(self):
  code=section('altmiller_cave.c','static s32 AltmillerCave_ResponseRock','static void AltmillerCave_TurnRock')
  run_c('''#include <assert.h>
typedef int s32; enum { ACTOR_FIRST_ROCK=16, LIGHT_COUNT=5 };
'''+code+'''
int main(void){for(int r=0;r<3;r++)for(int l=0;l<5;l++){
 int a=AltmillerCave_ResponseRock(r,l)-16;
 assert(a>=0&&a<5); assert(a==(r==1?4-l:l)); if(r==1&&l!=2)assert(a!=l);
}return 0;}
''')
 def test_activation_and_reset(self):
  code=section('altmiller_cave.c','static void AltmillerCave_TurnRock(s32 rock) {','/// Divides the nonnegative')
  self.assertIn('gSceneLocalState[0] = 0;',code)
  self.assertIn('activating = 1;',code)
  self.assertIn('if (!activating) rounds = ++puzzleState[-1];',code)
  self.assertIn('if (rounds < 3)',code)
  self.assertIn('if (rounds == 1 && puzzleState[1] == 2)',code)
  self.assertLess(code.index('if (rounds < 3)'),code.index('AltmillerCave_ReleaseWallBurst();'))
  self.assertIn('rounds == 1 ? MsgWeyardAltmillerReflect : MsgWeyardAltmillerMatch',code)
if __name__=='__main__':unittest.main()
