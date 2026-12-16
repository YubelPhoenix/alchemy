"""Compile actual NPC event bodies and exercise independent cargo-account state."""
import re
from test_pass295_continuity import section, run_c


def test_earned_declined_delivered_and_repeat():
    worker = section('mccoy_palace_grounds.c', 'static void McCoyPalaceGrounds_TalkToNorthWorkerAfterCurse(void) {', '// Optional conversation.')
    guard = section('kalay.c', 'static void Kalay_ReceiveAjaLetterWarning(void) {', '// The returned signed account changes how caravan families view the records.')
    source = worker + guard
    ids = sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)', source)))
    run_c('''#include <assert.h>
#include <string.h>
enum{'''+','.join(ids)+'''};
static int f[256],msg,choice,asks,opened,closed,logbuf[32],n;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){opened++;}
static void Event_End(void){closed++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){(void)a;(void)b;logbuf[n++]=msg;}
static void Event_ShowMessageThenWait(int a,int b,int c){(void)c;Event_ShowMessageAndWait(a,b);}
static void FieldMessage_ShowAtActor(int a,int b){(void)a;(void)b;}
static int Event_AskYesNoWithActorAnimation(int a,int b){(void)a;(void)b;asks++;return choice;}
'''+source+'''
int main(void){
for(int cargo=0;cargo<2;cargo++)for(int letter=0;letter<2;letter++)for(int no=0;no<2;no++){
 memset(f,0,sizeof f);f[FLAG_WEYARD_GOMA_CARGO_REPORTED]=cargo;f[FLAG_WEYARD_AJA_LETTER_WARNING_TAKEN]=letter;
 choice=no;n=asks=0;McCoyPalaceGrounds_TalkToNorthWorkerAfterCurse();
 int accepted=cargo&&(letter||!no)&&!no;
 assert(f[FLAG_WEYARD_AJA_CARGO_ACCOUNT_TAKEN]==accepted);
 assert(!f[FLAG_WEYARD_AJA_CARGO_ACCOUNT_FILED]);
 if(cargo&&letter&&no){assert(msg==MsgWeyardAjaCargoWorkerDecline);choice=0;n=0;McCoyPalaceGrounds_TalkToNorthWorkerAfterCurse();assert(f[FLAG_WEYARD_AJA_CARGO_ACCOUNT_TAKEN]);accepted=1;}
 n=asks=0;Kalay_ReceiveAjaLetterWarning();assert(f[FLAG_WEYARD_AJA_CARGO_ACCOUNT_FILED]==accepted);
 if(accepted){assert(msg==MsgWeyardAjaCargoGuardReply);n=0;Kalay_ReceiveAjaLetterWarning();assert(msg==MsgWeyardAjaCargoGuardAfter);n=asks=0;McCoyPalaceGrounds_TalkToNorthWorkerAfterCurse();assert(msg==MsgWeyardAjaCargoWorkerFiled&&!asks);}
 assert(opened==closed);
}
return 0;}
''')
