"""Exact-source engine doubles for survey evidence and voluntary disclosure."""
import re,unittest
from test_pass295_continuity import section,run_c,SC

class SurveyEvidence(unittest.TestCase):
 def test_independent_record_order(self):
  code=section('survey_excavation_scene.inc','static void SurveyExcavation_CompareRecords(void) {','/* The worker only returns')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static struct{int instructionsMsg,openedFlag;}sSurveyWinch={100,31};
static int f[32],depth,compare,intake,notice;
static int SurveyWinch_ConfigValid(void *c){return c==&sSurveyWinch;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(!depth++);}static void Event_End(void){assert(depth--==1);}
static void FieldMessage_Show(int m,int v){assert(v==1);compare+=m==MsgWeyardSurveyChannelComparison;intake+=m==MsgWeyardSurveyIntakeRecord;notice+=m==MsgSurveyDownstreamRecord;}
'''+code+'''
int main(void){for(int witness=0;witness<2;witness++)for(int reverse=0;reverse<2;reverse++)for(int opened=0;opened<2;opened++){
 memset(f,0,sizeof(f));compare=intake=notice=0;f[FLAG_WEYARD_FRAGMENT_WITNESSED]=witness;f[31]=opened;
 if(reverse){SurveyExcavation_Notice();assert(!compare);SurveyExcavation_Supplies();}else{SurveyExcavation_Supplies();assert(!compare);SurveyExcavation_Notice();}
 assert(compare==witness*opened&&intake==witness&&notice==opened&&f[FLAG_WEYARD_SURVEY_CHANNEL_COMPARED]==witness*opened);
 SurveyExcavation_Supplies();SurveyExcavation_Notice();assert(compare==witness*opened&&intake==witness&&!depth);
 }return 0;}
''')
 def test_disclosure_requires_affirmative_choice(self):
  code=section('venus_lighthouse.c','  // Give the player agency over sharing','  Event_SetMessageId(MsgDarkMystery12);')
  heart=section('suhalla_desert.c','  // Isaac can offer the physical survey findings','  Event_SetMessageId(MsgDarkHeartIsaacReady);')
  rift=section('umbral_rift.c','  if (GameFlag_Get(FLAG_WEYARD_SURVEY_EVIDENCE_SHARED)) {','  UmbralRift_Say(MsgDarkRiftPre020')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code+heart+rift)))
  run_c('''#include <assert.h>
enum{ACTOR_PARTY_LEADER,ACTOR_RIFT_MYSTERY};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[32],msg,no,choices,isaac,mystery,h,ri;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v&&msg==MsgWeyardSurveyMysteryChoice);choices++;}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);return no;}
static void VenusLighthouse_IsaacAnswers(void){assert(msg==MsgWeyardSurveyMysteryEvidence);isaac++;}
static void VenusLighthouse_MysterySays(void){assert(msg==MsgWeyardSurveyMysteryReply);mystery++;}
#define SPEAKER_WINDOW_BOTTOM_BAND 0xc000
static void Event_ShowMessageThenWait(int a,int b,int c){assert(a==(ACTOR_PARTY_LEADER|0xc000)&&!b&&c==2&&msg==MsgWeyardSurveyHeartEvidence);h++;}
static void SuhallaDesert_HeartSays(int framing){assert(framing==0xc000);assert(msg==MsgWeyardSurveyHeartReply);h++;}
static void UmbralRift_Say(int m,int a){assert((ri==0&&a==ACTOR_PARTY_LEADER&&m==MsgWeyardSurveyRiftIsaac)||(ri==1&&a==ACTOR_RIFT_MYSTERY&&m==MsgWeyardSurveyRiftReply));ri++;}
'''+ 'static void disclose(void){\n'+code+'}\nstatic void heart(void){\n'+heart+'}\nstatic void rift(void){\n'+rift+'}\n'+'''
int main(void){for(int compared=0;compared<2;compared++)for(int shared=0;shared<2;shared++)for(no=0;no<2;no++)for(int returned=0;returned<2;returned++){
 f[FLAG_WEYARD_SURVEY_CHANNEL_COMPARED]=compared;f[FLAG_WEYARD_SURVEY_EVIDENCE_SHARED]=shared;f[FLAG_WEYARD_HEART_RETURN]=returned;choices=isaac=mystery=h=ri=0;
 disclose();assert(choices==(compared&&!shared));assert(isaac==(compared&&!shared&&!no)&&isaac==mystery);assert(f[FLAG_WEYARD_SURVEY_EVIDENCE_SHARED]==(shared||(compared&&!no)));
 heart();assert(h==2*compared*returned);rift();assert(ri==2*f[FLAG_WEYARD_SURVEY_EVIDENCE_SHARED]);
 }return 0;}
''')
