import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assetforge as af  # noqa: E402


def room(w, h):
    return {(x, y) for x in range(w) for y in range(h)}


def test_sites_keep_a_ring_of_floor_and_skip_reserved():
    prop = dict(cells=[(0, 0)], overhead=[], w=1, h=1)
    s = af.sites(prop, room(5, 5))
    assert (0, 0) not in s and (2, 2) in s           # never against the room's edge
    assert (2, 2) not in af.sites(prop, room(5, 5), reserved={(2, 1)})


def test_sites_need_floor_under_the_overhead_top():
    prop = dict(cells=[(0, 1)], overhead=[(0, 0)], w=1, h=2)
    assert (2, 1) in af.sites(prop, room(5, 5))
    assert (2, 1) not in af.sites(prop, room(5, 5) - {(2, 1)})


def test_connectivity_guard():
    corridor = {(x, 1) for x in range(5)} | {(x, 0) for x in range(5)} | {(x, 2) for x in range(5)}
    assert af._connected(corridor - {(2, 1)})
    assert not af._connected(corridor - {(2, 0), (2, 1), (2, 2)})


def test_candidate_lines_are_library_prefabs():
    line = af.tsv_lines([dict(source='map_057', origin=(3, 4), w=1, h=2, uses=3)])[0].split('\t')
    assert line[:8] == ['prefab', 'prop_00', 'map_057', '3', '4', '1', '2', 'prop']
