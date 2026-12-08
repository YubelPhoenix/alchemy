"""Compile actual callbacks; both recipients share a single delivery flag."""
import re
from test_pass295_continuity import section,run_c,ROOT

def test_exact_source_all_states():
    kitchen=section('gaol.c','static void VeilrestKitchenTalk(void)', 'static void VeilrestLodgingTalk(void)')
    attendant=section('gaol.c','static void VeilrestReliefAttendant(void)', 'static const struct ActorTemplate veilrestActors')
    flags=['FLAG_VEILREST_WATER_REQUEST','FLAG_VEILREST_BUCKET_BORROWED','FLAG_VEILREST_WATER_DRAWN','FLAG_VEILREST_WATER_DELIVERED','FLAG_VEILREST_HERB_GIVEN']
    msgs=sorted(set(re.findall(r'Msg\w+',kitchen+attendant)))
    run_c('''#include <assert.h>
enum{ACTOR_PARTY_LEADER=1,ACTOR_FIRST_PLACED=10};
'''+ 'enum{'+','.join(flags)+'};\nenum{'+','.join(msgs)+'};\n'+'''
static int f[5],no,depth,msg,choices,writes;
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){assert(x==0||x==3);f[x]=1;writes++;}
static void BlackmereSay(int a,int m){assert(a==10||a==11);msg=m;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_OpenMessage(int a,int b){assert((a==10||a==11)&&!b);}
static int Event_AskYesNoWithActorAnimation(int a,int b){assert(a==1&&!b);choices++;return no;}
'''+kitchen+attendant+'''
int main(void){for(int bits=0;bits<32;bits++)for(no=0;no<2;no++){
for(int i=0;i<5;i++)f[i]=(bits>>i)&1;
choices=writes=0;VeilrestReliefAttendant();int eligible=(bits&15)==7;
assert(!depth&&choices==eligible&&writes==(eligible&&!no));
assert(f[3]==(!!(bits&8)||(eligible&&!no)));
for(int i=0;i<5;i++)if(i!=3)assert(f[i]==((bits>>i)&1));
if(eligible){assert(msg==(no?MsgVeilrestWaterHandoverDecline:MsgVeilrestWaterHandoverThanks));
 if(no){VeilrestKitchenTalk();assert(f[3]&&msg==MsgWeyardVeilrestWaterThanks);}
 else {VeilrestKitchenTalk();assert(msg==MsgWeyardVeilrestKitchenAfter);}
 assert(writes==1);VeilrestReliefAttendant();assert(choices==1&&writes==1&&!depth);
}}
return 0;}
''')

def test_registered_choice_and_original_route():
    c=(ROOT/'games/tbs/src/scene/gaol.c').read_text();p=(ROOT/'games/tbs/text/en.po').read_text()
    assert 'EVENT(VeilrestKitchenTalk)' in c and 'EVENT(VeilrestReliefAttendant)' in c
    assert re.search(r'msgctxt "MsgVeilrestWaterHandoverChoice"\nmsgid "12952"\nmsgstr "[^\n]+\{end_now\}"',p)
