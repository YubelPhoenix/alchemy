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
    assert all(m.walk_of[p] == ((x, y) in mask) for (x, y), p in pics.items())
    q = hallbrush.quality(m, pics, 48, 40)
    assert q['native_joins'] > 0.5 and q['visible_seams'] < 0.05
    assert sum(v == 0 for v in level.values()) > 0.9 * len(level)   # the widest layout window almost everywhere
