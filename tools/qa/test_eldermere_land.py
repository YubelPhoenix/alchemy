"""Eldermere's December 2026 land: the functional coverage agreed in place of R552's pinned cells.

eldermere_r552_ground.txt is the R552 town's strict reach, read from its map before this one replaced it:
^ upper terrace (32 px), . lower ground, / a stair cell, # not reachable. 870 cells. STATIC evidence only."""
import re, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/ashfall_devkit/map_factory'), str(ROOT / 'tools/qa/collision')]
import core, sim, hidden

Q = 65536; SCENE = ROOT / 'games/tbs/src/scene'; STAIRS = (8, 20, 35)
TABLES = (SCENE / 'northroad_scene_tables.inc').read_text(); NORTHROAD = (SCENE / 'northroad.c').read_text()
OLD = {(x, y): c for y, row in enumerate((ROOT / 'tools/qa/fixtures/eldermere_r552_ground.txt').read_text().split()) for x, c in enumerate(row) if c != '#'}


@pytest.fixture(scope='module')
def town():
    m = core.Map(str(ROOT), 'Field_FabEldermere'); return m, sim.reach(m, [(1, 30)], strict=True)[0]


def height(m, x, z): return sim.ground_at(m, x, z) // Q


def test_seven_entrances_keep_their_place_and_height(town):
    m, seen = town; body = TABLES.split('sNorthroadEldermereEntrances[] = {')[1].split('SCENE_TABLE_END')[0]
    e = [tuple(map(int, v)) for v in re.findall(r'\{ (\d+), CONDITION_ALWAYS, (-?\d+), (-?\d+), (-?\d+),', body)]
    assert e == [(1, 24, 0, 488), (2, 152, 32, 280), (3, 264, 32, 296), (4, 408, 32, 264), (5, 264, 0, 456), (6, 408, 0, 472), (7, 600, 0, 456)]
    for i, x, y, z in e: assert (x // 16, z // 16) in seen and height(m, x, z) == y, i


def test_six_doors_open_from_the_front(town):
    m, seen = town
    for x, y, i in [(9, 16, 2), (16, 17, 3), (25, 15, 4), (16, 27, 5), (24, 28, 6), (37, 27, 7)]:
        assert m.cell(x, y)['behavior'] == i and (x, y) in seen and (x, y + 1) in seen
    assert {m.cell(x, y)['behavior'] for x in range(55) for y in range(37)} <= {0, 255, 2, 3, 4, 5, 6, 7}


def test_every_resident_and_both_petition_walks_stand_on_open_ground(town):
    m, seen = town; body = TABLES.split('sNorthroadEldermereActors[] = {')[1].split('SCENE_TABLE_END')[0]
    people = [(int(a) // 16, int(b) // 16) for a, b in re.findall(r'PIXELS\((\d+)\), PIXELS\(0\), PIXELS\((\d+)\)', body)]
    assert len(people) == 6 and set(people) <= seen
    for part in ('Named', 'Sealed'):
        walks = re.findall(r'\{\w+, \d+, [01], 0, (\d+), (\d+)\}', NORTHROAD.split(f'static void Northroad_Eldermere{part}Consequence(void)')[1].split('\n}')[0])
        assert walks and all((int(x) // 16, int(z) // 16) in seen for x, z in walks)
    assert all((x, 31) in seen for x in range(6, 36))                        # the south lane they walk along
    assert all((x // 16, 31) in seen for x in (104, 152, 328, 376))          # restored places, and the step aside


@pytest.mark.parametrize('shut', STAIRS)
def test_each_of_three_stairs_works_alone(town, shut):
    m, _ = town; closed = [(x + a, 19) for x in STAIRS if x != shut for a in (0, 1)]
    seen, _ = sim.reach(m, [(1, 30)], dynamic_blocked=closed); assert {(9, 17), (16, 18), (25, 16)} <= seen
    seen, _ = sim.reach(m, [(1, 30)], dynamic_blocked=closed + [(shut, 19), (shut + 1, 19)]); assert not {(9, 17), (16, 18), (25, 16)} & seen


def test_nobody_leaves_the_town_or_drops_off_the_ledge_in_any_of_sixteen_directions(town):
    """Diagonals included: from the centre and from near each corner of every reachable cell."""
    m, seen = town
    assert not [c for c in seen if c[0] in (0, 54) or c[1] in (0, 36)]
    for x, y in seen:
        for dx, dz in ((8, 8), (3, 3), (12, 3), (3, 12), (12, 12)):
            px, pz = x * 16 + dx, y * 16 + dz
            for h in range(16):
                r = sim.walk(m, px, pz, h, 24); c = m.actor_cell(*r['final']); assert c in seen, ((x, y), h, c)
                if not any(s - 1 <= x <= s + 2 for s in STAIRS): assert abs(height(m, *r['final']) - height(m, px, pz)) < 16, ((x, y), h)


def test_the_bridge_is_the_only_way_over_the_water(town):
    m, seen = town; assert (50, 25) in seen and all((x, 30) in seen for x in range(40, 49))
    assert (50, 25) not in sim.reach(m, [(1, 30)], dynamic_blocked=[(44, 30)])[0]


def mask():
    body = (SCENE / 'eldermere_land_settle.inc').read_text(); first = int(re.search(r'row < (\d+) \|\|', body).group(1))
    return body, {(x, first + i) for i, (a, b) in enumerate(re.findall(r'\{ 0x([0-9a-f]{8}), 0x([0-9a-f]{8}) \}', body)) for x in range(42) if (int(b, 16) << 32 | int(a, 16)) >> x & 1}


def test_every_old_saved_place_is_still_good_or_is_moved_to_a_good_one(town):
    m, seen = town; body, moved = mask(); assert len(OLD) == 870 and moved <= set(OLD)
    level = {'^': 32, '.': 0}
    for c, k in OLD.items():
        if c in moved: continue
        if m.cell(*c)['behavior'] == 255:          # a wall or a tree by now (R664)
            assert 'Northroad_SettleInWall(PIXELS(328), PIXELS(488), FACING_NORTH);' in NORTHROAD; continue
        assert c in seen, c
        if k in level: assert height(m, c[0] * 16 + 8, c[1] * 16 + 8) == level[k], c
    for x, z, y in ((184, 280, 32), (472, 280, 32), (328, 488, 0)):
        c = (x // 16, z // 16); assert c in seen and c not in moved and height(m, x, z) == y
    assert 'column < 20 ? 184 : 472), PIXELS(280)' in body and 'PIXELS(328), PIXELS(488)' in body and 'FLAG_KEEP_PARTY_POSITION' in body
    a, b = (NORTHROAD.index(f'        Northroad_EldermereSettle{n}Position();') for n in ('Kept', 'Land')); assert a < b      # R552's repair first


def test_nobody_is_hidden_by_the_wall_behind_them():
    P = hidden.viewer.Project(ROOT); row = next(i for i, r in enumerate(P.rows) if r[0] == 'Field_FabEldermere')
    assert not [f for f in hidden.scan(P.load(row)) if f[0] == 'wall']


def test_art_fits_the_hardware_and_the_water_moves():
    d = ROOT / 'games/tbs/src/map/fab_eldermere'; s = (d / 'map.s').read_text()
    assert 'map_header 0, 0, 110, 74, 3, 2, 1, 1, 1, 1, 0, 0' in s and '_ANIMATION' in s and (d / 'tileset_anims.tsv').stat().st_size > 500
    assert len((d / 'metatiles.tsv').read_text().splitlines()) - 1 <= 1024
