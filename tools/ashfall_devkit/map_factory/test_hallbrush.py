"""Hall brush (built dungeons from native maps): static checks."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hallbrush  # noqa: E402
import dunforge  # noqa: E402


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
