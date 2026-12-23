"""Rooms smaller than the screen must show nothing but void around them (the author saw wall pieces in a Nythera house, R664)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools/qa/collision'), str(ROOT/'tools/qa/map_graphics')]
import screenfill, viewer
def test_the_arrival_draw_keeps_a_small_room_at_the_left():
    s = (ROOT/'games/tbs/src/field/field/map_grid.c').read_text(); b = s[s.index('void MapGrid_SetCameraCenter'):]; b = b[:b.index('for (layerIndex')]
    assert b.index('if (maxX < grid->minX)') < b.index('CLAMP(x, grid->minX, maxX)') and b.index('if (maxY < grid->minY)') < b.index('CLAMP(y, grid->minY, maxY)')
def test_nothing_floats_beside_a_small_room():
    P = viewer.Project(str(ROOT)); assert screenfill.stale(P) == [] and screenfill.narrow(P) == []
def test_the_upper_layer_never_reads_the_ground_layer():
    """West of a room narrower than the screen, the upper layer must find empty columns and not the ground layer's own wall."""
    import sys; from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'ashfall_devkit/map_factory')); import narrow_gap
    rooms = list(narrow_gap.narrow()); assert len(rooms) == 7
    for m, s, W, H, at in rooms:
        assert at == W+narrow_gap.GAP and W+narrow_gap.GAP >= 15, m.parent.name
        for r in m.with_name('map.txt').read_text().split('\n')[1:H+1]: assert all(c.split(':')[0] == '0' for c in r.split()[W:at]), m.parent.name
