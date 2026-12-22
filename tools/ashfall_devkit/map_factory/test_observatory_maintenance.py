"""Verify native maintenance wing output and quest/height contracts."""
import pytest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import observatory_maintenance as o

@pytest.mark.skip(reason="R664 finishes these maps with observatory_night.py; tools/qa/test_observatory_night.py checks the installed files.")
def test_maintenance_export(tmp_path):
    report=o.build(tmp_path)
    root=o.legacy.t.ROOT
    installed=root/'games/tbs/src/map/fab_observatory_ascent'
    for name in ('map.txt','map.s','metatiles.tsv','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png'):
        assert __import__('same_file').same(installed/name,tmp_path/name),name
    assert (root/'games/tbs/src/scene/observatory_maintenance.inc').read_bytes()==(tmp_path/'observatory_maintenance.inc').read_bytes()
    layers=o.m.parse_grid((tmp_path/'map.txt').read_text(),o.W,o.H)
    def attr(x,y):return layers[0][y*o.W+x][1:]
    assert tuple(attr(*o.LADDER_TOP))==(253,1)
    assert tuple(attr(*o.LADDER_BOTTOM))==(253,0)
    assert tuple(attr(*o.CHEST))==(102,1)
    assert all(attr(*p)[0]==255 for p in o.GATE)
    assert report['solver']['solvable'] and report['solver']['order'][-1]=='relay'
    assert report['additional_floor']>=100
    assert report['furnishings']['palette_rows_added']==0
    assert len(report['furnishings']['solid_footprint'])==8
    assert attr(*o.furnishings.INSPECT)==(55,1)
    assert len(report['statepack'][0])>2
    for pos,code in o.furnishings.CONTROLS.items():assert attr(*pos)==(code,1)
    for pos in o.furnishings.BENCH-o.furnishings.CONTROLS.keys():assert attr(*pos)==(255,0)
    assert (root/'games/tbs/src/scene/observatory_return_light.inc').read_bytes()==(tmp_path/'observatory_return_light.inc').read_bytes()
    assert 'treasure_spot 26, 8, 102' in (tmp_path/'map.s').read_text()


def test_installed_conduit_cycle():
    """Every actual runtime copy is local, ordered, repeatable and nonphysical."""
    import re
    root=o.legacy.t.ROOT
    scene=root/'games/tbs/src/scene'
    text=(scene/'observatory_maintenance.inc').read_text()
    raw=(root/'games/tbs/src/map/fab_observatory_ascent/map.txt').read_text()
    grid={(x,y):tuple(int(v,16) for v in cell.split(':'))
          for y,line in enumerate(raw.splitlines()[1:])
          for x,cell in enumerate(line.split())}
    initial=grid.copy()
    def apply(body,allowed=None):
        for sx,sy,w,h,dx,dy in re.findall(r'MapGrid_CopyCells\((\d+),(\d+),(\d+),(\d+),(\d+),(\d+)\)',body):
            sx,sy,w,h,dx,dy=map(int,(sx,sy,w,h,dx,dy))
            assert h==1
            for i in range(w):
                point=(dx+i,dy)
                if allowed is not None:
                    assert point in allowed
                    assert grid[point][1:]==grid[sx+i,sy][1:]
                grid[point]=grid[sx+i,sy]
    entry,pulse=text.split('static void Observatory_PulseMaintenance(void)')
    apply(entry)
    powered=grid.copy()
    allowed={(x,y+o.H) for x in o.CONDUIT_COLUMNS for y in o.CONDUIT_ROWS}
    changed={p for p in allowed if initial[p]!=powered[p]}
    assert len(changed)==11
    phases=pulse.split('Event_WaitFrames(OBS_MAINTENANCE_PULSE_FRAMES);')
    assert len(phases)==7
    for repeat in range(2):
        for stage,phase in enumerate(phases[:-1]):
            apply(phase,allowed)
            for p in changed:
                expected=powered[p] if p[0]<22+stage else initial[p]
                assert grid[p]==expected
            assert all(grid[p]==powered[p] for p in grid.keys()-allowed)
        assert grid==powered
    reverse=(scene/'observatory_return_light.inc').read_text()
    path,chart=reverse.split('static void Observatory_ExposeChart')
    expose,reset=chart.split('static void Observatory_ResetChart')
    phases=path.split('Event_WaitFrames(6);')
    assert len(phases)==7
    projection={(24,22),(25,22),(23,23),(24,23)}
    for repeat in range(2):
        for stage,phase in enumerate(phases[:-1]):
            apply(phase,allowed)
            for p in changed:
                assert grid[p]==(powered[p] if p[0]>=27-stage else initial[p])
        assert grid==powered
        apply(expose,projection)
        assert {p for p in grid if grid[p]!=powered[p]}==projection
        apply(reset,projection)
        assert grid==powered
    triggers=(scene/'observatory_desert.inc').read_text()
    for code,name in [(56,'Trace'),(57,'Miss')]:
        assert f',{code},IF_FLAG_SET(FLAG_OBSERVATORY_ARCHIVE_OPEN),EVENT(Observatory_{name})' in triggers
    event=(scene/'observatory_maintenance_lens_event.inc').read_text()
    calls=['Event_Start()','FieldCamera_MoveWithinMapBounds','FieldCamera_WaitForArrival()',
           'Observatory_PulseMaintenance()','FieldCamera_FollowActor',
           'FieldMessage_Show','Event_End()']
    assert [event.index(c) for c in calls]==sorted(event.index(c) for c in calls)
    assert event.count('FieldCamera_WaitForArrival()')==2
    assert 'GameFlag_' not in pulse+event
    assert 'IF_FLAG_SET(FLAG_OBSERVATORY_ARCHIVE_OPEN),EVENT(Observatory_ExamineMaintenanceLens)' in (scene/'observatory_desert.inc').read_text()


def test_maintenance_event_actual_c(tmp_path):
    """Call the actual event and generated pulse against engine-boundary mocks."""
    import subprocess
    scene=o.legacy.t.ROOT/'games/tbs/src/scene'
    packed=(scene/'observatory_maintenance.inc').read_text()
    pulse=packed[packed.index('/* Replay only the conduit light;'):]
    event=(scene/'observatory_maintenance_lens_event.inc').read_text()
    source='''#include <assert.h>
typedef int s32;
#define PIXELS(x) (x)
enum {ACTOR_PARTY_LEADER=1,MsgObservatoryMaintenanceLens=13685};
static int running, camera, arrived, copies, waits, messages, starts, ends;
static void Event_Start(void){assert(!running);running=1;starts++;}
static void Event_End(void){assert(running&&camera==2&&arrived&&messages==starts);running=0;ends++;}
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int speed){assert(running&&x==392&&y==-1&&z==248&&speed==1);camera=1;arrived=0;}
static void FieldCamera_WaitForArrival(void){assert(running&&camera);arrived=1;}
static void FieldCamera_FollowActor(int actor,int speed){assert(running&&camera==1&&arrived&&actor==1&&speed==1&&copies==14&&waits==7);camera=2;arrived=0;}
static void MapGrid_CopyCells(int x,int y,int w,int h,int dx,int dy){assert(running&&camera==1&&arrived&&x>=91&&x+w<=113&&y==0&&h==1&&dx>=22&&dx+w<=27&&dy>=34&&dy<=36);copies++;}
static void Event_WaitFrames(int n){assert(running&&camera==1&&arrived);assert(waits==0?n==8:n==6);waits++;}
static void FieldMessage_Show(int msg,int mode){assert(running&&camera==2&&arrived&&msg==13685&&mode==1);messages++;}
'''+pulse+event+'''
int main(void){int i; for(i=0;i<3;i++){camera=arrived=copies=waits=0;Observatory_ExamineMaintenanceLens();assert(!running&&starts==i+1&&ends==starts&&messages==starts);}return 0;}
'''
    c=tmp_path/'probe.c';c.write_text(source)
    subprocess.run(['cc','-std=c99','-Wall','-Werror',str(c),'-o',str(tmp_path/'probe')],check=True)
    subprocess.run([str(tmp_path/'probe')],check=True)
