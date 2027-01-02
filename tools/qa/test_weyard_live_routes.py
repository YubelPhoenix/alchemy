"""Source-bound static route regressions for reported and audited Weyard cutscenes.

Read the route tables that actually compile, not a separate duplicate plan.
A static pass is not native playback, gait, rendered occlusion or approval.
"""
import math
import re
import subprocess
import sys
import tempfile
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
    result = []
    for body in found:
        row_pattern = r'\{\s*(ACTOR_\w+),\s*(\d+),\s*([01]),\s*0,\s*(\d+),\s*(\d+)\s*\}'
        rows = re.findall(row_pattern, body)
        assert rows and not re.sub(row_pattern, '', body).replace(',', '').strip(), name
        lanes = set()
        for i, (actor, speed, then, _, _) in enumerate(rows):
            assert int(speed) > 0, name
            if not i or rows[i-1][2] == '0':
                assert actor not in lanes, (name, actor)
                lanes.add(actor)
            if then == '1':
                assert i+1 < len(rows) and rows[i+1][0] == actor, (name, actor)
        result.append(rows)
    return result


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
    p = {L:(240,472), G:(232,491), I:(248,491), ASH:(232,400), 'strongman':(264,432), 'cursed tree':(256,440)}
    for a in (G,I,ASH):
        assert f'Actor_SetPosition({a}, PIXELS({p[a][0]}), PIXELS({p[a][1]}));' in s
    p = check_route(m, arrays(s,'approach')[0], p, clearance=12)
    assert math.dist(p[ASH], p['cursed tree']) >= 24
    p = check_route(m, arrays(s,'leave')[0], p, clearance=12)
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
    assert 'Actor_SetPosition(ACTOR_OLD_WOMAN, PIXELS(160), PIXELS(152));' in s
    assert math.dist((182,150),(160,152))>=20
    assert re.search(r'Actor_WalkToAndWait\(ACTOR_MIA, 202, 198\);\s*Event_WaitFrames\(40\);\s*Actor_FaceActor\(ACTOR_MIA, ACTOR_PARTY_LEADER, 0\);',s)
    assert re.search(r'Event_SetMessageId\(MsgWeyardImilAlexHistory\);\s*FieldEvent_ShowMessageThenWait\(ACTOR_OLD_WOMAN \| SPEAKER_WINDOW_BOTTOM_BAND',s)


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


def test_hama_lesson_serial_exit_and_reunion():
    s = (SCENE/'fuchin_temple.c').read_text()
    body = s.split('static void FuchinTemple_RunHamasRevealLesson(void) {',1)[1].split('\n}',1)[0]
    m = core.Map(str(ROOT),0x3f)
    assert 'LacquerRoomsA' in m.P.scenes[m.row]
    feizhi, hama, monk = 'ACTOR_FEIZHI_IN_LAMA_TEMPLE', 'ACTOR_HAMA', 'ACTOR_HAMAS_BOY_MONK'
    p = {L:(448,512), G:(504,496), I:(488,512), MIA:(448,496),
         feizhi:(472,568), hama:(480,540), monk:(440,536)}
    # Garet's expanded lane and Feizhi's entrance stay on the actual floor.
    assert 'Actor_WalkTo(ACTOR_GARET, 504, 496);' in body
    assert math.dist((504,496),(480,504)) > 20
    check_route(m,[(G,1,0,504,496)],{G:(472,536),hama:(472,472),monk:(440,536)},clearance=12)
    arriving = {L:(464,504),G:(504,496),I:(480,504),MIA:(448,496),
                feizhi:(472,572),hama:(472,472),monk:(440,536)}
    check_route(m,arrays(body,'hamaFeizhiArrival')[0],arriving,clearance=12)
    assert m.kind(m.cell(*m.actor_cell(472,580))) == 'blocked'
    for name, actor in [('hamaFeizhiExit',feizhi), ('hamaMasterExit',hama), ('hamaMonkExit',monk)]:
        route = arrays(body,name)[0]
        assert [int(v) for v in route[-1][-2:]] == [472,572]
        p = check_route(m,route,p,clearance=12)
        del p[actor]
    p[I]=(488,520)
    for name, actor in [('hamaMiaRejoin',MIA), ('hamaGaretRejoin',G)]:
        p=check_route(m,arrays(body,name)[0],p,clearance=12,merge=actor)
        del p[actor]
    assert body.index('Party_LearnAbility(IVAN, ABILITY_REVEAL)') < body.index('EVENTFORGE_WALK(hamaFeizhiExit)') < body.index('GameFlag_Set(FLAG_XIAN_HEARD_HSU_TRAPPED)')
    assert '472, 608' not in body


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
        if i in (1,3):
            assert math.dist(p[w],p[h]) >= 24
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
    policy=walking.split('if (gSaveBlock.sceneType == SCENE_TYPE_TOWN &&',1)[1].split('townDungeon = (s16)',1)[0]
    pp=set(re.findall(r'&SceneId_(\w+)',policy))
    assert towns & encounter_scenes, 'no encounter-bearing towns parsed'
    assert (towns & encounter_scenes) <= pp, sorted((towns & encounter_scenes)-pp)
    assert {'NorthroadMoonlightVillage','NorthroadNytheraAccess','NorthroadNytheraReflection',
            'NorthroadNytheraSpillway','NorthroadNytheraReceiver'} <= pp
    assert 'accumulatedDistance >= 96 * Q16_ONE' in walking
    assert 'Party_AddPp(1, 0);' in walking


def test_town_coded_dungeon_walking_effects():
    # Compile the actual walking-policy blocks with small host-engine stubs.
    # Only linker scene symbols are replaced by distinct enum values.
    source=(ROOT/'games/tbs/src/overworld/overworld/walking.c').read_text()
    recovery=source.split('    townDungeon = 0;',1)[1].split('    // Hazardous ground:',1)[0]
    recovery='    townDungeon = 0;'+recovery
    avoid=source.split('    // Avoid wears off in the field,',1)[1].split('\n  }\n',1)[0]
    avoid='    // Avoid wears off in the field,'+avoid
    names=list(dict.fromkeys(re.findall(r'&SceneId_(\w+)',recovery)))
    assert 'NorthroadMoonlightVillage' in names and len(names)>1
    recovery=re.sub(r'\(s32\)&SceneId_(\w+)',r'SceneId_\1',recovery)
    enums=', '.join('SceneId_'+name for name in names)
    dungeons=', '.join('SceneId_'+name for name in names if name!='NorthroadMoonlightVillage')
    harness=r"""
#include <assert.h>
#include <string.h>
typedef short s16;
typedef int s32;
enum { Q16_ONE=65536, SCENE_TYPE_TOWN=2, SE_DJINNI_SET=3,
       ACT_PACKED=16, ABILITY_AVOID=1 };
enum { SCENE_ENUMS };
static struct { s32 sceneType, sceneId, avoidDistance; } gSaveBlock;
static struct { s32 walkingDistance, walkingDistanceScale, psynergy; } field;
static struct { s32 speedLimit; } actor;
static int pp, djinn, sound, clear, poison, recovered, hurt;
static void Party_AddPp(int n, int unused) { assert(!unused); pp+=n; }
static int DjinnRecovery_TickFar(void) { ++djinn; return recovered; }
static void Sound_PlaySongFar(int n) { assert(n==SE_DJINNI_SET); ++sound; }
static void Event_ClearInvalidPackedValues(void) { ++clear; }
static int Party_ApplyPoisonDamage(void) { ++poison; return hurt; }
static s32 Iwram_MulQ16(s32 a, s32 b) { return (long)a*b/Q16_ONE; }
static int walk(int fullEncounterRate, int speed) {
    typeof(field) *work=&field;
    typeof(actor) *leader=&actor;
    s32 townDungeon, accumulatedDistance, stepDistance, amount, partyHurt=0;
    leader->speedLimit=speed;
    RECOVERY_BLOCK
    AVOID_BLOCK
    return partyHurt;
}
static void reset(int type, int scene) {
    memset(&field,0,sizeof field);
    gSaveBlock.sceneType=type;
    gSaveBlock.sceneId=scene;
    gSaveBlock.avoidDistance=97*Q16_ONE;
    field.walkingDistanceScale=type==SCENE_TYPE_TOWN ? 0 : 0x199;
    pp=djinn=sound=clear=poison=0;
    recovered=1;
    hurt=1;
}
int main(void) {
    static const int rooms[]={ DUNGEON_ENUMS };
    unsigned int j;
    int i;
    for (j=0;j<sizeof rooms/sizeof rooms[0];++j) {
        reset(SCENE_TYPE_TOWN,rooms[j]);
        for (i=0;i<95;++i) assert(!walk(1,Q16_ONE));
        assert(!pp && !djinn && !sound && !clear && !poison);
        assert(gSaveBlock.avoidDistance==2*Q16_ONE);
        assert(walk(1,Q16_ONE)==1);
        assert(pp==1 && djinn==1 && sound==1 && clear==1 && poison==1);
        assert(field.walkingDistance==0 && gSaveBlock.avoidDistance==Q16_ONE);
        assert(!walk(1,Q16_ONE));
        assert(gSaveBlock.avoidDistance==1 && field.psynergy==(ACT_PACKED|ABILITY_AVOID));
        /* The expiry handler clears Avoid after handling the request. */
        gSaveBlock.avoidDistance=0;
        field.psynergy=0;
        recovered=hurt=0;
        for (i=0;i<95;++i) assert(!walk(0,Q16_ONE));
        assert(pp==2 && djinn==2 && sound==1 && clear==2 && poison==2);
        assert(!field.psynergy);
    }
    reset(SCENE_TYPE_TOWN,SceneId_NorthroadMoonlightVillage);
    for (i=0;i<96;++i) assert(!walk(0,Q16_ONE));
    assert(pp==1 && !djinn && !sound && !clear && !poison);
    assert(gSaveBlock.avoidDistance==97*Q16_ONE && !field.psynergy);
    reset(SCENE_TYPE_TOWN,999);
    for (i=0;i<192;++i) assert(!walk(0,Q16_ONE));
    assert(!pp && !djinn && !sound && !clear && !poison);
    assert(gSaveBlock.avoidDistance==97*Q16_ONE && !field.psynergy);
    reset(1,999);
    gSaveBlock.avoidDistance=0;
    for (i=0;i<160;++i) assert(!walk(1,Q16_ONE));
    assert(!pp && !djinn && !poison);
    assert(walk(1,Q16_ONE)==1);
    assert(pp==1 && djinn==1 && poison==1 && clear==1 && sound==1);
    reset(1,999);
    gSaveBlock.avoidDistance=0;
    for (i=0;i<321;++i) assert(!walk(0,Q16_ONE));
    assert(!pp && !djinn && !poison);
    assert(walk(0,Q16_ONE)==1);
    assert(pp==1 && djinn==1 && poison==1 && clear==1 && sound==1);
    return 0;
}
"""
    harness=harness.replace('SCENE_ENUMS',enums).replace('DUNGEON_ENUMS',dungeons)
    harness=harness.replace('RECOVERY_BLOCK',recovery).replace('AVOID_BLOCK',avoid)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        (path/'walking.c').write_text(harness)
        subprocess.run(['cc','-std=gnu89','-Wall','-Wextra','-Werror',
                        str(path/'walking.c'),'-o',str(path/'walking')],check=True)
        subprocess.run([str(path/'walking')],check=True)


def test_alderwatch_aja_well_departure():
    s=(SCENE/'alderwatch_events.inc').read_text()
    templates=(SCENE/'alderwatch_actor_tables.inc').read_text()
    m=core.Map(str(ROOT),0xc4)
    a='ACTOR_ALDERWATCH_AJA'
    assert 'Alderwatch' in m.P.scenes[m.row]
    assert 'PIXELS(216), 0, PIXELS(440)' in templates # well keeper
    assert 'PIXELS(232), 0, PIXELS(408)' in templates # outside resident
    assert 'SC_MOVE(PIXELS(232), 0, PIXELS(392))' in templates
    start={L:(264,392),a:(264,296),'well':(216,440),'child':(216,472)}
    for resident_z in range(392,409,4):
        for child_z in (472,488):
            pos=dict(start, resident=(232,resident_z),child_one=(296,child_z))
            for name in ('sAlderwatchApproach','sAlderwatchDeparture'):
                body=s.split(name+'[] = {',1)[1].split('};',1)[0]
                route=[(a,1,0,int(x)*16+8,int(z)*16+8) for x,z in re.findall(r'\{\s*(\d+),\s*(\d+)\s*\}',body)]
                pos=check_route(m,route,pos,clearance=12)
            assert pos[a]==(248,488)
    # Aja's approved wording was retained; both crowded pages were reflowed.
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for mid in (11316,11330):
        msg=re.search(fr'msgid "{mid}"\nmsgstr "(.*?)"',po).group(1)
        for page in msg.removesuffix('{end_wait}').split('{page_break}'):
            lines=page.split(r'\n')
            assert len(lines)<=3 and max(map(len,lines))<=23,(mid,lines)


def test_imil_sarah_escort_approach_positions():
    s=(SCENE/'imil.c').read_text()
    body=s.split('static void Imil_SarahEscortTraveler(void) {',1)[1].split('\n}',1)[0]
    m=core.Map(str(ROOT),0x35)
    a,b='ACTOR_WEYARD_SARAH','ACTOR_WEYARD_TRAVELER'
    assert 'Imil' in m.P.scenes[m.row]
    assert re.search(r'SPRITE_SARAH, FLAG_WEYARD_SARAH_IMIL_SHELTER, MOVEMENT_TYPE_STAND,\s*PIXELS\(392\), 0, PIXELS\(424\)',s)
    assert re.search(r'SPRITE_MAN_WITH_DARK_HAIR, FLAG_WEYARD_SARAH_IMIL_SHELTER, MOVEMENT_TYPE_STAND,\s*PIXELS\(424\), 0, PIXELS\(424\)',s)
    assert body.index('MsgImilSarahGreetsIsaac') < body.index('MsgWeyardSarahImilRoom')
    assert body.index('walk(clearLane,') < body.index('walk(escortSarah,') < body.index('walk(escortTraveler,') < body.index('Actor_ReleaseById(ACTOR_WEYARD_SARAH)')
    assert 'clearLane[0].x = leader->x.part.pixel;' in body
    assert 'leader->x.part.pixel >= 384' in body and 'leader->x.part.pixel < 432' in body
    assert 'leader->z.part.pixel >= 384' in body and 'leader->z.part.pixel < 424' in body
    anchors={a:(392,424),b:(424,424)}
    # Sample reachable positions in the talk/escort vicinity, not just one
    # approach. The moving boy is not modelled here; he is paused in source.
    candidates=[(x,z) for x in range(372,440,4) for z in range(384,449,4)] + [(399,384),(424,408)]
    n=0
    for x,z in candidates:
        if min(math.dist((x,z),p) for p in anchors.values())<8: continue
        if any(m.kind(m.cell(*m.actor_cell(x+dx,z+dz)))=='blocked' for dx,dz in ((0,0),(3,0),(-3,0),(0,3),(0,-3))): continue
        p=dict(anchors);p[L]=(x,z)
        if 384<=x<432 and 384<=z<424:
            route=arrays(body,'clearLane')[0]
            first=route[0];route[0]=(*first[:3],x,first[4])
            p=check_route(m,route,p)
            n+=1
        # Positions outside the talk range need not be staged: no event
        # can be started there. Terrain and principal actor clearance only.
        elif min(math.dist((x,z),q) for q in anchors.values())>32: continue
        p=check_route(m,arrays(body,'escortSarah')[0],p)
        p=check_route(m,arrays(body,'escortTraveler')[0],p)
        assert p[a]==(424,400) and p[b]==(424,416)
    assert n>=70
    assert 'Actor_CenterAndWalk(ACTOR_WEYARD_TRAVELER, 3, -32);' in body
    # The animated doorway cells are intentionally not certified by static ground.
    assert body.index('goto escortInterrupted;') < body.index('GameFlag_Set(FLAG_WEYARD_SARAH_IMIL_SHELTER)')


def test_xian_ash_west_elevation_bypass():
    s=(SCENE/'xian.c').read_text()
    m=core.Map(str(ROOT),0x4a)
    a,k='ACTOR_WEYARD_ASH_XIAN','ACTOR_WEYARD_KEGARE_XIAN'
    p={L:(336,408),a:(312,408),k:(248,392)}
    assert t_height_jump(m,(312,408),(288,408)) > 8*65536
    p=check_route(m,arrays(s,'ashWestBypass')[0],p,clearance=12)
    assert p[a]==(288,408)
    check_route(m,[(a,1,0,272,408)],p,clearance=12)
    assert 'walk(ashWestBypass,' in s
    assert 'Actor_WalkToAndWait(ACTOR_WEYARD_ASH_XIAN, 288, 408);' not in s


def t_height_jump(m,a,b):
    h=[sim.ground_at(m,*p) for p in samples(a,b)]
    return max(abs(x-y) for x,y in zip(h,h[1:]))


def test_lamakan_ash_sighting_safe_offsets():
    s=(SCENE/'lamakan_desert.c').read_text()
    m=core.Map(str(ROOT),0x5e)
    assert 'LamakanDesertManticore' in m.P.scenes[m.row]
    helper=s.split('static s32 LamakanDesert_FindAshSighting(',1)[1].split('\n}',1)[0]
    def pairs(name):
        block=helper.split(name+'[][2] = {',1)[1].split('};',1)[0]
        return [(int(x),int(z)) for x,z in re.findall(r'\{(-?\d+), (-?\d+)\}',block)]
    offsets,probes=pairs('offsets'),pairs('probes')
    assert offsets[0]==(0,-32) and len(offsets)==4 and len(probes)==5
    assert 'MapGrid_GetMetatileBehaviorAt(0, px, pz)' in helper
    assert 'MapGrid_GetTerrainHeight(0, px, pz)' in helper
    assert 'ph < h - PIXELS(4) || ph > h + PIXELS(4)' in helper
    def good(x,z,h):
        if not 8<=x<1528 or not 8<=z<504:return False
        if any(abs(x-a)<24 and abs(z-b)<24 for a,b in ((168,104),(128,316))):return False
        return all(m.cell(*m.actor_cell(x+dx,z+dz))['behavior'] in (0,21) and
                   abs(sim.ground_at(m,x+dx,z+dz)-h)<=4*65536 for dx,dz in probes)
    bad,rescued,defer=0,0,0
    for z in range(136,265,8):
        for x in range(56,281,8):
            if m.cell(*m.actor_cell(x,z))['behavior'] != 21:continue
            h=sim.ground_at(m,x,z)
            if good(x,z-32,h):continue
            bad+=1
            if any(good(x+dx,z+dz,h) for dx,dz in offsets):rescued+=1
            else:defer+=1
    assert bad>0 and rescued>0 and defer>0 and rescued+defer==bad
    approach=s.split('static void LamakanDesert_ApproachManticore(void) {',1)[1].split('\n}',1)[0]
    assert approach.index('LamakanDesert_FindAshSighting(')<approach.index('Event_Start();')
    assert 'LamakanDesert_PlaceAshSighting(ashX, ashZ);' in approach
    assert 'LamakanDesert_FindAshSighting(Actor_GetById(ACTOR_PARTY_LEADER), &ashX, &ashZ)' in s
    assert 'MsgDarkLamakanJennaClimb' in s and 'MsgDarkLamakanIsaacSilent' in s


def test_nythera_vigil_and_bilibin_continuity():
    s=(SCENE/'nythera_scene_tables.inc').read_text()
    meeting=s.split('sNorthroadMoonlightMeetingHouseActors[] = {',1)[1].split('};',1)[0]
    assert meeting.count('SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS') == 3
    triggers=s.split('sNorthroadMoonlightMeetingHouseTriggers[] = {',1)[1].split('};',1)[0]
    assert 'MSGNO(MsgNytheraVigilOne)' in triggers and 'MSGNO(MsgNytheraVigilTwo)' in triggers
    b=(SCENE/'bilibin.c').read_text()
    warning=b.split('static void Bilibin_JezeraWarning(void) {',1)[1].split('\n}',1)[0]
    for name in ('MsgBilibinJezeraQuestion','MsgBilibinJezeraAnswer','MsgMoonlightBilibinVisitor'):
        assert name in warning
    po=(ROOT/'games/tbs/text/en.po').read_text()
    def msg(name):
        return re.search(fr'msgctxt "{name}"\nmsgid "\d+"\nmsgstr "(.*?)"',po).group(1)
    assert 'Few of us can endure' in msg('MsgNytheraStoryNight') and 'it hurts her' in msg('MsgNytheraStoryNight')
    assert 'My cloak helps, but' in msg('MsgBilibinJezeraAnswer') and 'sunlight still hurts' in msg('MsgBilibinJezeraAnswer')
    assert 'I followed her here' in msg('MsgMoonlightBilibinVisitor')


def test_sarah_later_victory_departures():
    # Test the authored tables against current map geometry and every placed
    # actor template, including nearby optional actors. Moving NPC positions
    # and camera visibility still require native playback.
    cases = (
        ('kalay', 95, 'gKalay_TownActorTemplates', 'ACTOR_SARAH',
         (300,318), (300,342), [(412,318)], {}, (432,328)),
        ('tolbi', 122, 'gTolbiActorTemplates', 'ACTOR_TOLBI_SARAH',
         (232,296), (232,320), [(248,296),(248,440)],
         {'ash':(232,256), 'spring visitor':(316,328), 'older brother':(352,352),
          'younger sister':(368,320), 'burgundy alternate':(264,296)}, (264,440)),
        ('lalivero', 164, 'gLaliveroActorTemplatesAfterLighthouse',
         'ACTOR_LALIVERO_SARAH', (176,216), (176,240), [(320,216)],
         {'ash':(160,240), 'west guard':(56,184), 'east soldier':(280,312)}, (176,160)),
    )
    for scene,row,table,actor,start,leader,old,extra,goal in cases:
        src=(SCENE/(scene+'.c')).read_text()
        templates=src.split('struct ActorTemplate '+table+'[] = {',1)[1].split('};',1)[0]
        rows=re.findall(r'\{\s*(\w+),[^{}]*?PIXELS\((-?\d+)\),\s*0,\s*PIXELS\((-?\d+)\)',templates)
        assert len(rows)>=20
        assert ('SPRITE_SARAH',str(start[0]),str(start[1])) in rows
        pos={name+str(i):(int(x),int(z)) for i,(name,x,z) in enumerate(rows)
             if name!='SPRITE_SARAH' and int(x)>0 and int(z)>0}
        pos.update(extra)
        pos.update({actor:start,L:leader})
        assert re.search(fr'SARAH_AFTERMATH_BY\({actor}, {leader[0]}, {leader[1]},',src)
        m=core.Map(str(ROOT),row)
        assert scene.capitalize() in m.P.scenes[row]
        try:
            check_route(m,[(actor,1,0,x,z) for x,z in old],pos,clearance=12)
        except AssertionError:
            pass
        else:
            raise AssertionError((scene,'old unsafe route unexpectedly passes'))
        route=arrays(src,'sarahDeparture')[0]
        assert check_route(m,route,pos,clearance=12)[actor]==goal
        assert f'SARAH_ROUTED_DEPARTURE({actor}, sarahDeparture)' in src
    shared=(ROOT/'games/tbs/include/sarah_fight.h').read_text()
    assert 'EVENTFORGE_WALK(route);' in shared
    assert 'Actor_ConfigureSpriteColor((actorId), SPRITE_COLOR_HIDDEN);' in shared
    aftermath=shared.split('#define SARAH_AFTERMATH_BY',1)[1]
    assert aftermath.index('leave;')<aftermath.index('GameFlag_Set(foughtFlag)')<aftermath.index('Event_End();')


def test_suhalla_kegare_live_departures():
    src=(SCENE/'suhalla.c').read_text()
    a='ACTOR_WEYARD_KEGARE'
    templates=src.split('struct ActorTemplate gSuhallaActorTemplatesLater[] = {',1)[1].split('};',1)[0]
    rows=re.findall(r'\{\s*(\w+),[^{}]*?PIXELS\((-?\d+)\),\s*0,\s*PIXELS\((-?\d+)\)',templates)
    assert ('SPRITE_KEGARE','216','184') in rows
    pos={name+str(i):(int(x),int(z)) for i,(name,x,z) in enumerate(rows)
         if name!='SPRITE_KEGARE' and int(x)>0 and int(z)>0}
    assert 'Actor_SetPosition(ACTOR_WEYARD_HEART, PIXELS(144), PIXELS(184));' in src
    pos.update({a:(216,184),'Heart':(144,184)})
    m=core.Map(str(ROOT),154)
    assert 'Suhalla' in m.P.scenes[m.row]
    body=src.split('static void Suhalla_KegareRoadExchange(void) {',1)[1].split('\n}',1)[0]
    assert body.count('FieldCamera_MoveWithinMapBounds(PIXELS(216), -1, PIXELS(196), 1);')==2
    for side,leader,goal in [('East',(200,184),(348,184)),('West',(232,184),(72,168))]:
        p=check_route(m,arrays(body,'approach'+side)[0],{**pos,L:leader},clearance=12)
        assert check_route(m,arrays(body,'leave'+side)[0],p,clearance=12)[a]==goal
        assert abs(goal[0]-216)>=132
        assert 'walk(approach'+side+',' in body
        assert 'EVENTFORGE_WALK(leave'+side+');' in body
    try:
        check_route(m,[(a,1,0,200,184),(a,1,0,72,184)],{**pos,L:(232,184)},clearance=12)
    except AssertionError:
        pass
    else:
        raise AssertionError('old west departure crosses resident and Heart')
    assert body.rindex('EVENTFORGE_WALK(leaveWest);')<body.index('GameFlag_Set(FLAG_KEGARE_SUHALLA_MET)')
    assert body.index('GameFlag_Set(FLAG_KEGARE_SUHALLA_MET)')<body.index('Actor_ReleaseById(ACTOR_WEYARD_KEGARE)')


def test_suhalla_gate_ash_battle_staging_and_return():
    src=(SCENE/'suhalla_gate.c').read_text()
    m=core.Map(str(ROOT),156)
    assert 'SuhallaGateCheckpoint' in m.P.scenes[m.row]
    assert 'Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 120, 438);' in src
    a='ACTOR_ASH_JENNA'
    p={L:(120,438),a:(184,388),'west guard':(136,408),'east guard':(168,424),'burgundy':(104,392)}
    for x,z in p.values():
        assert f'PIXELS({x}), 0, PIXELS({z})' in src or (x,z)==p[L]
    stage=src.split('static s32 SuhallaGate_StageParty(void) {',1)[1].split('\n}',1)[0]
    rejoin=src.split('static void SuhallaGate_RejoinCompanions(void) {',1)[1].split('\n}',1)[0]
    talk=src.split('static void SuhallaGate_TalkToAshJenna(void) {',1)[1].split('\n}',1)[0]
    after=src.split('static void SuhallaGate_AshJennaAftermath(void) {',1)[1].split('\n}',1)[0]
    # Retry may enter any behavior-10 tile, rather than Iodem's fixed anchor.
    # Exclude starts already within the nominal radius of a stationary actor.
    assert 'leadNorth[0].x = x;' in stage
    assert 'x >= 112 && x < 160 && z >= 432 && z < 448' in stage
    assert 'x >= 112 && x < 160 && z >= 416 && z < 432 && z != 424' in stage
    tested=0
    for z in range(416,448):
        for x in range(112,160):
            if m.cell(*m.actor_cell(x,z))['behavior'] != 10:
                continue
            if any(math.dist((x,z),q)<12 for actor,q in p.items() if actor!=L):
                continue
            if (x,z)==(152,424):
                tested+=1
                continue
            if z>=432 and (x,z)!=(120,438):
                route=arrays(stage,'leadSouth')[0]
            elif z<432 and z!=424:
                route=arrays(stage,'leadNorth')[0]
                route[0]=(*route[0][:3],x,route[0][4])
            else:
                route=arrays(stage,'lead')[0]
            assert check_route(m,route,{**p,L:(x,z)},clearance=12)[L]==(152,424)
            tested+=1
    assert tested==1227
    p=check_route(m,arrays(stage,'lead')[0],p,clearance=12)
    assert p[L]==(152,424)
    p[MIA]=p[L]
    p=check_route(m,arrays(stage,'splitMia')[0],p,clearance=12,merge=MIA)
    p[G]=p[L]
    assert t_height_jump(m,p[G],(176,440))>8*65536
    p=check_route(m,arrays(stage,'splitGaret')[0],p,clearance=12,merge=G)
    assert p[MIA]==(132,424) and p[G]==(176,408)
    for actor in (L,MIA,G):
        x,z=p[actor]
        assert f'Actor_SetPosition({actor}, PIXELS({x}), PIXELS({z}));' in after
    assert stage.index('walk(lead,')<stage.index('walk(splitMia,')<stage.index('walk(splitGaret,')
    assert 'leader->x.part.pixel != 152 || leader->z.part.pixel != 424' in stage
    p=check_route(m,arrays(rejoin,'joinMia')[0],p,clearance=12,merge=MIA)
    assert p[MIA]==p[L]
    del p[MIA]
    p=check_route(m,arrays(rejoin,'joinGaret')[0],p,clearance=12,merge=G)
    assert p[G]==p[L]
    assert rejoin.index('EVENTFORGE_WALK(joinMia);')<rejoin.index('Actor_SetPosition(ACTOR_MIA, 0, 0);')<rejoin.index('EVENTFORGE_WALK(joinGaret);')
    assert talk.index('!SuhallaGate_StageParty()')<talk.index('SuhallaGate_ParkCompanions();')<talk.index('Field_RequestBattleFromEncounterTable(')
    assert talk.index('SuhallaGate_RejoinCompanions();')>talk.index('gSaveBlock.battleMusic = oldMusic;')
    assert after.index('GameFlag_Clear(FLAG_DARK_ASH_GATE_PENDING);')<after.index('gSaveBlock.sequenceResult != 1')<after.index('Event_Start();')<after.index('Actor_SetPosition(ACTOR_PARTY_LEADER')
    assert after.index('AshWarp_Out(ACTOR_ASH_JENNA);')<after.index('GameFlag_Set(FLAG_DARK_ASH_GATE_FOUGHT);')<after.index('GameFlag_Clear(FLAG_ASH_GATE_REQUIRED);')<after.index('SuhallaGate_RejoinCompanions();')


def test_lalivero_aja_gateway_staging():
    src=(SCENE/'lalivero.c').read_text()
    m=core.Map(str(ROOT),164)
    assert 'Lalivero' in m.P.scenes[m.row]
    execution=src.split('static void Lalivero_WitnessAjaExecution(void) {',1)[1].split('\n}',1)[0]
    templates=src.split('static struct ActorTemplate sLaliveroCaptainActors[] = {',1)[1].split('};',1)[0]
    for actor,x,z in [(G,286,440),(I,262,440),(MIA,216,440)]:
        assert re.search(r'\{\s*'+actor+r',[^{}]*PIXELS\('+str(x)+r'\), 0, PIXELS\('+str(z)+r'\)',templates)
    p={L:(278,424),G:(286,440),I:(262,440),MIA:(216,440),
       'Aja':(208,424),'captain':(244,424),'gate W':(206,388),'gate E':(284,386),
       'guard W':(236,402),'guard E':(262,422)}
    for actor,q in p.items():
        check_route(m,[(actor,1,0,*q)],p,clearance=12)
    assert check_route(m,arrays(execution,'miaMedic')[0],p,clearance=12)[MIA]==(234,440)
    assert 'EVENTFORGE_WALK(miaMedic);' in execution

    stage=src.split('static void Lalivero_AjaDownfall(void) {',1)[1].split('\n}',1)[0]
    setup=stage.split('Event_StartScreenTransition();',1)[0]
    p={actor:(int(x),int(z)) for actor,x,z in re.findall(r'Actor_SetPosition\((ACTOR_\w+), PIXELS\((\d+)\), PIXELS\((\d+)\)\);',setup)}
    assert len(p)==11
    a='ACTOR_AJA_DOWNFALL'
    assert t_height_jump(m,(184,368),(216,368))==32*65536
    # The event starts from either trigger-50 tile, before its scene transition.
    tested=0
    for z in range(368,400):
        for x in range(96,112):
            if m.cell(*m.actor_cell(x,z))['behavior']!=50:
                continue
            if any(m.kind(m.cell(*m.actor_cell(x+dx,z+dz)))=='blocked'
                   for dx,dz in [(0,0),(-3,0),(3,0),(0,-3),(0,3)]):
                continue
            check_route(m,[(L,1,0,104,376)],{L:(x,z)},clearance=12)
            tested+=1
    assert tested==464
    assert 'Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 104, 376);' in stage
    try:
        check_route(m,[('ACTOR_IODEM',1,0,152,368)],{'ACTOR_IODEM':(88,368)},clearance=12)
    except AssertionError:
        pass
    else:
        raise AssertionError('old Iodem route crosses the blocked wall')
    for actor,q in p.items():
        assert sim.ground_at(m,*q)==0
        check_route(m,[(actor,1,0,*q)],p,clearance=12)
    order=['iodemApproach','councilGuards','isaacApproach','residentsApproach','ajaDeparture']
    for route in order:
        p=check_route(m,arrays(stage,route)[0],p,clearance=12)
    assert p[a]==(112,440)
    assert 248-p[a][0]>=132
    assert stage.index('Event_FinishScreenTransition();')<stage.index('Actor_SetPosition(ACTOR_AJA_DOWNFALL')<stage.index('Event_StartScreenTransition();')
    assert stage.index('EVENTFORGE_WALK(iodemApproach);')<stage.index('EVENTFORGE_WALK(councilGuards);')<stage.index('EVENTFORGE_WALK(isaacApproach);')<stage.index('EVENTFORGE_WALK(residentsApproach);')<stage.index('!walk(ajaDeparture,')
    assert stage.rindex('Event_FinishScreenTransition();')<stage.index('Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(104), PIXELS(376));')<stage.rindex('Event_StartScreenTransition();')<stage.rindex('Event_End();')
    # Rejecting a scripted battle must clear its fixed camera in Altin.
    altin=(SCENE/'altin_peak.c').read_text()
    challenge=altin.split('static void AltinPeak_ChallengeKegare(void) {',1)[1].split('\n}',1)[0]
    assert challenge.index('AltinPeak_StageKegare(0);')<challenge.index('FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);')<challenge.index('Event_End();')


def test_vault_victory_serial_staging():
    s = (SCENE/'log_rooms_a.c').read_text()
    first=s.split('static void LogRoomsA_DefeatThieves(void) {',1)[1].split('\n}',1)[0]
    second=s.split('static void LogRoomsA_ReturnStolenGoods(void) {',1)[1].split('\n}',1)[0]
    m = core.Map(str(ROOT),0x14)
    assert 'LogRoomsA' in m.P.scenes[m.row]
    V='ACTOR_TIED_UP_VILLAGER'; M='ACTOR_LOFT_MAYOR'
    H='ACTOR_STRONGMAN_OPENING_THE_CHESTS'; E='ACTOR_LOFT_ESCORT'
    defeated={'thief leader':(788,392),'first thief':(808,392),'second thief':(768,392)}
    party={L:(792,440),G:(792,456),I:(768,440)}
    p={**party,**defeated,V:(824,456)}
    p=check_route(m,arrays(first,'villagerRise')[0],p,clearance=12)
    assert p[V]==(808,408)
    for end in [(784,408),(744,408),(808,408)]:
        p=check_route(m,[(V,1,0,*end)],p,clearance=12)
    p[M]=(744,408)
    p=check_route(m,[(M,1,0,768,420)],p,clearance=12)
    p[H]=(744,408)
    p=check_route(m,arrays(first,'strongmanEnter')[0],p,clearance=12)
    p[E]=(744,408)
    p=check_route(m,arrays(first,'escortEnter')[0],p,clearance=12)
    assert min(math.dist(p[a],p[b]) for a in p for b in p if a!=b)>=12
    assert first.index('EVENTFORGE_WALK(strongmanEnter)') < first.index('EVENTFORGE_WALK(escortEnter)')
    assert first.index('Actor_SetPosition(ACTOR_TIED_UP_VILLAGER, 0, 0);') < first.index('Actor_SetPosition(ACTOR_TIED_UP_VILLAGER, PIXELS(744), PIXELS(408));')
    assert re.search(r'Actor_WalkToAndWait\(ACTOR_LOFT_MAYOR, 744, 408\);\s*Actor_SetPosition\(ACTOR_LOFT_MAYOR, 0, 0\);\s*Actor_WalkToAndWait\(ACTOR_STRONGMAN_OPENING_THE_CHESTS, 744, 408\);\s*Actor_SetPosition\(ACTOR_STRONGMAN_OPENING_THE_CHESTS, 0, 0\);',second)
    # Post-fade bound thieves are separated on the same flat floor. The mayor
    # stays south of the strongman's first chest-script leg, not in its lane.
    bound = {a: tuple(map(int, re.search(
        r'Actor_SetPosition\(' + a + r', PIXELS\((\d+)\), PIXELS\((\d+)\)\)', second).groups()))
        for a in ('ACTOR_FIRST_THIEF', 'ACTOR_THIEF_LEADER', 'ACTOR_SECOND_THIEF')}
    assert min(math.dist(bound[a],bound[b]) for a in bound for b in bound if a!=b) >= 20
    for a,(x,z) in bound.items():
        assert check_route(m, [(a,1,0,776,408)], {a:(x,z)})[a] == (776,408)
    assert 'Actor_MoveToAndWait(ACTOR_LOFT_MAYOR, 792, 424);' in second
    assert 'Actor_WalkToAndWait(ACTOR_LOFT_MAYOR, 784, 424);' in second
    assert 'Actor_WalkToAndWait(ACTOR_STRONGMAN_OPENING_THE_CHESTS, 764, 408);' in second
    staged = {M:(792,424), H:(768,424)}
    staged = check_route(m, [(M,1,0,784,424)], staged, clearance=12)
    staged = check_route(m, [(H,1,0,764,408)], staged, clearance=12)
    check_route(m, [(H,1,0,792,408)], staged, clearance=12)
    # Both choices still exist and the native-proven chest routes stay intact.
    assert first.count('Event_AskYesNoWithActorAnimation')==1
    assert second.count('Event_AskYesNoWithActorAnimation')==1
    assert 'gLogRoomsA_VaultScriptC' in second and 'gLogRoomsA_VaultScriptD' in second


def test_altmiller_companion_message_windows():
    # Native run #10 completed the Babi interaction, but the three
    # companion speakers were covered in the fixed-camera cave formation.
    # Check only this handler; do not move Babi's own messages or choices.
    s = (SCENE/'altmiller_cave.c').read_text()
    body = s.split('static void AltmillerCave_MeetInvisibleBabi(void) {',1)[1].split('\n}',1)[0]
    companions = re.findall(
        r'Event_ShowMessage(?:AndWait)?\((ACTOR_(?:GARET|IVAN|MIA))([^,]*), 0\);', body)
    assert len(companions) == 22
    assert {actor for actor,_ in companions} == {G, I, MIA}
    assert all(flags.strip() == '| SPEAKER_WINDOW_ABOVE' for _,flags in companions)
    assert body.count('Event_AskYesNoWithActorAnimation') == 1
    assert 'GameFlag_Set(FLAG_MET_INVISIBLE_BABI);' in body
    assert body.rstrip().endswith('Event_End();')


def test_lalivero_in_place_fade_and_farewell_windows():
    src = (SCENE/'lalivero.c').read_text()
    for handler, expected in (('Lalivero_WitnessAjaExecution', 1),
                              ('Lalivero_AjaDownfall', 3)):
        body = src.split('static void '+handler+'(void) {',1)[1].split('\n}',1)[0]
        reopen = body.split('Event_FinishScreenTransition();')[1:]
        assert len(reopen) == expected
        for segment in reopen:
            before = segment.split('Event_StartScreenTransition();',1)[0]
            assert before.rstrip().endswith('PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);')
    stage = src.split('static void Lalivero_AjaDownfall(void) {',1)[1].split('\n}',1)[0]
    assert 'Actor_SetPosition(ACTOR_GARET, PIXELS(296), PIXELS(424));' in stage
    assert 'Actor_SetPosition(ACTOR_IVAN, PIXELS(272), PIXELS(424));' in stage
    assert 'Actor_SetPosition(ACTOR_DOWNFALL_GUARD_WEST, PIXELS(192), PIXELS(432));' in stage
    assert '{ACTOR_DOWNFALL_GUARD_WEST, 1, 0, 0, 192, 416}' in stage
    assert '{ACTOR_DOWNFALL_GUARD_EAST, 1, 0, 0, 216, 416}' in stage
    body = src.split('static void Lalivero_IodemGivesBlackOrb(void) {',1)[1].split('\n}',1)[0]
    assert 'Event_ShowMessage(ACTOR_IODEM, 0);' not in body
    assert 'Event_ShowMessage(ACTOR_MIA, 0);' not in body
    assert 'Event_ShowMessage(ACTOR_IODEM | SPEAKER_WINDOW_BOTTOM_BAND, 0);' in body
    assert 'Event_ShowMessage(ACTOR_MIA | SPEAKER_WINDOW_ABOVE, 0);' in body
    assert body.count('Event_AskYesNoWithActorAnimation') == 2
    assert body.count('PartyInventory_GiveItem(ITEM_BLACK_ORB, 0);') == 1
    assert 'Actor_SetPosition(ACTOR_BLACK_ORB, PIXELS(88), PIXELS(332));' in body
    assert 'Actor_SetDestinationOffset(ACTOR_BLACK_ORB, 0, 16);' in body
    assert 'GameFlag_Set(FLAG_IODEM_FAREWELL_SEEN);' in body


def test_late_weyard_dialogue_presentation():
    hama = (SCENE/'fuchin_temple.c').read_text().split('static void FuchinTemple_RunHamasRevealLesson(void) {',1)[1].split('\n}',1)[0]
    north = hama.split('Actor_WalkToAndWait(ACTOR_HAMA, 472, 536);',1)[0]
    assert 'FieldEvent_ShowMessageThenWait(ACTOR_HAMA, 0, 20);' not in north
    assert 'Party_LearnAbility(IVAN, ABILITY_REVEAL);' in hama
    sand = (SCENE/'lamakan_desert.c').read_text()
    sight = sand.split('static void LamakanDesert_AshSightingSays(void) {',1)[1].split('\n}',1)[0]
    assert 'ash->z.part.pixel < leader->z.part.pixel' in sight
    assert 'SPEAKER_WINDOW_BOTTOM_BAND : SPEAKER_WINDOW_ABOVE' in sight
    assert 'ACTOR_LAMAKAN_ASH_JENNA | window' in sight
    assert sight.index('GameFlag_Set(FLAG_DARK_ASH_JENNA_SPEAKING)') < sight.index('Event_ShowMessageThenWait(') < sight.index('GameFlag_Clear(FLAG_DARK_ASH_JENNA_SPEAKING)')
    gate = (SCENE/'suhalla_gate.c').read_text()
    for msg in ('MsgAshGateMiaAfter', 'MsgAshGateMiaHelp'):
        assert 'Actor_FaceActor(ACTOR_GARET, ACTOR_MIA, 0);\n    Event_SetMessageId('+msg+');' in gate

if __name__ == '__main__':
    test_bilibin_live_approach_and_departure_routes()
    test_cave_live_approach_and_retreat_routes()
    test_imil_live_departure_after_party_clears_aisle()
    test_mercury_aerie_live_reunion()
    test_mercury_aerie_live_mia_departure()
    test_fuchin_pair_arrival_geometry()
    test_hama_lesson_serial_exit_and_reunion()
    test_active_world_map_mercury_story_staging()
    test_mogall_kegare_live_routes()
    test_altin_early_pair_arrival_geometry()
    test_no_encounter_bearing_town_loses_walking_pp()
    test_town_coded_dungeon_walking_effects()
    test_alderwatch_aja_well_departure()
    test_imil_sarah_escort_approach_positions()
    test_xian_ash_west_elevation_bypass()
    test_lamakan_ash_sighting_safe_offsets()
    test_nythera_vigil_and_bilibin_continuity()
    test_sarah_later_victory_departures()
    test_suhalla_kegare_live_departures()
    test_suhalla_gate_ash_battle_staging_and_return()
    test_lalivero_aja_gateway_staging()
    test_vault_victory_serial_staging()
    test_altmiller_companion_message_windows()
    test_lalivero_in_place_fade_and_farewell_windows()
    test_late_weyard_dialogue_presentation()
    print('25 live route and progression regressions passed (STATIC; native pending)')

