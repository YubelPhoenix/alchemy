"""Exact-source host tests: diagonal seal rule and legacy compatibility."""
import unittest
from test_pass295_continuity import section, run_c

class SanctumPairTests(unittest.TestCase):
 def test_all_flags_and_corners(self):
  code=section('sol_sanctum_statue.c','static s32 SolSanctumStatue_SealAllowed(s32 flag) {','static void SolSanctumStatue_OpenSeal(void) {')
  run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_SOL_SANCTUM_NORTHWEST_SEAL_OPEN,FLAG_SOL_SANCTUM_NORTHEAST_SEAL_OPEN,FLAG_SOL_SANCTUM_SOUTHWEST_SEAL_OPEN,FLAG_SOL_SANCTUM_SOUTHEAST_SEAL_OPEN,FLAG_SOL_SANCTUM_CENTER_STATUE_MOVED};
static int f[5]; static int GameFlag_Get(int k){return f[k];}
'''+code+'''
int main(void){for(int center=0;center<2;center++)for(int mask=0;mask<16;mask++)for(int corner=0;corner<4;corner++){
 int n=0,first=-1;f[4]=center;
 for(int i=0;i<4;i++){f[i]=(mask>>i)&1;if(f[i]){n++;first=i;}}
 assert(!!SolSanctumStatue_SealAllowed(corner)==(!center||n!=1||corner==3-first));
 }
 /* All permitted incomplete legacy states can still reach all four seals. */
 for(int mask=0;mask<15;mask++){
 f[4]=1;for(int i=0;i<4;i++)f[i]=(mask>>i)&1;
 int added;do{added=0;for(int i=0;i<4;i++)if(!f[i]&&SolSanctumStatue_SealAllowed(i)){f[i]=1;added++;}}while(added);
 for(int i=0;i<4;i++)assert(f[i]);}
 return 0;}
''')
 def test_native_reset_path(self):
  code=section('sol_sanctum_statue.c','static void SolSanctumStatue_OpenSeal(void) {','/// Draws the left beam')
  self.assertIn('if (!wrongPair) {\n      GameFlag_Set(seal->flag);',code)
  self.assertIn('if (wrongPair || !GameFlag_Get(FLAG_SOL_SANCTUM_CENTER_STATUE_MOVED))',code)
  for check in ('COPY_CELLS(seal->stairs[0])','COPY_CELLS(seal->stairs[1])','COPY_CELLS(seal->stairs[2])','Actor_SetPositionAndCommit(seal->actorId, seal->actorX, seal->actorZ)','GameFlag_Clear(seal->flag)','MsgWeyardSanctumSealRejected'):
   self.assertIn(check,code)
if __name__=='__main__':unittest.main()
