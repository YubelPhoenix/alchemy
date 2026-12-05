"""Independent written-report route and downstream fragment-choice dialogue."""
import re, unittest
from test_pass295_continuity import section, run_c, SC

class KalayEvidence(unittest.TestCase):
    def test_report_independent_of_heart_return(self):
        code = section('kalay.c', 'static s32 Kalay_SurveyReportAvailable(void) {', '/* A separate report about the guardian')
        ids = sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)', code)))
        run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
'''+'enum{'+','.join(ids)+'};\n'+'''
static int f[64], last, no, choices, lines;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void Kalay_PairSay(int m,int a){(void)a;last=m;lines++;}
static void Event_SetMessageId(int m){last=m;}
static void FieldMessage_ShowAtActor(int a,int v){assert(a==ACTOR_TUNNEL_GUARD&&!v);assert(last==MsgWeyardSurveyReportChoice);choices++;}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);return no;}
static void Actor_SetAnimationAndWait(int a,int v){assert(a==ACTOR_SECOND_PALACE_GUARD&&v==1);}
#define ANIM_NOD 1
'''+code+'''
int main(void){
 for(int mask=0;mask<16;mask++){
 memset(f,0,sizeof(f)); choices=lines=0;
 f[FLAG_WEYARD_SURVEY_RECORD_READ]=!!(mask&1);f[FLAG_SURVEY_WINCH_OPEN]=!!(mask&2);
 f[FLAG_WEYARD_TUNNEL_SURVEY]=!!(mask&4);f[FLAG_WEYARD_PAIR_SURVEY]=!!(mask&8);
 assert(!!Kalay_SurveyReportAvailable()==(mask==15));
 no=1;Kalay_OfferSurveyReport();assert(choices==(mask==15));assert(!f[FLAG_WEYARD_SURVEY_REPORT_ACCEPTED]);
 Kalay_DeliverSurveyReport();assert(!f[FLAG_WEYARD_SURVEY_REPORT_DELIVERED]);
 no=0;Kalay_OfferSurveyReport();assert(f[FLAG_WEYARD_SURVEY_REPORT_ACCEPTED]==(mask==15));
 Kalay_DeliverSurveyReport();assert(f[FLAG_WEYARD_SURVEY_REPORT_DELIVERED]==(mask==15));
 Kalay_DeliverSurveyReport();if(mask==15)assert(last==MsgWeyardSurveyReportPalaceRepeat);
 Kalay_OfferSurveyReport();if(mask==15)assert(last==MsgWeyardSurveyReportClosed);
 assert(choices==2*(mask==15));
 }return 0;}
''')
    def test_venus_fragment_choice(self):
        code = section('venus_lighthouse.c','  // Both of us witnessed the fragment inquiry.', '  // Give the player agency over sharing')
        ids = sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)', code)))
        run_c('''#include <assert.h>
'''+'enum{'+','.join(ids)+'};\n'+'''
static int f[2],msg,isaac,mystery,im,mm;
static int GameFlag_Get(int x){return f[x];}
static void Event_SetMessageId(int m){msg=m;}
static void VenusLighthouse_IsaacAnswers(void){isaac++;im=msg;}
static void VenusLighthouse_MysterySays(void){mystery++;mm=msg;}
static void callback(void){
'''+code+'''}
int main(void){for(int done=0;done<2;done++)for(int copy=0;copy<2;copy++){
 f[FLAG_WEYARD_FRAGMENT_INQUIRY_DONE]=done;f[FLAG_WEYARD_FRAGMENT_PUBLIC_COPY]=copy;
 isaac=mystery=0;callback();assert(isaac==done&&mystery==done);
 if(done){assert(im==(copy?MsgWeyardFragmentVenusCopyIsaac:MsgWeyardFragmentVenusPrivateIsaac));assert(mm==(copy?MsgWeyardFragmentVenusCopyReply:MsgWeyardFragmentVenusPrivateReply));}
 }return 0;}
''')
    def test_altin_return_contract(self):
        src=(SC/'altin_peak.c').read_text()
        self.assertIn('ENTRANCE_AFTER_FLOOD_GUARD = 96, ENTRANCE_AFTER_BATTLE = 99',src)
        self.assertIn('frozen ? ENTRANCE_AFTER_BATTLE : ENTRANCE_AFTER_FLOOD_GUARD',src)
        self.assertIn('if (gSaveBlock.entrance == ENTRANCE_AFTER_FLOOD_GUARD)\n    return gSaveBlock.sequenceResult == 2;',src)
        runner=(SC.parents[3]/'tools/ashfall_devkit/runner/field_battle.py').read_text()
        block=runner.split("'altin-flood-victory': dict(",1)[1].split("'altin-flood-defeat'",1)[0]
        self.assertIn('sequence_result=2',block);self.assertIn('entrance=96',block)

if __name__=='__main__': unittest.main()
