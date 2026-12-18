"""Both merchant rosters use the same evidence gate; no reward or flag duplication."""
import re
from test_pass295_continuity import ROOT, section, run_c


def test_wage_retry_matrix():
    body=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_OfferWageStatement(s32 merchant) {','static void KalayTolbiDocks_TalkToWageMerchant(void) {')
    ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',body)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_PARTY_LEADER=1, MERCHANT_BEFORE=9, MERCHANT_AFTER=10};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[32],present,answer,actor,msg,prompts,shows,faces;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){assert(x==FLAG_WEYARD_AJA_WAGE_STATEMENT);f[x]=1;}
static int Actor_GetById(int a){assert(a==actor);return present;}
static void Actor_FaceActor(int a,int b,int c){assert(a==actor&&b==ACTOR_PARTY_LEADER&&!c);faces++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){assert(a==actor&&!b);assert(msg==(shows?answer?MsgWeyardAjaWageDeclined:MsgWeyardAjaWageAccepted:MsgWeyardAjaWageOffer));shows++;}
static void FieldMessage_ShowAtActor(int a,int b){assert(a==actor&&!b&&msg==MsgWeyardAjaWageChoice);prompts++;}
static int Event_AskYesNoWithActorAnimation(int a,int b){assert(a==ACTOR_PARTY_LEADER&&!b&&prompts==1);return answer;}
'''+body+'''
int main(void){for(actor=MERCHANT_BEFORE;actor<=MERCHANT_AFTER;actor++)for(present=0;present<2;present++)for(answer=0;answer<2;answer++)for(int bits=0;bits<8;bits++){
 memset(f,0,sizeof(f));shows=prompts=faces=0;
 int witnessed=bits&1,received=!!(bits&2),orders=!!(bits&4);
 f[FLAG_WEYARD_AJA_DOCKS_WITNESSED]=witnessed;f[FLAG_WEYARD_AJA_WAGE_STATEMENT]=received;f[FLAG_WEYARD_CAMPAIGN_AJA_ORDERS]=orders;
 int eligible=witnessed&&!received&&!orders&&present;
 KalayTolbiDocks_OfferWageStatement(actor);
 assert(prompts==eligible&&shows==eligible*2&&faces==eligible);
 assert(f[FLAG_WEYARD_AJA_WAGE_STATEMENT]==(received||(eligible&&!answer)));
 assert(f[FLAG_WEYARD_AJA_DOCKS_WITNESSED]==witnessed&&f[FLAG_WEYARD_CAMPAIGN_AJA_ORDERS]==orders);
 if(eligible){int old=answer;answer=0;shows=prompts=faces=0;KalayTolbiDocks_OfferWageStatement(actor);assert(prompts==old&&f[FLAG_WEYARD_AJA_WAGE_STATEMENT]);answer=old;}
}return 0;}''')


def test_actual_roster_dispatch():
    before=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_TalkToWageMerchant(void) {','// The signed agreement')
    after=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_AjaMerchantAfter(void) {','struct Trigger gKalayTolbiDocks_TolbiTriggersStranded[]')
    assert 'OfferWageStatement(ACTOR_DOCKS_MERCHANT);' in before
    assert 'OfferWageStatement(ACTOR_DOCKS_MERCHANT_AFTER_COLOSSO);' in after
    assert before.count('Event_Start();')==before.count('Event_End();')==1
    assert after.count('Event_Start();')==after.count('Event_End();')==1


def test_tla_field_dispatch_priority():
    s=(ROOT/'games/tbs/src/overworld/overworld/scene_manager.c').read_text()
    i=s.index('} else if (work->stepTrigger != 0) {')
    j=s.index('} else if (work->pushCell != 0) {')
    k=s.index('} else if (work->encounter != 0) {')
    assert i<j<k
    assert 'Scene_RunStepTriggerOrExit(work->stepTrigger);' in s[i:j]
    assert 'Field_RunPushCell(work->pushCell);' in s[j:k]
    assert 'Field_StartEncounterTransition(work->encounter);' in s[k:]


def test_exact_dispatch_conflicts():
    s=(ROOT/'games/tbs/src/overworld/overworld/scene_manager.c').read_text()
    start=s.index('} else if (work->stepTrigger != 0) {')
    end=s.index('} else if (work->aButton != 0) {',start)
    code='if (work->exit != 0) { return; '+s[start:end]+'}'
    run_c('''#include <assert.h>
#include <string.h>
#define SEQUENCE_BATTLE 17
#define EXIT_KEEP_DESTINATION 99
static struct { int stepTrigger,pushCell,encounter,exit,busy,encounterBias; } w,*work=&w;
static struct { int returnMusic,sceneId,entrance,encounterSteps; } gSaveBlock;
static int logbuf[8],n,step_mode;
static void Scene_RunStepTriggerOrExit(int x){assert(x==10&&w.busy);logbuf[n++]=1;if(step_mode==1)w.exit=42;else if(step_mode==2)w.encounter=321;}
static void Field_RunPushCell(int x){assert(x==20);logbuf[n++]=2;}
static void Leader_StopMoving(void){}
static void Actor_Snapshot(void){}
/* The live scene must still own its terrain bank until the fade ends. */
static void Field_StartEncounterTransition(int x){assert(x==w.encounter);assert(gSaveBlock.sceneId==314&&gSaveBlock.entrance==201);logbuf[n++]=3;}
static void dispatch(void){'''+code+'''}
int main(void){for(int mode=0;mode<3;mode++)for(int mask=0;mask<8;mask++){
 memset(&w,0,sizeof(w));memset(&gSaveBlock,0,sizeof(gSaveBlock));gSaveBlock.sceneId=314;gSaveBlock.entrance=201;n=0;step_mode=mode;
 w.stepTrigger=(mask&1)?10:0;w.pushCell=(mask&2)?20:0;w.encounter=(mask&4)?123:0;w.encounterBias=4;gSaveBlock.encounterSteps=27;
 for(int i=0;i<4;i++)dispatch();
 int i=0;if(mask&1){assert(logbuf[i++]==1&&!w.stepTrigger&&!w.busy);if(mode==1){assert(n==i&&w.exit==42);continue;}}
 if(mask&2)assert(logbuf[i++]==2&&!w.pushCell);
 if((mask&4)||((mask&1)&&mode==2)){assert(logbuf[i++]==3&&w.exit==99&&!w.encounter&&!w.encounterBias&&!gSaveBlock.encounterSteps);assert(gSaveBlock.sceneId==SEQUENCE_BATTLE&&gSaveBlock.entrance==((mask&1)&&mode==2?321:123));}
 assert(n==i);
}return 0;}''')
