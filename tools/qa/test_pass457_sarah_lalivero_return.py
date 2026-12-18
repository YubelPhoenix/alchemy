"""Execute Sarah's exact Lalivero event across a first visit, refusal and late evidence."""
import re
from test_pass295_continuity import ROOT, run_c, section


def test_first_visit_return_and_late_evidence():
    body=section('lalivero.c','static void Lalivero_SarahReunionReport(void)', 'static s32 Lalivero_KegareActor(void)')
    flags=sorted(set(re.findall(r'FLAG_\w+',body)))
    msgs=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{'''+','.join(flags)+''',FLAG_COUNT};
enum{'''+','.join(msgs)+''',MSG_COUNT};
enum{ACTOR_PARTY_LEADER,ACTOR_LALIVERO_SARAH,SceneId_Lalivero};
static int f[FLAG_COUNT],seen[MSG_COUNT],answer,battles,depth,offers,current;
static int GameFlag_Get(int flag){return f[flag];}
static void GameFlag_Set(int flag){f[flag]=1;}
static void GameFlag_Clear(int flag){f[flag]=0;}
static void Event_Start(void){depth++;}
static void Event_End(void){depth--;}
static void Actor_FaceActor(int a,int b,int frames){assert(a==ACTOR_LALIVERO_SARAH&&b==ACTOR_PARTY_LEADER&&frames==0);}
static void Event_WaitFrames(int frames){assert(frames==8);}
#define SARAH_SCENE_FRAME() ((void)0)
#define SPEAKER_WINDOW_BOTTOM_BAND 0x300
#define SPEAKER_PORTRAIT_RIGHT 0x400
#define SARAH_SAYS(a,m) (assert((a)==ACTOR_LALIVERO_SARAH),seen[m]++)
#define SARAH_ISAAC_SAYS(m) (seen[m]++)
#define SARAH_START_BATTLE(stage,scene) (assert((stage)==3&&(scene)==SceneId_Lalivero),battles++)
static void Event_SetMessageId(int m){current=m;}
static void Event_ShowMessageAndWait(int a,int x){assert(depth==1&&!x);assert(a==(ACTOR_PARTY_LEADER|SPEAKER_WINDOW_BOTTOM_BAND)||a==(ACTOR_LALIVERO_SARAH|SPEAKER_WINDOW_BOTTOM_BAND|SPEAKER_PORTRAIT_RIGHT));seen[current]++;}
static void FieldMessage_ShowAtActor(int a,int x){assert(a==(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND)&&current==MsgWeyardSarahSparChoice);}
static int Event_AskYesNoWithActorAnimation(int a,int x){assert(a==ACTOR_PARTY_LEADER);offers++;return answer;}
'''+body+'''
static void clear(void){memset(seen,0,sizeof(seen));}
int main(void){
for(int initial=0;initial<2;initial++)for(int late=0;late<16;late++){
 memset(f,0,sizeof(f));clear();offers=battles=0;answer=1;
 f[FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED]=1;
 f[FLAG_WEYARD_SARAH_VENUS_FALL_SHARED]=initial;
 Lalivero_TalkToSarah();assert(!depth&&offers==1&&!battles);
 assert(f[FLAG_WEYARD_SARAH_VENUS_FALL_SHARED]);
 assert(seen[MsgWeyardSarahFelixWitness]==!initial&&seen[MsgWeyardSarahFelixReply]==!initial);
 assert(seen[MsgDarkSarahLaliveroGreet]==!initial&&seen[MsgWeyardSarahLaliveroHome]==!initial);
 assert(seen[MsgWeyardSarahSearchBoats]==!initial&&seen[MsgDarkSarahLaliveroChallenge]==!initial);
 assert(seen[MsgWeyardSarahLaliveroReturn]==initial&&seen[MsgWeyardSarahLaliveroRetrySpar]==initial);
 assert(seen[MsgWeyardSarahLaliveroDefer]==1);
 f[FLAG_GAOL_REPORT_SHARED]=late&1;f[FLAG_WEYARD_MOGALL_RECORD_READ]=(late>>1)&1;f[FLAG_WEYARD_MOGALL_RESCUE_DONE]=(late>>1)&1;
 f[FLAG_WEYARD_SARAH_TRAVELER_REUNITED]=(late>>2)&1;
 f[FLAG_WEYARD_MOGALL_ESCORT_DONE]=(late>>3)&1;
 clear();Lalivero_TalkToSarah();assert(!depth&&offers==2&&!battles);
 assert(!seen[MsgDarkSarahLaliveroGreet]&&!seen[MsgWeyardSarahFelixWitness]&&!seen[MsgWeyardSarahSearchBoats]);
 assert(seen[MsgWeyardSarahLaliveroRetrySpar]&&seen[MsgWeyardSarahLaliveroReturn]);
 assert(seen[MsgWeyardSarahGaolReportIsaac]==!!(late&1));
 assert(seen[MsgWeyardMogallRescueSarahIsaac]==!!(late&2));
 assert(seen[MsgWeyardSarahReunionReportIsaac]==!!(late&4));
 assert(seen[MsgSarahEscortIsaac]==!!(late&8)&&seen[MsgSarahEscortLateReply]==!!(late&8));
 assert(f[FLAG_WEYARD_SARAH_ESCORT_SHARED]==!!(late&8));
 assert(f[FLAG_WEYARD_SARAH_GAOL_SHARED]==!!(late&1)&&f[FLAG_WEYARD_SARAH_RESCUE_SHARED]==!!(late&2)&&f[FLAG_WEYARD_SARAH_REUNION_REPORTED]==!!(late&4));
 clear();answer=0;Lalivero_TalkToSarah();assert(!depth&&offers==3&&battles==1);
 assert(!seen[MsgWeyardSarahGaolReportIsaac]&&!seen[MsgWeyardMogallRescueSarahIsaac]&&!seen[MsgWeyardSarahReunionReportIsaac]&&!seen[MsgSarahEscortIsaac]&&!seen[MsgSarahEscortLateReply]);
}
memset(f,0,sizeof(f));clear();answer=1;Lalivero_TalkToSarah();assert(!f[FLAG_WEYARD_SARAH_VENUS_FALL_SHARED]&&!seen[MsgWeyardSarahFelixWitness]&&!seen[MsgWeyardSarahVenusFallReport]);
for(int earned=0;earned<2;earned++)for(int relayed=0;relayed<2;relayed++)for(int returning=0;returning<2;returning++){
 memset(f,0,sizeof(f));clear();answer=1;
 f[FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED]=1;
 f[FLAG_WEYARD_SARAH_VENUS_FALL_SHARED]=returning;
 f[FLAG_WEYARD_SARAH_XIAN_WATCH]=earned;
 f[FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED]=relayed;
 Lalivero_TalkToSarah();
 assert(seen[MsgSarahXianWatchPayoff]==(earned&&relayed&&!returning));
 assert(seen[MsgSarahXianWatchPayoffIsaac]==seen[MsgSarahXianWatchPayoff]);
 assert(seen[MsgSarahXianWatchPayoffReply]==seen[MsgSarahXianWatchPayoff]);
 assert(seen[MsgSarahXianRelayIsaac]==(earned&&!relayed));
 clear();Lalivero_TalkToSarah();assert(!seen[MsgSarahXianWatchPayoff]&&!seen[MsgSarahXianRelayIsaac]);
}
return 0;}
''')


def test_no_new_flags_or_trigger_changes():
    body=section('lalivero.c','static void Lalivero_TalkToSarah(void)', 'static s32 Lalivero_KegareActor(void)')
    assert body.index('MsgWeyardSarahVenusFallReport') < body.index('MsgWeyardSarahFelixWitness') < body.index('GameFlag_Set(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED)')
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,ctx in enumerate(('LaliveroReturn','FelixWitness','FelixReply','LaliveroRetrySpar'),12787):
        assert po.count(f'msgid "{i}"')==1
        assert f'msgctxt "MsgWeyardSarah{ctx}"\nmsgid "{i}"' in po
    assert r'He called to her before\nshe fell. He wanted\nher to hold on.' in po
    aerie=(ROOT/'games/tbs/src/scene/venus_lighthouse_aerie.c').read_text()
    start=aerie.index('static void VenusLighthouseAerie_PlayShebasFall(void) {')
    fall=aerie[start:]
    assert fall.index('SHEBA_ANIMATION_SLIP') < fall.index('Actor_Jump(ACTOR_FELIX') < fall.index('gVenusLighthouseAerie_LeapAction')
