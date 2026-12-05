"""Exact-source conditional Sarah follow-up; no emulator claim."""
import unittest
from test_pass295_continuity import section,run_c,SC
class Campaign(unittest.TestCase):
 def test_sarah_once_only_when_trace_shared(self):
  code=section('lalivero.c','  if (GameFlag_Get(FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED) &&','  if (GameFlag_Get(FLAG_MOURNHOLLOW_CLERK_COMPARED) &&')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED,FLAG_WEYARD_SARAH_UPPER_TRACE_FOLLOWUP,ACTOR_LALIVERO_SARAH,MsgWeyardSarahStrapFollowup,MsgWeyardSarahStrapIsaac,MsgWeyardSarahStrapReply};
static int f[2],n,logbuf[3];static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
#define SARAH_SAYS(a,m) do{assert((a)==ACTOR_LALIVERO_SARAH);logbuf[n++]=(m);}while(0)
#define SARAH_ISAAC_SAYS(m) do{logbuf[n++]=(m);}while(0)
static void scene(void){\n'''+code+'''}
int main(void){scene();assert(!n&&!f[1]);f[0]=1;scene();assert(n==3&&f[1]&&logbuf[0]==MsgWeyardSarahStrapFollowup&&logbuf[1]==MsgWeyardSarahStrapIsaac&&logbuf[2]==MsgWeyardSarahStrapReply);scene();assert(n==3);return 0;}
''')
 def test_goma_evidence_follows_actual_move(self):
  code=section('goma_cave_stream.c','static void GomaCaveBridge_CrateMoved(void)','static void GomaCaveBridge_DebrisHint')
  self.assertLess(code.index('crate->x.fixed == PIXELS(392)'),code.index('GameFlag_Set(FLAG_WEYARD_GOMA_CARGO_SEEN)'))
  self.assertLess(code.index('GameFlag_Clear(FLAG_WEYARD_GOMA_DEBRIS_PENDING)'),code.index('GameFlag_Set(FLAG_WEYARD_GOMA_CARGO_SEEN)'))
