"""Exact-source detour exit gate; diagnostic host coverage only."""
from test_pass295_continuity import section, run_c, SC, ROOT
import json, re

def test_earned_choice_and_exit():
    choice=section('lamakan_desert.c','  // Only fresh survey parties receive the choice.', '  Event_SetMessageId(MsgDarkFinaleJennaCruel);')
    gate=section('lamakan_desert.c','static void LamakanDesert_LeaveAfterSurvey(void) {','static void LamakanDesert_RevealUpperTrace(void)')
    upper=section('lamakan_desert.c','static s32 LamakanDesert_UpperTracePending(void) {','static void LamakanDesert_UpdateSurveyMarker(void)')
    ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)',choice+gate+upper)))
    run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;
#define PIXELS(x) ((x)*65536)
enum{'''+','.join(ids)+''',COUNT};
static char SceneId_LamakanDesertCave;
static struct{ s32 sceneId; }gSaveBlock;
static int f[COUNT],answer,asked,m,opened,shown,walks,leaves,start,end;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void Event_SetMessageId(int v){m=v;}
static void LamakanDesert_AshJennaSays(void){assert(m==(shown==0?MsgWeyardAshCaveBait:answer?MsgWeyardAshSearchRefused:MsgWeyardAshSearchAccepted));shown++;}
static void Event_OpenMessage(int a,int b){assert(a==ACTOR_PARTY_LEADER&&!b&&m==MsgWeyardAshCaveChoice);opened++;}
static int Event_AskYesNoWithActorAnimation(int a,int b){assert(a==ACTOR_PARTY_LEADER&&!b);asked++;return answer;}
static void Event_Start(void){start++;}static void Event_End(void){end++;}
static void FieldMessage_Show(int a,int b){assert(b==1);m=a;}
static void Actor_SetSpeed(int a,int b,int c){assert(a==ACTOR_PARTY_LEADER&&b==PIXELS(1)&&c==PIXELS(1)/2);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(a==ACTOR_PARTY_LEADER&&x==136&&z==296);walks++;}
static void LamakanDesert_LeaveForTheWorldMap(void){leaves++;}
static void choose(void){'''+choice+'}\n'+upper+gate+'''
int main(void){
for(int p=0;p<2;p++)for(int a=0;a<2;a++){
 memset(f,0,sizeof(f)); f[FLAG_WEYARD_LAMAKAN_SURVEY_PENDING]=p; answer=a; asked=opened=shown=0;
 choose();assert(asked==p&&opened==p&&shown==2*p);assert(f[FLAG_WEYARD_ASH_CAVE_DETOUR]==(p&&!a));
}
for(int bits=0;bits<128;bits++){
 memset(f,0,sizeof(f));int cave=bits&1, pending=(bits>>1)&1, chosen=(bits>>2)&1, preview=(bits>>3)&1, lower=(bits>>4)&1, upperDone=(bits>>5)&1, revealed=(bits>>6)&1;
 gSaveBlock.sceneId=cave?(s32)&SceneId_LamakanDesertCave:0;
 f[FLAG_WEYARD_LAMAKAN_SURVEY_PENDING]=pending;f[FLAG_WEYARD_ASH_CAVE_DETOUR]=chosen;f[FLAG_LAMAKAN_SURVEY_PREVIEW]=preview;f[FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED]=lower;f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]=upperDone;f[FLAG_LAMAKAN_UPPER_TRACE_FOUND]=revealed;
 walks=leaves=start=end=0;LamakanDesert_LeaveAfterSurvey();int block=cave&&pending&&(chosen||preview)&&lower&&!upperDone;
 assert(walks==block&&leaves==!block&&start==block&&end==block);
 if(block)assert(m==(revealed?MsgWeyardLamakanUpperTraceInspect:MsgWeyardLamakanUpperTraceHint));
}return 0;}
''')

def test_disproof_and_registration():
    body=section('lamakan_desert.c','static void LamakanDesert_RecordUpperTrace(void) {','/* A revealed floor clue')
    assert body.index('GameFlag_Set(FLAG_LAMAKAN_UPPER_TRACE_RECORDED)')<body.index('MsgWeyardAshCaveDisproof')
    assert 'if (GameFlag_Get(FLAG_WEYARD_ASH_CAVE_DETOUR))' in body
    f=(ROOT/'games/tbs/include/flags.h').read_text();assert len(re.findall(r'^#define FLAG_\w+ 0xb80\b',f,re.M))==1
    r=json.loads((ROOT/'tools/ashfall_qa/flag_registry.json').read_text());assert r['allocations']['0xb80']['name']=='FLAG_WEYARD_ASH_CAVE_DETOUR'


def test_manticore_return_opens_field_before_confrontation():
    init=section('lamakan_desert.c','s32 LamakanDesert_Initialize(void) {','/// Unused: the Manticore walks back')
    assert init.index('if (!gFieldWork->transitionActive)') < init.index('Event_StartScreenTransition();') < init.index('Event_WaitTransitionFrames();') < init.index('LamakanDesert_AshJennaFinale();')
    assert init.count('Event_StartScreenTransition();') == 1


def test_ash_portrait_scope():
    helper=section("lamakan_desert.c","static void LamakanDesert_AshJennaSays(void) {","static void LamakanDesert_AshJennaFinale(void) {")
    assert helper.index("GameFlag_Set(FLAG_DARK_ASH_JENNA_SPEAKING)") < helper.index("Event_ShowMessageThenWait(ACTOR_LAMAKAN_ASH_JENNA, 0, 20)") < helper.index("GameFlag_Clear(FLAG_DARK_ASH_JENNA_SPEAKING)")
