"""Exact-source host guards for reversible statue choice and the Kegare coda."""
import unittest
from test_pass295_continuity import section, run_c, SC

class Pass356(unittest.TestCase):
 def test_statue_revisit_choice(self):
  code=section('venus_lighthouse.c','  if (!!GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_FIRST_PATH) !=','  PaletteFade_ApplySource(PALETTE_TINT_NONE, PALETTES_ALL);')
  run_c('''#include <assert.h>
enum{FLAG_VENUS_LIGHTHOUSE_FIRST_PATH,FLAG_VENUS_LIGHTHOUSE_SECOND_PATH};
enum{MsgWeyardVenusSwitchSecond=2,MsgWeyardVenusSwitchFirst,MsgVenusStatueSpeaksIsaacSoulYe,MsgWeyardVenusPathChoice,ACTOR_PARTY_LEADER};
static int f[2],msg,answer,end,initial,asks;
static struct{int busy;} w,*work=&w;
static int GameFlag_Get(int x){return f[x];}
static void Event_SetMessageId(int m){msg=m;}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_PARTY_LEADER&&v==1);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&v==1);asks++;return answer;}
static void Event_End(void){end++;}
static void FieldMessage_Show(int m,int v){assert(m==MsgVenusStatueSpeaksIsaacSoulYe&&v==1);initial++;}
static void choose(int *result){int first=-1;\n'''+code+'''
*result=first;}
int main(void){for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(answer=0;answer<2;answer++){
 int r=-1;f[0]=a;f[1]=b;work->busy=1;msg=end=initial=asks=0;choose(&r);
 assert(asks==1&&f[0]==a&&f[1]==b);
 if(a==b){assert(initial==1&&msg==MsgWeyardVenusPathChoice&&r==!answer&&!end&&work->busy);}
 else {assert(!initial&&msg==(a?MsgWeyardVenusSwitchSecond:MsgWeyardVenusSwitchFirst));
 if(answer)assert(r==-1&&end==1&&!work->busy);else assert(r==!a&&!end&&work->busy);}
}return 0;}
''')
 def test_guard_after_crew_and_without_warning(self):
  t=(SC/'kalay.c').read_text();self.assertIn('IF_FLAG_SET(FLAG_SURVEY_GOLEM_BEATEN), EVENT(Kalay_ReportSurveyGuardian)',t)
  code=section('kalay.c','static void Kalay_RelaySurveyGuardian(s32 guard) {','static void Kalay_SurveyGuardFollowup(void) {')
  self.assertIn('FLAG_SURVEY_CREW_TOOLS_RETURNED',code);self.assertIn('MsgWeyardSurveyCrewClosed',code)
 def test_survey_guard_shared_report(self):
  code=section('kalay.c','static void Kalay_RelaySurveyGuardian(s32 guard) {','static void Kalay_ReportSurveyGuardian(void) {')
  run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_SURVEY_GOLEM_BEATEN,FLAG_SURVEY_GUARDIAN_REPORTED,FLAG_SURVEY_CREW_TOOLS_RETURNED,FLAG_SURVEY_ANCIENT_WARNING_READ,MsgWeyardSurveyCrewClosed,MsgSurveyGuardianRepeat,MsgSurveyGuardianIsaac,MsgSurveyGuardianDirectReport,MsgSurveyGuardianSoldier,ACTOR_PARTY_LEADER};
static int f[4], count, messages[4], actors[4];
static int GameFlag_Get(int flag){return f[flag];}
static void GameFlag_Set(int flag){f[flag]=1;}
static void Kalay_PairSay(int msg,int actor){messages[count]=msg;actors[count++]=actor;}
'''+code+'''
int main(void){for(int won=0;won<2;won++)for(int warning=0;warning<2;warning++){
 f[0]=won;f[1]=0;f[2]=0;f[3]=warning;count=0;Kalay_RelaySurveyGuardian(20);
 assert(f[1]==won&&count==2*won);
 if(won){assert(messages[0]==(warning?MsgSurveyGuardianIsaac:MsgSurveyGuardianDirectReport)&&actors[0]==ACTOR_PARTY_LEADER&&messages[1]==MsgSurveyGuardianSoldier&&actors[1]==20);
 count=0;Kalay_RelaySurveyGuardian(21);assert(count==1&&messages[0]==MsgSurveyGuardianRepeat&&actors[0]==21);
 f[2]=1;count=0;Kalay_RelaySurveyGuardian(20);assert(count==1&&messages[0]==MsgWeyardSurveyCrewClosed);}
}return 0;}
''')
  t=(SC/'kalay.c').read_text();self.assertIn('Kalay_RelaySurveyGuardian(ACTOR_TUNNEL_GUARD);',t);self.assertIn('Kalay_RelaySurveyGuardian(ACTOR_SOLDIER_PROTECTING_THE_PEACE);',t)
 def test_kegare_coda_witness_only(self):
  code=section('lalivero.c','  if (GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)) {\n    Event_SetMessageId(MsgWeyardKegareAfterIsaac);','  Event_End();')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_KEGARE_LALIVERO_TRUST,FLAG_WEYARD_ALTIN_MEDICINE_REPLACED,ACTOR_PARTY_LEADER,ACTOR_MIA,MsgWeyardKegareAfterIsaac,MsgWeyardKegareAfterMia,MsgWeyardKegareAfterIsaacReply,MsgWeyardKegareAfterMiaReply,MsgWeyardKegareRestoredAfterIsaac,MsgWeyardKegareRestoredAfterMia};
static int flag,restitution,count,msg;
static int GameFlag_Get(int f){assert(f==FLAG_WEYARD_KEGARE_LALIVERO_TRUST||f==FLAG_WEYARD_ALTIN_MEDICINE_REPLACED);return f==FLAG_WEYARD_KEGARE_LALIVERO_TRUST?flag:restitution;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int f,int w){assert(!f&&w==20);assert(a==(count%2?ACTOR_MIA:ACTOR_PARTY_LEADER));assert(msg==(flag?MsgWeyardKegareAfterIsaac:MsgWeyardKegareRestoredAfterIsaac)+count);count++;}
static void coda(void){\n'''+code+'''}
int main(void){for(flag=0;flag<2;flag++)for(restitution=0;restitution<2;restitution++){count=0;coda();assert(count==(flag?4:restitution?2:0));}return 0;}
''')
if __name__=='__main__':unittest.main()
