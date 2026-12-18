"""Run the installed wheel handlers with field and camera calls instrumented."""
from test_pass295_continuity import SC, run_c


def test_wheel_retry():
    pulse = (SC/'observatory_maintenance.inc').read_text()
    pulse = pulse[pulse.index('#define OBS_MAINTENANCE_PULSE_FRAMES'):]
    wheels = (SC/'observatory_wheels.inc').read_text().replace(
        '#include "observatory_return_light.inc"', (SC/'observatory_return_light.inc').read_text())
    run_c('''#include <assert.h>
#define PIXELS(x) (x)
enum {ACTOR_PARTY_LEADER=1, FLAG_OBSERVATORY_ARCHIVE_OPEN,
      MsgObservatoryBearing, MsgObservatoryMiss, MsgObservatoryTrace};
struct Actor {struct {struct {int pixel;} part;} x,z;};
static struct Actor leader;
static int present,open,running,view,ready,copies,frames,last,total;
static struct Actor *Actor_GetById(int id){assert(id==1);return present?&leader:0;}
static int GameFlag_Get(int flag){assert(flag==FLAG_OBSERVATORY_ARCHIVE_OPEN);return open;}
static void Event_Start(void){
    assert(!running && !view);
    running=ready=1;
    copies=frames=last=0;
}
static void Event_End(void){assert(running && !view && ready && last);running=0;total++;}
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int speed){
    assert(running && ready && x==392 && y==-1 && speed==1);
    assert((!view && z==248) || (view==248 && copies==14 && frames==44 && z==80));
    view=z;
    ready=0;
}
static void FieldCamera_WaitForArrival(void){assert(!ready);ready=1;}
static void FieldCamera_FollowActor(int id,int speed){
    assert(running && ready && id==1 && speed==1);
    assert(view==248 ? copies==14 && frames==44 : view==80 && copies==18 && frames==100);
    view=ready=0;
}
static void MapGrid_CopyCells(int x,int y,int w,int h,int dx,int dy){
    assert(running && ready && y==0 && h==1 && dx>=22 && dx+w<=27);
    assert(view==248 ? x<113 && dy>=34 : view==80 && x>=113 && dy<=23);
    copies++;
}
static void Event_WaitFrames(int n){
    assert(running && ready && view);
    if(n==48) assert(view==80 && copies==16);
    frames+=n;
}
static void FieldMessage_Show(int msg,int mode){
    assert(running && ready && !view && !last && mode==1);
    assert(msg==(copies==0?MsgObservatoryBearing:copies==14?MsgObservatoryMiss:MsgObservatoryTrace));
    last=msg;
}
'''+pulse+wheels+'''
int main(void){
    int i;
    leader.x.part.pixel=392;
    leader.z.part.pixel=128;
    open=1;
    Observatory_Bearing();
    present=1;
    open=0;
    Observatory_Bearing();
    open=1;
    leader.x.part.pixel=367;
    Observatory_Bearing();
    leader.x.part.pixel=416;
    Observatory_Bearing();
    leader.x.part.pixel=392;
    leader.z.part.pixel=95;
    Observatory_Bearing();
    leader.z.part.pixel=160;
    Observatory_Bearing();
    assert(!total);
    for(i=0;i<2;i++){
        Observatory_Miss();
        assert(last==MsgObservatoryMiss);
        leader.x.part.pixel=i?415:368;
        leader.z.part.pixel=i?159:96;
        Observatory_Bearing();
        assert(last==MsgObservatoryBearing);
        Observatory_Trace();
        assert(last==MsgObservatoryTrace && total==3*(i+1) && !running);
    }
    return 0;
}
''')
