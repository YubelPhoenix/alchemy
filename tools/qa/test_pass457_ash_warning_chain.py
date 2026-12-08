"""Earned Lamakan choice has a practical later consequence, not phantom testimony."""
from test_pass295_continuity import ROOT, section, run_c
from test_pass457_xian_aftercare import entries, validate
import json, re, subprocess


def test_earned_warning_matrix():
    body=section('suhalla_gate.c','static void SuhallaGate_OfferAshWarning(s32 firstBriefing) {','/// In Suhalla Gate (SceneId_SuhallaGateCheckpoint) after Babi')
    flags=['FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD','FLAG_DARK_FINALE_DONE','FLAG_WEYARD_ASH_CAVE_DETOUR','FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED','FLAG_LAMAKAN_UPPER_TRACE_RECORDED','FLAG_WEYARD_ASH_WARNING_DELIVERED','FLAG_WEYARD_ASH_WARNING_ACCEPTED']
    msgs=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
typedef int s32;
enum{'''+','.join(flags)+'''};
enum{'''+','.join(msgs)+'''};
enum{ACTOR_PARTY_LEADER,ACTOR_WEST_GUARD};
static int f[7], msg, answer, choices, writes,n,log[8],actors[8];
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){assert(x==6);f[x]=1;writes++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v&&n<8);actors[n]=a;log[n++]=msg;}
static void FieldMessage_ShowAtActor(int a,int v){assert(a==ACTOR_WEST_GUARD&&!v&&msg==MsgWeyardAshWarningChoice);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v&&msg==MsgWeyardAshWarningChoice);choices++;return answer;}
'''+body+'''
int main(void){for(int bits=0;bits<128;bits++)for(int first=0;first<2;first++)for(int no=0;no<2;no++){
for(int i=0;i<7;i++)f[i]=(bits>>i)&1;
choices=writes=n=0;answer=no;
int eligible=(bits&1)||((bits&30)==30),old=!!(bits&96),offer=eligible&&!old;
SuhallaGate_OfferAshWarning(first);
assert(choices==offer&&writes==(offer&&!no));assert(n==3*offer+(eligible&&old&&!first));
if(offer){assert(log[0]==((bits&1)?MsgWeyardAshWarningIsaac:MsgWeyardAshWarningCaveReport)&&actors[0]==ACTOR_PARTY_LEADER);assert(log[1]==MsgWeyardAshWarningRequest&&actors[1]==ACTOR_WEST_GUARD);assert(log[2]==(no?MsgWeyardAshWarningDeclined:MsgWeyardAshWarningAccepted));}
if(eligible&&old&&!first)assert(log[0]==((bits&32)?MsgWeyardAshWarningReturned:MsgWeyardAshWarningReminder));
for(int i=0;i<7;i++)assert(f[i]==(((bits>>i)&1)||(i==6&&offer&&!no)));
}return 0;}
''')


def test_existing_route_and_registration():
    s=(ROOT/'games/tbs/src/scene/suhalla_gate.c').read_text()
    assert s.count('GameFlag_Set(FLAG_WEYARD_ASH_WARNING_ACCEPTED)')==1
    assert s.count('SuhallaGate_OfferAshWarning(1);')==1
    assert s.count('SuhallaGate_OfferAshWarning(0);')==1
    assert s.index('GameFlag_Set(FLAG_SUHALLA_GATE_ATTACK_SEEN);')<s.index('SuhallaGate_OfferAshWarning(1);')<s.index('Actor_SetPosition(ACTOR_ASH_JENNA, PIXELS(184), PIXELS(388));')
    assert s.index('SuhallaGate_OfferAshWarning(0);')<s.index('  SuhallaGate_AjaReserveRelief();')
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text()); parent=entries(subprocess.check_output(['git','show','53187e34eb:'+p],cwd=ROOT,text=True));stock=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());old=next(x for x in ledger['replacements'] if x['id']=='09874');new=next(x for x in ledger['additions'] if x['id']=='12938')
    assert parent['09874']==stock['09874']==(old['context'],old['original']);assert now['09874']==(old['context'],old['revised'].replace('\n',r'\n'));validate('09874',stock['09874'][1],now['09874'][1]);assert '12938' not in parent;assert now['12938']==(new['context'],new['text'].replace('\n',r'\n'));validate('12938',now['12938'][1],now['12938'][1])
