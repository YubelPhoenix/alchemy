"""Hollow Crown rebuilt in the palace's stone (hollow_crown.py): its people, its hidden arch and its statue still work, and old saves stand on open floor."""
import re, sys
from collections import deque
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]; G = ROOT/'games/tbs/src'; SC = G/'scene'
T = (SC/'northroad_scene_tables.inc').read_text(); Q = (SC/'quest_hollow_crown.inc').read_text(); N = (SC/'northroad.c').read_text()
def grid(n): return [[tuple(int(v, 16) for v in q.split(':')) for q in r.split()] for r in (G/f'map/fab_hollow_crown_f{n}/map.txt').read_text().split('\n')[1:] if r]
def reach(g, start, blocked=()):
    seen, q = {start}, deque([start])
    while q:
        x, z = q.popleft()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if c not in seen and c not in blocked and 0 <= c[0] < 48 and 0 <= c[1] < 40 and g[c[1]][c[0]][1] != 255: seen.add(c); q.append(c)
    return seen
def opened():
    g = grid(1); c = [tuple(map(int, m)) for m in re.findall(r'MapGrid_CopyCells\((\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\)', (SC/'hollow_crown_gate.inc').read_text())]; assert len(c) == 2
    for sx, sz, w, h, x, z in c:
        k = [r[sx:sx+w] for r in g[sz:sz+h]]
        for j in range(h): g[z+j][x:x+w] = k[j]
    return g
def test_the_arch():
    shut, opened_ = grid(1), opened(); assert not [1 for r in shut[:40] for c in r[:48] if c[1] == 2]
    assert [(x, z) for z in range(40) for x in range(48) if opened_[z][x][1] == 2] == [(7, 6)] and (7, 6) in reach(opened_, (37, 37))
    assert Q.count('HollowCrown_OpenArch();') == 2 and 'MapGrid_CopyCells' not in Q and '{ 2, CONDITION_ALWAYS, 120, 0, 120, FACING_SOUTH' in T and shut[7][7][1] == 0
    i = Q.index('static void QuestHollowCrown_RevealBurialSeal'); b = Q[i:Q.index('\n}\n', i)]; assert b.index('!GameFlag_Get(FLAG_HOLLOW_CROWN_INSCRIPTION)) return') < b.index('HollowCrown_OpenArch')
@pytest.mark.parametrize('n,start,spots', [(1, (37, 37), ((39, 27), (16, 22), (39, 28), (16, 23), (7, 8))), (2, (18, 37), ((34, 11), (34, 12), (19, 12), (21, 12), (20, 10), (18, 39)))])
def test_every_open_square_is_reached(n, start, spots):
    g = grid(n); s = reach(g, start); assert set(spots) <= s and s == {(x, z) for z in range(40) for x in range(48) if g[z][x][1] != 255}
def test_the_statue_still_shuts_the_procession_way():
    g = grid(2); assert (19, 12) in reach(g, (18, 37), {(20, 12)}) and [z for z in range(9, 16) if g[z][20][1] == 0] == [10, 11, 12]
    west = reach(g, (19, 12), {(20, 12)} | {(x, 17) for x in range(48)}); assert (21, 12) not in west and (21, 12) in reach(g, (19, 12), {(20, 11)} | {(x, 17) for x in range(48)})
def test_old_saves_and_colours():
    assert re.search(r'QuestHollowCrown_OnEnter\(\);\n    if \(NORTHROAD_SCENE_IS\(NorthroadHollowCrownF1\) \|\| NORTHROAD_SCENE_IS\(NorthroadHollowCrownF2\)\)\n        Northroad_SettleOldFloor\(\);', N); assert 'for (r = 0; r < 9; r++)' in N
    for n in (1, 2):
        g = grid(n)
        assert all(any(0 <= x+a < 48 and 0 <= z+b < 40 and g[z+b][x+a][1] == 0 for a in range(-8, 9) for b in range(-8, 9)) for z in range(40) for x in range(2, 44) if n == 1 and x in (7, 8) and z < 7)
    rows = [l for l in (G/'field/maps.c').read_text().split('\n') if l.startswith('    {{')]; assert '{{1059, 1083, 176, 177, 178, 179}}' in rows[0x125] and '{{1060, 1083, 176, 177, 178, 179}}' in rows[0x126]
    r = re.findall(r'^\tresource (\w+),', (G/'system/resource/directory.s').read_text(), re.M); assert r.index('Field_FabHollowCrown_Palette')-r.index('Field_FabHarbourMercy_Palette') == 1
