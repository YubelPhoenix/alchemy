"""Venus Lighthouse: Sarah below and Ash Jenna above, once each, before the original summit."""
from pathlib import Path
import re
R = Path(__file__).resolve().parents[2]/'games/tbs'
I = (R/'src/field/story_scenes.c').read_text(); C = (R/'src/scene/venus_lighthouse.c').read_text(); L = (R/'src/scene/lalivero.c').read_text(); PO = (R/'text/en.po').read_text()
T = dict(re.findall(r'msgctxt "(MsgTower\w+)"\nmsgid "\d+"\nmsgstr "(.*)"', PO))
def rows(floor): return re.findall(r'^    \{ (\w+), ', re.search(r'gVenusLighthouse%sActorTemplates\[\] = \{(.*?)SCENE_TABLE_END' % floor, C, re.S)[1], re.M)
def test_rows_match_numbers():
    g, f = rows('GroundFloor'), rows('FourthFloor')
    assert g[0] == 'ACTOR_GARET' and g.index('SPRITE_SARAH') == 17 and len(g) == 18
    assert 'ACTOR_TOWER_SARAH = ACTOR_FIRST_PLACED + 16, ACTOR_TOWER_ASH = ACTOR_FIRST_PLACED + 13' in I and 'TOWER_SARAH_ROW = 17, TOWER_ASH_ROW = 13' in C
    assert f.index('SPRITE_ASH_JENNA') == 13 and f[12] == 'SPRITE_FLOATING_PLATFORM'
def test_every_line_is_used_once_somewhere():
    assert len(T) == 40
    for m in T: assert m in I or m in L, m
    assert set(re.findall(r'MsgTower\w+', I+L)) == set(T)
def test_lines_fit():
    for m, t in T.items():
        for page in t.replace('{end_wait}', '').split('{page_break}'):
            ls = re.sub(r'\{actor_name:1\}', 'Isaac', page).split('\\n'); assert len(ls) <= 3 and max(map(len, ls)) <= 27, m
def test_once_and_before_the_summit():
    for f in ('FLAG_TOWER_SARAH_MET', 'FLAG_TOWER_ASH_MET'): assert I.count('GameFlag_SetFar(%s)' % f) == 1 and '!GameFlag_GetFar(%s)' % f in I
    assert I.count('!GameFlag_GetFar(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED)') == 3
    assert 'MsgTower' not in (R/'src/scene/venus_lighthouse_aerie.c').read_text()
def test_choices_are_remembered():
    for f in ('FLAG_TOWER_SARAH_TOLD', 'FLAG_TOWER_SARAH_MET', 'FLAG_TOWER_ASH_MET'): assert f in L
