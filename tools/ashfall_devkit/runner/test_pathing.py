"""Collision-aware routes (pathing.py) on a native map."""
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parent)); import pathing

def test_route_turns_a_corner_and_ends_on_the_goal():
    pts, cells = pathing.route('alderwatch/exterior', (280, 232), (360, 550))
    assert pts[-1] == (360, 550) and len(pts) >= 2 and cells > 20
def test_adjacent_goal_is_direct():
    pts, _ = pathing.route('alderwatch/exterior', (280, 544), (360, 550)); assert pts == [(360, 550)]
def test_no_route_is_refused():
    with pytest.raises(ValueError): pathing.route('alderwatch/exterior', (280, 232), (5000, 5000))
