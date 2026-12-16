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


def test_chest_sites_sit_against_a_north_wall_and_keep_the_floor_whole():
    floor = room(9, 6)
    sites = af.chest_sites(floor, 2, start=(4, 5))
    assert len(sites) == 2
    for x, y in sites:
        assert y == 0 and (x - 1, y) in floor and (x + 1, y) in floor
    assert abs(sites[0][0] - sites[1][0]) >= 4
    corridor = {(x, 0) for x in range(6)}                   # a one-cell corridor has no place for a chest
    assert af.chest_sites(corridor, 1) == []


def test_chest_rows_need_an_item_each_and_use_free_flags():
    import pytest
    chests = [dict(at=[3, 4], id=100), dict(at=[9, 4], id=101)]
    defines, rows = af.chest_c('AqueductVault', chests, ['ITEM_HERB', 'ITEM_ELIXIR'])
    flags = [int(d.split()[-1], 16) for d in defines]
    assert all(af.CLAUDE_FLAGS[0] <= f <= af.CLAUDE_FLAGS[1] for f in flags) and len(set(flags)) == 2
    assert rows[0].startswith('    { EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_AQUEDUCTVAULT_CHEST_1, FIND_ITEM(ITEM_HERB)')
    with pytest.raises(af.mapfab.FabError):
        af.chest_c('X', chests, ['ITEM_HERB'])


def test_map_carries_treasure_spots():
    spec = dict(id='chest_asm', label='ChestAsm', size=[4, 4], chests=[dict(at=[1, 2], id=100)], library='x', sections=[])
    text = af.mapfab.map_asm(spec, type('P', (), {'d': {'header': [0] * 12, 'layers': [[0] * 8] * 3}, 'dir': 'x'})(), ())
    assert '\ttreasure_spot 1, 2, 100\n\ttreasure_spots_end' in text
