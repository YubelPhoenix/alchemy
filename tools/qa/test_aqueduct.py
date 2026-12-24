"""The Sunken Aqueduct (aqueduct.inc, map_factory/aqueduct.py): the installed maps walked square by square with the water in every place the wheels put it."""
import re
from collections import deque
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; TBS = ROOT / 'games/tbs'; SRC = (TBS / 'src/scene/aqueduct.inc').read_text(); GAOL = (TBS / 'src/scene/gaol.c').read_text()
C = {k: i for i, k in enumerate(('AQ_WEST_OUT', 'AQ_WEST_DOWN', 'AQ_ACROSS', 'AQ_EAST_DOWN', 'AQ_EAST_OUT', 'AQ_TO_ALTIN'))}
RECTS = [(C[k], *map(int, v)) for k, *v in re.findall(r'\{(AQ_\w+), (\d+), (\d+), (\d+), (\d+)\}', SRC)]
WHEELS = [[C[k.strip()] for k in w.split(',')] for w in re.findall(r'_HIGH, \{(AQ_[^}]*)\}', SRC)]


def grid(name): return [[int(c.split(':')[1], 16) for c in r.split()] for r in (TBS / f'src/map/{name}/map.txt').read_text().split('\n')[1:] if r]


def actors(name): return [(s, int(x) // 16, int(z) // 16) for s, x, z in re.findall(r'\{(SPRITE_\w+), .*?PIXELS\((\d+)\), 0, PIXELS\((\d+)\)', SRC.split(name + 'Actors[] = {')[1].split('SCENE_TABLE_END')[0])]


def cave(a, b, drained=False, w=46, h=42):
    """the ground as Aqueduct_Show leaves it"""
    g = grid('fab_aqueduct'); wet = {WHEELS[0][a], WHEELS[1][b]} | ({C['AQ_TO_ALTIN']} if drained else set())
    for c, x, z, rw, rh in RECTS:
        for j, i in product(range(rh), range(rw)): g[z + j][x + i] = g[j][i] if c in wet else g[h + z + j][w + x + i]
    for _, x, z in actors('aqueductGallery'): g[z][x] = 255
    return [r[:w] for r in g[:h]]


def reach(g, start):
    seen, q = {start}, deque([start])
    while q:
        x, z = q.popleft()
        for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if n not in seen and 0 <= n[1] < len(g) and 0 <= n[0] < len(g[0]) and (g[n[1]][n[0]] == 0 or g[n[1]][n[0]] < 40): seen.add(n); q.append(n)
    return seen


IN, DOOR = (25, 39), (38, 14); WHEEL = [(0, 38, 27), (1, 8, 19), (1, 22, 17)]


def test_the_wheels_stand_where_the_puzzle_needs_them():
    assert [(x, z) for s, x, z in actors('aqueductGallery') if s == 'SPRITE_MINE_WINCH'] == [w[1:] for w in WHEEL]
    assert WHEELS == [[0, 1, 2], [3, 2, 4]]


def test_the_puzzle_can_be_done_and_nobody_is_ever_shut_in():
    grounds = {(a, b): cave(a, b) for a in range(3) for b in range(3)}; area = {}
    def at(a, b, p):
        if (a, b, p) not in area: area[a, b, p] = frozenset(reach(grounds[a, b], p))
        return area[a, b, p]
    first = (1, 2, at(1, 2, IN)); dist, q, back = {first: 0}, deque([first]), {}
    while q:
        s = q.popleft(); a, b, r = s
        for k, x, z in WHEEL:
            hands = [n for n in ((x, z + 1), (x, z - 1), (x + 1, z), (x - 1, z)) if n in r]
            if hands:
                n = ((a + 1) % 3, b) if k == 0 else (a, (b + 1) % 3); t = (*n, at(*n, hands[0])); back.setdefault(t, set()).add(s)
                if t not in dist: dist[t] = dist[s] + 1; q.append(t)
    goal = {s for s in dist if DOOR in s[2]}; home = {s for s in dist if IN in s[2]}; assert goal and home
    assert min(dist[s] for s in goal) == 3                         # turns of a wheel at the least
    arrive = SRC.split('static void Aqueduct_Arrive(void) {')[1]; assert 'Aqueduct_SetWheel(0, 1);' in arrive and 'FLAG_AQUEDUCT_INSPECTED) ? 1 : 2);' in arrive
    for ends in (goal, home):
        ok, q = set(ends), deque(ends)
        while q:
            for p in back.get(q.popleft(), ()):
                if p not in ok: ok.add(p); q.append(p)
        assert ok == set(dist)


def test_running_water_stops_you_and_dry_channels_do_not():
    for a, b, d in product(range(3), range(3), (False, True)):
        g = cave(a, b, d); wet = {WHEELS[0][a], WHEELS[1][b]} | ({C['AQ_TO_ALTIN']} if d else set())
        for c, x, z, w, h in RECTS: assert {g[z + j][x + i] for j, i in product(range(h), range(w))} == ({255} if c in wet else {0})


def test_every_open_square_belongs_to_a_ground_that_is_reached():
    for a, b in product(range(3), range(3)):
        g = cave(a, b); seen = set()
        for p in (IN, DOOR, (10, 19), (20, 18), (7, 28), (36, 29)): seen |= reach(g, p)
        assert not [(x, z) for z, r in enumerate(g) for x, v in enumerate(r) if v < 40 and (x, z) not in seen]


def test_the_cistern_opens_only_when_it_is_empty():
    g = grid('fab_cistern'); w, h = 17, 22; r = [v[:w] for v in g[:h]]; assert r[4][8] == 52 and (8, 5) not in reach(r, (8, 18))
    for z in range(7, 13):
        for x in range(2, 15): r[z][x] = g[h + z][w + x]
    assert (8, 5) in reach(r, (8, 18)); assert 'Aqueduct_Lay(1, 2, 7, 13, 6, AQ_CISTERN_WIDTH, AQ_CISTERN_HEIGHT)' in SRC
    empty = SRC.split('static void Aqueduct_Empty(void) {')[1].split('\n}\n')[0]; assert empty.index('!GameFlag_Get(FLAG_AQUEDUCT_OUTLET)') < empty.index('GameFlag_Set(FLAG_AQUEDUCT_DRAINED)')


def test_old_saves_come_in_at_the_door_and_keep_what_they_had():
    arrive = SRC.split('static void Aqueduct_Arrive(void) {')[1].split('\n}\n')[0]
    assert arrive.index('FLAG_AQUEDUCT_CAVE_SEEN') < arrive.index('Aqueduct_SetWheel(1, GameFlag_Get(FLAG_AQUEDUCT_INSPECTED) ? 1 : 2)') < arrive.index('Aqueduct_Show();')
    assert DOOR in reach(cave(1, 1), IN)                             # they had reached the cistern: the way is open
    assert GAOL.count('Aqueduct_Arrive();') == 1 and (25, 39) in reach(cave(0, 0), (25, 40))


def test_the_line_names_the_channel_that_ran_dry():
    text = (TBS / 'text/en.po').read_text(); say = lambda n: re.search(r'msgctxt "%s"\nmsgid "\d+"\nmsgstr ((?:"[^\n]*"\n?)+)' % n, text)[1]
    views = re.findall(r'\{(\d+), (\d+), MSGNO\((\w+)\)\}', SRC); assert len(views) == 5
    for c, ((x, z, n), name) in enumerate(zip(views, ('west', 'south west', 'middle', 'south east', 'east'))):
        assert f'The {name} channel' in say(n)
        assert any(c == r[0] and r[1] * 16 <= int(x) < (r[1] + r[3]) * 16 and r[2] * 16 <= int(z) < (r[2] + r[4]) * 16 for r in RECTS), name       # and the camera looks at it


def test_the_dark_round_the_rooms_is_black():
    from PIL import Image
    for name in ('fab_aqueduct', 'fab_cistern'): assert Image.open(TBS / f'src/map/{name}/palette.png').getpalette()[:3] == [0, 0, 0]
