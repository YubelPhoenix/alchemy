"""Exercise the exact Sheba consent event and both Sarah report branches."""
import re
from test_pass295_continuity import section, run_c, ROOT


def test_consent_decline_retry_and_repeat():
    body=section('babi_palace.c','static void BabiPalace_ShebaRequest(s32 opening)', '/// Mind Read on Sheba')
    ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)',body)))
    run_c('''#include <assert.h>
typedef int s32;
enum{'''+','.join(ids)+'''};
static int taken,answer,asks,depth,msg,seen[100];
static int GameFlag_Get(int x){assert(x==FLAG_WEYARD_SHEBA_REQUEST_TAKEN);return taken;}
static void GameFlag_Set(int x){assert(x==FLAG_WEYARD_SHEBA_REQUEST_TAKEN);taken=1;}
static void Event_Start(void){depth++;}
static void Event_End(void){depth--;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){assert(a==ACTOR_SHEBA);seen[msg]++;}
static void FieldMessage_ShowAtActor(int a,int b){assert(a==ACTOR_SHEBA&&msg==MsgWeyardShebaRequestChoice);}
static int Event_AskYesNoWithActorAnimation(int a,int b){assert(a==ACTOR_PARTY_LEADER);asks++;return answer;}
'''+body+'''
int main(void){
answer=1;BabiPalace_ShebaEarlyRequest();assert(!taken&&!depth&&asks==1&&seen[MsgWeyardShebaRequestDecline]);
answer=0;BabiPalace_ShebaFinalsRequest();assert(taken&&!depth&&asks==2&&seen[MsgWeyardShebaRequestAccept]);
BabiPalace_ShebaEarlyRequest();assert(taken&&!depth&&asks==2&&seen[MsgWeyardShebaRequestRepeat]);
assert(seen[MsgBabiPalaceBabiIsHoldingMeHostageIn]==2&&seen[MsgBabiPalaceHmphIWishColossoWouldHurry]==1);
return 0;}
''')


def test_report_paths_are_earned_and_exclusive():
    sources=[]
    for file,actor,ctx in [('tolbi.c','ACTOR_TOLBI_SARAH','MsgWeyardSarahShebaRequest'),('lalivero.c','ACTOR_LALIVERO_SARAH','MsgWeyardSarahShebaRequestLate')]:
        s=(ROOT/'games/tbs/src/scene'/file).read_text()
        block=re.search(r'  if \(GameFlag_Get\(FLAG_WEYARD_SHEBA_REQUEST_TAKEN\).*?\n  }',s,re.S).group(0)
        assert ctx in block and actor in block
        sources.append(block)
    code='\n'.join('static void report'+str(i)+'(void){'+s+'}' for i,s in enumerate(sources))
    ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)',code)))
    run_c('''#include <assert.h>
enum{'''+','.join(ids)+'''};
static int f[100],seen[100];
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
#define SARAH_SAYS(a,m) seen[m]++
#define SARAH_ISAAC_SAYS(m) seen[m]++
'''+code+'''
int main(void){
report0();report1();assert(!f[FLAG_WEYARD_SHEBA_REQUEST_SHARED]);
f[FLAG_WEYARD_SHEBA_REQUEST_TAKEN]=1;report0();report1();report0();assert(f[FLAG_WEYARD_SHEBA_REQUEST_SHARED]);assert(seen[MsgWeyardSarahShebaRequest]==1&&!seen[MsgWeyardSarahShebaRequestLate]&&seen[MsgWeyardSarahShebaPromise]==1);
f[FLAG_WEYARD_SHEBA_REQUEST_SHARED]=0;report1();report0();assert(seen[MsgWeyardSarahShebaRequestLate]==1&&seen[MsgWeyardSarahShebaPromise]==1&&seen[MsgWeyardSarahShebaPromiseLate]==1);
return 0;}
''')


def test_ash_felix_exchange_occurs_before_warp():
    s=section('lamakan_desert.c','static void LamakanDesert_AshJennaFinale(void)', 'static void LamakanDesert_AshJennaWatches(void)')
    assert s.index('MsgWeyardAshIsaacRefuses') < s.index('MsgWeyardAshFelixQuestion') < s.index('MsgWeyardAshFelixLeverage') < s.index('MsgWeyardAshFelixAnswer') < s.index('AshWarp_Out')
    assert 'GameFlag_Set(FLAG_DARK_FINALE_DONE)' in s
    po=(ROOT/'games/tbs/text/en.po').read_text()
    assert 'msgctxt "MsgDarkFinaleIsaacWarning"\nmsgid "10877"\nmsgstr ""\n"Stay away from them.{end_wait}"' in po
