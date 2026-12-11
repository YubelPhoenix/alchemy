"""Earned cave investigation affects the mandatory arrival without granting phantom evidence."""
import json, re, subprocess
from test_pass295_continuity import ROOT, SC, section, run_c
from test_pass457_xian_aftercare import entries, validate


def test_actual_choice_and_witness_matrix():
    offer = section('kalay_tolbi_docks.c', 'static void KalayTolbiDocks_OfferTraceInquiry(void) {', '/// Tolbi Docks, stepping off the ship')
    witness = section('kalay_tolbi_docks.c', 'static void KalayTolbiDocks_CheckJennaRumor(s32 actor) {', '/// Tolbi Docks: a man on the docks has heard')
    flags = ['FLAG_DARK_FINALE_DONE','FLAG_WEYARD_CAMPAIGN_SEARCH_DECIDED','FLAG_WEYARD_ASH_CAVE_DETOUR',
             'FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED','FLAG_LAMAKAN_UPPER_TRACE_RECORDED',
             'FLAG_WEYARD_DOCK_RUMOR_SOURCE','FLAG_WEYARD_DOCK_RUMOR_WITNESS']
    msgs = sorted(set(re.findall(r'Msg\w+', offer+witness)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{'''+','.join(flags)+''',FLAG_COUNT};
enum{'''+','.join(msgs)+'''};
enum{ACTOR_PARTY_LEADER,ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP,ACTOR_MAN_DONE_SAILING};
static int f[FLAG_COUNT], answer,msg,choices,opens,n,log[8],actors[8],writes;
static int GameFlag_Get(int x){assert(x>=0&&x<FLAG_COUNT);return f[x];}
static void GameFlag_Set(int x){assert(x==FLAG_WEYARD_DOCK_RUMOR_SOURCE||x==FLAG_WEYARD_DOCK_RUMOR_WITNESS);f[x]=1;writes++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v&&msg==MsgWeyardDockTraceInquiry);opens++;}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v&&msg==MsgWeyardDockTraceInquiry);choices++;return answer;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v&&n<8);actors[n]=a;log[n++]=msg;}
'''+witness+offer+'''
int main(void){for(int bits=0;bits<128;bits++)for(int no=0;no<2;no++){
 for(int i=0;i<FLAG_COUNT;i++)f[i]=(bits>>i)&1;
 n=writes=choices=opens=0;answer=no;
 int offered=(bits&63)==31, earned=offered&&!no, closed=earned&&!!(bits&64);
 KalayTolbiDocks_OfferTraceInquiry();
 assert(choices==offered&&opens==offered&&writes==earned&&n==2*earned+closed);
 if(earned){assert(log[0]==MsgWeyardDockRumorAsk&&actors[0]==ACTOR_PARTY_LEADER);
 assert(log[1]==MsgWeyardDockRumorSource&&actors[1]==ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP);
 if(closed)assert(log[2]==MsgWeyardDockRumorClosed&&actors[2]==ACTOR_PARTY_LEADER);}
 for(int i=0;i<FLAG_COUNT;i++)assert(f[i]==(((bits>>i)&1)||(i==FLAG_WEYARD_DOCK_RUMOR_SOURCE&&earned)));
 // The player can still follow up manually if they refused; no double credit if accepted.
 n=writes=0;KalayTolbiDocks_CheckJennaRumor(ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP);
 int manual=!!(bits&2)&&!(bits&32)&&!earned;
 assert(writes==manual&&n==2*manual+manual*!!(bits&64));
 n=writes=0;KalayTolbiDocks_CheckJennaRumor(ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP);assert(!writes&&!n);
 }return 0;}
''')


def test_registration_and_mandatory_placement():
    path='games/tbs/text/en.po'
    current=entries((ROOT/path).read_text()); parent=entries(subprocess.check_output(['git','show','a648533ad4:'+path],cwd=ROOT,text=True)); stock=entries(subprocess.check_output(['git','show','09c1b067e4:'+path],cwd=ROOT,text=True));
    ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    old=next(r for r in ledger['replacements'] if r['id']=='07958'); new=next(r for r in ledger['additions'] if r['id']=='12929')
    assert parent['07958']==stock['07958']==(old['context'],old['original']);assert current['07958']==(old['context'],old['revised'].replace('\n',r'\n'));validate('07958',stock['07958'][1],current['07958'][1]);assert '12929' not in parent
    assert current['12929']==(new['context'],new['text'].replace('\n',r'\n'));validate('12929',current['12929'][1],current['12929'][1])
    greet=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_GreetArrivals(void) {','/// Selects each scene\'s events')
    assert greet.count('KalayTolbiDocks_OfferTraceInquiry();')==1
    assert greet.index('MsgWeyardCampaignDockReply')<greet.index('KalayTolbiDocks_OfferTraceInquiry();')<greet.index('MsgWeyardDockMissingArrival')
    assert greet.count('Event_End();')==1
    assert 'GameFlag_Set(FLAG_TOLBI_DOCKS_ARRIVALS_GREETED);' in greet
