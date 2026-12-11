"""Exercise archive report choice, repeat and return independently of the escort."""
import re, unittest
from test_pass295_continuity import SC,section,run_c

class Pass370(unittest.TestCase):
 def test_report_and_repeat(self):
  code=section('gaol.c','static void DepotArchiveReport(void) {','static void DepotGaolEscort(void) {')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)',code)))
  run_c('''#include <assert.h>\n#include <string.h>\nenum{'''+','.join(ids)+'''};
static int f[32], choice, started, ended, escorts, clerks, asks, said, msg;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){started++;}static void Event_End(void){ended++;}
static void DepotGaolEscort(void){assert(started==ended);escorts++;}
static void DepotClerk(void){clerks++;}
static void BlackmereSay(int a,int m){assert(a==ACTOR_PARTY_LEADER||a==ACTOR_FIRST_PLACED);said++;msg=m;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_FIRST_PLACED&&!v&&msg==MsgWeyardGaolReportChoice);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asks++;return choice;}
'''+code+'''
int main(void){for(int compared=0;compared<2;compared++)for(int read=0;read<2;read++)for(int shared=0;shared<2;shared++)for(choice=0;choice<2;choice++){
 memset(f,0,sizeof(f));started=ended=escorts=clerks=asks=said=msg=0;
 f[FLAG_BLACKMERE_DEPOT_COMPARED]=compared; f[FLAG_GAOL_ARCHIVE_READ]=read; f[FLAG_GAOL_REPORT_SHARED]=shared;
 DepotArchiveReport();assert(started==ended);assert(clerks==!compared);
 int eligible=compared&&read&&!shared;
 assert(asks==eligible);assert(said==2*eligible);assert(f[FLAG_GAOL_REPORT_SHARED]==(shared||(eligible&&!choice)));
 assert(escorts==(compared&&(!eligible||choice)));
 if(eligible&&!choice){DepotArchiveReport();assert(asks==1&&escorts==1&&f[FLAG_GAOL_REPORT_SHARED]);}
 if(eligible&&choice){choice=0;DepotArchiveReport();assert(f[FLAG_GAOL_REPORT_SHARED]&&asks==2&&escorts==1);choice=1;}
 }return 0;}
''')
 def test_triggers(self):
  s=(SC/'gaol.c').read_text(); t=s[s.index('static const struct Trigger depotTriggers[]'):s.index('/* Resident supplies:')]
  self.assertLess(t.index('EVENT(DepotArchiveReport)'),t.index('EVENT(DepotGaolEscort)'))
  self.assertLess(t.index('MSGNO(MsgWeyardGaolReportMind)'),t.index('MSGNO(MsgWeyardBlackmereDepotMind)'))
  self.assertIn('IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),EVENT(DepotArchiveReport)',t)
if __name__=='__main__':unittest.main()
