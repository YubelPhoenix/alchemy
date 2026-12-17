"""Current Dunrath departure contract; does not depend on retired Git refs."""
from pathlib import Path
import gzip, json, re, math, sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/qa/collision'))
import core, sim

def test_departure_routed_waypoints_are_walkable():
    p = ROOT/'tools/ashfall_devkit/scene/plans/round498-dunrath-departure.json'
    beats = json.loads(p.read_text())['beats']
    points = [tuple(b['to']) for b in beats if b.get('walk') == 'ACTOR_DUNRATH_PRISONER']
    source = (ROOT/'games/tbs/src/scene/northroad.c').read_text()
    body = source.split('static void Northroad_DunrathDeparture(void) {',1)[1].split('static void Northroad_DunrathTalkPrisoner',1)[0]
    assert json.loads(p.read_text())["movement"] == "routed"
    assert [tuple(map(int, pt)) for pt in re.findall(r"\{ACTOR_DUNRATH_PRISONER, 2, [01], 0, (\d+), (\d+)\}", body)] == points
    assert points[0] == (648,520) and points[-1] == (408,680)
    assert body.rindex('EVENTFORGE_WALK(walks)') < body.index('FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1)') < body.index('Event_WaitFrames(60)') < body.index('GameFlag_Set(FLAG_DUNRATH_PRISONER_DEPARTED)') < body.index('Actor_ReleaseById(ACTOR_DUNRATH_PRISONER)')
    assert 'prisoner->x.part.pixel == 408 && prisoner->z.part.pixel == 680' in body
    m = core.Map(str(ROOT),'Field_FabDunrathCitadelF3')
    for start in ((616,520),(664,520)):
        a=start
        for b in points:
            dx,dz=b[0]-a[0],b[1]-a[1]
            assert not dx or not dz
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


def test_whole_departure_rejects_visible_release_and_passes_routed_candidate():
    path = ROOT / 'docs/round592-evidence'
    with gzip.open(path / 'baseline/cinematic.json.gz', 'rt') as f:
        before = json.load(f)
    with gzip.open(path / 'candidate/cinematic.json.gz', 'rt') as f:
        after = json.load(f)
    assert before['continuity']['status'] == 'rejected'
    assert [p['kind'] for p in before['continuity']['actors']['ACTOR_DUNRATH_PRISONER']['problems']] == ['disappears']
    assert after['continuity']['status'] == 'continuous'
    assert after['continuity']['frames'] == 473
    assert after['continuity']['pairs'] == 472
    assert after['continuity']['unresolved'] == []
    assert after['samples'][0]['event_running'] is False
    assert after['samples'][-1]['event_running'] is False
    assert all(b['frame'] == a['frame'] + 1 for a,b in zip(after['samples'], after['samples'][1:]))
    assert all(not a['problems'] for a in after['continuity']['actors'].values())
    assert after['continuity']['actors']['ACTOR_DUNRATH_PRISONER']['largest_step'] < 2.1
    full = json.loads((path / 'full/report.json').read_text())
    assert full['ok'] and full['rom_sha256'] == after['identity']['rom']
