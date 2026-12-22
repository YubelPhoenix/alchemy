"""The rebuilt Nythera facility (R664): one route through four floors, both locks in order, and Jezera's reveal on open floor."""
import re, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]; SC = ROOT/'games/tbs/src/scene'; TAB = (SC/'nythera_scene_tables.inc').read_text(); REV = (SC/'nythera_reveal.inc').read_text(); GATES = (SC/'nythera_gates.inc').read_text()
NAMES = ('access', 'reflection', 'spillway', 'receiver'); SIZE = dict(access=(29, 27), reflection=(32, 27), spillway=(29, 24), receiver=(33, 24))
def grid(n): return [[[int(v, 16) for v in c.split(':')] for c in l.split()] for l in (ROOT/f'games/tbs/src/map/fab_nythera_{n}/map.txt').read_text().splitlines()[1:]]
def opened(n):
    g = grid(n); body = re.search(r'Open%sGate\(void\) \{(.*?)\n\}' % n.capitalize(), GATES, re.S).group(1)
    for a in re.findall(r'CopyCells\(([\d, ]+)\)', body):
        sx, sz, w, h, x, z = map(int, a.split(','))
        for j in range(h):
            for i in range(w): g[z+j][x+i] = list(g[sz+j][sx+i])
    return g
def reach(g, s, block=()):
    seen, q = {s}, [s]
    while q:
        x, z = q.pop()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if c not in seen and c not in block and g[c[1]][c[0]][1] != 255: seen.add(c); q.append(c)
    return seen
def at(g, n, b): W, H = SIZE[n]; return [(x, z) for z in range(H) for x in range(W) if g[z][x][1] == b]
def table(n, kind): i = TAB.index(f'sNorthroadNythera{n.capitalize()}{kind}[]'); return TAB[i:TAB.index('};', i)]
def door(n, e): m = re.search(r'\{ %d, CONDITION_ALWAYS, (\d+), 0, (\d+)' % e, table(n, 'Entrances')); return int(m[1])//16, int(m[2])//16
def actors(n): return [(int(a)//16, int(b)//16) for a, b in re.findall(r'PIXELS\((\d+)\), 0, PIXELS\((\d+)\)', table(n, 'Actors'))]
@pytest.mark.parametrize('n', NAMES)
def test_floor(n):
    g = grid(n); who = actors(n); s = door(n, 1); W, H = SIZE[n]; r = reach(g, s, who); south, north = at(g, n, 1), at(g, n, 2)
    assert len(south) == 1 and (south[0][0], south[0][1]-1) == s and south[0] in r
    assert {(x, z) for z in range(H) for x in range(W) if g[z][x][1] == 0}-set(who) <= r                      # no square a player can see but never reach
    for x, z in who: assert g[z][x][1] == 0 and r & {(x+1, z), (x-1, z), (x, z+1), (x, z-1)}
    if n == 'access': assert north[0] in r and door(n, 2) == (north[0][0], north[0][1]+1)
    if n in ('reflection', 'spillway'):
        assert not north; o = opened(n); north = at(o, n, 2); assert len(north) == 1 and north[0] in reach(o, s, [(16, 20)] if n == 'reflection' else who) and door(n, 2) == (north[0][0], north[0][1]+1)
        assert sum(c[1] == 0 for l in o[:H] for c in l[:W]) == sum(c[1] == 0 for l in g[:H] for c in l[:W])          # opening moves nothing underfoot
def test_the_stone_can_be_pushed_east_into_its_socket():
    g = grid('reflection'); assert actors('reflection') == [(15, 20)]; r = reach(g, door('reflection', 1), [(15, 20)]); assert {(14, 20), (16, 20)} <= r and g[20][17][1] == 255
def test_jezeras_scene_stays_on_open_floor():
    v = {k: int(a) for k, a in re.findall(r'(REVEAL_\w+) = (\d+)', REV)}; g = grid('receiver'); ok = lambda x, z: g[z//16][x//16][1] == 0; X, Z = v['REVEAL_X'], v['REVEAL_Z']
    assert all(ok(X, z) for z in range(Z, v['REVEAL_DOOR_Z']+1)); assert all(ok(x, Z) for x in range(v['REVEAL_ISAAC_X'], v['REVEAL_CLOAK_X']+1)); assert v['REVEAL_DOOR_Z'] > 216+80+16         # she waits below the view
    orb = actors('receiver')[1]; stand = reach(g, door('receiver', 1), [orb]) & {(orb[0]+a, orb[1]+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}; assert len(stand) == 4
    for x, z in stand:
        lane = v['REVEAL_EAST_LANE'] if x*16+8 > v['REVEAL_RECEIVER_X'] else v['REVEAL_WEST_LANE']; path = [(q, z*16+8) for q in range(min(x*16+8, lane), max(x*16+8, lane)+1)]+[(lane, q) for q in range(z*16+8, Z+1)]
        assert all(ok(*p) and (p[0]//16, p[1]//16) != orb for p in path)
    assert door('receiver', 2) == (264//16, 216//16) and ok(264, 216)
@pytest.mark.parametrize('n', NAMES)
def test_kept_positions(n):
    t = (SC/'nythera_facility_walkable.inc').read_text(); m = re.search(r'sNythera%sWalkable\[(\d+)\]\[(\d+)\] = \{\n(.*?)\n\};' % n.capitalize(), t, re.S); W, H = SIZE[n]; g = grid(n); rows = [[int(v, 16) for v in re.findall(r'0x\w\w', l)] for l in m[3].splitlines()]
    assert (int(m[1]), int(m[2])) == (H, (W+7)//8) and all(bool(rows[z][x >> 3] >> (x & 7) & 1) == (g[z][x][1] == 0) for z in range(H) for x in range(W))
    c = (SC/'nythera.c').read_text(); a = re.search(r'%sWalkable\[0\]\[0\], (\d+), (\d+), (\d+), (\d+), (\d+)\)' % n.capitalize(), c); assert tuple(map(int, a.groups()))[:3] == (W, H, (W+7)//8) and (int(a[4])//16, int(a[5])//16) == door(n, 1)
def test_the_gallery_chest_is_optional_and_reachable():
    g = grid('reflection'); r = reach(g, door('reflection', 1), [(15, 20), (25, 21)]); assert g[21][25][1] == 100 and {(24, 21), (26, 21), (25, 20), (25, 22)} <= r
    assert 'treasure_spot 25, 21, 100' in (ROOT/'games/tbs/src/map/fab_nythera_reflection/map.s').read_text() and '{ EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_NYTHERA_GALLERY_CHEST, FIND_ITEM(ITEM_WATER_OF_LIFE) }' in table('reflection', 'Triggers')
