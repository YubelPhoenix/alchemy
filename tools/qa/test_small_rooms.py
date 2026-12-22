"""Rooms smaller than the screen must show nothing but void around them (the author saw wall pieces in a Nythera house, R664)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools/qa/collision'), str(ROOT/'tools/qa/map_graphics')]
import screenfill, viewer
def test_the_arrival_draw_keeps_a_small_room_at_the_left():
    s = (ROOT/'games/tbs/src/field/field/map_grid.c').read_text(); b = s[s.index('void MapGrid_SetCameraCenter'):]; b = b[:b.index('for (layerIndex')]
    assert b.index('if (maxX < grid->minX)') < b.index('CLAMP(x, grid->minX, maxX)') and b.index('if (maxY < grid->minY)') < b.index('CLAMP(y, grid->minY, maxY)')
def test_nothing_floats_beside_a_small_room():
    P = viewer.Project(str(ROOT)); assert 'Field_FabMoonlightWestHome' in dict(screenfill.stale(P, guard=False)); assert screenfill.stale(P) == [] and screenfill.narrow(P) == []
