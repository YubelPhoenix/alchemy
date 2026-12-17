"""Current Dunrath departure contract; does not depend on retired Git refs."""
from pathlib import Path
import json, re, math, sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/qa/collision'))
import core, sim

def test_departure_native_waypoints_are_short_and_walkable():
    p = ROOT/'tools/ashfall_devkit/scene/plans/round498-dunrath-departure.json'
    beats = json.loads(p.read_text())['beats']
    points = [tuple(b['to']) for b in beats if b.get('walk') == 'ACTOR_DUNRATH_PRISONER']
    source = (ROOT/'games/tbs/src/scene/northroad.c').read_text()
    body = source.split('static void Northroad_DunrathDeparture(void) {',1)[1].split('static void Northroad_DunrathTalkPrisoner',1)[0]
    route = re.search(r'route\[\]\[2\] = \{(.*?)\};',body).group(1)
    assert [tuple(map(int,p)) for p in re.findall(r'\{(\d+),(\d+)\}',route)] == points[1:]
    assert points[0] == (648,520) and points[-1] == (408,680)
    assert body.index('Actor_WalkToAndWait(ACTOR_DUNRATH_PRISONER, route[i][0]') < body.index('GameFlag_Set(FLAG_DUNRATH_PRISONER_DEPARTED)') < body.index('Actor_ReleaseById(ACTOR_DUNRATH_PRISONER)')
    m = core.Map(str(ROOT),'Field_FabDunrathCitadelF3')
    for start in ((616,520),(664,520)):
        a=start
        for b in points:
            dx,dz=b[0]-a[0],b[1]-a[1]
            assert not dx or not dz
            assert abs(dx)+abs(dz)<=80
            heading=0 if dx>0 else 8 if dx<0 else 4 if dz>0 else 12
            result=sim.walk(m,*a,heading,abs(dx)+abs(dz))
            assert result['final']==b and result['blocked_at'] is None,(a,b,result)
            a=b

def test_native_motion_receipt():
    path=ROOT/'docs/round591-evidence'
    a=json.loads((path/'baseline/summary.json').read_text())
    b=json.loads((path/'candidate/summary.json').read_text())
    assert a['ok'] and b['ok'] and a['max_actor_step']>180 and b['max_actor_step']<2.1
    frames=json.loads((path/'candidate/motion.json').read_text())
    assert len(frames)==b['frames']
    assert all(math.hypot(a['pos'][0]-b['pos'][0],a['pos'][2]-b['pos'][2])<2.1 for a,b in zip(frames,frames[1:]) if a['pos'] is not None and b['pos'] is not None)
