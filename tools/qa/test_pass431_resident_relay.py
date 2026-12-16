"""Exact-source host guards for the anonymous Blackmere/Sarah relay."""
import re, unittest
from test_pass295_continuity import section, run_c, SC

class ResidentRelay(unittest.TestCase):
 def test_sarah_once_and_only_after_consent(self):
  code=section('lalivero.c','static void Lalivero_SarahGaolReport(void)','static void Lalivero_TalkToSarah(void)')
  run_c('''#include <assert.h>
enum{FLAG_GAOL_REPORT_SHARED,FLAG_WEYARD_SARAH_GAOL_SHARED,ACTOR_LALIVERO_SARAH,MsgWeyardSarahGaolReportIsaac,MsgWeyardSarahGaolReportSarah,MsgWeyardSarahGaolReportPlan};
static int f[2], n, logbuf[3];
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){assert(x==FLAG_WEYARD_SARAH_GAOL_SHARED && n==3); f[x]=1;}
#define SARAH_ISAAC_SAYS(m) do{assert(n==0);logbuf[n++]=(m);}while(0)
#define SARAH_SAYS(a,m) do{assert((a)==ACTOR_LALIVERO_SARAH&&n>0&&n<3);logbuf[n++]=(m);}while(0)
'''+code+'''
int main(void){for(int shared=0;shared<2;shared++)for(int prior=0;prior<2;prior++){
 f[0]=shared;f[1]=prior;n=0;int deliver=shared&&!prior;
 Lalivero_SarahGaolReport();assert(n==3*deliver&&f[0]==shared&&f[1]==(prior||deliver));
 if(deliver){assert(logbuf[0]==MsgWeyardSarahGaolReportIsaac&&logbuf[1]==MsgWeyardSarahGaolReportSarah&&logbuf[2]==MsgWeyardSarahGaolReportPlan);}
 Lalivero_SarahGaolReport();assert(n==3*deliver);
 }return 0;}
''')
 def test_resident_priorities(self):
  s=section('gaol.c','static const struct Trigger familyhomeTriggers[]','/* BlackmereWorkshop:')
  for trigger, suffix in [('TRIGGER_TALK','Talk'),('PSYNERGY_ON_ACTOR(ABILITY_MIND_READ)','Mind')]:
   rows=[l for l in s.splitlines() if l.strip().startswith('{'+trigger+',')]
   self.assertEqual(len(rows),3)
   for row,flag,msg in zip(rows,['IF_FLAG_SET(FLAG_OSSUARY_IMPRESSIONS_SHARED)','IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED)','CONDITION_ALWAYS'],['Marks','Report','Home']):
    self.assertIn(flag,row);self.assertIn('MSGNO(MsgWeyardBlackmereFamily'+msg+suffix+')',row)
  self.assertIn('{TRIGGER_EXIT,1,CONDITION_ALWAYS,1}',s)
if __name__=='__main__':unittest.main()
