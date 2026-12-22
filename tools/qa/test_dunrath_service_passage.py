"""Dunrath F3 shortcut, using the installed map and actual runtime copies."""
from collections import deque
import re
import sys
from round_source_scope import ROOT, function
from test_pass295_continuity import run_c

sys.path[:0] = [str(ROOT/'tools/qa/collision'), str(ROOT/'tools/ashfall_devkit/map_factory')]
import core
import sim
import mapfab

SOURCE = (ROOT/'games/tbs/src/scene/northroad.c').read_text() + (ROOT/'games/tbs/src/scene/dunrath_gates.inc').read_text()   # R664: the copies are generated with the map


def apply(m, name):
    body = function(SOURCE, 'Northroad_Dunrath'+name.replace('Open', 'Copy')); assert 'Northroad_Dunrath'+name.replace('Open', 'Copy')+'();' in function(SOURCE, 'Northroad_Dunrath'+name)
    for args in re.findall(r'MapGrid_CopyCells\(([^)]+)\)', body):
        sx, sy, w, h, dx, dy = map(int, args.split(','))
        for y in range(h):
            for x in range(w):
                m.cells[128*(dy+y)+dx+x] = m.cells[128*(sy+y)+sx+x]


def distance(m, start, goal):
    queue = deque([(start, 0)])
    seen = {start, (36, 32), (42, 31), (7, 20)}
    while queue:
        (x, y), cost = queue.popleft()
        if (x, y) == goal:
            return cost
        for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if p not in seen and m.cell(*p)['behavior'] == 0:
                seen.add(p)
                queue.append((p, cost+1))


def test_physical_shortcut():
    m = core.Map(str(ROOT), 'Field_FabDunrathCitadelF3')
    native = mapfab.Source.get('fab_dunrath_citadel_f3')
    assert (native.W, native.H) == (52,44)
    assert distance(m,(37,30),(32,30)) is None
    apply(m, 'OpenCell')
    assert distance(m,(37,30),(32,30)) == 5
    assert all(m.cell(35,y+44)['metatile']==0 for y in (30,31))
    before = list(m.cells)
    endpoints = ((37,30),(32,21))
    old = distance(m,*endpoints)
    assert sim.walk(m,520,456,12,112)['blocked_at'] is not None
    apply(m, 'OpenPassage')
    new = distance(m,*endpoints)
    assert new < old
    print('Ward to north junction, cardinal steps:', old, new)
    opened_up = {(i%128,i//128) for i,(a,b) in enumerate(zip(before,m.cells)) if a[1]!=b[1]}
    assert opened_up == {(x,y) for x in (32,33) for y in range(22,27)}
    for y in range(22,27):
        for x in (31,34):
            assert m.cell(x,y)['behavior']==255
        for x in (32,33):
            assert m.cell(x,y+44)['metatile']==0
    for x in (520,528,536):
        for start,heading,end in [(456,12,344),(344,4,456)]:
            assert sim.walk(m,x,start,heading,112)['final']==(x,end)
    opened = list(m.cells)
    apply(m,'OpenCell')
    apply(m,'OpenPassage')
    assert m.cells == opened


def test_restoration_all_states():
    names = ('CopyCell','CopyPassage','OpenCell','PassageReady','OpenPassage','Restore')
    body = '\n'.join(function(SOURCE, 'Northroad_Dunrath'+n) for n in names)
    run_c('''#include <assert.h>
typedef int s32;
enum {FLAG_DUNRATH_CELL_RELEASED,FLAG_DUNRATH_PRISONER_RESCUED,FLAG_DUNRATH_PRISONER_DEPARTED};
enum {ACTOR_PARTY_LEADER=0,ACTOR_DUNRATH_POST=9,ACTOR_DUNRATH_PRISONER=10};
struct Axis {struct {int pixel;} part;};
struct Actor {struct Axis x,z;};
static int mask,cell,passage,released;
static struct Actor *Actor_GetById(int id){return 0;}
static int GameFlag_Get(int id){return (mask>>id)&1;}
static void Actor_SetPositionAndReset(int id,int x,int z){}
static void Actor_ReleaseById(int id){assert(id==10);released++;}
static void MapGrid_CopyCells(int sx,int sy,int w,int h,int dx,int dy){
    if(dx==35)cell++;else passage++;
}
'''+body+'''
int main(void){
    for(mask=0;mask<8;mask++){
        cell=passage=released=0;
        Northroad_DunrathRestore();
        assert(cell==2*(mask&1));
        assert(passage==2*(mask==7));
        assert(released==!!(mask&4));
    }
    return 0;
}
''')
    depart = function(SOURCE, 'Northroad_DunrathDeparture')
    assert depart.index('GameFlag_Set(FLAG_DUNRATH_PRISONER_DEPARTED)') < depart.index('Northroad_DunrathOpenPassage()')


def test_interrupted_departure_and_retry():
    body = '\n'.join(function(SOURCE, 'Northroad_Dunrath'+n)
                     for n in ('CopyPassage', 'PassageReady', 'OpenPassage', 'Departure'))
    run_c('''#include <assert.h>
typedef int s32;
enum {FLAG_DUNRATH_CELL_RELEASED,FLAG_DUNRATH_PRISONER_RESCUED,FLAG_DUNRATH_PRISONER_DEPARTED};
enum {ACTOR_PARTY_LEADER,ACTOR_DUNRATH_PRISONER,SE_STONE_RUMBLE};
struct Axis {struct {int pixel;} part;};
struct Actor {struct Axis x,z;};
struct EventforgeWalk {int id,speed,mode,pad,x,z;};
static struct Actor prisoner;
static int present,mask=3,starts,ends,camera,copies,releases,sounds;
static struct Actor *Actor_GetById(int id){return present ? &prisoner : 0;}
static int GameFlag_Get(int id){return (mask>>id)&1;}
static void GameFlag_Set(int id){mask |= 1<<id;}
#define Event_Start() (++starts)
#define Event_End() (++ends)
#define FieldCamera_MoveWithinMapBounds(a,b,c,d) ((void)0)
#define FieldCamera_WaitForArrival() ((void)0)
#define FieldCamera_FollowActor(id,m) (camera=(id))
#define EVENTFORGE_WALK(path) ((void)(path))
#define Actor_FaceActor(a,b,c) ((void)0)
#define Event_SetMessageId(a) ((void)0)
#define Event_ShowMessageAndWait(a,b) ((void)0)
#define Event_WaitFrames(a) ((void)0)
#define Actor_ReleaseById(id) (++releases)
#define MapGrid_CopyCells(a,b,c,d,e,f) (++copies)
#define Sound_PlaySong(id) do {assert(id==SE_STONE_RUMBLE);sounds++;} while(0)
'''+body+'''
int main(void){
    int i;
    for(i=0;i<3;i++){
        present=i!=0;
        prisoner.x.part.pixel=408-(i==1);
        prisoner.z.part.pixel=680-(i==2);
        Northroad_DunrathDeparture();
        assert(mask==3 && !copies && !releases && !sounds);
        assert(starts==i+1 && ends==starts && camera==ACTOR_PARTY_LEADER);
    }
    prisoner.z.part.pixel=680;
    Northroad_DunrathDeparture();
    assert(mask==7 && copies==2 && releases==1 && sounds==1);
    Northroad_DunrathDeparture();
    assert(starts==4 && ends==4 && camera==ACTOR_PARTY_LEADER);
    assert(copies==2 && releases==1 && sounds==1);
    return 0;
}
''')


def test_passage_reload_escape():
    """Replay the restoration copies on a fresh map, without emulating save I/O."""
    init = SOURCE.split('s32 Northroad_Initialize(void) {', 1)[1].split('\n}', 1)[0]
    assert re.search(r'if\s*\(NORTHROAD_SCENE_IS\(NorthroadDunrathCitadelF3\)\)\s*'
                     r'\{\s*Northroad_DunrathRestore\(\);', init)
    restore = function(SOURCE, 'Northroad_DunrathRestore')
    assert 'ACTOR_PARTY_LEADER' not in re.findall(
        r'Actor_SetPositionAndReset\(\s*(\w+)', restore)
    m = core.Map(str(ROOT), 'Field_FabDunrathCitadelF3')
    apply(m, 'OpenCell')
    assert all(m.cell(x,y)['behavior'] == 255
               for x in (32,33) for y in range(22,27))
    apply(m, 'OpenPassage')
    # Sample the interior every four pixels, including both tile centres.
    for x in range(520,537,4):
        for z in range(352,432,4):
            for heading, target in ((12,344), (4,456)):
                result = sim.walk(m,x,z,heading,abs(target-z))
                assert result['final'] == (x,target), (x,z,heading,result)
