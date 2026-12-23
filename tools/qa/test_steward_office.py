"""The steward's office behind the hearing house (docs/nereth-places-and-story.md)."""
from pathlib import Path
from collections import deque
import re
R = Path(__file__).resolve().parents[2]/'games/tbs'; read = lambda p: (R/p).read_text()
S = read('src/field/story_scenes.c'); T = read('src/scene/northroad_scene_tables.inc'); PO = read('text/en.po')
def grid(name): return [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in read(f'src/map/{name}/map.txt').split('\n')[1:] if r]
def reach(g, a, w, h):
    seen, q = {a}, deque([a])
    while q:
        x, z = q.popleft()
        for n in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if n not in seen and 0 <= n[0] < w and 0 <= n[1] < h and g[n[1]][n[0]][1] in (0, 1, 2): seen.add(n); q.append(n)
    return seen
def test_everything_in_the_room_can_be_reached():
    g = grid('fab_caer_vareth_in10'); s = reach(g, (8, 9), 16, 13)
    for mark in (10, 11, 12, 13):
        assert any(g[z][x][1] == mark and any((x+a, z+b) in s for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))) for z in range(13) for x in range(16)), mark
    assert any(g[z][x][1] == 1 for x, z in s)
def test_the_door_stands_behind_the_registrar():
    g = grid('fab_caer_vareth_in08'); s = reach(g, (8, 16), 18, 20)
    assert (8, 7) in s and (9, 7) in s and g[7][8][1] == g[7][9][1] == 2 and g[6][8][1] == g[6][9][1] == 3
def test_it_opens_only_when_the_registrar_says_so():
    room = T.split('sNorthroadCaerVarethIn08Triggers')[1].split('TRIGGERS_END')[0]
    assert '{ TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_OFFICE_OPEN), 2 }' in room and room.index('Office_Registrar') < room.index('QuestSepulcherRecord_TalkRegistrar')
    n = read('src/scene/northroad.c'); assert re.search(r'NorthroadCaerVarethIn08\) && GameFlag_Get\(FLAG_SEPULCHER_RECORD_FILED\)\) GameFlag_Set\(FLAG_OFFICE_READY\)', n)
def test_it_is_part_of_nereth():
    assert 'SceneId_NorthroadCaerVarethIn10' in read('src/field/ashfall_worlds.c') and 'SceneId_NorthroadCaerVarethIn10' in read('src/game/ashfall_lighting.c')
def test_the_lines_fit_and_name_nobody():
    t = re.findall(r'msgctxt "(MsgOffice\w+)"\nmsgid "\d+"\nmsgstr "(.*)"', PO); assert len(t) == 22
    for n, m in t:
        assert n in S or n in T, n
        assert not re.search(r'Vaelen|Maelis|Archon|Compact', m), n
        for pg in re.sub(r'\{end\w*\}', '', m).replace('\\"', '"').split('{page_break}'):
            ls = pg.split('\\n'); assert len(ls) <= 3 and max(map(len, ls)) <= 27, n
