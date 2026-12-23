"""Veyra, the crown's sword (docs/nereth-places-and-story.md)."""
from pathlib import Path
import re
R = Path(__file__).resolve().parents[2]/'games/tbs'; S = (R/'src/field/story_scenes.c').read_text(); N = (R/'src/scene/northroad.c').read_text(); T = (R/'src/scene/northroad_scene_tables.inc').read_text()
L = dict(re.findall(r'msgctxt "(MsgVeyra\w+)"\nmsgid "\d+"\nmsgstr "(.*)"', (R/'text/en.po').read_text()))
def test_every_line_is_used_and_fits():
    assert len(L) == 36
    for m, t in L.items():
        assert m in S or m in T, m
        for pg in re.sub(r'\{end\w*\}', '', t).replace('{actor_name:1}', 'Isaac').replace('\\"', '"').split('{page_break}'):
            ls = pg.split('\\n'); assert len(ls) <= 3 and max(map(len, ls)) <= 27, m
def test_her_place_in_the_street():
    rows = re.findall(r'\{\s*(\w+),(?=[^{}]*TALK_FACING)', re.search(r'sNorthroadCaerVarethActors\[\] = \{(.*?)SCENE_TABLE_END', T, re.S)[1])
    assert rows[13:] == ['SPRITE_VEYRA', 'SPRITE_NERETH_GUARD', 'SPRITE_FLOUR_SACKS'] and rows[11] == 'SPRITE_NERETH_COOK'
    assert 'ACTOR_CAER_SELLER = 19, ACTOR_CAER_NELL, ACTOR_CAER_VEYRA' in (R/'include/story_scenes.h').read_text()
def test_only_a_win_counts():
    e = S[S.index('void Veyra_Enter(void) {'):]; e = e[:e.index('\n}\n')]
    assert 'gSaveBlock.sequenceResult == 1' in e and 'FLAG_KEEP_PARTY_POSITION' in e and e.index('GameFlag_ClearFar(FLAG_VEYRA_PENDING)') < e.index('Veyra_Aftermath')
    f = N[N.index('static void Northroad_VeyraTalk(void) {'):]; assert 'FORMATION_SWORDSWOMAN' in f and f.index('sequenceResult = 0') < f.index('Event_SetAfterBattleDestination')
def test_the_steward_stays_offstage():
    assert not re.search(r'SPRITE_\w*STEWARD', T)
