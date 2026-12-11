"""Run the actual Lalivero witness/name event against active-party combinations."""
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries,validate
import json,subprocess

def test_existing_name_and_trust_require_speakers():
 code=section('lalivero.c','static void Lalivero_OldManAfterVenus(void) {','static s32 Lalivero_FrameKegare(s32 actor, s32 staged);')
 # section returns content beginning with the start marker.
 if not code.startswith('static void'): code='static void Lalivero_OldManAfterVenus(void) {'+code
 run_c('''#include <assert.h>
typedef int s32; struct Actor{int dummy;};static struct Actor actors[40];
enum{ACTOR_PARTY_LEADER,ACTOR_MIA,ACTOR_IVAN,ACTOR_OLD_MAN_RUMBLING_WARNING,ACTOR_KEGARE_AFTER_VENUS, MIA=3,IVAN=2};
enum{FLAG_WEYARD_KEGARE_LALIVERO_TRUST,FLAG_WEYARD_KEGARE_NAME_SHARED,FLAG_DARK_KEGARE_WON,FLAG_MIA_JOINED_PARTY,FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED,FLAG_COLOSSO_OVER,FLAG_DARK_KEGARE_MET,FLAG_DARK_KEGARE_BEATEN,FLAG_DARK_KEGARE_PENDING};
#define FLAG_IN_PARTY(x) (10+(x))
enum{MsgLaliveroThePeninsulaBehindVenusLighthouseIs,MsgWeyardKegareNameRemembered,MsgWeyardKegareTrustAfterWin,MsgWeyardKegareTrustRepeat,MsgWeyardKegareNameMia,MsgWeyardKegareNameMan,MsgWeyardKegareTrustMan,MsgWeyardKegareTrustClaim,MsgWeyardKegareTrustMia,MsgWeyardKegareTrustDoubt,MsgWeyardKegareTrustAnswer,MsgWeyardKegareTrustIvan,MsgWeyardKegareTrustRefusal};
enum{EMOTE_IN_FRONT=1,EMOTE_QUESTION=2,FACING_SOUTH=3};
static int flags[20],msg,spoken[20],near=1,started,ended;
static struct Actor *Actor_GetById(int n){return &actors[n];}
static int Lalivero_KegareNear(struct Actor*a,struct Actor*b){return a&&b&&near;}
static void Event_Start(void){started++;} static void Event_End(void){ended++;}
static void Event_SetMessageId(int n){msg=n;} static void Event_ShowMessageAndWait(int a,int b){(void)b;spoken[msg]++;if(a==ACTOR_MIA)assert(flags[FLAG_IN_PARTY(MIA)]);if(a==ACTOR_IVAN)assert(flags[FLAG_IN_PARTY(IVAN)]);}
static int GameFlag_Get(int f){return flags[f];}static void GameFlag_Set(int f){flags[f]=1;}
static void Actor_FaceActor(int a,int b,int c){(void)a;(void)b;(void)c;}static void Actor_FaceDirection(int a,int b,int c){(void)a;(void)b;(void)c;}static void Actor_ShowEmote(int a,int b,int c){(void)a;(void)b;(void)c;}
'''+code+'''
int main(void){for(int mask=0;mask<64;mask++){for(int i=0;i<20;i++){flags[i]=spoken[i]=0;}started=ended=0;near=1;
int trust=!!(mask&1),won=!!(mask&2),mia=!!(mask&4),ivan=!!(mask&8),joined=!!(mask&16),post=!!(mask&32);
flags[FLAG_WEYARD_KEGARE_LALIVERO_TRUST]=trust;flags[FLAG_DARK_KEGARE_WON]=won;flags[FLAG_MIA_JOINED_PARTY]=joined;flags[FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED]=post;flags[FLAG_COLOSSO_OVER]=1;flags[FLAG_IN_PARTY(MIA)]=mia;flags[FLAG_IN_PARTY(IVAN)]=ivan;
Lalivero_OldManAfterVenus();int delivered=trust&&won&&joined&&mia;int witness=!trust&&!won&&post&&joined&&mia&&ivan;assert(flags[FLAG_WEYARD_KEGARE_NAME_SHARED]==delivered);assert(flags[FLAG_WEYARD_KEGARE_LALIVERO_TRUST]==(trust||witness));assert(spoken[MsgWeyardKegareNameMia]==delivered);assert(spoken[MsgWeyardKegareTrustIvan]==witness);assert(started==1&&ended==1);if(delivered){Lalivero_OldManAfterVenus();assert(spoken[MsgWeyardKegareNameMia]==1&&spoken[MsgWeyardKegareNameRemembered]==1);}}
return 0;}
''')

def test_xian_original_choice_responses():
 p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
 for i in ('06715','06716'):
  row=rows[i];assert old[i]==(row['context'],row['original']);assert new[i]==(row['context'],row['revised'].replace('\n',r'\n'));validate(i,old[i][1],new[i][1]);assert old[i]!=new[i]
