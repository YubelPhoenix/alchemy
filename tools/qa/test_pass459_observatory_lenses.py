"""The actual Observatory hall mechanism, art and collision; native still separate."""
import pytest
from collections import deque
from test_pass295_continuity import ROOT, run_c


@pytest.mark.skip(reason="The hall was rebuilt in R664 (observatory_hall.py); tools/qa/test_observatory_hall.py holds these promises for the new map.")
def test_lens_position_direction_all_orders_and_restore():
    src=(ROOT/'games/tbs/src/scene/observatory_desert.inc').read_text()
    body=src[src.index('static void Observatory_OpenGate'):src.index('/* Keep the native chest marker')]
    init=src[src.index('static void Observatory_Initialize'):src.index('static const struct SceneEntrance')]
    run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;
#define PIXELS(x) ((x)*65536)
enum {ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED=4,FLAG_OBSERVATORY_MOVE=0,FLAG_OBSERVATORY_FORCE,FLAG_OBSERVATORY_REVEAL,FLAG_OBSERVATORY_ALIGNED,FLAG_OBSERVATORY_REWARD,FLAG_OBSERVATORY_GUARD_PENDING,FLAG_OBSERVATORY_GUARD_WON,FLAG_KEEP_PARTY_POSITION,FLAG_OBSERVATORY_ARCHIVE_OPEN,SE_STONE_GRIND=100,MsgObservatoryLensesOpen=101,MsgObservatoryLensSet=102,MsgObservatoryRelayReady,MsgObservatoryRelayHint,MsgObservatoryRelayDark,MsgObservatoryArchiveLight,MsgObservatoryArchiveGap,MsgObservatoryRelayOpen,MsgObservatoryMoveMiss,MsgObservatoryForceMiss};
typedef union {int32_t fixed;struct{uint16_t sub;int16_t pixel;}part;} Coord;
struct Actor {Coord x,z;}; static struct Actor actors[6];
static char SceneId_ObservatoryHall,SceneId_ObservatorySummit,SceneId_ObservatoryExterior;
static struct {s32 sceneId;int entrance,sequenceResult;} gSaveBlock;
static int flags[9],archiveCopies,copies,starts,ends,shown,missing;
static struct Actor* Actor_GetById(int i){return missing==i?0:&actors[i];}
static void Actor_SetPosition(int i,int x,int z){actors[i].x.fixed=x;actors[i].z.fixed=z;}
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static int lights[3], transmission, camera_moves, camera_follow;
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int speed){assert(y==-1&&z==PIXELS(280)&&speed==1);assert(x==PIXELS(552)||x==PIXELS(440));camera_moves++;}
static void FieldCamera_WaitForArrival(void){}
static void Event_WaitFrames(int frames){assert(frames==4||frames==16);}
static void FieldCamera_FollowActor(int actor,int speed){assert(actor==ACTOR_PARTY_LEADER&&speed==1);camera_follow++;}
static void MapGrid_CopyCells(int sx,int sy,int w,int h,int x,int y){
 if(sy==1){assert(h==1&&y==17&&sx>=96&&sx<112&&x==sx-96+23);assert(w==1||(sx==96&&w==16));transmission+=w;return;}
 if(sx==52){assert(sy==32&&w==2&&h==1&&x==29&&y==21);archiveCopies++;return;}
 if(sx==48){assert(sy==32&&w==4&&h==1&&x==16&&y==3);copies++;return;}
 assert(sy==0&&w==3&&h==1&&sx>=96&&sx<=120&&(sx-96)%3==0);
 int lens=(sx-96)/9,row=((sx-96)%9)/3;
 int xx[]={7,39,39},yy[]={13,8,25};assert(x==xx[lens]&&y==yy[lens]+row);lights[lens]++;
}
static void Sound_PlaySong(int i){assert(i==SE_STONE_GRIND);}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void FieldMessage_Show(int m,int p){assert(p==1);shown=m;}
'''+body+init+'''
static void cast(int i){
 if(i==0){Actor_SetPosition(4,PIXELS(136),PIXELS(232));Observatory_Move();}
 if(i==1){Actor_SetPosition(0,PIXELS(648),PIXELS(192));Observatory_Force();}
 if(i==2){Actor_SetPosition(0,PIXELS(648),PIXELS(424));Observatory_Reveal();}
}
int main(void){
 int orders[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
 missing=-1;
 for(int n=0;n<6;n++){
 memset(flags,0,sizeof(flags));memset(lights,0,sizeof(lights));copies=starts=ends=shown=transmission=camera_moves=camera_follow=0;
 gSaveBlock.sceneId=(s32)&SceneId_ObservatoryHall;
 Actor_SetPosition(4,PIXELS(104),PIXELS(232));Observatory_Move();
 assert(!flags[0]&&actors[4].x.fixed==PIXELS(120)&&!copies&&shown==MsgObservatoryMoveMiss);
 Actor_SetPosition(0,PIXELS(648),PIXELS(144));Observatory_Force();
 assert(!flags[1]&&!copies&&shown==MsgObservatoryForceMiss);
 Actor_SetPosition(0,PIXELS(624),PIXELS(192));Observatory_Force();
 assert(!flags[1]&&!copies&&shown==MsgObservatoryForceMiss);
 Actor_SetPosition(0,PIXELS(320),PIXELS(424));Observatory_Reveal();
 assert(!flags[2]&&!copies&&starts==3&&ends==3);
 for(int i=0;i<3;i++){cast(orders[n][i]);assert(flags[orders[n][i]]);assert(flags[3]==(i==2));assert(copies==(i==2));assert(lights[orders[n][i]]==3);}
 assert(transmission==16&&camera_moves==2&&camera_follow==1);
 assert(starts==6&&ends==6&&shown==MsgObservatoryLensesOpen);assert(lights[0]==3&&lights[1]==3&&lights[2]==3);
 Actor_SetPosition(4,PIXELS(152),PIXELS(232));Observatory_Move();
 assert(actors[4].x.fixed==PIXELS(136)&&copies==1&&starts==6);
 cast(1);cast(2);assert(starts==6&&copies==1);assert(lights[0]==3&&lights[1]==3&&lights[2]==3);
 Actor_SetPosition(4,PIXELS(120),PIXELS(232));Actor_SetPosition(5,PIXELS(648),PIXELS(168));
 Observatory_Initialize();assert(actors[4].x.fixed==PIXELS(136)&&actors[5].z.fixed==PIXELS(152)&&copies==2);assert(lights[0]==6&&lights[1]==6&&lights[2]==6);assert(transmission==32&&camera_moves==2&&camera_follow==1);
 }
 /* Restore each individual saved combination without falsely activating another lens. */
 for(int mask=0;mask<8;mask++){
  memset(flags,0,sizeof(flags));memset(lights,0,sizeof(lights));copies=transmission=0;
  for(int j=0;j<3;j++)flags[j]=(mask>>j)&1;
  flags[FLAG_OBSERVATORY_ALIGNED]=(mask==7);
  Observatory_Initialize();
  for(int j=0;j<3;j++)assert(lights[j]==3*((mask>>j)&1));
  assert(copies==(mask==7));assert(transmission==(mask==7?16:0));
 }
 memset(flags,0,sizeof(flags));copies=0;flags[FLAG_KEEP_PARTY_POSITION]=1;
 Actor_SetPosition(0,PIXELS(280),PIXELS(56));Observatory_Initialize();
 assert(actors[0].z.fixed==PIXELS(72)&&!copies);
 Actor_SetPosition(0,PIXELS(120),PIXELS(232));Observatory_Initialize();
 assert(actors[0].x.fixed==PIXELS(120)&&actors[0].z.fixed==PIXELS(232));
 int migrated[7][2]={{10,20},{11,20},{12,20},{13,20},{13,15},{13,16},{13,19}};
 for(int j=0;j<7;j++){Actor_SetPosition(0,PIXELS(migrated[j][0]*16+8),PIXELS(migrated[j][1]*16+8));Observatory_Initialize();assert(actors[0].x.fixed==PIXELS(232)&&actors[0].z.fixed==PIXELS(280));}
 Actor_SetPosition(0,PIXELS(648),PIXELS(424));Observatory_Initialize();assert(actors[0].x.fixed==PIXELS(648)&&actors[0].z.fixed==PIXELS(424));
 /* An actual defeat leaves all lens flags but never earns a reward. */
 flags[FLAG_KEEP_PARTY_POSITION]=0;flags[FLAG_OBSERVATORY_MOVE]=1;
 flags[FLAG_OBSERVATORY_FORCE]=1;flags[FLAG_OBSERVATORY_REVEAL]=1;
 flags[FLAG_OBSERVATORY_ALIGNED]=1;flags[FLAG_OBSERVATORY_GUARD_PENDING]=1;
 gSaveBlock.entrance=1;gSaveBlock.sequenceResult=-1;
 Observatory_Initialize();assert(!flags[FLAG_OBSERVATORY_GUARD_PENDING]&&!flags[FLAG_OBSERVATORY_GUARD_WON]&&!flags[FLAG_OBSERVATORY_REWARD]);
 assert(flags[FLAG_OBSERVATORY_ALIGNED]&&actors[4].x.fixed==PIXELS(136)&&actors[5].z.fixed==PIXELS(152));
 flags[FLAG_OBSERVATORY_REWARD]=1;Observatory_Initialize();assert(flags[FLAG_OBSERVATORY_GUARD_WON]);
 /* Exercise the archive against the actual native handlers, not a second model. */
 memset(flags,0,sizeof(flags));archiveCopies=0;
 Actor_SetPosition(0,PIXELS(472),PIXELS(312));Observatory_Reveal();
 assert(!flags[FLAG_OBSERVATORY_ARCHIVE_OPEN]&&!archiveCopies);
 Observatory_RelayHint();assert(shown==MsgObservatoryRelayDark);
 flags[FLAG_OBSERVATORY_MOVE]=flags[FLAG_OBSERVATORY_FORCE]=flags[FLAG_OBSERVATORY_REVEAL]=flags[FLAG_OBSERVATORY_ALIGNED]=1;
 Observatory_RelayHint();assert(shown==MsgObservatoryRelayHint);
 Actor_SetPosition(0,PIXELS(496),PIXELS(312));Observatory_Reveal();assert(!archiveCopies);
 Actor_SetPosition(0,PIXELS(472),PIXELS(312));Observatory_Reveal();assert(archiveCopies==1&&flags[FLAG_OBSERVATORY_ARCHIVE_OPEN]&&shown==MsgObservatoryRelayOpen);
 Observatory_Reveal();assert(archiveCopies==1);
 Observatory_Initialize();assert(archiveCopies==2);
 Observatory_RelayHint();assert(shown==MsgObservatoryRelayReady);
 Observatory_ArchiveLight();assert(shown==MsgObservatoryArchiveLight);Observatory_ArchiveGap();assert(shown==MsgObservatoryArchiveGap);
 /* The native map's ordinary-floor cells must preserve valid positions;
  * invalid legacy saves relocate to the new safe portal forecourt. */
 memset(flags,0,sizeof(flags));gSaveBlock.sceneId=(s32)&SceneId_ObservatoryExterior;
 const char *walk[36]={
  "00000000000000000000000000000000",
  "00000000000000000000000000000000",
  "00000000000000000000000000000000",
  "00000000000000000000000000000000",
  "00000000100000000000000000000000",
  "00001111111000000000000000000000",
  "00011111110000000000000000000000",
  "00010000000000000000000000000000",
  "00010000000000000000000000000000",
  "00110000000000000000000000011100",
  "01111000110000000000000000011110",
  "00111111111000000000000000111110",
  "00000111111000000000000000111100",
  "00000011111100000000000001111000",
  "00000011111100000000000001111000",
  "00000011111110000000000011110000",
  "00000011111111111111111111000000",
  "00000111111111111111111111000000",
  "00001111111111111111111111000000",
  "00000111111111111111111111100000",
  "00000000110000111111111111110000",
  "00000000000000011111100001100000",
  "00000000000000000111000000000000",
  "00000000000000000111000000000000",
  "00000000000000000111000000000000",
  "00000000000000000111000000000000",
  "00000000000000000111000000000000",
  "00000000010000111111100000000000",
  "00000000111011111111110000000000",
  "00000001111111011111110000000000",
  "00000000011101111111110000000000",
  "00000000111111101111110000000000",
  "00000000101111111111110000000000",
  "00000000111101111111110000000000",
  "00000000111111111111111000000000",
  "00000000000000000000000000000000",
 };
 for(int z=0;z<36;z++)for(int x=0;x<32;x++){
   int moved=walk[z][x]!='1';
   flags[FLAG_KEEP_PARTY_POSITION]=1;
   Actor_SetPosition(0,PIXELS(x*16+8),PIXELS(z*16+8));Observatory_Initialize();
   assert(actors[0].x.fixed==PIXELS(moved?296:x*16+8));
   assert(actors[0].z.fixed==PIXELS(moved?264:z*16+8));
 }
 flags[FLAG_KEEP_PARTY_POSITION]=0;Actor_SetPosition(0,PIXELS(200),PIXELS(24));Observatory_Initialize();
 assert(actors[0].x.fixed==PIXELS(200)&&actors[0].z.fixed==PIXELS(24));
 return 0;
}''')


@pytest.mark.skip(reason="The hall was rebuilt in R664 (observatory_hall.py); tools/qa/test_observatory_hall.py holds these promises for the new map.")
def test_actual_grid_gate_and_all_mechanism_approaches():
    p=ROOT/'games/tbs/src/map/fab_observatory_desert_hall/map.txt'
    rows=[line.split() for line in p.read_text().splitlines()[1:]]
    def behavior(x,y):return int(rows[y][x].split(':')[1],16)
    assert [behavior(x,3) for x in range(16,20)]==[255]*4
    assert [behavior(x,32) for x in range(48,52)]==[0,2,2,0]
    # The hidden source is outside the three rendered layers.
    assert all(48<=x<96 and 32<=32<64 for x in range(48,52))
    def reach():
        walk={(x,y) for y in range(32) for x in range(48) if behavior(x,y)!=255}
        seen={(17,29)};todo=deque(seen)
        while todo:
            x,y=todo.popleft()
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q in walk and q not in seen:seen.add(q);todo.append(q)
        return seen
    before=reach()
    assert {(6,14),(7,14),(8,14),(40,12),(40,10),(40,9),(40,26),(17,4),(17,30),(18,30)}<=before
    assert not {(17,3),(18,3)}&before
    rows[3][16:20]=rows[32][48:52]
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
