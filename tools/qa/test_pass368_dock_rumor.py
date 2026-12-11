"""Exercise the two-source inquiry, preserving all prior dock interactions."""
import re, unittest
from test_pass295_continuity import ROOT, SC, section, run_c

class DockRumor(unittest.TestCase):
 def test_two_sources_either_order_and_no_repeat(self):
  code=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_CheckJennaRumor(s32 actor) {','/// Tolbi Docks: a man on the docks has heard')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_PARTY_LEADER,ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP,ACTOR_MAN_DONE_SAILING};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[256],msg,n,closed;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v);n++;
 if(msg==MsgWeyardDockRumorClosed){assert(a==ACTOR_PARTY_LEADER);closed++;}
 if(msg==MsgWeyardDockRumorSource)assert(a==ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP);
 if(msg==MsgWeyardDockRumorWitness)assert(a==ACTOR_MAN_DONE_SAILING);
 if(msg==MsgWeyardDockRumorAsk)assert(a==ACTOR_PARTY_LEADER);}
'''+code+'''
int main(void){for(int decided=0;decided<2;decided++)for(int first=1;first<=2;first++)for(int mask=0;mask<4;mask++){
 memset(f,0,sizeof(f));n=closed=0;f[FLAG_WEYARD_CAMPAIGN_SEARCH_DECIDED]=decided;
 f[FLAG_WEYARD_DOCK_RUMOR_SOURCE]=mask&1;f[FLAG_WEYARD_DOCK_RUMOR_WITNESS]=!!(mask&2);
 int before=f[FLAG_WEYARD_DOCK_RUMOR_SOURCE]+f[FLAG_WEYARD_DOCK_RUMOR_WITNESS];
 KalayTolbiDocks_CheckJennaRumor(first);KalayTolbiDocks_CheckJennaRumor(first);
 assert(closed==(decided&&before==1&&!(mask&(1<<(first-1)))));
 KalayTolbiDocks_CheckJennaRumor(3-first);KalayTolbiDocks_CheckJennaRumor(3-first);
 assert(n==decided*(2*(2-before)+(before<2)));assert(closed==(decided&&before<2));
 assert(f[FLAG_WEYARD_DOCK_RUMOR_SOURCE]==(decided||!!(mask&1)));assert(f[FLAG_WEYARD_DOCK_RUMOR_WITNESS]==(decided||!!(mask&2)));
}return 0;}
''')
 def test_sarah_and_crossing_preserved(self):
  s=(SC/'kalay_tolbi_docks.c').read_text();self.assertEqual(s.count('KalayTolbiDocks_CrossingRecordReaction();\n  KalayTolbiDocks_CheckJennaRumor'),2)
  for table in ('gKalayTolbiDocks_TolbiTriggers[]','gKalayTolbiDocks_TolbiTriggersStranded[]'):
   part=s[s.index('struct Trigger '+table):];part=part[:part.index('{ TRIGGERS_END }')];self.assertLess(part.index('EVENT(KalayTolbiDocks_SarahListWitness)'),part.index('EVENT(KalayTolbiDocks_RumorSailor)'))
  scene=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_SarahListWitness(void) {','static void KalayTolbiDocks_RumorSailor(void) {');self.assertIn('GameFlag_Set(FLAG_WEYARD_SARAH_LIST_VERIFIED);',scene);self.assertIn('KalayTolbiDocks_CheckJennaRumor(ACTOR_MAN_DONE_SAILING);',scene)
  gate=(SC/'suhalla_gate.c').read_text();self.assertIn('if (GameFlag_Get(FLAG_WEYARD_DOCK_RUMOR_SOURCE) &&\n        GameFlag_Get(FLAG_WEYARD_DOCK_RUMOR_WITNESS))',gate)
if __name__=='__main__':unittest.main()
