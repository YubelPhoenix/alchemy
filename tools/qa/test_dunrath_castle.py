"""Dunrath Citadel (dunrath_halls.py): the yard, the hall of rolls and the cells; people and scripted walks stand on open floor, and the cell and the passage open what they should."""
import re, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]; SC = ROOT/'games/tbs/src/scene'; sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/map_factory'))
TAB = (SC/'northroad_scene_tables.inc').read_text(); C = (SC/'northroad.c').read_text(); GATES = (SC/'dunrath_gates.inc').read_text(); W, H = 52, 44
def grid(n, *opens):
    g = [[[int(v, 16) for v in c.split(':')] for c in l.split()] for l in (ROOT/f'games/tbs/src/map/fab_dunrath_citadel_f{n}/map.txt').read_text().splitlines()[1:]]
    for k in opens:
        for a in re.findall(r'CopyCells\(([\d, ]+)\)', re.search(r'Copy%s\(void\) \{(.*?)\n\}' % k, GATES, re.S)[1]):
            sx, sz, w, h, x, z = map(int, a.split(','))
            for j in range(h):
                for i in range(w): g[z+j][x+i] = list(g[sz+j][sx+i])
    return g
def reach(g, s, block=()):
    seen, q = {s}, [s]
    while q:
        x, z = q.pop()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if 0 <= c[0] < W and 0 <= c[1] < H and c not in seen and c not in block and g[c[1]][c[0]][1] in (0, 1, 2): seen.add(c); q.append(c)
    return seen
def table(n, k): i = TAB.index(f'sNorthroadDunrathCitadelF{n}{k}[]'); return TAB[i:TAB.index('\n};', i)]
def doors(n): return [(int(a)//16, int(b)//16) for a, b in re.findall(r'CONDITION_ALWAYS, (\d+), 0, (\d+), FACING', table(n, 'Entrances'))]
def people(n): return [(int(a)//16, int(b)//16) for a, b in re.findall(r'PIXELS\((\d+)\), PIXELS\(0\), PIXELS\((\d+)\)', table(n, 'Actors'))]
def near(c): x, z = c; return {(x+1, z), (x-1, z), (x, z+1), (x, z-1)}
@pytest.mark.parametrize('n', (1, 2, 3))
def test_floor(n):
    g = grid(n); who = people(n); D = doors(n); r = reach(g, D[0], who); floor = {(x, z) for z in range(H) for x in range(W) if g[z][x][1] == 0}
    shut = {(x, z) for x in range(11, 35) for z in range(27, 33) if g[z][x][1] == 0} if n == 3 else set()                    # the prisoner's cell
    annex = {(x, z) for x in range(14, 24) for z in range(11, 21) if g[z][x][1] == 0 and (z < 18 or x == 18)} if n == 2 else set()                    # behind the statue, which Move shifts
    assert floor-set(who)-shut-annex <= r and all(d in r for d in D) and not shut & r
    for c in who: assert g[c[1]][c[0]][1] == 0 and (r & near(c) or c in shut)
    if n == 2: assert annex & floor <= reach(g, D[0]) and {g[z][x][1] for z in (13, 14) for x in (20, 21, 22)} == {200} and (20, 15) in reach(g, D[0])
    if n < 3: X, Z = D[1]; assert [g[Z-1][X+i][1] for i in (0, 1)] == [2, 2] and (X, Z-1) in r
def test_the_rescue():
    shut, cell, both = grid(3), grid(3, 'Cell'), grid(3, 'Cell', 'Passage'); d = doors(3)[0]; pris = (32, 30); assert pris not in reach(shut, d) and pris in reach(cell, d) and (32, 24) not in reach(cell, d) and (32, 24) in reach(both, d)
    assert {(x, z) for z in range(H) for x in range(W) if both[z][x][1] == 0 and not (x < 28 and 27 < z < 33 and x > 10)} == {c for c in reach(both, d) if both[c[1]][c[0]][1] == 0}
    post = [(int(a)//16, int(b)//16) for a, b in re.findall(r'ACTOR_DUNRATH_POST, ?(\d+), ?(\d+)', C)]; assert post and all(cell[z][x][1] == 0 for x, z in post)
    for x in range(37, 41): assert (x, 30) in reach(shut, d, people(3))                                     # where Force is struck from
    esc = C[C.index('static void Northroad_DunrathEscort'):C.index('static void Northroad_DunrathTalkPrisoner')]; p = [(520, 488)]+[(int(a), int(b)) for a, b in re.findall(r'(?:ACTOR_DUNRATH_PRISONER, |ACTOR_DUNRATH_PRISONER, 2, [01], 0, )(\d{3}), (\d{3})[)}]', esc)]; assert len(p) == 12
    for (a, b), (c, e) in zip(p, p[1:]):
        for i in range(33): x, z = a+(c-a)*i//32, b+(e-b)*i//32; assert cell[z//16][x//16][1] in (0, 1), (x, z)
def test_old_saves_find_open_floor():
    assert C.count('Northroad_SettleOldFloor();') == 2
