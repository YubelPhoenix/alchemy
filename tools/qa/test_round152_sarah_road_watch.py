"""Exercise both real optional relay branches with shared earned flags."""
from test_pass295_continuity import ROOT, run_c, section


def test_road_watch_relay_at_first_available_meeting():
    marker = '  if (GameFlag_Get(FLAG_WEYARD_SARAH_XIAN_WATCH) &&'
    early = section('kalay.c', marker, '  // This action is independent of battle victory;')
    late = section('lalivero.c', marker + '\n      !GameFlag_Get(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED)) {', '  Lalivero_SarahLamakanReports();')
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_SARAH_XIAN_WATCH,FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED};
enum {MsgSarahXianRelayIsaac,MsgSarahXianRelayAnswer,MsgSarahXianRelayPlan};
enum {ACTOR_PARTY_LEADER=1,ACTOR_LALIVERO_SARAH=2,ACTOR_SARAH=2,ANIM_NOD=3,SARAH_SCENE_SPEAKER_FLAGS=0x1000};
static int f[2], n, seen[3], speakers[3], msg;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){assert(x==1); f[x]=1;}
static void say(int m,int a){assert(n<3);seen[n]=m;speakers[n++]=a;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int b,int c){(void)b;(void)c;say(msg,a & 0xff);}
static void Kalay_SarahSays(void){say(msg,2);}
static void Actor_FaceActor(int a,int b,int frames){assert(a==2 && b==1 && frames==8);}
static void Event_WaitFrames(int frames){assert(frames==12 || frames==8);}
static void Actor_SetAnimationAndWait(int a,int anim){assert(a==2 && anim==ANIM_NOD);}
#define SARAH_ISAAC_SAYS(m) say(m,1)
#define SARAH_SAYS(a,m) say(m,a)
static void kalay(void){'''+early+'''}
static void lalivero(void){'''+late+'''}
int main(void){for(int earned=0;earned<2;earned++)for(int done=0;done<2;done++)for(int first=0;first<2;first++){
 f[0]=earned;f[1]=done;n=0;
 if(first){kalay();assert(n==3*(earned&&!done));kalay();}
 lalivero();kalay();lalivero();
 assert(n==3*(earned&&!done));assert(f[0]==earned);assert(f[1]==(earned||done));
 if(n){for(int i=0;i<3;i++){assert(seen[i]==i);assert(speakers[i]==(i?2:1));}}
 }return 0;}
''')


def test_no_new_flags_or_battle_gate_changes():
    k=(ROOT/'games/tbs/src/scene/kalay.c').read_text()
    l=(ROOT/'games/tbs/src/scene/lalivero.c').read_text()
    assert k.count('GameFlag_Set(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED)')==1
    assert l.count('GameFlag_Set(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED)')==1
    assert k.index('MsgSarahXianRelayIsaac')<k.index('MsgWeyardSarahSparChoice')
