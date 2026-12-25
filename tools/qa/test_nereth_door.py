"""The way to Nereth: the crack in the Tunnel Ruins, ???'s scene, the two brothers, and the violet crystal in three graveyards."""
from pathlib import Path
import re
R = Path(__file__).resolve().parents[2]/'games/tbs'; SC = R/'src/scene'
I = (R/'src/field/story_scenes.c').read_text(); H = (R/'include/story_scenes.h').read_text(); T = (SC/'tunnel_ruins.c').read_text(); N = (SC/'northroad_scene_tables.inc').read_text(); HC = (SC/'hollow_crown_story.inc').read_text()
PO = dict(re.findall(r'msgctxt "(MsgNereth\w+)"\nmsgid "\d+"\nmsgstr "(.*)"', (R/'text/en.po').read_text()))
def fn(t, head): i = t.index(head); return t[i:t.index('\n}\n', i)]
def rows(f, t): return re.findall(r'\{\s*(\w+),(?=[^{}]*TALK_FACING)', re.search(t+r'\[\] = \{(.*?)SCENE_TABLE_END', (SC/f).read_text(), re.S)[1])
def test_actor_numbers():
    r = rows('tunnel_ruins.c', 'gTunnelRuinsGreatStatueActorTemplates'); assert 'ACTOR_NERETH_CRACK = 23' in H and len(r) == 24
    assert r[15:20] == ['SPRITE_VIOLET_CRACK', 'SPRITE_MYSTERY_SEEN', 'SPRITE_MAN_WITH_PICKAXE', 'SPRITE_VIOLET_CRACK', 'SPRITE_MAN_WITH_PICKAXE']
    v = rows('northroad_scene_tables.inc', 'sNorthroadPortVeylanActors'); assert len(v) == 8 and v[7] == 'SPRITE_NERETH_PELL' and v[5] == 'SPRITE_MAN_WITH_PICKAXE' and 'SPRITE_MAN_WITH_PICKAXE, FLAG_NERETH_DOOR_SEEN,' in N
    for f, t, s, name, k in (('imil.c', 'gImil_TownActorTemplatesCured', 'SMALL', 'Imil', 1), ('altin.c', 'gAltin_ActorTemplates', 'MEDIUM', 'Altin', 1), ('tolbi.c', 'gTolbiActorTemplates', 'LARGE', 'Tolbi', 3)):
        r = rows(f, t); assert r[-1] == 'SPRITE_CRYSTAL_'+s and len(re.findall(r'TRIGGER_TALK, %d, \S+, EVENT\(Crystal_Listen%s\)' % (7+len(r), name), (SC/f).read_text())) == k, f
def test_every_line_is_used_and_fits():
    kept = {m for m in PO if re.match('MsgNereth(Aldo|Tobin)', m)}; assert len(PO) == 84 and set(re.findall(r'MsgNereth\w+', I+HC)) == set(PO)-kept      # the two brothers' lines keep their numbers and are said by nobody
    for m, t in PO.items():
        for page in t.replace('{end_wait}', '').replace('\\"', '"').split('{page_break}'):
            ls = page.replace('{actor_name:1}', 'Isaac').split('\\n'); assert len(ls) <= 3 and max(map(len, ls)) <= 27, m
def test_after_her_fight_and_before_the_dragon():
    b = fn(I, 'static s32 Door_SheWaits(void) {'); assert 'GameFlag_GetFar(FLAG_DARK_MYSTERY_DONE) &&' in b and '!GameFlag_GetFar(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED)' in b
    a = fn(I, 'void NerethDoor_Approach(void) {'); assert a.index('Door_SheWaits()') < a.index('Event_StartFar') and 'Battle' not in a
    assert I.count('GameFlag_SetFar(FLAG_LOWER_WORLD_DOOR_OPEN)') == 1 and a.index('sDoorAfter') < a.index('FLAG_LOWER_WORLD_DOOR_OPEN') < a.index('Event_EndFar')
def test_everyone_speaks_and_she_answers():
    t = I[I.index('sDoorMeet[]'):I.index('sDoorYes[]')]
    for who in 'EIGVM': assert '{%s, ' % who in t
    for w in ('Fusion', 'Dragon', 'Matthew', 'Vaelen', 'seal'): assert not any(w in v for k, v in PO.items() if 'Door' in k or 'Back' in k)   # canon: no names, no cause
def test_her_question_is_remembered(): assert 'GameFlag_SetFar(FLAG_NERETH_WOULD_CHANGE)' in I and 'GameFlag_GetFar(FLAG_NERETH_WOULD_CHANGE) ? MsgNerethBackYes : MsgNerethBackNo' in I
def test_the_way_through():
    assert '{STEP_TRIGGER_WALKING_INTO(FACING_NORTH), MB_NERETH_CRACK, IF_FLAG_SET(FLAG_LOWER_WORLD_DOOR_OPEN), EVENT(NerethDoor_GoDown)}' in T
    assert 'Event_SetExitRequestFar(TUNNEL_RUINS_GREAT_STATUE_TO_LOWER_WORLD)' in I and re.search(r'FROM_LOWER_WORLD, CONDITION_ALWAYS, 124, 0, 256', T)
    s = fn(T, 's32 TunnelRuins_Initialize(void) {'); assert s.index('NerethDoor_Enter') < s.index('FLAG_VENUS_LIGHTHOUSE_FIRST_PATH') < s.index('NerethDoor_OnArrival')
    assert 'Actor_SetPositionAndReset(ACTOR_PARTY_LEADER, 808, 448)' in fn(T, 'static void TunnelRuins_LeaveOldDoor(void) {')
def test_her_size_in_battle():
    p = (R/'src/battle/battle/placement.c').read_text(); size = lambda c: int(re.search(r'case %s:\n    actor->scale = (0x\w+);' % c, p)[1], 16)/65536
    assert 0.97 < size('ENEMY_ID_FIRST \\+ ENEMY_ROW_MYSTERY_CAMPAIGN') < 1.15 and abs(size('ENEMY_RIFT_MYSTERY_LEADER')-1.22) < .01
    assert p.count('ENEMY_RIFT_MYSTERY_LEADER') == 2      # beside Heart, not behind her
def test_nobody_else_is_at_the_gate():
    """"get rid of aldo to he hurts this so much" (the author, 24 December 2026)"""
    assert not re.search('Aldo|Tobin', I+T+N) and 'i++) crack[i - ACTOR_NERETH_CRACK].condition = Story_Presence(0);' in I
def test_a_portrait_leaves_with_its_line():
    a = fn(I, 'static s32 Story_Ask('); assert a.index('Event_AskYesNoWithActorAnimationFar') < a.index('GameFlag_ClearFar(voice)')
def test_the_crack_is_a_size_the_hardware_draws():
    for t in ('sprites', 'spriteit', 'spriteja'): assert '\nSPR_137\t32\t64\t' in (R/f'src/graphics/sprite/{t}.tsv').read_text()
