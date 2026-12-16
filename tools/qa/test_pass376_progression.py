"""Pass 376: exact-source tests for discovery before quest acceptance."""
import unittest,re
from test_pass295_continuity import SC,section,run_c

class Pass376(unittest.TestCase):
 def test_tool_recovery(self):
  code=section('survey_excavation_scene.inc','static void SurveyExcavation_SearchTools(void) {','static const struct ActorTemplate sSurveyExcavationActors')
  syms=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
typedef int s32; enum{SURVEY_ACTOR_RETURNED_WORKER, MESSAGE_ARGUMENT_NUMBER, FIELD_MESSAGE_ZOOM};
'''+ 'enum{'+','.join(syms)+'};\n'+'''
static int f[32],msg,depth;
static struct{int coins;}gSaveBlock;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static void FieldMessage_Show(int m,int v){msg=m;}
static void Event_SetMessageId(int m){msg=m;}static void Event_ShowMessageAndWait(int a,int v){assert(a==SURVEY_ACTOR_RETURNED_WORKER&&!v);}
static int Party_AdjustCoins(int n){return gSaveBlock.coins+=n;}static void MessageArgument_Push(int n,int a){assert(n==40&&a==MESSAGE_ARGUMENT_NUMBER);}
'''+code+'''
int main(void){
for(int report=0;report<2;report++){
 for(int i=0;i<32;i++){f[i]=0;}gSaveBlock.coins=100;
 f[FLAG_SURVEY_GUARDIAN_REPORTED]=report;SurveyExcavation_SearchTools();assert(f[FLAG_SURVEY_CREW_TOOLS_FOUND]&&msg==MsgSurveyCrewCrateFind&&!f[FLAG_SURVEY_CREW_TOOLS_RETURNED]&&gSaveBlock.coins==100);
 SurveyExcavation_SearchTools();assert(msg==MsgSurveyCrewCrateTaken&&gSaveBlock.coins==100);
 if(!report){SurveyExcavation_TalkWorker();assert(!f[FLAG_SURVEY_CREW_TOOLS_RETURNED]&&gSaveBlock.coins==100);f[FLAG_SURVEY_GUARDIAN_REPORTED]=1;}
 SurveyExcavation_TalkWorker();assert(f[FLAG_SURVEY_CREW_TOOLS_RETURNED]&&gSaveBlock.coins==140);
 SurveyExcavation_SearchTools();assert(msg==MsgSurveyCrewCrateEmpty);SurveyExcavation_TalkWorker();assert(msg==MsgSurveyCrewAfter&&gSaveBlock.coins==140&&!depth);
}return 0;}
''')
  self.assertIn('TRIGGER_TALK,SURVEY_ACTOR_CRATES,CONDITION_ALWAYS,EVENT(SurveyExcavation_SearchTools)',(SC/'survey_excavation_scene.inc').read_text())
 def test_unpaid_office_option(self):
  code=section('kalay_tolbi_docks.c','    /* The office record is public evidence','    Event_SetMessageId(MsgKalayLookingForTickets);')
  pred=section('kalay_tolbi_docks.c','static s32 KalayTolbiDocks_ManifestInvestigationOpen(void) {','static s32 KalayTolbiDocks_ManifestRequired(void)')
  run_c('''#include <assert.h>
typedef int s32;enum{FLAG_KALAY_COLOSSO_TOUR_LEFT,FLAG_KALAY_DOCKS_TICKET_HANDED_OVER,FLAG_WEYARD_DOCK_MANIFEST_WORKER,ACTOR_SELLING_TICKETS,ACTOR_PARTY_LEADER,MsgWeyardDockOfficeChoice};
static int f[3],prompts,ledger,buy,choice,depth;
static int GameFlag_Get(int x){return f[x];}static void Event_SetMessageId(int m){assert(m==MsgWeyardDockOfficeChoice);}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_SELLING_TICKETS&&!v);prompts++;}static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);return choice;}
static void Event_End(void){assert(depth--==1);}static void KalayTolbiDocks_ManifestLedger(void){assert(!depth);ledger++;f[FLAG_WEYARD_DOCK_MANIFEST_WORKER]=1;}
'''+pred+'''static void unpaid(void){depth=1;'''+code+'''buy++;Event_End();}
int main(void){for(int tour=0;tour<2;tour++)for(int boarded=0;boarded<2;boarded++)for(int seen=0;seen<2;seen++)for(choice=0;choice<2;choice++){
 f[0]=tour;f[1]=boarded;f[2]=seen;prompts=ledger=buy=0;unpaid();int eligible=tour&&!boarded&&!seen;assert(prompts==eligible&&ledger==(eligible&&!choice)&&buy==!(eligible&&!choice)&&!depth);
}return 0;}
''')
