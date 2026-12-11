"""The actual Observatory hall mechanism, art and collision; native still separate."""
from collections import deque
from test_pass295_continuity import ROOT, run_c


def test_lens_position_direction_all_orders_and_restore():
    src=(ROOT/'games/tbs/src/scene/observatory_desert.inc').read_text()
    body=src[src.index('static void Observatory_OpenGate'):src.index('/* Keep the native chest marker')]
    init=src[src.index('static void Observatory_Initialize'):src.index('static const struct SceneEntrance')]
    run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;
#define PIXELS(x) ((x)*65536)
enum {ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED=4,FLAG_OBSERVATORY_MOVE=0,FLAG_OBSERVATORY_FORCE,FLAG_OBSERVATORY_REVEAL,FLAG_OBSERVATORY_ALIGNED,FLAG_OBSERVATORY_REWARD,FLAG_OBSERVATORY_GUARD_PENDING,FLAG_OBSERVATORY_GUARD_WON,FLAG_KEEP_PARTY_POSITION,SE_STONE_GRIND=100,MsgObservatoryLensesOpen=101,MsgObservatoryLensSet=102};
typedef union {int32_t fixed;struct{uint16_t sub;int16_t pixel;}part;} Coord;
struct Actor {Coord x,z;}; static struct Actor actors[6];
static char SceneId_ObservatoryHall,SceneId_ObservatorySummit;
static struct {s32 sceneId;int entrance,sequenceResult;} gSaveBlock;
static int flags[8],copies,starts,ends,shown,missing;
static struct Actor* Actor_GetById(int i){return missing==i?0:&actors[i];}
static void Actor_SetPosition(int i,int x,int z){actors[i].x.fixed=x;actors[i].z.fixed=z;}
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void MapGrid_CopyCells(int sx,int sy,int w,int h,int x,int y){assert(sx==36&&sy==32&&w==4&&h==1&&x==16&&y==3);copies++;}
static void Sound_PlaySong(int i){assert(i==SE_STONE_GRIND);}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void FieldMessage_Show(int m,int p){assert(p==1);shown=m;}
'''+body+init+'''
static void cast(int i){
 if(i==0){Actor_SetPosition(4,PIXELS(136),PIXELS(232));Observatory_Move();}
 if(i==1){Actor_SetPosition(0,PIXELS(440),PIXELS(288));Observatory_Force();}
 if(i==2){Actor_SetPosition(0,PIXELS(280),PIXELS(424));Observatory_Reveal();}
}
int main(void){
 int orders[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
 missing=-1;
 for(int n=0;n<6;n++){
 memset(flags,0,sizeof(flags));copies=starts=ends=shown=0;
 gSaveBlock.sceneId=(s32)&SceneId_ObservatoryHall;
 Actor_SetPosition(4,PIXELS(104),PIXELS(232));Observatory_Move();
 assert(!flags[0]&&actors[4].x.fixed==PIXELS(120)&&!copies);
 Actor_SetPosition(0,PIXELS(440),PIXELS(240));Observatory_Force();
 assert(!flags[1]&&!copies);
 Actor_SetPosition(0,PIXELS(416),PIXELS(288));Observatory_Force();
 assert(!flags[1]&&!copies);
 Actor_SetPosition(0,PIXELS(320),PIXELS(424));Observatory_Reveal();
 assert(!flags[2]&&!copies);
 for(int i=0;i<3;i++){cast(orders[n][i]);assert(flags[orders[n][i]]);assert(flags[3]==(i==2));assert(copies==(i==2));}
 assert(starts==3&&ends==3&&shown==MsgObservatoryLensesOpen);
 Actor_SetPosition(4,PIXELS(152),PIXELS(232));Observatory_Move();
 assert(actors[4].x.fixed==PIXELS(136)&&copies==1&&starts==3);
 cast(1);cast(2);assert(starts==3&&copies==1);
 Actor_SetPosition(4,PIXELS(120),PIXELS(232));Actor_SetPosition(5,PIXELS(440),PIXELS(264));
 Observatory_Initialize();assert(actors[4].x.fixed==PIXELS(136)&&actors[5].z.fixed==PIXELS(248)&&copies==2);
 }
 memset(flags,0,sizeof(flags));copies=0;flags[FLAG_KEEP_PARTY_POSITION]=1;
 Actor_SetPosition(0,PIXELS(280),PIXELS(56));Observatory_Initialize();
 assert(actors[0].z.fixed==PIXELS(72)&&!copies);
 Actor_SetPosition(0,PIXELS(120),PIXELS(232));Observatory_Initialize();
 assert(actors[0].x.fixed==PIXELS(120)&&actors[0].z.fixed==PIXELS(232));
 /* An actual defeat leaves all lens flags but never earns a reward. */
 flags[FLAG_KEEP_PARTY_POSITION]=0;flags[FLAG_OBSERVATORY_MOVE]=1;
 flags[FLAG_OBSERVATORY_FORCE]=1;flags[FLAG_OBSERVATORY_REVEAL]=1;
 flags[FLAG_OBSERVATORY_ALIGNED]=1;flags[FLAG_OBSERVATORY_GUARD_PENDING]=1;
 gSaveBlock.entrance=1;gSaveBlock.sequenceResult=-1;
 Observatory_Initialize();assert(!flags[FLAG_OBSERVATORY_GUARD_PENDING]&&!flags[FLAG_OBSERVATORY_GUARD_WON]&&!flags[FLAG_OBSERVATORY_REWARD]);
 assert(flags[FLAG_OBSERVATORY_ALIGNED]&&actors[4].x.fixed==PIXELS(136)&&actors[5].z.fixed==PIXELS(248));
 flags[FLAG_OBSERVATORY_REWARD]=1;Observatory_Initialize();assert(flags[FLAG_OBSERVATORY_GUARD_WON]);
 return 0;
}''')


def test_actual_grid_gate_and_all_mechanism_approaches():
    p=ROOT/'games/tbs/src/map/fab_observatory_desert_hall/map.txt'
    rows=[line.split() for line in p.read_text().splitlines()[1:]]
    def behavior(x,y):return int(rows[y][x].split(':')[1],16)
    assert [behavior(x,3) for x in range(16,20)]==[255]*4
    assert [behavior(x,32) for x in range(36,40)]==[0,2,2,0]
    # The hidden source is outside the three rendered layers.
    assert all(36<=x<72 and 32<=32<64 for x in range(36,40))
    def reach():
        walk={(x,y) for y in range(32) for x in range(36) if behavior(x,y)!=255}
        seen={(17,29)};todo=deque(seen)
        while todo:
            x,y=todo.popleft()
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q in walk and q not in seen:seen.add(q);todo.append(q)
        return seen
    before=reach()
    assert {(6,14),(7,14),(8,14),(27,17),(27,16),(27,15),(17,26),(17,4),(17,30),(18,30)}<=before
    assert not {(17,3),(18,3)}&before
    rows[3][16:20]=rows[32][36:40]
    after=reach()
    assert {(17,3),(18,3)}<=after and before<=after
    assert after-before=={(x,3) for x in range(16,20)}


def test_guardian_defeat_route_is_local_and_pending_cannot_leak():
    src=(ROOT/'games/tbs/src/scene/observatory_desert.inc').read_text()
    guardian=src[src.index('static void Observatory_Guardian'):src.index('static void Observatory_Initialize')]
    assert 'Event_SetDefeatDestination((s32)&SceneId_ObservatoryHall,1)' in guardian
    assert 'Event_SetAfterBattleDestination((s32)&SceneId_ObservatorySummit,2)' in guardian
    defeat=(ROOT/'games/tbs/src/overworld/overworld/sequence_manager.c').read_text()
    loss=defeat[defeat.index('if (result == -1)'):defeat.index('sceneId = gSaveBlock.defeatScene;')]
    assert 'GameFlag_ClearFar(FLAG_OBSERVATORY_GUARD_PENDING);' in loss
