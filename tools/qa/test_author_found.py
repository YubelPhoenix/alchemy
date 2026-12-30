"""What the author found by playing, one test for each, so that none of it comes back (24 December 2026: "ypu see the issues i found by casually loading up the game").
Those with a test of their own elsewhere: Weyard's mountains (test_weyard_map_art), Heart and ??? in colour and the face left on the screen (test_story_people), the water (test_moving_water),
the songs (test_nereth_music). The captain's death is played through by tools/ashfall_devkit/watch/scenewatch.py."""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; G = ROOT/'games/tbs'; S = G/'src'; sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/watch'))
read = lambda p: (S/p).read_text()


def test_garet_knows_sarah_by_the_venus_lighthouse():
    s = read('field/story_scenes.c'); assert 'Story_Play(Tower_KnowsSarah() ? sSarahKnown : sSarahStranger);' in s


def test_no_place_on_the_map_crowds_another_or_stands_in_a_road():
    import places
    found = [l for l in places.check(ROOT) if 'Weyard' in l and 'RIFT_MONOLITH' not in l]; assert not found, found


def test_the_nythera_elders_words_do_not_cover_him():
    assert 'if (actor == ACTOR_FIRST_PLACED) actor |= SPEAKER_WINDOW_BOTTOM_BAND;' in read('scene/nythera_story.inc')


def test_the_ground_by_nytheras_water_can_be_walked():
    r = [l.split() for l in read('map/fab_moonlightvillage/map.txt').split('\n')[1:] if l]; assert r[29][31].split(':')[1] != 'ff'


def test_the_spillway_has_falls_of_its_own():
    m = read('map/fab_nythera_spillway/map.s'); assert 'fab_nythera_spillway' in m; assert all(len(np.unique(np.array(Image.open(S/f'map/fab_nythera_spillway/tiles_{c}.png')))) > 4 for c in 'ab')


def test_jezeras_wings_are_as_wide_as_each_other():
    sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/sprites')); import jezera_wing as J
    a = np.array(Image.open(J.F)); assert (a[:, J.NEW:J.OLD] > 0)[4:38].any()


def test_she_faces_whoever_she_speaks_to():
    f = next(S.rglob('ashfall_rear_facing.h'), None) or next((G/'include').rglob('ashfall_rear_facing.h')); assert '== 489' in f.read_text()


def test_her_blows_are_halved_and_none_fells_a_hero_from_full():
    s = read('battle/party_join.c').split('s32 PartyJoin_ClampDamage(')[1].split('\n}')[0]; assert 'hpMax / 3;' in s and 'amount /= 2;' in s and s.index('BRINK_STRIKING') < s.index('amount /= 2;')


def test_mia_has_falling_wind_in_time_for_her():
    levels = [int(l) for l in re.findall(r'\{137, *(\d+)\}', read('game/game/levels.c'))]; assert levels and max(levels) <= 25


def test_each_villain_has_a_song_and_nobody_borrows_one():
    s = read('field/ashfall_worlds.c').split('int AshfallWorlds_VillainMusic')[1].split('\n}')[0]; songs = re.findall(r'return (MUS_\w+);', s)
    assert len(songs) == len(set(songs)) >= 5 and 'FORMATION_VENGEFUL_WRAITH: return MUS_WRAITH_BATTLE' in s


def test_no_two_themes_begin_alike():
    """the author, of the first villain themes: they all "start the same". The first bars after the opening, as steps between notes and as lengths"""
    sys.path.insert(0, str(ROOT/'tools/music')); import compose_nereth as C, compose_dark
    def head(s):
        for q in (0, s.loop):
            t = sorted((n for g, v, p, part in s.parts if g not in (127, 47) for n in part if n[0] >= q*96), key=lambda n: (n[0], -n[1]))
            tops = {}; [tops.setdefault(a, k) for a, k, l, v in t]; w = sorted(tops.items())[:7]; yield tuple((b[1]-a[1], b[0]-a[0]) for a, b in zip(w, w[1:]))
    seen = {}
    for n, f in C.PIECES.items():
        if n == 'eldermere_helped': continue                       # the same town, in better days
        for h in set(head(f())): assert h not in seen, (n, seen[h]); seen[h] = n


def test_nobody_who_vanishes_leaves_a_shadow():
    """"when you beat her her shadow stays there when she teleports away" (24 December 2026): a sprite drawn hidden keeps its shadow, so ours are put off the map or lose it, in the same breath."""
    import re
    root = Path(__file__).resolve().parents[2] / 'games/tbs/src'; bad = []
    for name in ('scene/venus_lighthouse.c', 'scene/kalay.c', 'scene/umbral_rift.c', 'scene/threshold.inc', 'field/story_scenes.c'):
        lines = (root / name).read_text().split('\n')
        for n, line in enumerate(lines):
            m = re.search(r'Actor_ConfigureSpriteColor(?:Far)?\((\w+), SPRITE_COLOR_HIDDEN\)', line)
            if not m or 'WaitFrames' in lines[n + 1] or 'WaitFrames' in lines[n + 2] or m[1] in ('who', 'ACTOR_PARTY_LEADER'): continue      # a flicker, a helper whose callers move them, and the leader while a scene is carried in
            if not re.search(r'(SetPosition|Story_Place|SetSpriteFlags|PositionWithTerrain)', '\n'.join(lines[n + 1:n + 5])): bad.append(f'{name}:{n + 1}')
    assert not bad, bad


def test_every_place_says_its_own_name():
    """"major issue" (24 December 2026): thirteen places of ours opened a small broken box on the way in. A name's row counts from the first of the names, not from the first of all messages."""
    import re
    root = Path(__file__).resolve().parents[2] / 'games/tbs'; po = {int(b): (a, c) for a, b, c in re.findall(r'msgctxt "(\w+)"\nmsgid "(\d+)"\nmsgstr "(.*)"', (root / 'text/en.po').read_text())}
    first = next(k for k, v in po.items() if v[0] == 'MsgDebugEntryName'); bad = []
    for scene, n in re.findall(r'^\s*scene_name (\w+), -?\d+, (\d+)', (root / 'src/overworld/scene_rules.s').read_text(), re.M):
        name = po.get(first + int(n), ('', ''))[1]
        if not 2 < len(name) < 30 or '{' in name or '\\n' in name: bad.append((scene, n, name))
    assert not bad, bad

def test_no_place_is_named_after_somewhere_else():
    """The game takes the first row that fits, and an area's row fits every scene of the area: the Drowned Reach announced itself as Imil (found 29 December 2026)."""
    root = Path(__file__).resolve().parents[2] / 'games/tbs/src'; area = {n: int(a, 0) for n, a in re.findall(r'^\s*scene (\w+), 0x[0-9a-f]+, (\w+),', (root/'field/scenes.s').read_text(), re.M)}
    rules = (root/'overworld/scene_rules.s').read_text().split('gArea_NameRules:')[1].split('.global gScene_RestartRules')[0]; seen, late = set(), []
    for kind, who, entrance in re.findall(r'^\s*(area_name|scene_name) (\w+), (-?\d+),', rules, re.M):
        if kind == 'area_name' and entrance == '-1': seen.add(int(who, 0))
        elif kind == 'scene_name' and area.get(who) in seen: late.append(who)
    assert not late, late

def test_a_menu_does_not_bring_weyards_colours_into_nereth():
    light = (ROOT/'games/tbs/src/scene/lower_world.c').read_text(); back = (ROOT/'games/tbs/src/field/field/world_map.c').read_text().split('void WorldMap_LoadAreaGraphics(void) {')[1].split('\n}')[0]
    assert 'gPaletteFadeWork->palette[i] = sColours[i];' in light and 'if (ASHFALL_IN_LOWER_WORLD)\n    decodeBuffer = (u8 *)gPaletteFadeWork->palette;' in back

def test_the_boat_is_boarded_from_anywhere_beside_it():
    s = (ROOT/'games/tbs/src/field/field/naval_pilot.inc').read_text(); assert int(re.search(r'BOARD_RADIUS (\d+)', s)[1]) >= 24 and s.count('NavalPilot_CanBoardFromLand(actor, NAVAL_') == 2
