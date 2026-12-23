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
WET = {(x, 17) for x in (4, 5, 6)} | {(x, 20) for x in (14, 15, 16)} | {(x, 4) for x in range(21, 28)}                # where the leaks run: floor once they stop
def table(n, kind): i = TAB.index(f'sNorthroadNythera{n.capitalize()}{kind}[]'); return TAB[i:TAB.index('};', i)]
def door(n, e): m = re.search(r'\{ %d, CONDITION_ALWAYS, (\d+), 0, (\d+)' % e, table(n, 'Entrances')); return int(m[1])//16, int(m[2])//16
def actors(n): return [(int(a)//16, int(b)//16) for a, b in re.findall(r'PIXELS\((\d+)\), 0, PIXELS\((\d+)\)', table(n, 'Actors'))]
def body(name): return re.search(r'void Northroad_%s\(void\) \{(.*?)\n\}' % name, GATES, re.S).group(1)
def apply(g, *names):
    for n in names:
        for a in re.findall(r'CopyCells\(([\d, ]+)\)', body(n)):
            sx, sz, w, h, x, z = map(int, a.split(','))
            for j in range(h):
                for i in range(w): g[z+j][x+i] = list(g[sz+j][sx+i])
    return g
LEAKS = [(int(a)//16, int(b)//16) for a, b in re.findall(r'\{ FLAG_\w+, (\d+), (\d+) \}', (SC/'nythera.c').read_text().split('sNytheraLeaks[3] = {')[1].split('};')[0])]
def slide(g): W, H = SIZE['reflection']; return {(x, z) for z in range(H) for x in range(W) if g[H+z][x][1] == 0}
@pytest.mark.parametrize('n', NAMES)
def test_floor(n):
    g = grid(n); who = actors(n) if n != 'reflection' else []; s = door(n, 1); W, H = SIZE[n]; r = reach(g, s, who); south, north = at(g, n, 1), at(g, n, 2)
    assert len(south) == 1 and (south[0][0], south[0][1]-1) == s and south[0] in r
    if n == 'reflection': return
    assert {(x, z) for z in range(H) for x in range(W) if g[z][x][1] == 0}-set(who) <= r                      # no square a player can see but never reach
    for x, z in who: assert g[z][x][1] == 0 and (n == 'access' or (x, z) != actors(n)[-1] or all(g[c[1]][c[0]][1] == 255 for c in ((x-1, z), (x+1, z), (x-1, z-1), (x, z-1), (x+1, z-1), (x, z-2)))) and r & {(x+1, z), (x-1, z), (x, z+1), (x, z-1)}
    if n == 'access': assert north[0] in r and door(n, 2) == (north[0][0], north[0][1]+1)
    if n == 'spillway':
        assert not north; o = opened(n); north = at(o, n, 2); assert len(north) == 1 and north[0] in reach(o, s, who) and door(n, 2) == (north[0][0], north[0][1]+1)
        assert sum(c[1] == 0 for l in o[:H] for c in l[:W]) == sum(c[1] == 0 for l in g[:H] for c in l[:W])          # opening moves nothing underfoot
def near(c): x, z = c; return [(x+1, z), (x-1, z), (x, z+1), (x, z-1)]
def test_the_leaks_in_order():
    """from the door: only the first stone is in reach; each leak stopped brings the next; the third opens the arch"""
    g = grid('reflection'); s = door('reflection', 1); stones = actors('reflection'); free = slide(g); W, H = SIZE['reflection']; assert len(stones) == len(LEAKS) == 3 and len(free) == 15
    for k in range(3):
        r = reach(g, s, stones); assert [bool(r & set(near(c))) for c in stones[k:]] == [True]+[False]*(2-k) and (22, 2) not in r and g[2][22][1] == 255 and not {(25, 20), (22, 3)} & r-({(25, 20)} if k == 2 else set())
        at_, steps = stones[k], 0; seen = {at_}                                                           # walk the stone along its track, the player beside it at every push
        while at_ != LEAKS[k]:
            stones[k] = at_; r = reach(g, s, stones); go = [c for c in near(at_) if c in free and c not in seen]; assert len(go) == 1 and (r & set(near(at_)))-{go[0]}; at_ = go[0]; seen.add(at_); steps += 1
        assert steps == 4; stones[k] = at_; apply(g, 'SealLeak%d' % (k+1))
    apply(g, 'OpenReflectionGate'); r = reach(g, s, stones); assert g[2][22][1] == 2 and (22, 2) in r and door('reflection', 2) == (22, 3) and {(x, z) for z in range(H) for x in range(W) if g[z][x][1] == 0}-set(stones) <= r
def test_a_stone_left_anywhere_never_bars_the_way():
    """every stone at every square of its track, leaks as they would then be: the way back to the door and to the stone itself stays open"""
    base = actors('reflection')
    for k in range(3):
        g = grid('reflection'); apply(g, *['SealLeak%d' % (i+1) for i in range(k)]); st = LEAKS[:k]+base[k:]; track = {base[k]}; q = [base[k]]
        while q:
            for c in near(q.pop()):
                if c in slide(g) and c not in track: track.add(c); q.append(c)
        for c in track-{LEAKS[k]}: st[k] = c; assert reach(g, door('reflection', 1), st) & set(near(c)), (k, c)
def test_old_saves_and_flags():
    c = (SC/'nythera.c').read_text(); b = c[c.index('static void Northroad_InitializeLeaks'):]; b = b[:b.index('\n}\n')]; assert 'if (done) GameFlag_Set(leak->flag);' in b and 'done = GameFlag_Get(FLAG_NYTHERA_REFLECTOR_ALIGNED)' in b
    assert 'Northroad_InitializeLeaks();' in c.split('NYTHERA_SCENE_IS(NorthroadNytheraReflection)')[-1].split('NYTHERA_SCENE_IS')[0]
def test_jezeras_scene_stays_on_open_floor():
    v = {k: int(a) for k, a in re.findall(r'(REVEAL_\w+) = (\d+)', REV)}; g = grid('receiver'); ok = lambda x, z: g[z//16][x//16][1] == 0; X, Z = v['REVEAL_X'], v['REVEAL_Z']
    D = v['REVEAL_DOOR_X']; assert all(ok(D, z) for z in range(232, v['REVEAL_DOOR_Z']+1)) and all(ok(D+(X-D)*t//32, 232+(Z-232)*t//32) for t in range(33)); assert all(ok(x, Z) for x in range(v['REVEAL_WEST_LANE'], v['REVEAL_CLOAK_X']+1)) and X-v['REVEAL_EAST_LANE'] >= 32; assert v['REVEAL_DOOR_Z'] > 216+80+16         # she waits below the view
    orb = actors('receiver')[1]; stand = reach(g, door('receiver', 1), [orb]) & {(orb[0]+a, orb[1]+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}; assert stand == {(orb[0], orb[1]+1)}                        # its whole foot is solid: used from the front, never stood on
    for x, z in stand:
        if (x, z) == (orb[0], orb[1]+1): assert z*16+8 >= v['REVEAL_NEAR_SIDE'] and all(ok(x*16+8, q) for q in range(z*16+8, Z+1)); continue       # below it: straight down
        lane = v['REVEAL_EAST_LANE'] if x*16+8 > v['REVEAL_RECEIVER_X'] else v['REVEAL_WEST_LANE']; path = [(q, z*16+8) for q in range(min(x*16+8, lane), max(x*16+8, lane)+1)]+[(lane, q) for q in range(z*16+8, Z+1)]
        assert all(ok(*p) and (p[0]//16, p[1]//16) != orb for p in path)
    assert door('receiver', 2) == (264//16, 216//16) and ok(264, 216)
@pytest.mark.parametrize('n', NAMES)
def test_kept_positions(n):
    t = (SC/'nythera_facility_walkable.inc').read_text(); m = re.search(r'sNythera%sWalkable\[(\d+)\]\[(\d+)\] = \{\n(.*?)\n\};' % n.capitalize(), t, re.S); W, H = SIZE[n]; g = grid(n); rows = [[int(v, 16) for v in re.findall(r'0x\w\w', l)] for l in m[3].splitlines()]
    assert (int(m[1]), int(m[2])) == (H, (W+7)//8) and all(bool(rows[z][x >> 3] >> (x & 7) & 1) == ((g[z][x][1] == 0 or (n == 'reflection' and (x, z) in WET)) and not (n == 'reflection' and (x, z) in actors(n))) for z in range(H) for x in range(W))
    c = (SC/'nythera.c').read_text(); a = re.search(r'%sWalkable\[0\]\[0\], (\d+), (\d+), (\d+), (\d+), (\d+)\)' % n.capitalize(), c); assert tuple(map(int, a.groups()))[:3] == (W, H, (W+7)//8) and (int(a[4])//16, int(a[5])//16) == door(n, 1)
def test_the_gallery_chest_is_optional_and_reachable():
    g = grid('reflection'); apply(g, 'SealLeak1', 'SealLeak2'); r = reach(g, door('reflection', 1), [LEAKS[0], LEAKS[1], (23, 6), (25, 21)]); assert g[21][25][1] == 100 and {(24, 21), (26, 21), (25, 20), (25, 22)} <= r
    assert 'treasure_spot 25, 21, 100' in (ROOT/'games/tbs/src/map/fab_nythera_reflection/map.s').read_text() and '{ EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_NYTHERA_GALLERY_CHEST, FIND_ITEM(ITEM_WATER_OF_LIFE) }' in table('reflection', 'Triggers')
def test_whoever_stands_in_these_rooms_is_in_front():
    """the author saw pipes over Isaac, jets over a stone and a pool's edge over the orb: every square asks for the front"""
    for n in NAMES: W, H = SIZE[n]; assert all(c[0] >> 14 == 1 for l in grid(n)[:H] for c in l[:W]), n
def test_the_stones_also_go_by_hand():
    c = (SC/'nythera.c').read_text(); assert '{ TRIGGER_RAISED, TRIGGER_NYTHERA_PUSH, CONDITION_ALWAYS, EVENT(Nythera_PushStone) }' in table('reflection', 'Triggers') and 'Task_AddFrame(Nythera_WatchStones' in c
def test_the_rooms_wear_their_own_colours():
    from PIL import Image
    rows = [l for l in (ROOT/'games/tbs/src/field/maps.c').read_text().splitlines() if l.strip().startswith('{{')][266:270]
    for l in rows: v = list(map(int, re.findall(r'\d+', l))); assert v[1] == v[0]+1
    for n in NAMES:
        p = Image.open(ROOT/f'games/tbs/src/map/fab_nythera_{n}/palette.png').getpalette(); assert not any(g > r+40 and g > b+40 for i in (*range(6), 7, 8) for r, g, b in [p[(i*16+j)*3:(i*16+j)*3+3] for j in range(1, 16)]), n
def test_one_fall_stops_and_leaves_no_spray():
    o = opened('spillway'); H = 24; assert all(o[H*0+z][29+x][0] & 4095 == 0 for z in (5, 6) for x in range(17, 20)), 'spray without a fall'
def test_jezera_breathes_without_long_pauses():
    idle = (ROOT/'games/tbs/src/graphics/sprite/spr_518.tsv').read_text().splitlines()[1]; n = list(map(int, re.findall(r'frame \d+ (\d+)', idle))); assert max(n) <= 40 and sum(n) <= 100 and idle.endswith('loop')
def test_the_village_rock_is_solid_and_the_cliff_tops_are_open():
    g = [[c.split(':') for c in l.split()] for l in (ROOT/'games/tbs/src/map/fab_moonlightvillage/map.txt').read_text().splitlines()[1:]]; b = lambda x, z: tuple(g[z][x][1:])
    assert b(31, 18)[0] == b(33, 18)[0] == 'ff' and b(32, 18) == ('0', '1') and all(b(x, 17) == ('0', '1') for x in range(34, 39)) and all(b(x, 16) == ('0', '1') for x in range(24, 28))
    for c in ((26, 18), (26, 19)): assert int(g[c[1]][c[0]][0], 16) >> 14 == 1                  # Isaac whole in the door behind the falls
