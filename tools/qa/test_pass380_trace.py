"""Late Tolbi evidence: actual event body, all flag combinations and once-only delivery."""
import unittest
from test_pass295_continuity import section,run_c,SC
class LateTrace(unittest.TestCase):
 def test_late_delivery(self):
  code=section('tolbi.c','static void Tolbi_SarahUpperTrace(void)','/// Sarah in Tolbi, her third fight')
  run_c('''#include <assert.h>
#include <string.h>
enum{FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED,FLAG_LAMAKAN_UPPER_TRACE_RECORDED,FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED,ACTOR_TOLBI_SARAH,MsgWeyardSarahUpperTrace,MsgWeyardSarahUpperTraceReply};
static int f[3],n,logbuf[2];static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
#define SARAH_ISAAC_SAYS(m) do{assert(n==0);logbuf[n++]=(m);}while(0)
#define SARAH_SAYS(a,m) do{assert((a)==ACTOR_TOLBI_SARAH&&n==1);logbuf[n++]=(m);}while(0)
'''+code+'''
int main(void){for(int survey=0;survey<2;survey++)for(int trace=0;trace<2;trace++)for(int prior=0;prior<2;prior++){
 f[0]=survey;f[1]=trace;f[2]=prior;n=0;int deliver=survey&&trace&&!prior;
 Tolbi_SarahUpperTrace();assert(n==2*deliver&&f[2]==(prior||deliver));if(deliver){assert(logbuf[0]==MsgWeyardSarahUpperTrace&&logbuf[1]==MsgWeyardSarahUpperTraceReply);}Tolbi_SarahUpperTrace();assert(n==2*deliver);
 }return 0;}
''')
 def test_delivery_precedes_all_optional_returns(self):
  s=section('tolbi.c','static void Tolbi_TalkToSarah(void)','// Optional direct manipulation')
  self.assertLess(s.index('Tolbi_SarahUpperTrace();'),s.index('if (Tolbi_SarahListFollowup())'))
  self.assertLess(s.index('Tolbi_SarahUpperTrace();'),s.index('SARAH_START_BATTLE'))
