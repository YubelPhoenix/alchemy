"""What the author found by watching a film for a minute, and what the audit after it found (25 December 2026)."""
import re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT/'games/tbs/src/map'
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/watch'), str(ROOT/'tools/ashfall_devkit/map_factory'), str(ROOT/'tools/qa/collision')]


def test_still_water_moves():
    import ripple
    for folder in ripple.WATER:
        t = (MAPS/folder/'tileset_anims.tsv').read_text(); assert t.count('frame') >= 8, folder
        assert f'src/map/{folder}/tileset_anims' in (MAPS/folder/'map.s').read_text(), folder


def test_dungeons_below_do_not_play_a_town():
    t = (ROOT/'games/tbs/src/field/ashfall_worlds.c').read_text().split('int AshfallWorlds_Music(')[1].split('\n}')[0]
    line = next(l for l in t.split('\n') if 'SceneId_SaltVein' in l)
    assert 'NorthroadDunrathCitadelF1, NorthroadSepulcherF2' in line and 'Lockworks, RiftScarTrench' in line and 'MUS_NERETH_SEALS' in line
    assert t.index('MournhollowEastHome') < t.index('NorthroadPortVeylan')


def test_nobody_walks_through_a_wall_into_the_dark():
    import offmap
    for n in ('NorthroadEldermereIn01', 'NorthroadEldermereIn02', 'NorthroadEldermereIn03', 'NorthroadEldermereIn04', 'NorthroadEldermereIn05', 'NorthroadEldermereIn06', 'BleakwatchRooms', 'LastQuaysRooms', 'LowerRooms'):
        k, b = offmap.out(n); assert len(b) <= offmap.MOST, (n, b)


def test_watchall_sees_doubles_flashes_and_songs():
    import watchall as W
    assert W.jumps([(50, 50, 50)]*10+[(200, 50, 50)]*4+[(50, 50, 50)]*40) == [(10, 4, (200, 50, 50))] and not W.jumps([(50, 50, 50)]*10+[(200, 50, 50)]*60)
    P = lambda i, x: dict(id=i, x=x, y=0, z=100, seen=True); q = dict(song=1, scene='A', t=0, box=(0, 0, 9, 9), camera=(100, 100), people=[P(8, 90), P(12, 140)])
    kinds = lambda film: [k for k, *_ in W.more(film)]
    assert kinds([dict(q, looks={8: 83, 12: 83})]*5) == ['double'] and not kinds([dict(q, looks={8: 83, 12: 88})]*5)
    assert kinds([dict(q, looks={}), dict(q, looks={}, song=2)]) == ['music']


def test_nythera_is_a_dungeon_in_weyard():
    assert re.search(r'SCENES\(NorthroadNytheraAccess, NorthroadNytheraReceiver\)\) return MUS_DUNGEON;', (ROOT/'games/tbs/src/field/ashfall_worlds.c').read_text())


def test_jezera_is_never_cloaked_after_nythera():
    """the author, 25 December 2026: she throws the cloak off in the receiver, and nobody meets her elsewhere before that"""
    S = ROOT/'games/tbs/src'; n = 0
    for p in [*(S/'scene').glob('*.c'), *(S/'scene').glob('*.inc')]:
        if p.name.startswith('nythera'): continue
        t = p.read_text(errors='ignore'); assert 'FLAG_MOONLIGHT_ATTACK_SEEN' not in t, p.name
        for c in re.findall(r'\{\s*SPRITE_MOONLIGHT_BURGUNDY, ([^,]+),', t): n += 1; assert c == 'IF_FLAG_SET(FLAG_NYTHERA_CONTAINED)' or p.name == 'xian.c', (p.name, c)      # Xian's two never appear
    assert n >= 8; a = (S/'overworld/overworld/actors.c').read_text(); assert re.search(r'SPRITE_MOONLIGHT_BURGUNDY &&\s+GameFlag_GetFar\(FLAG_NYTHERA_CONTAINED\)\)\s+spriteId = SPRITE_JEZERA_UNVEILED', a)


def test_first_villains_grow_with_the_party():
    """Aja (Alderwatch, beside Vault: reached at level 5) and Ash Jenna (Bilibin) keep their rows for a party that comes on time, and have a learning boss's HP for one of level 12 (the author: "the vanilla game was trivial because of cheap cheese")"""
    t = (ROOT/'games/tbs/src/game/game/party.c').read_text(); t = t[t.index('static void Enemy_KeepPace('):t.index('static s32 Enemy_HasOwnMatch(')]
    hp = [int(v) for v in re.search(r'baseHp, lead \* \(boss \? (\d+) : (\d+)\)', t).groups()]; lv = [int(v) for v in re.search(r'Party_Lead\(boss \? (\d+) : (\d+)\)', t).groups()]
    lead = lambda average, level: max(0, average-(level*3//4+4)); learn = int(re.search(r'#define BOSS_LEARN_HP (\d+)', (ROOT/'games/tbs/include/battle/battle_unit.h').read_text()).group(1))
    for base, percent, level, early, late in ((320, hp[0], lv[0], 7, 13), (460, hp[1], lv[1], 8, 11)): assert lead(early, level) == 0 and base+base*percent*lead(late, level)//100 >= learn


def test_nythera_facility_waits_for_jezera():
    """found by Ayre's review: he could walk in without ever hearing her"""
    S = ROOT/'games/tbs/src/scene'; t = (S/'nythera_scene_tables.inc').read_text(); v = t[t.index('sNorthroadMoonlightVillageTriggers[]'):]; v = v[:v.index('TRIGGERS_END')]
    assert re.findall(r'\{ TRIGGER_EXIT, 7, ([^,]+), 7 \}', v) == ['IF_FLAG_SET(FLAG_NYTHERA_JEZERA_TALKED)'] and '{ TRIGGER_STEP, 7, FLAG_NYTHERA_JEZERA_TALKED, EVENT(Nythera_TurnBackAtDoor) }' in v
    assert 'if (GameFlag_Get(FLAG_NYTHERA_CONTAINED)) GameFlag_Set(FLAG_NYTHERA_JEZERA_TALKED);' in (S/'nythera.c').read_text()      # a finished facility is not shut to an old save
