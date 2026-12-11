"""Exercise the actual earned Suhalla dialogue, with no identity revelation."""
from test_pass295_continuity import section, run_c, ROOT

def test_earned_heart_and_mystery_exchange():
    code=section('umbral_rift.c','  // A defeated Heart already knows Isaac is not Matthew;', '  UmbralRift_Say(MsgDarkRiftPre029, ACTOR_RIFT_HEART);')
    run_c('''#include <assert.h>
enum{FLAG_DARK_HEART_BEATEN,ACTOR_RIFT_HEART,ACTOR_RIFT_MYSTERY};
enum{MsgRiftHeartSuhallaRecognition,MsgDarkRiftPre025,MsgDarkRiftPre028,MsgRiftMysterySuhallaRebuke};
static int victory, n, seen[4], speaker[4];
static int GameFlag_Get(int f){assert(f==FLAG_DARK_HEART_BEATEN);return victory;}
static void UmbralRift_Say(int m,int a){seen[n]=m;speaker[n++]=a;}
static void Actor_FaceActor(int a,int b,int c){(void)a;(void)b;(void)c;}
static void exchange(void){'''+code+'''}
int main(void){for(victory=0;victory<2;victory++){n=0;exchange();assert(n==2+victory);
assert(seen[0]==(victory?MsgRiftHeartSuhallaRecognition:MsgDarkRiftPre025)&&speaker[0]==ACTOR_RIFT_HEART);
assert(seen[1]==MsgDarkRiftPre028&&speaker[1]==ACTOR_RIFT_MYSTERY);
if(victory)assert(seen[2]==MsgRiftMysterySuhallaRebuke&&speaker[2]==ACTOR_RIFT_MYSTERY);
}return 0;}
''')
