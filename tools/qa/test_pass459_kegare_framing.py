"""Exercise the exact framing helper, blocked lanes and portrait-side selection."""
from test_pass295_continuity import section, run_c


def test_framing_guards_and_portraits():
    body = section('lalivero.c', 'static s32 Lalivero_FrameKegare(s32 actor, s32 staged) {', '/// Kegare, a demon from another age')
    run_c('''#include <assert.h>
typedef int s32;
#define PIXELS(x) (x)
#define SPEAKER_WINDOW_ABOVE 0x4000
#define SPEAKER_PORTRAIT_LEFT 0x1000
#define SPEAKER_PORTRAIT_RIGHT 0x2000
enum {ACTOR_PARTY_LEADER=0, ACTOR_MIA=3, KEGARE=28};
struct Coord {struct {int pixel;} part;};
struct Actor {struct Coord x,z;};
static struct Actor leader,mia;
static int missing,blocked,checks,steps,faces,frames,speed;
static struct Actor *Actor_GetById(int a){return missing==a+1?0:(a==ACTOR_MIA?&mia:&leader);}
static int Lalivero_KegareMiaLaneClear(int a,int x,int z){assert(a==KEGARE);checks++;return checks!=blocked;}
static void Actor_SetSpeed(int a,int x,int z){assert(a==KEGARE&&x==1&&z==0);speed++;}
static void Actor_WalkToAndWait(int a,int x,int z){int xs[]={376,376,328,328},zs[]={328,344,344,328};assert(a==KEGARE&&steps<4&&x==xs[steps]&&z==zs[steps]);steps++;}
static void Actor_FaceActor(int a,int b,int c){assert(a!=b&&c==0);faces++;}
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int glide){assert(x==384&&y==-1&&z==304&&!glide);frames++;}
'''+body+'''
int main(void){for(int mode=0;mode<10;mode++){
leader.z.part.pixel=330;mia.x.part.pixel=424;missing=blocked=checks=steps=faces=frames=speed=0;
if(mode==1){missing=1;}
if(mode==2){missing=4;}
if(mode==3){leader.z.part.pixel=296;}
if(mode==4){mia.x.part.pixel=376;}
if(mode>=5&&mode<=8){blocked=mode-4;}
int ok=Lalivero_FrameKegare(KEGARE,mode!=9);assert(ok==(mode==0));assert(steps==4*ok&&frames==ok&&faces==3*ok&&speed==ok);
assert(Lalivero_KegareSpeaker(KEGARE,ok)==(KEGARE|(ok?0x5000:0)));
assert(Lalivero_KegareSpeaker(ACTOR_MIA,ok)==(ACTOR_MIA|(ok?0x6000:0)));
assert(Lalivero_KegareSpeaker(ACTOR_PARTY_LEADER,ok)==(ACTOR_PARTY_LEADER|(ok?0x5000:0)));
}return 0;}
''')
