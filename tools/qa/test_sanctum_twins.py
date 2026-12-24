"""The Forbidden Sanctum's twin statues: both rooms can be solved by walking and pushing, from the map and the scene as they are."""
import re
from collections import deque
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / 'games/tbs/src'
SCENE = (SRC / 'scene/forbidden_sanctum.inc').read_text()
GRID = [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in (SRC / 'map/fab_forbidden_sanctum/map.txt').read_text().split('\n')[1:] if r]
ROOMS = [tuple(map(int, m)) for m in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), FLAG', SCENE)]
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def floor(x, z): return 0 <= x < 15 and 0 <= z < 46 and GRID[z][x][1] == 0


def walk(start, blocked, limits=(0, 46)):
    """every square reached from one, and the way there"""
    seen, todo = {start: None}, deque([start])
    while todo:
        x, z = todo.popleft()
        for dx, dz in STEPS:
            q = x + dx, z + dz
            if q not in seen and floor(*q) and q not in blocked and limits[0] <= q[1] < limits[1]: seen[q] = (x, z); todo.append(q)
    return seen


def solve(room):
    top, sx, sz, px, pz, *_ = ROOMS[room]; free = lambda x, z, right: (9 if right else 0) <= x < (15 if right else 6) and top <= z < top + 6 and floor(x, z)
    start = ((sx, sz), (14 - sx, sz), (7, top + 7)); goal = ((px, pz), (14 - px, pz)); seen, todo = set(), deque([(start, ())])
    while todo:
        (left, right, at), done = todo.popleft()
        if (left, right) == goal: return done
        ground = walk(at, {left, right}, (top, top + 9)); key = left, right, min(ground)
        if key in seen: continue
        seen.add(key)
        for i, (x, z) in enumerate((left, right)):
            for dx, dz in STEPS:
                if (x - dx, z - dz) in ground and free(x + dx, z + dz, i):
                    other = (right, left)[i]; q = other[0] - dx, other[1] + dz; other = q if free(*q, not i) else other
                    two = ((x + dx, z + dz), other) if i == 0 else (other, (x + dx, z + dz)); todo.append(((*two, (x, z)), done + ((i, (x, z), (dx, dz)),)))


def test_both_rooms_can_be_solved():
    assert len(ROOMS) == 2
    assert [len(solve(r)) for r in (0, 1)] == [5, 14]


def test_the_halves_are_mirrors_but_for_the_holes():
    differ = {(x, z) for z in range(46) for x in range(7) if (GRID[z][x][1] == 0) != (GRID[z][14 - x][1] == 0)}
    assert differ and all(any(top <= z < top + 6 for top, *_ in ROOMS) or z in (35, 36) for x, z in differ)


def test_the_way_is_shut_until_the_bridges_stand():
    from_door = walk((7, 40), set())
    assert (7, 35) in from_door and (7, 23) not in from_door and (7, 10) not in from_door


def test_the_bridges_can_be_walked():
    """The squares the scene lays down are floor themselves, on every layer it copies."""
    for room, (*_, bridge, length) in enumerate(ROOMS):
        assert floor(7, bridge - 1) and floor(7, bridge + length)
        assert all(GRID[46 + row][15 + room * 6 + layer * 2][1] == 0 and GRID[46 + row][15 + room * 6][0] for row in range(length) for layer in range(3))


def test_only_a_real_win_opens_the_record():
    init = SCENE.split('static void ForbiddenSanctum_Initialize(void) {')[1].split('\n}\n')[0]
    assert 'gSaveBlock.sequenceResult == 1' in init and 'gSaveBlock.entrance == 2' in init and init.index('FLAG_FORBIDDEN_WON') < init.index('GameFlag_Clear(FLAG_FORBIDDEN_PENDING)')
    record = SCENE.split('static void ForbiddenSanctum_Archive(void) {')[1].split('\n}\n')[0]
    assert record.index('PartyInventory_Add(ITEM_PSY_CRYSTAL)==-1') < record.index('GameFlag_Set(FLAG_FORBIDDEN_REWARD)')
    assert '!GameFlag_Get(FLAG_FORBIDDEN_OPEN)' in record and 'FORMATION_FORBIDDEN_SANCTUM_GUARDIAN' in record


def test_an_old_save_keeps_what_it_had():
    assert 'if (GameFlag_Get(FLAG_FORBIDDEN_OPEN)) GameFlag_Set(FLAG_FORBIDDEN_FROST);' in SCENE


def test_somebody_sends_the_party_there_and_it_is_worth_it():
    rift = (SRC / 'scene/umbral_rift.c').read_text(); archive = rift.split('static void UmbralRift_ArchiveReward(void) {')[1].split('\n}\n')[0]
    assert 'MsgTwinPointer' in archive
    assert SCENE.index('PartyInventory_Add(ITEM_MOON_SWORD)==-1') < SCENE.index('GameFlag_Set(FLAG_TWIN_SWORD)')


def test_nobody_stands_on_the_carved_blocks():
    rows = (SRC / 'map/fab_forbidden_sanctum/map.txt').read_text().split('\n')[1:]
    for x, z in ((3, 36), (2, 24), (12, 24)): assert int(rows[z - 1].split()[x].split(':')[1], 16) == 255 and int(rows[z].split()[x].split(':')[1], 16) >= 50
