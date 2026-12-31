"""The Sepulcher of Kings (kings_hall.py, first_kings.py): both rites still open its gates, every open square is reached, and Orrin and Nell play through."""
import re
from collections import deque
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]; G = ROOT/'games/tbs/src'; SC = G/'scene'
T = (SC/'northroad_scene_tables.inc').read_text(); Q = (SC/'quest_sepulcher.inc').read_text(); S = (G/'field/story_scenes.c').read_text(); GATES = ''.join((SC/f'sepulcher_{k}.inc').read_text() for k in ('descent', 'inner')); SIZE = {1: 48, 2: 64}
def grid(n): return [[tuple(int(v, 16) for v in q.split(':')) for q in r.split()] for r in (G/f'map/fab_sepulcher_f{n}/map.txt').read_text().split('\n')[1:] if r]
def firm(c): return c[1] == 255 or c[2] == 1
def opened(n, *gates):
    g = grid(n)
    for k in gates:
        b = GATES.split(f'Sepulcher_Open{k}(void) {{')[1].split('}')[0]; c = [tuple(map(int, m)) for m in re.findall(r'CopyCells\((\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\)', b)]; assert len(c) == 2
        for sx, sz, w, h, x, z in c:
            q = [r[sx:sx+w] for r in g[sz:sz+h]]
            for j in range(h): g[z+j][x:x+w] = q[j]
    return g
def reach(n, g, start):
    seen, q = {start}, deque([start])
    while q:
        x, z = q.popleft()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if c not in seen and 0 <= c[0] < SIZE[n] and 0 <= c[1] < 40 and not firm(g[c[1]][c[0]]): seen.add(c); q.append(c)
    return seen
def test_the_epitaphs_open_the_stair():
    shut, open_ = reach(1, grid(1), (37, 37)), reach(1, opened(1, 'Descent'), (37, 37))
    assert {(41, 28), (12, 26)} <= shut and (11, 0) not in shut and {(11, 0), (12, 0), (11, 2)} <= open_
    assert open_ == {(x, z) for z in range(40) for x in range(48) if not firm(opened(1, 'Descent')[z][x])}
def test_the_weight_opens_the_first_king_and_the_gallery():
    shut, g = reach(2, grid(2), (20, 37)), opened(2, 'Burial', 'Gallery'); open_ = reach(2, g, (20, 37))
    assert {(13, z) for z in range(20, 25)} <= shut and (16, 20) in shut and (13, 10) not in shut and {(13, 10), (11, 10), (22, 10)} <= open_
    assert {(x, z) for x in (51, 59) for z in range(12, 17)} | {(55, 9)} <= shut                         # the eastern court is open from the start
    assert open_ == {(x, z) for z in range(40) for x in range(64) if not firm(g[z][x])}
@pytest.mark.parametrize('n', (1, 2))
def test_every_marked_tomb_answers(n):
    marks = {c[1] for r in grid(n)[:40] for c in r[:SIZE[n]] if 50 <= c[1] < 70}; i = T.index(f'sNorthroadSepulcherF{n}Triggers[]'); t = T[i:T.index('\n};', i)]
    assert marks == {int(v) for v in re.findall(r'EXAMINE_STONE_COFFIN\), (\d+)', t)}
def test_wiring():
    assert Q.count('Sepulcher_OpenDescent();') == 1 and Q.count('Sepulcher_OpenBurial();') == Q.count('Sepulcher_OpenGallery();') == 1 and 'MapGrid_CopyCells' not in Q
    r = re.findall(r'^\tresource (\w+),', (G/'system/resource/directory.s').read_text(), re.M); a = r.index('Field_FabHollowCrownF1_Palette'); m = (G/'field/maps.c').read_text()
    assert r[a+1:a+3] == ['Field_FabSepulcherF1_Palette', 'Field_FabSepulcherF2_Palette'] and '{{1061, 1084, ' in m and '{{1062, 1085, ' in m
def body(name): return S.split('void %s(void) {' % name)[1].split('\n}\n')[0]
def test_orrin_and_nell():
    b = body('Orrin_Speaks'); assert (b.count('Event_StartFar'), b.count('Event_EndFar')) == (1, 1) and b.index('FLAG_SEPULCHER_PROOF') < b.index('Event_StartFar')
    assert all('FLAG_'+f in b for f in ('ORRIN_MET', 'ORRIN_AT_COURT', 'NELL_ASKED')); n = body('Nell_Talk'); assert n.count('Event_EndFar') == 1 and 'FLAG_NELL_THANKED' in n
    assert Q.index('QuestSepulcher_RestoreGuardian();') < Q.index('Orrin_Enter') and 'FLAG_ORRIN_AT_COURT, MOVEMENT' in T and 'IF_FLAG_SET(FLAG_ORRIN_AT_COURT), MOVEMENT' in T
