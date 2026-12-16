"""Exercise the real departure tail, including flag and private offer ordering."""
from test_pass295_continuity import ROOT, run_c, section


def test_departure_before_statement_and_legacy_gates():
    body=section('kalay_tolbi_docks.c','  // The merchant cannot safely volunteer evidence','  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);\n  Event_End();\n}')
    run_c(r'''#include <assert.h>
enum {ACTOR_DOCKS_AJA,ACTOR_DOCKS_MERCHANT,ACTOR_PARTY_LEADER};
enum {FLAG_WEYARD_AJA_DOCKS_WITNESSED,FLAG_WEYARD_AJA_WAGE_STATEMENT,FLAG_WEYARD_CAMPAIGN_AJA_ORDERS};
enum {MsgAjaDockPrivateStatement,SPEAKER_WINDOW_BOTTOM_BAND=0xc000};
#define PIXELS(x) (x)
static int f[3],n,hidden,private_msg,offers;
static void Actor_WalkToAndWait(int a,int x,int z){const int path[4][2]={{160,264},{104,264},{56,248},{24,232}};assert(a==ACTOR_DOCKS_AJA&&n<4&&!hidden&&x==path[n][0]&&z==path[n][1]);n++;}
static void Actor_SetPosition(int a,int x,int z){assert(a==ACTOR_DOCKS_AJA&&x==-64&&z==-64&&n==4);hidden=1;}
static void GameFlag_Set(int id){assert(id==FLAG_WEYARD_AJA_DOCKS_WITNESSED&&hidden);f[id]=1;}
static int GameFlag_Get(int id){return f[id];}
static void Actor_FaceActor(int a,int b,int c){assert(a==ACTOR_DOCKS_MERCHANT&&b==ACTOR_PARTY_LEADER&&!c&&hidden);}
static void Event_SetMessageId(int m){assert(m==MsgAjaDockPrivateStatement&&hidden);}
static void Event_ShowMessageAndWait(int a,int b){assert(a==(ACTOR_DOCKS_MERCHANT|SPEAKER_WINDOW_BOTTOM_BAND)&&!b&&hidden&&f[0]);private_msg++;}
static void KalayTolbiDocks_OfferWageStatement(int a){assert(a==ACTOR_DOCKS_MERCHANT&&hidden&&f[0]);offers++;}
static void tail(void){'''+body+r'''}
int main(void){for(int i=0;i<4;i++){f[0]=0;f[1]=i&1;f[2]=!!(i&2);n=hidden=private_msg=offers=0;tail();assert(n==4&&hidden&&offers==1&&private_msg==(i==0)&&f[0]&&f[1]==(i&1)&&f[2]==!!(i&2));}return 0;}
''')


def test_original_merchant_and_wage_logic_unchanged():
    import subprocess
    path='games/tbs/src/scene/kalay_tolbi_docks.c'
    old=subprocess.check_output(['git','show','cf2e48b9ed:'+path],cwd=ROOT,text=True)
    live=(ROOT/path).read_text()
    # Round260 adds an explicitly earned callback to the two merchant
    # conversations and inserts a separate helper. Preserve exact equality
    # of the old wage function and the remaining two bodies after only that
    # exact, reviewed callback has been removed. The new helper has its own tests.
    import re
    def fn(text, name):
        return re.search(r'^static void '+name+r'\([^;\n]*\)\s*\{.*?^}', text, re.M | re.S).group()
    name='KalayTolbiDocks_OfferWageStatement'
    assert fn(old,name)==fn(live,name)
    for name, actor in [('KalayTolbiDocks_TalkToWageMerchant','ACTOR_DOCKS_MERCHANT'),('KalayTolbiDocks_AjaMerchantAfter','ACTOR_DOCKS_MERCHANT_AFTER_COLOSSO')]:
        added=('  if (GameFlag_Get(FLAG_WEYARD_AJA_ASH_DOCKS_MET)) {\n'
               '    Event_SetMessageId(MsgAjaAshDockMerchantAfter);\n'
               f'    Event_ShowMessageAndWait({actor} | SPEAKER_WINDOW_BOTTOM_BAND, 0);\n'
               '  }\n')
        body=fn(live,name)
        assert body.count(added)==1
        assert fn(old,name)==body.replace(added,'')
