"""Source-bound static route regressions for reported and audited Weyard cutscenes.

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


def test_mercury_aerie_live_reunion():
    s = (SCENE/'mercury_lighthouse_aerie.c').read_text()
    s = s.split('static void MercuryLighthouseAerie_MiaRejoinsParty(void) {',1)[1].split('\n}',1)[0]
    m = core.Map(str(ROOT), 0x3d)
    assert 'MercuryLighthouseAerie' in m.P.scenes[m.row]
    p = {L:(280,208),G:(280,192),I:(296,192),MIA:(264,208)}
    for a,(x,z) in p.items():
        assert f'Import_ActorSetPosition({a}, PIXELS({x}), PIXELS({z}));' in s
    p = check_route(m, arrays(s,'reunionLeader')[0], p, clearance=12)
    assert p[L] == (312,216)
    for a,name in [(I,'reunionIvan'),(G,'reunionGaret'),(MIA,'reunionMia')]:
        p = check_route(m, arrays(s,name)[0], p, clearance=12, merge=a)
        assert p[a] == p[L]
        del p[a]
    assert re.search(
        r'EVENTFORGE_WALK\(reunionLeader\);\s*EVENTFORGE_WALK\(reunionIvan\);\s*'
        r'Actor_SetPosition\(ACTOR_IVAN, 0, 0\);\s*EVENTFORGE_WALK\(reunionGaret\);\s*'
        r'Actor_SetPosition\(ACTOR_GARET, 0, 0\);\s*EVENTFORGE_WALK\(reunionMia\);\s*'
        r'Actor_SetPosition\(ACTOR_MIA, 0, 0\);',s)
    assert s.index('EVENTFORGE_WALK(reunionMia)') < s.index('GameFlag_Set(FLAG_SATUROS_BEATEN_AT_MERCURY)')


def test_mercury_aerie_live_mia_departure():
    s = (SCENE/'mercury_lighthouse_aerie.c').read_text()
    anchors = s.split('static void MercuryLighthouseAerie_PlaceForDeparture(s32 miaHere) {',1)[1].split('\n}',1)[0]
    scene = s.split('static void MercuryLighthouseAerie_MiaYields(void) {',1)[1].split('\n}',1)[0]
    m = core.Map(str(ROOT),0x3d)
    p = {L:(328,216),G:(352,224),I:(360,248),MIA:(296,216),'ACTOR_SATUROS':(352,192)}
    for a,(x,z) in p.items():
        assert f'Actor_SetPosition({a}, PIXELS({x}), PIXELS({z}));' in anchors
    route = [(a,1,0,x,z) for a,x,z in re.findall(r'Actor_WalkToAndWait\((ACTOR_\w+), (\d+), (\d+)\);',scene)]
    assert route and all(a==MIA for a,*_ in route)
    assert check_route(m,route,p,clearance=12)[MIA] == (272,240)


def test_fuchin_pair_arrival_geometry():
    s = (SCENE/'fuchin_temple.c').read_text()
    body = s.split('static void FuchinTemple_EarlyPairScene(s32 arriving) {',1)[1].split('\n}',1)[0]
    m = core.Map(str(ROOT),0x3e)
    assert 'FuchinTempleGrounds' in m.P.scenes[m.row]
    assert re.search(r'FUCHIN_TEMPLE_GROUNDS_FROM_WORLD_MAP, CONDITION_ALWAYS, 296, 0, 504,',s)
    h, w = 'ACTOR_WEYARD_HEART_EARLY','ACTOR_WEYARD_MYSTERY_EARLY'
    p = {L:(296,504),h:(312,408),w:(328,424),'young man':(296,440),'boy':(272,424),
         'monk2':(392,392),'monk3':(312,328),'elder':(232,312),'falls monk':(168,360)}
    for a in (h,w):
        x,z=p[a]
        assert f'Actor_SetPosition({a}, PIXELS({x}), PIXELS({z}));' in body
    # Only the nominal arrival composition: the wandering NPC and interaction
    # fallback with an arbitrary player position still require native review.
    steps = re.findall(r'Actor_WalkToAndWait\((ACTOR_\w+), (\d+), (\d+)\);',body)
    assert len(steps)==12
    for i,(a,x,z) in enumerate(steps):
        p=check_route(m,[(a,1,0,x,z)],p,clearance=12)
        if i==8: # Mystery is hidden before Heart follows.
            assert f'Actor_ConfigureSpriteColor({w}, SPRITE_COLOR_HIDDEN);' in body
            del p[w]


def test_active_world_map_mercury_story_staging():
    s = (SCENE/'world_map.c').read_text()
    aerie = (SCENE/'mercury_lighthouse_aerie.c').read_text()
    active = aerie.split('static void MercuryLighthouseAerie_SaturosFallsAndMiaRuns(void) {',1)[1].split('\n}',1)[0]
    assert 'MERCURY_LIGHTHOUSE_AERIE_TO_WORLD_MAP_MIA_MENARDI' in active
    for name in ('MiaFacesMenardi', 'MiaBeatsMenardi'):
        body=s.split(f'static void WorldMap_{name}(void) {{',1)[1].split('\n}',1)[0]
        assert body.index('WorldMap_PlaceMenardisGroup();') < body.index('WorldMap_MiaThievesOpen();')
    fight=s.split('static void WorldMap_MiaFacesMenardi(void) {',1)[1].split('\n}',1)[0]
    assert re.search(r'Event_SetMessageId\(MsgDarkAerieKradenWarn\);\s*WorldMap_MiaSay\(ACTOR_WM_KRADEN, 30\);',fight)
    assert 'WORLD_MAP_MIA_MENARDI_WON' in fight and 'WORLD_MAP_MIA_MENARDI' in fight
    reunion=s.split('static void WorldMap_MiaRejoinsParty(void) {',1)[1].split('\n}',1)[0]
    for a in (MIA,G,I):
        assert reunion.index(f'Actor_SetPosition({a},') < reunion.index('WorldMap_MiaThievesOpen();')
    assert reunion.index('WorldMap_MiaThievesOpen();') < reunion.index('Event_SetMessageId(MsgDarkAerieGaretHurt)')
    assert reunion.index('WorldMap_Unfreeze();') < reunion.index('GameFlag_Set(FLAG_DARK_MIA_REUNITED);')
    # The shared opener must not turn Mia away from Isaac during the fade.
    opener=s.split('static void WorldMap_MiaThievesOpen(void) {',1)[1].split('\n}',1)[0]
    assert 'Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);' in opener


def test_mogall_kegare_live_routes():
    s=(SCENE/'mogall_forest.c').read_text()
    m=core.Map(str(ROOT),0x46)
    assert 'MogallForestSign' in m.P.scenes[m.row]
    assert re.search(r'MOGALL_FOREST_SIGN_FROM_WORLD_MAP, CONDITION_ALWAYS, 136, 0, 24,',s)
    assert re.search(r'MOGALL_FOREST_SIGN_AFTER_KEGARE, CONDITION_ALWAYS, 136, 0, 64,',s)
    assert 'Actor_ResetAndSetPositionInMode2(ACTOR_PARTY_LEADER, 136, 64);' in s
    k='ACTOR_WEYARD_KEGARE_FOREST'
    scene=s.split('static void MogallForest_MeetKegare(void) {',1)[1].split('\n}',1)[0]
    for a,x,z in [(k,216,72),(k,160,72),(MIA,136,80)]:
        assert f'Actor_SetPosition({a}, PIXELS({x}), PIXELS({z}));' in scene
    for z in (24,64):
        p={L:(136,z),MIA:(136,80),k:(216,72),'ape':(136,120)}
        assert check_route(m,arrays(s,'mogallKegareApproach')[0],p,clearance=12)[k]==(160,72)
    p={L:(136,64),MIA:(136,80),k:(160,72),'ape':(136,120)}
    p=check_route(m,arrays(s,'mogallKegareDepart')[0],p,clearance=12)
    assert p[k]==(216,72)
    del p[k]
    assert check_route(m,arrays(s,'mogallMiaRejoin')[0],p,clearance=12,merge=MIA)[MIA]==p[L]
    assert re.search(r'EVENTFORGE_WALK\(mogallMiaRejoin\);\s*Actor_ConfigureSpriteColor\(ACTOR_MIA, SPRITE_COLOR_HIDDEN\);',s)
    assert scene.index('EVENTFORGE_WALK(mogallKegareDepart);') < scene.index('MogallForest_FinishKegare();')


def test_altin_early_pair_arrival_geometry():
    s=(SCENE/'altin.c').read_text()
    m=core.Map(str(ROOT),0x4d)
    assert 'Altin' in m.P.scenes[m.row]
    assert re.search(r'ALTIN_FROM_WORLD_MAP, CONDITION_ALWAYS, 488, 0, 184,',s)
    body=s.split('static void Altin_MeetEarlyPair(void) {',1)[1].split('\n}',1)[0]
    h,w='ACTOR_WEYARD_HEART_ALTIN','ACTOR_WEYARD_MYSTERY_ALTIN'
    p={L:(488,184),h:(376,184),w:(360,184),'man':(440,200),'strongman':(408,216),
       'woman':(422,208),'crate':(452,216),'statue':(344,168)}
    for a in (h,w):
        x,z=p[a]
        assert f'Actor_SetPosition({a}, PIXELS({x}), PIXELS({z}));' in body
    steps=re.findall(r'Actor_WalkToAndWait\((ACTOR_\w+), (\d+), (\d+)\);',body)
    assert len(steps)==6
    for i,(a,x,z) in enumerate(steps):
        p=check_route(m,[(a,1,0,x,z)],p,clearance=12)
        if i==4:
            assert f'Actor_ConfigureSpriteColor({w}, SPRITE_COLOR_HIDDEN);' in body
            del p[w]


def test_no_encounter_bearing_town_loses_walking_pp():
    # Town headers deliberately block Retreat and also zero the ordinary
    # walking accumulator. Every room with a random encounter rule must
    # therefore be covered by the explicit town-coded dungeon PP policy.
    scenes=(ROOT/'games/tbs/src/field/scenes.s').read_text()
    rules=(ROOT/'games/tbs/src/overworld/encounter_rules.s').read_text()
    walking=(ROOT/'games/tbs/src/overworld/overworld/walking.c').read_text()
    towns=set(re.findall(r'^\s*scene\s+(\w+),\s*[^,]+,\s*[^,]+,\s*2,',scenes,re.M))
    encounter_scenes=set(re.findall(r'^\s*encounter_rule\s+(\w+),',rules,re.M))
    policy=walking.split('if (gSaveBlock.sceneType == SCENE_TYPE_TOWN &&',1)[1].split('accumulatedDistance = work->walkingDistance + leader->speedLimit;',1)[0]
    pp=set(re.findall(r'&SceneId_(\w+)',policy))
    assert towns & encounter_scenes, 'no encounter-bearing towns parsed'
    assert (towns & encounter_scenes) <= pp, sorted((towns & encounter_scenes)-pp)
    assert {'NorthroadMoonlightVillage','NorthroadNytheraAccess','NorthroadNytheraReflection',
            'NorthroadNytheraSpillway','NorthroadNytheraReceiver'} <= pp
    assert 'accumulatedDistance >= 96 * Q16_ONE' in walking
    assert 'Party_AddPp(1, 0);' in walking


if __name__ == '__main__':
    test_bilibin_live_approach_and_departure_routes()
    test_cave_live_approach_and_retreat_routes()
    test_imil_live_departure_after_party_clears_aisle()
    test_mercury_aerie_live_reunion()
    test_mercury_aerie_live_mia_departure()
    test_fuchin_pair_arrival_geometry()
    test_active_world_map_mercury_story_staging()
    test_mogall_kegare_live_routes()
    test_altin_early_pair_arrival_geometry()
    test_no_encounter_bearing_town_loses_walking_pp()
    print('10 live route and progression regressions passed (STATIC; native pending)')
