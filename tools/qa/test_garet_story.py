"""Garet's own story: the wooden knight, from Vale to the letter on Lalivero's wharf. Rule: a good person who makes mistakes (the author)."""
from pathlib import Path
import re
R = Path(__file__).resolve().parents[2]/'games/tbs'; S = R/'src/scene'
I = (R/'src/field/story_scenes.c').read_text(); H = (R/'include/story_scenes.h').read_text()
T = dict(re.findall(r'msgctxt "(MsgGaret\w+)"\nmsgid "\d+"\nmsgstr "(.*)"', (R/'text/en.po').read_text())); read = lambda f: (S/f).read_text()
def fn(h): i = I.index(h); return I[i:I.index('\n}\n', i)]
def rows(f, t): return re.findall(r'\{\s*(\w+),(?=[^{}]*TALK_FACING)', re.search(t+r'\[\] = \{(.*?)SCENE_TABLE_END', read(f), re.S)[1])
def test_every_line_is_used_and_fits():
    assert len(T) == 75 and set(re.findall(r'MsgGaret\w+', I)) == set(T)
    for m, t in T.items():
        for page in t.replace('{end_wait}', '').replace('\\"', '"').split('{page_break}'):
            ls = re.sub(r'\{actor_name:[12]\}', 'Isaac', page).split('\\n'); assert len(ls) <= 3 and max(map(len, ls)) <= 27, m
def test_the_people_are_who_the_code_says():
    assert 'ACTOR_VALE_GARETS_BROTHER = 19, ACTOR_LUNPA_BOY = 15, ACTOR_VEYLAN_WREN = 14' in H
    assert rows('lunpa.c', 'gLunpaActorTemplates')[7] == 'SPRITE_BOY_WITH_FAIR_HAIR' and rows('northroad_scene_tables.inc', 'sNorthroadPortVeylanActors')[6] == 'SPRITE_GIRL_WITH_PIGTAILS'
def test_the_original_lines_come_first():
    for f, m in (('void Garet_TalkToAaron(void) {', 'MsgValePleaseTakeCareOfMyBrother'), ('void Garet_TalkToLunpaBoy(void) {', 'MsgLunpaVillageVillagerGReopened')): b = fn(f); assert b.index(m) < b.index('Story_Play')
    w = read('lalivero.c'); i = w.index('static void Lalivero_WharfGuardLetsPartyThrough(void) {'); b = w[i:w.index('\n}\n', i)]; assert b.index('Garet_WriteToAaron') < b.index('MsgLaliveroWasToldLetInIf')
def test_nobody_promises_what_was_never_asked():
    assert 'GameFlag_GetFar(FLAG_GARET_KNIGHT_LENT) ? MsgGaretWrenPromise : MsgGaretWrenAarons' in I and 'GameFlag_GetFar(FLAG_GARET_KNIGHT_LENT) ? MsgGaretLetterGiven : MsgGaretLetterGaveAway' in I
def test_every_answer_is_remembered():
    w = fn('void Garet_WriteToAaron(void) {')
    for f in ('LUNPA_FORTY', 'STORM_BLAMED', 'KNIGHT_GIVEN'): assert I.count('GameFlag_SetFar(FLAG_GARET_%s)' % f) == 1 and 'FLAG_GARET_'+f in w
def test_the_storm_is_told_once_at_the_cave_mouth():
    c = read('altmiller_cave.c'); assert 'ALTMILLER_CAVE_ENTRANCE_FROM_WORLD_MAP)\n    STORY_CALL(Garet_TellOfTheStorm' in c and '!' not in fn('void Garet_TellOfTheStorm(void) {').split('return;')[0]
