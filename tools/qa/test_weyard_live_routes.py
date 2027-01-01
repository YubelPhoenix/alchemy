"""Source-bound static route regressions for the three reported Weyard cutscenes.

Read the route tables that actually compile, not a separate duplicate plan.
A static pass is not native playback, gait, rendered occlusion or approval.
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa/collision'))
import core
import sim

SCENE = ROOT / 'games/tbs/src/scene'
L, G, I = 'ACTOR_PARTY_LEADER', 'ACTOR_GARET', 'ACTOR_IVAN'
ASH, CAVE, MIA = 'ACTOR_WEYARD_ASH_EARLY', 'ACTOR_WEYARD_ASH_CAVE', 'ACTOR_MIA'


def arrays(src, name):
    found = re.findall(r'struct EventforgeWalk\s+' + name + r'\[\]\s*=\s*\{(.*?)\};', src, re.S)
    assert found, name
    return [re.findall(r'\{\s*(ACTOR_\w+),\s*(\d+),\s*([01]),\s*0,\s*(\d+),\s*(\d+)\s*\}', f) for f in found]


def samples(a, b):
    n = max(1, math.ceil(math.dist(a, b)))
    return [(round(a[0]+(b[0]-a[0])*i/n), round(a[1]+(b[1]-a[1])*i/n)) for i in range(n+1)]


def check_route(m, route, pos, clearance=8, merge=None):
    """Conservative swept ground samples and stationary/parallel actor clearance.

    Merge permits only one explicitly named actor to reunite with Isaac.
    """
    assert route
    pos = dict(pos)
    paths = {}
    for actor, speed, then, x, z in route:
        end = int(x), int(z)
        assert int(speed) > 0 and actor in pos
        path = samples(pos[actor], end)
        for px, pz in path:
            for dx, dz in [(0,0), (3,0), (-3,0), (0,3), (0,-3)]:
                qx, qz = px+dx, pz+dz
                assert m.x0 <= qx < m.x1 and m.z0 <= qz < m.z1
                assert m.kind(m.cell(*m.actor_cell(qx,qz))) != 'blocked', (actor,qx,qz)
        heights = [sim.ground_at(m, *p) for p in path]
        assert all(-12*65536 <= b-a <= 8*65536 for a,b in zip(heights, heights[1:])), (actor,path)
        paths.setdefault(actor, []).extend(path)
        pos[actor] = end
    for a, path in paths.items():
        for b, q in pos.items():
            if b not in paths and not (a == merge and b == L):
                assert min(math.dist(p,q) for p in path) >= clearance, (a,b,q)
        for b, other in paths.items():
            if a < b:
                assert min(math.dist(p,q) for p in path for q in other) >= clearance, (a,b)
    return pos


def test_bilibin_live_approach_and_departure_routes():
    s = (SCENE / 'bilibin.c').read_text()
    assert re.search(r'\{BILIBIN_FROM_WORLD_MAP, CONDITION_ALWAYS, 240, 0, 472,',s)
    m = core.Map(str(ROOT), 0x21)
    assert 'Bilibin' in m.P.scenes[m.row]
    p = {L:(240,472), G:(232,491), I:(248,491), ASH:(240,400), 'strongman':(264,432)}
    for a in (G,I,ASH):
        assert f'Actor_SetPosition({a}, PIXELS({p[a][0]}), PIXELS({p[a][1]}));' in s
    p = check_route(m, arrays(s,'approach')[0], p)
    p = check_route(m, arrays(s,'leave')[0], p)
    del p[ASH]
    p = check_route(m, arrays(s,'rejoinGaret')[0], p, merge=G)
    del p[G]
    check_route(m, arrays(s,'rejoinIvan')[0], p, merge=I)
    assert re.search(r'EVENTFORGE_WALK\(rejoinGaret\);\s*Actor_SetPosition\(ACTOR_GARET, 0, 0\);\s*EVENTFORGE_WALK\(rejoinIvan\);',s)


def test_cave_live_approach_and_retreat_routes():
    s = (SCENE/'bilibin_cave.c').read_text()
    m = core.Map(str(ROOT), 0x32)
    assert 'BilibinCaveEntrance' in m.P.scenes[m.row]
    assert re.search(r'BILIBIN_CAVE_ENTRANCE_FROM_WORLD_MAP, CONDITION_ALWAYS, 99, 0, 447,',s)
    p = {L:(99,447),G:(80,450),I:(120,450),CAVE:(264,424)}
    for a in (G,I,CAVE):
        assert f'Actor_SetPosition({a}, PIXELS({p[a][0]}), PIXELS({p[a][1]}));' in s
    retreat, approach = arrays(s,'path')[:2]
    p = check_route(m, approach, p)
    assert p[CAVE] == (104,424)
    check_route(m, retreat, p)
    del p[CAVE]
    p = check_route(m, arrays(s,'joinGaret')[0], p, merge=G)
    del p[G]
    check_route(m, arrays(s,'joinIvan')[0], p, merge=I)
    assert re.search(r'EVENTFORGE_WALK\(joinGaret\);\s*Actor_SetPosition\(ACTOR_GARET, 0, 0\);\s*EVENTFORGE_WALK\(joinIvan\);',s)


def test_imil_live_departure_after_party_clears_aisle():
    s = (SCENE/'imil.c').read_text()
    m = core.Map(str(ROOT), 0x36)
    assert 'IceRooms' in m.P.scenes[m.row]
    for a,x,z in [(L,142,221),(G,150,234),(I,134,234),(MIA,202,198)]:
        assert re.search(r'Actor_WalkTo(?:AndWait)?\('+a+fr', {x}, {z}\);',s)
    p = {L:(142,221),G:(150,234),I:(134,234),MIA:(202,198),'old woman':(111,215),'old man':(166,116)}
    p = check_route(m, arrays(s,'clearLeft')[0], p)
    p = check_route(m, arrays(s,'clearRight')[0], p)
    check_route(m, arrays(s,'miaOut')[0], p)
    assert re.search(r'EVENTFORGE_WALK\(clearLeft\);\s*EVENTFORGE_WALK\(clearRight\);\s*EVENTFORGE_WALK\(miaOut\);',s)


if __name__ == '__main__':
    test_bilibin_live_approach_and_departure_routes()
    test_cave_live_approach_and_retreat_routes()
    test_imil_live_departure_after_party_clears_aisle()
    print('3 live Weyard route regressions passed (STATIC; native pending)')
