"""Exercise the two real event helpers, all prerequisites and decisions."""
import re
from test_pass295_continuity import ROOT, run_c

def test_earned_warning_and_delivery():
    s=(ROOT/'games/tbs/src/scene/kalay.c').read_text()
    body=s[s.index('static void Kalay_KegareRouteWarning(void) {'):s.index('static void Kalay_RepeatMiaDouble(void) {')]+s[s.index('static void Kalay_CaravanSay(s32 message) {'):s.index('static void Kalay_CaravanWarningOnly(void) {')]
    names=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum {FLAG_WEYARD_MIA_DOUBLE_WITNESSED, FLAG_DARK_KEGARE_WON, FLAG_WEYARD_KEGARE_WARNING_ACCEPTED, FLAG_WEYARD_KEGARE_WARNING_DELIVERED,MIA};
#define FLAG_IN_PARTY(x) (x)
enum {ACTOR_MIA, ACTOR_PARTY_LEADER, ACTOR_WOMAN_ON_LAMAKAN_DESERT, ACTOR_WOMAN_ON_HAMMETS_CARAVANS};
'''+ 'enum{'+','.join(names)+'};\n'+'''
enum {ANIM_NOD=3};
static int f[5],m,choice,seen[40],nods,relay_speaker;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_SetMessageId(int x){m=x;}static void Event_ShowMessageAndWait(int a,int b){assert(a!=ACTOR_MIA||f[MIA]);seen[m]++;if(m==MsgWeyardKegareRouteRelay)relay_speaker=a;}
static void Actor_SetAnimationAndWait(int a,int anim){assert(a==ACTOR_WOMAN_ON_HAMMETS_CARAVANS&&anim==ANIM_NOD&&!f[FLAG_WEYARD_KEGARE_WARNING_DELIVERED]);nods++;}
static void Event_OpenMessage(int a,int b){assert(a==ACTOR_PARTY_LEADER);seen[m]++;}
static int Event_AskYesNoWithActorAnimation(int a,int b){return choice;}
'''+body+'''
int main(void){for(int mask=0;mask<32;mask++)for(choice=0;choice<2;choice++){
 nods=0;relay_speaker=-1;memset(seen,0,sizeof(seen));for(int i=0;i<5;i++)f[i]=(mask>>i)&1;
 int available=f[0]&&!f[1]&&!f[2]&&f[MIA];int already=f[3];
 int expected=f[2]||(available&&!choice);Kalay_KegareRouteWarning();assert(f[2]==expected);assert(seen[MsgWeyardKegareRouteOffer]==available);
 assert(seen[MsgWeyardKegareRouteAccept]==(available&&!choice));assert(seen[MsgWeyardKegareRouteDecline]==(available&&choice));
 assert(f[3]==already);Kalay_DeliverKegareRouteWarning();assert(f[3]==(already||(expected&&f[0])));
 assert(seen[MsgWeyardKegareRouteRelay]==(!already&&expected&&f[0]));Kalay_DeliverKegareRouteWarning();assert(seen[MsgWeyardKegareRouteRelay]==(!already&&expected&&f[0]));assert(nods==(!already&&expected&&f[0]));if(nods)assert(relay_speaker==(f[MIA]?ACTOR_MIA:ACTOR_PARTY_LEADER));
 }return 0;}
''')

def test_callbacks_and_catalogue():
    s=(ROOT/'games/tbs/src/scene/kalay.c').read_text()
    assert s.count('  Kalay_KegareRouteWarning();')==2
    assert s.count('  Kalay_DeliverKegareRouteWarning();')==2
    l=(ROOT/'games/tbs/src/scene/lalivero.c').read_text();assert 'if (GameFlag_Get(FLAG_WEYARD_KEGARE_WARNING_DELIVERED)) {' in l
    text=(ROOT/'games/tbs/text/en.po').read_text()
    for m in re.finditer(r'msgctxt "MsgWeyardKegareRoute\w+"\nmsgid "\d+"\nmsgstr "(.*?)"',text):
        for page in m[1].split('{page_break}'):
            assert all(len(line)<=27 for line in re.sub(r'\{[^}]+\}','',page).split(r'\n'))
