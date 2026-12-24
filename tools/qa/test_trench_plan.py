"""The Rift-Scar Trench (map_factory/trench.py), read back from the map the game uses: every open square can be walked to by its ladders and bridges, and the two boarded
ladders hold until they are broken."""
from collections import deque
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]; MAP = ROOT / 'games/tbs/src/map/fab_trench'; BOARDS = {(5, 28): 24, (12, 44): 13}


def grid(): return [[int(c.split(':')[1], 16) for c in r.split()] for r in (MAP / 'map.txt').read_text().rstrip('\n').split('\n')[1:]]
def ladders():
    s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text(); return [tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+), (\d+)\}', s.split('sTrenchLadders[] = ')[1].split(';')[0])]


def walked(g):
    seen, todo, links = {(30, 7)}, deque([(30, 7)]), {}
    for n, (x, top, foot) in enumerate(ladders()):
        if g[top][x] == 10 + n and g[foot][x] == 20 + n: links[x, top], links[x, foot] = (x, foot), (x, top)
    while todo:
        x, z = todo.popleft()
        for q in [(x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)] + ([links[x, z]] if (x, z) in links else []):
            if q not in seen and 0 <= q[0] < 44 and 0 <= q[1] < 64 and (g[q[1]][q[0]] == 0 or 10 <= g[q[1]][q[0]] < 30): seen.add(q); todo.append(q)
    return seen


def test_everything_open_can_be_reached_once_the_boards_are_gone():
    g = grid()
    for (x, z), n in BOARDS.items(): assert g[z][x] == 46; g[z][x] = n
    assert not [(x, z) for z in range(64) for x in range(44) if g[z][x] == 0 and (x, z) not in walked(g)]


def test_the_boards_hold():
    seen = walked(grid()); assert (12, 43) in seen and not any(z > 50 for _, z in seen) and not any(x < 10 and 21 < z < 25 for x, z in seen)


def test_a_pushed_thing_meets_the_same_walls():
    g = grid(); assert all(g[z][x] == g[z % 64][x % 64] for z in range(128) for x in range(128))


def test_the_river_moves():
    rows = [r.split() for r in (MAP / 'tileset_anims.tsv').read_text().split('\n') if r.startswith('frame')]; assert len(rows) == 8 and len({r[1] for r in rows}) == 8


def test_the_lit_and_cold_pictures_carry_their_own_ground():
    """Copying a lamp's picture copies the walls in it, so they must be those round the lamp."""
    g = grid(); lamps = [tuple(map(int, m)) for m in re.findall(r'\{(\d+), (\d+), [012]\}', (ROOT / 'games/tbs/src/scene/trench.inc').read_text().split('sTrenchLamps[] = ')[1].split(';')[0])]; assert len(lamps) == 6
    for n, (x, z) in enumerate(lamps):
        assert g[z][x] == 40 + n
        for top in (0, 12):
            for dz in range(5): assert g[top + n // 3 * 5 + dz][44 + n % 3 * 5:49 + n % 3 * 5] == g[z - 2 + dz][x - 2:x + 3]


def test_each_side_of_a_guarded_bridge_can_draw_the_moth_off():
    """Ledge 2 has a lamp on either side; ledge 3 and the camp are free both ways for good once crossed (the cage, the broken boards)."""
    s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text(); assert '{{9, 18, 0}, {38, 17, 0}' in s and 'FLAG_TRENCH_CAGE_LIT' in s and 'sMoth.state = MOTH_GONE' in s


def test_the_way_in_opens_with_the_drowned_drill_and_leads_back():
    z = (ROOT / 'games/tbs/src/scene/zealandia.c').read_text(); s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text()
    assert 'SPRITE_TRENCH_LADDER, IF_FLAG_SET(FLAG_LOCK_DROWNED)' in z and 'SCENE_IS(DeepBerth) && GameFlag_Get(FLAG_LOCK_DROWNED)' in z
    assert 'SCENE_EXIT(10, RiftScarTrench, 1)' in z and 'SCENE_EXIT(1, DeepBerth, 10)' in s and grid()[5][29] == 0


def test_mia_only_knows_the_words_if_she_heard_them():
    s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text(); assert 'if (GameFlag_Get(FLAG_LAMAKAN_CAMP) && GameFlag_Get(FLAG_KEGARE_TWIN_SEEN)) PartySay(ACTOR_MIA, MsgTrenchOrderMia);' in s


def test_the_lamp_moth():
    """It goes for fire that is thrown at it, not for any Mars Psynergy; the fight is the room's own and once won stays won."""
    b = (ROOT / 'games/tbs/src/battle/battle/boss_ai.c').read_text(); s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text()
    assert 'action->element == ELEMENT_MARS && action->targetMode == ABILITY_TARGET_FOES' in b and 'BossAI_MothBeginRound();' in b
    assert 'gFieldWork->encounter = FORMATION_LAMP_MOTH' in s and '!GameFlag_Get(FLAG_TRENCH_MOTH_WON)' in s
    assert 'GameFlag_Get(FLAG_TRENCH_LETTER) && !GameFlag_Get(FLAG_TRENCH_LETTER_SENT)' in s
    p = (ROOT / 'games/tbs/src/game/game/party.c').read_text(); rows = p.split('sNerethShare[][4] = {')[1].split('};')[0].strip().split('\n'); assert 'Lamp Moth' in rows[-3] and 'Soot Moth' in rows[-2] and 'Sentinel' in rows[-1]


def test_tide_the_chest_and_the_monsters():
    s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text(); r = (ROOT / 'games/tbs/src/overworld/encounter_rules.s').read_text()
    assert 'Djinn_JoinParty(TRENCH_TIDE, ELEMENT_MERCURY, DJINNI_INDEX(DJINNI_TIDE))' in s and grid()[58][33] == 100 and 'treasure_spot 33, 58, 100' in (MAP / 'map.s').read_text()
    assert 'encounter_rule RiftScarTrench, -1, -1, 1, 139' in r and 'sMoth.state == MOTH_RESTS || sMoth.state == MOTH_GONE' in s      # none while a lamp is burning, or it would be wasted


def test_the_letter_comes_up_in_alderwatch_and_everybody_comes_back():
    """The cutaway only runs from the river, once, and always returns; whoever visits Alderwatch on foot never meets it."""
    s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text(); a = (ROOT / 'games/tbs/src/scene/alderwatch.c').read_text(); v = (ROOT / 'games/tbs/src/scene/alderwatch_services.inc').read_text(); w = (ROOT / 'games/tbs/src/scene/alderwatch_scene_tables.inc').read_text()
    assert 'SCENE_EXIT(2, Alderwatch, ALDERWATCH_AT_WELL)' in s and 'SCENE_EXIT(ALDERWATCH_TO_TRENCH, RiftScarTrench, 3)' in w and '{TRENCH_FROM_WELL, CONDITION_ALWAYS' in s and '#define TRENCH_FROM_WELL 3' in s
    assert 'gSaveBlock.entrance == ALDERWATCH_AT_WELL && GameFlag_Get(FLAG_TRENCH_LETTER_SENT) && !GameFlag_Get(FLAG_TRENCH_WELL_SEEN)' in a and 'GameFlag_Set(FLAG_TRENCH_WELL_SEEN)' in v


def test_nobody_says_alderwatch_lives_who_has_not_been_there():
    s = (ROOT / 'games/tbs/src/scene/trench.inc').read_text(); z = (ROOT / 'games/tbs/src/scene/zealandia.c').read_text()
    assert 'GameFlag_Get(FLAG_TRENCH_OSK_MET) && KnowAlderwatch()' in s and 'if (KnowAlderwatch()) PartySay(ACTOR_PARTY_LEADER, MsgTaliaIsaacAlive);' in z
