"""Exercise the installed two-door callback, including stale save flags."""
from test_pass295_continuity import ROOT, run_c, section


def test_ground_floor_door_callbacks_and_save_matrix():
    source = (ROOT / 'games/tbs/src/scene/lunpa_fortress.c').read_text()
    count = source[source.index('enum { LUNPA_GROUND_FLOOR_DOOR_COUNT'):].splitlines()[0]
    table = source[source.index('u32 gLunpaFortressGroundFloorDoorCells[] = {'):].split('};', 1)[0] + '};'
    callbacks = section('lunpa_fortress.c', 'static void LunpaFortress_OpenGroundFloorDoor(s32 doorIndex) {', '/// Lunpa Fortress, every scene')
    approach = section('lunpa_fortress.c', 'static void LunpaFortress_CheckGroundFloorDoorApproach(void) {', '/// Every frame in LunpaFortressUpperFloor')
    restore = section('lunpa_fortress.c', 'static void LunpaFortress_RestoreGroundFloorDoors(void) {', '/// LunpaFortressUpperFloor\'s opened cell doors')
    run_c(r'''
#include <assert.h>
typedef int s32;
typedef unsigned u32;
enum {MB_LUNPA_FORTRESS_FIRST_DOOR=40, GROUND_FLOOR_DOOR_FLAG=0x35a, ITEM_CELL_KEY=0xea, SE_GATE_MOVE=1, Q16_ONE=65536};
#define PIXELS(x) ((x)*Q16_ONE)
static struct FieldWork {int stepTrigger, transitionActive;} work;
struct Actor {struct {int fixed;} x,z;};
enum {ACTOR_PARTY_LEADER=0};
static struct Actor leader={{PIXELS(696)},{PIXELS(504)}};
static struct Actor *Actor_GetById(int id){assert(id==ACTOR_PARTY_LEADER);return &leader;}
static struct FieldWork *gFieldWork=&work;
static int flags[3], held, copies, attributes, sound, shake;
static int GameFlag_Get(int f){assert(f>=0x35a&&f<=0x35c);return flags[f-0x35a];}
static void GameFlag_Set(int f){assert(f>=0x35a&&f<0x35c);flags[f-0x35a]=1;}
static int PartyInventory_FindMember(int i){assert(i==ITEM_CELL_KEY);return held?0:-1;}
static void MapGrid_CopyCells(int x,int y,int w,int h,int dx,int dy){(void)x;(void)y;(void)w;(void)h;assert((dy==72&&(dx==28||dx==29))||(dy==92&&(dx==43||dx==44)));copies++;}
static void MapGrid_CopyCellAttributeRect(int x,int y,int w,int h,int dx,int dy){assert(x==dx&&dy==y+1&&w==1&&h==1);attributes++;}
static void Event_PlaySong(int s){assert(s==SE_GATE_MOVE);sound++;}
static void MapGrid_SetShake(int x,int y,int t){(void)x;(void)y;(void)t;shake++;}
''' + count + '\n' + table + '\n' + callbacks + restore + approach + r'''
int main(void){
assert(sizeof(gLunpaFortressGroundFloorDoorCells)/sizeof(u32)==2*LUNPA_GROUND_FLOOR_DOOR_COUNT);
for(int f=0;f<8;f++){
flags[0]=f&1;flags[1]=(f>>1)&1;flags[2]=(f>>2)&1;copies=attributes=0;
LunpaFortress_RestoreGroundFloorDoors();assert(copies==2*(flags[0]+flags[1]));assert(attributes==flags[0]+flags[1]);assert(flags[2]==((f>>2)&1));}
for(int i=-1;i<4;i++){for(int k=0;k<2;k++){
held=k;flags[0]=flags[1]=0;flags[2]=1;copies=attributes=sound=shake=0;
work.stepTrigger=40+i;LunpaFortress_UnlockGroundFloorDoor();int valid=k&&i>=0&&i<2;
assert(copies==2*valid&&attributes==valid&&sound==valid&&shake==2*valid);
assert(flags[0]==(valid&&i==0)&&flags[1]==(valid&&i==1)&&flags[2]==1);}}
for(int active=0;active<2;active++){for(int k=0;k<2;k++){
held=k;flags[0]=flags[1]=0;flags[2]=1;copies=attributes=sound=shake=0;
work.stepTrigger=123;work.transitionActive=active;
LunpaFortress_CheckGroundFloorDoorApproach();int valid=active&&k;
assert(work.stepTrigger==123&&copies==2*valid&&attributes==valid&&sound==valid&&shake==2*valid);
assert(flags[0]==0&&flags[1]==valid&&flags[2]==1);
LunpaFortress_CheckGroundFloorDoorApproach();assert(copies==2*valid);}}
copies=attributes=0;LunpaFortress_OpenGroundFloorDoor(-1);LunpaFortress_OpenGroundFloorDoor(2);LunpaFortress_OpenGroundFloorDoor(99);assert(!copies&&!attributes);return 0;}
''')
