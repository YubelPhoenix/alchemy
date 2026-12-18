"""Hall brush (built dungeons from native maps): static checks."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hallbrush  # noqa: E402
import dunforge  # noqa: E402
import mapfab  # noqa: E402


def test_sol_sanctum_floor_plan_is_drawn_natively():
    m = hallbrush.Model(['map_009', 'map_012'])
    mask = dunforge.walk_mask({'rooms': 5, 'loops': 1}, 48, 40, 4)
    pics, level = hallbrush.draw(m, mask, 48, 40, 4)
    assert all(p is not None for p in pics.values())
    # Collision follows the plan exactly: every cell's picture walks exactly where the mask walks.
    assert all((m.walk_of[p] == hallbrush.FLOOR) == ((x, y) in mask) for (x, y), p in pics.items())
    q = hallbrush.quality(m, pics, 48, 40)
    assert q['native_joins'] > 0.45 and q['visible_seams'] < hallbrush.MAX_SEAMS
    assert sum(v == 0 for v in level.values()) > 0.6 * len(level)   # the widest layout window for most cells


def test_hall_section_collision_is_exactly_the_plan():
    import json
    import mapfab
    spec = dict(id='hall_test', label='HallTest', library='sol_sanctum', tileset='map_009', size=[48, 40], seed=4,
                sections=[dict(name='floor', ops=[dict(op='hall', maps=['map_009', 'map_012'],
                                                       plan=dict(rooms=5, loops=1, seed=4))])])
    b = mapfab.Builder(spec); b.build()
    off, unreached = hallbrush.contained(b, 'floor')
    assert off == [] and unreached == []          # the built collision walks the plan, nothing else
    assert b.warnings == []


def test_dunforge_dungeon_with_native_halls_is_solvable(tmp_path):
    import json
    d = json.loads((Path(__file__).resolve().parent / 'specs/dungeon_sanctum_demo.json').read_text())
    dg = dunforge.Dungeon(d)
    specs = [dg.floor_spec(k)[0] for k in range(len(dg.floors))]
    rep = dg.report(specs)
    assert rep['problems'] == [] and all(f['reachable_rooms'] == f['rooms'] for f in rep['floors'])
    assert all(op['op'] == 'hall' for s in specs for op in s['sections'][0]['ops'][:1])


def test_mercury_lighthouse_plans_are_sealed_and_walkable():
    rep = hallbrush.validate('mercury_lighthouse', seeds=(1,))
    assert rep['ok'], rep


def test_native_doorways_become_exits():
    """Native north-wall doorways are found in the style's own maps and pinned into a plan as exits: the door
    cells carry the exit id, are reachable, and the hall stays sealed."""
    st = hallbrush.STYLES['sol_sanctum']
    spec = dict(id='door_test', label='DoorTest', library=st['library'], tileset=st['tileset'], size=[48, 40], seed=3,
                sections=[dict(name='floor', ops=[dict(op='hall', maps=st['maps'], plan=dict(rooms=5, loops=1, seed=3),
                                                       doors=[dict(exit=2), dict(exit=3, piece=1)])])])
    b = mapfab.Builder(spec); b.build()
    doors = b.hall['floor']['doors']
    assert [d['exit'] for d in doors] == [2, 3]
    for d in doors:
        for X, Y in d['cells']:
            assert b.m.layers[0][Y * b.m.W + X][1] == d['exit']
    off, unreached = hallbrush.contained(b, 'floor')
    assert not off and not unreached
    a, c = doors[0]['cells'][0], doors[1]['cells'][0]
    assert abs(a[0] - c[0]) + abs(a[1] - c[1]) > 8          # spread apart, not stacked in one room


def test_art_edge_cache_preserves_native_and_directional_costs(monkeypatch):
    """Identical artwork must not erase the coordinate-dependent native join bonus."""
    m = hallbrush.Model(['map_009'])
    a = ('map_009', 0, 0)
    b = ('map_009', 1, 0)
    assert m.seam(a, b, True) == hallbrush.SEAM_NATIVE
    assert m.seam(a, a, True) >= hallbrush.NONNATIVE
    samples = list(m.edge)[::max(1, len(m.edge) // 40)]
    for first in samples:
        for second in samples:
            for horizontal in (True, False):
                native = first[0] == second[0] and (
                    (horizontal and second[1] == first[1] + 1 and second[2] == first[2]) or
                    (not horizontal and second[2] == first[2] + 1 and second[1] == first[1]))
                ea, eb = (m.edge[first]['r'], m.edge[second]['l']) if horizontal else (m.edge[first]['b'], m.edge[second]['t'])
                expected = 0.0 if native else sum(abs(u - v) for pa, pb in zip(ea, eb) for u, v in zip(pa, pb)) / 12 + hallbrush.NONNATIVE
                assert m.seam(first, second, horizontal) == expected
    # The cache bound must not alter an uncached answer.
    m._seam_costs.clear()
    monkeypatch.setattr(hallbrush, 'SEAM_CACHE_LIMIT', 0)
    assert m.seam(a, a, True) >= hallbrush.NONNATIVE
    assert not m._seam_costs


def test_draw_reuses_layout_candidates_without_mutating_pins(monkeypatch):
    m = hallbrush.Model(['map_009', 'map_012'])
    classes = {(x, y): hallbrush.VOID for y in range(10) for x in range(12)}
    calls = []
    original = m.candidates

    def counted(walk, x, y):
        calls.append((x, y))
        return original(walk, x, y)

    monkeypatch.setattr(m, 'candidates', counted)
    m.quilt = False
    pins = {(0, 0): next(p for p, k in m.walk_of.items() if k == hallbrush.VOID)}
    copy = dict(pins)
    result, level = hallbrush.draw(m, classes, 12, 10, seed=3, rounds=1, keep=pins)
    assert len(calls) == 1
    assert pins == copy and result[0, 0] == pins[0, 0] and level[0, 0] == -1
    assert all(m.walk_of[p] == hallbrush.VOID for p in result.values())
    # New draw must recompute candidates, not reuse lists from another pool or layout.
    result2, _ = hallbrush.draw(m, classes, 12, 10, seed=3, rounds=1, pool=1, keep=pins)
    assert len(calls) == 2 and result2[0, 0] == pins[0, 0]
