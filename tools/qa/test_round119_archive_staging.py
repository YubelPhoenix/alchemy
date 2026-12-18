"""Archive-local stage/restore and exact runtime scope relative to Round118."""
from pathlib import Path
import subprocess
from test_pass295_continuity import run_c
ROOT=Path(__file__).resolve().parents[2]
P='games/tbs/src/scene/umbral_rift.c'
BASE='93a611c2ce'
ROUND119='1aa99ae44c6264c97a742534c760df8cde3a5b8d'
S=(ROOT/P).read_text()
OLD=subprocess.check_output(['git','show',BASE+':'+P],cwd=ROOT,text=True)
START='// Optional archive: two records can be read in either order. The return is never gated.\n'
END='static struct SceneEntrance sUmbralArchiveEntrances[]'
def chunk(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
def test_scope():
    # Audit the original scope claim on the actual historical change. Later
    # Rift development must not be required to match the Round118 whole file.
    # The live archive behavior below still compiles the current scene source.
    historical=subprocess.check_output(['git','show',ROUND119+':'+P],cwd=ROOT,text=True)
    s=historical.replace(chunk(historical,START,END),chunk(OLD,START,END),1)
    s=s.replace('    struct Actor *west = Actor_Get(ACTOR_ARCHIVE_WEST);\n','',1)
    s=s.replace('    // The west record needs a clear reading space away from the shelf.\n    if (west && west->x.fixed == PIXELS(136) && west->z.fixed == PIXELS(280))\n      Actor_SetPosition(ACTOR_ARCHIVE_WEST, PIXELS(152), PIXELS(280));\n','',1)
    a=chunk(s,'static struct ActorTemplate sUmbralArchiveActors[]','static struct Trigger sUmbralArchiveTriggers[]')
    assert s.replace(a,a.replace('PIXELS(152), 0, PIXELS(280)','PIXELS(136), 0, PIXELS(280)'),1)==OLD

def test_reading_pose_and_reward_restore():
    # Exercise exact helper and event functions with four approach directions,
    # all reward outcomes, and repeated interactions. No scene engine changes.
    run_c('''#include <assert.h>
typedef int s32;
#define PIXELS(n) ((n)*65536)
enum {ACTOR_PARTY_LEADER,ACTOR_ARCHIVE_WEST,ACTOR_ARCHIVE_EAST,ACTOR_ARCHIVE_REWARD};
enum {FLAG_RIFT_ARCHIVE_WEST,FLAG_RIFT_ARCHIVE_EAST,FLAG_RIFT_ARCHIVE_CLAIMED};
enum {MsgRiftArchiveWest,MsgRiftArchiveEast,MsgRiftArchiveEmpty,MsgRiftArchiveHint,MsgRiftArchiveFull,MsgRiftArchiveReward};
enum {ITEM_WATER_OF_LIFE=189};
struct Actor {struct {int fixed;} x,y,z;} actors[4];
static int flags[3],full,adds,items,msg,expectedActor,dx,dy;
static struct Actor *Actor_Get(int id){return &actors[id];}
static void Event_Start(void){}
static void Event_End(void){assert(actors[expectedActor].x.fixed==PIXELS(152));assert(actors[expectedActor].y.fixed==0);}
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static int PartyInventory_Add(int item){assert(item==189);adds++;if(full)return -1;items++;return 0;}
static void FieldMessage_Show(int m,int f){assert(f==1);msg=m;assert(actors[expectedActor].x.fixed==PIXELS(152+dx));assert(actors[expectedActor].y.fixed==PIXELS(dy));}
static void ItemDisplay_ShowItem(int item,int mode){assert(item==189&&mode==3);}
''' + chunk(S,'static s32 UmbralRift_ArchiveRaise',END)+'''
int main(void){for(int d=0;d<4;d++){
 int px[]={0,0,16,-16},pz[]={16,-16,0,0};
 dx=d==1?-20:0;dy=d==0?20:d==1?28:0;
 actors[0].x.fixed=PIXELS(152+px[d]);actors[0].z.fixed=PIXELS(280+pz[d]);
 for(int i=1;i<=3;i++){actors[i].x.fixed=PIXELS(152);actors[i].z.fixed=PIXELS(280);actors[i].y.fixed=0;}
 flags[0]=flags[1]=flags[2]=adds=items=0;
 expectedActor=3;UmbralRift_ArchiveReward();assert(msg==MsgRiftArchiveHint&&adds==0);
 expectedActor=1;UmbralRift_ArchiveWest();assert(flags[0]&&msg==MsgRiftArchiveWest);
 expectedActor=2;UmbralRift_ArchiveEast();assert(flags[1]&&msg==MsgRiftArchiveEast);
 expectedActor=3;full=1;UmbralRift_ArchiveReward();assert(msg==MsgRiftArchiveFull&&adds==1&&!flags[2]&&!items);
 full=0;UmbralRift_ArchiveReward();assert(msg==MsgRiftArchiveReward&&adds==2&&flags[2]&&items==1);
 UmbralRift_ArchiveReward();assert(msg==MsgRiftArchiveEmpty&&adds==2&&items==1);
 }return 0;}''')
