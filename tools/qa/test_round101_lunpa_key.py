"""Exact-source tests for Cell Key acquisition and recovery."""
from test_pass295_continuity import ROOT, run_c, section
import subprocess

STUB = r'''
#include <assert.h>
typedef int s32;
enum {ITEM_CELL_KEY=0xea,ACTOR_UPPER_FLOOR_CELL_KEY=9,ACTOR_PARTY_LEADER=1,FACING_SOUTH,ANIM_STAND};
enum {FLAG_LUNPA_FORTRESS_CELL_KEY,FLAG_DODONPA_LOCKED_UP};
#define PIXELS(x) (x)
static int held, accepted, hidden, flags[2];
static int PartyInventory_FindMember(int i){assert(i==ITEM_CELL_KEY);return held?0:-1;}
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void Actor_SetPosition(int a,int x,int z){assert(a==ACTOR_UPPER_FLOOR_CELL_KEY&&x==0&&z==0);hidden++;}
'''

def test_key_pickup_retains_actor_if_declined():
    body=section('lunpa_fortress.c','static void LunpaFortress_TakeCellKey(void) {','/// Where the patrolling pair')
    run_c(STUB+r'''
#define Import_ActorSetPosition Actor_SetPosition
struct Actor {struct {int fixed;} x,z;int facing;};
static struct Actor leader={{264},{868},32768};
static struct Actor *Actor_GetById(int a){assert(a==ACTOR_PARTY_LEADER);return &leader;}
static void Actor_ResetAndSetPositionInMode2(int a,int x,int z){assert(a==ACTOR_PARTY_LEADER);leader.x.fixed=x;leader.z.fixed=z;}
#define Actor_WaitForMoveById(a) ((void)0)
static void Actor_ArmCallback(int a,int b,int c){assert(a==ACTOR_PARTY_LEADER&&c==0);leader.facing=b;}
static void Actor_FaceActor(int a,int b,int c){assert(a==ACTOR_PARTY_LEADER&&b==ACTOR_UPPER_FLOOR_CELL_KEY&&c==0);leader.facing=49152;}
#define Event_WaitFrames(a) ((void)0)
#define Import_ActorSetAnimation(a,b) ((void)0)
#define ItemDisplay_ShowItem(a,b) ((void)0)
static int PartyInventory_GiveItem(int i,int unused){assert(i==ITEM_CELL_KEY);held=accepted;return accepted?0:-1;}
'''+body+r'''
int main(void){(void)GameFlag_Get;(void)GameFlag_Clear;
accepted=0;LunpaFortress_TakeCellKey();assert(!held&&!flags[0]&&!hidden);
assert(leader.x.fixed==264&&leader.z.fixed==868&&leader.facing==49152);
accepted=1;LunpaFortress_TakeCellKey();assert(held&&flags[0]&&hidden==1);assert(leader.z.fixed==792);return 0;}
''')

def test_key_reentry_state_matrix():
    body=section('lunpa_fortress.c','  // Recover a discarded key','  switch (gSaveBlock.entrance) {')
    run_c(STUB+'static void restore(void){\n'+body+r'''}
int main(void){(void)accepted;for(int f=0;f<8;f++){held=f&1;flags[0]=(f>>1)&1;flags[1]=(f>>2)&1;hidden=0;restore();assert(hidden==(held||(f&2&&f&4)));assert(flags[0]==(held||(f&2&&f&4)));}return 0;}
''')

def test_rescue_and_trigger_tables_unchanged():
    p='games/tbs/src/scene/lunpa_fortress.c'
    old=subprocess.check_output(['git','show','c4e3c4ba61:'+p],cwd=ROOT,text=True)
    live=(ROOT/p).read_text()
    for a,b in [('static void LunpaFortress_FindHammet(void) {','static void LunpaFortress_TalkToDonpa(void) {'),('struct ActorTemplate gLunpaFortressUpperFloorActorTemplates[] = {','u32 gLunpaFortressGroundFloorDoorCells[] = {')]:
        def extract(s):return s[s.index(a):s.index(b,s.index(a))]
        # R534 removes only the two phantom ground-floor step triggers.
        expected = extract(old)
        if a.startswith("struct ActorTemplate"):
            expected = "".join(line for line in expected.splitlines(keepends=True)
                if not ("MB_LUNPA_FORTRESS_FIRST_DOOR + 2" in line and "GROUND_FLOOR_DOOR_FLAG + 2" in line))
        assert expected==extract(live)
