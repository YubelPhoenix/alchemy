"""Exact-source Wraith sighting guard tests; not native visual acceptance."""
from test_pass295_continuity import ROOT, run_c, section
import re, subprocess


def test_wraith_sightings_only_once_and_never_after_victory():
    body=section('umbral_rift.c','static void UmbralRift_WraithPrepare(s32 actor) {','/// ??? and Heart stand in black')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_DARK_RIFT_KARIS_BEATEN,FLAG_RIFT_WRAITH_GLIMPSED,FLAG_RIFT_WRAITH_APPROACHED};
enum{ACTOR_PARTY_LEADER,ACTOR_IVAN,ACTOR_FRACTURED_WRAITH,ACTOR_MAZE_WRAITH};
enum{SPRITE_COLOR_HIDDEN,SPRITE_COLOR_BLACK,FACING_EAST,FACING_WEST,FACING_NORTH,MsgRiftWraithApproach,MsgRiftWraithIvanQuestion};
#define PIXELS(x) ((x)*65536)
static int flags[3],present,vanishes,hidden,black,priority,moved,starts,ends,lines,faces,waits;
static int GameFlag_Get(int f){return flags[f];}static void GameFlag_Set(int f){flags[f]=1;}
static int Actor_GetById(int a){assert(a==ACTOR_FRACTURED_WRAITH||a==ACTOR_MAZE_WRAITH);return present;}
static void Actor_ConfigureSpriteColor(int a,int c){(void)a;if(c==SPRITE_COLOR_HIDDEN)hidden++;else{assert(c==SPRITE_COLOR_BLACK);black++;}}
static void Actor_SetSpritePriority(int a,int p){(void)a;assert(p==1);priority++;}
static void Actor_SetPosition(int a,int x,int z){(void)a;assert(x==PIXELS(-9)&&z==PIXELS(488));moved++;}
static void UmbralRift_FlickerOut(int a,int b){assert(a==b);vanishes++;}
static void Actor_SetSpeed(int a,int v,int accel){assert(a==ACTOR_PARTY_LEADER&&v==PIXELS(1)&&accel==PIXELS(1)/2);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(a==ACTOR_PARTY_LEADER&&x==392&&z==280);}
static void Actor_FaceDirection(int a,int f,int t){(void)a;(void)f;(void)t;faces++;}
static void Event_WaitFrames(int f){assert(f>0);waits++;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void FieldMessage_Show(int m,int a){assert(m==MsgRiftWraithApproach&&a==1);lines++;}
static void UmbralRift_Say(int m,int a){assert(m==MsgRiftWraithIvanQuestion&&a==ACTOR_IVAN);lines++;}
'''+body+'''
int main(void){for(int i=0;i<8;i++)for(present=0;present<2;present++){
 for(int f=0;f<3;f++)flags[f]=(i>>f)&1;
 vanishes=hidden=black=priority=moved=starts=ends=lines=faces=waits=0;
 UmbralRift_WraithPrepare(ACTOR_FRACTURED_WRAITH);
 assert(hidden==(present&&flags[0]));assert(black==(present&&!flags[0]));
 assert(priority==black&&moved==hidden);
 int g=present&&!flags[0]&&!flags[1],a=present&&!flags[0]&&!flags[2];
 vanishes=hidden=moved=0;
 UmbralRift_WraithGlimpse();UmbralRift_WraithApproach();
 UmbralRift_WraithGlimpse();UmbralRift_WraithApproach();
 assert(vanishes==g+a&&hidden==g+a&&moved==g+a);
 assert(starts==a&&ends==a&&lines==2*a);
 assert(flags[1]==(((i>>1)&1)||g)&&flags[2]==(((i>>2)&1)||a)&&flags[0]==(i&1));
 }return 0;}
''')


def test_only_two_maze_step_cells_changed_and_ritual_access_unchanged():
    p='games/tbs/src/map/map_182/map.txt'
    old=subprocess.check_output(['git','show','ff6d53821c:'+p],cwd=ROOT,text=True).splitlines()
    new=(ROOT/p).read_text().splitlines()
    changed=[]
    assert len(old)==len(new)
    for y,(a,b) in enumerate(zip(old,new)):
        if a==b:continue
        for x,(c,d) in enumerate(zip(a.split(),b.split())):
            if c==d:continue
            v=c.split(':');w=d.split(':');assert v[0]==w[0] and v[2]==w[2] and v[1]=='0' and w[1]=='24'
            changed.append((x,y-1))
    assert changed==[(25,17),(26,17)]
    s=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()
    assert '{TRIGGER_EXIT, UMBRAL_MAZE_TO_RITUAL, CONDITION_ALWAYS,' in s
    ritual=section('umbral_rift.c','static void UmbralRift_SeeRitual(void) {','/// After the fight the Wraith')
    assert 'FLAG_RIFT_WRAITH_' not in ritual
    assert 'UmbralRift_KarisSay(MsgDarkRiftKaris016, ACTOR_RITUAL_KARIS);' in s
    assert 'MsgRiftWraithIvanAfter : MsgDarkRiftKaris018, ACTOR_IVAN)' in s
