"""December 15 rebuild: ten more family stones, the door on the father's tomb, and colours used by these two rooms only."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/ashfall_devkit/map_factory'), str(ROOT / 'tools/qa/collision'), str(ROOT / 'tools/qa/map_graphics')]
import core, mapfab, sim, viewer

STONES = {'gallery': [(8, 4), (24, 4), (11, 4), (11, 6), (19, 4), (19, 6), (10, 12), (18, 12)], 'vault': [(10, 5), (14, 5), (24, 5), (29, 5)]}
ENTRY = {'gallery': (14, 20), 'vault': (6, 18)}


def test_stones_are_whole_and_solid_and_nothing_is_cut_off():
    for room, stones in STONES.items():
        s = mapfab.Source.get('map_editor_ossuary' + room)
        tops = [(x, y) for y in range(s.H) for x in range(s.W) if s.cell(1, x, y)[0] & 4095 == 293]
        assert sorted(tops) == sorted(stones), room
        for x, y in stones:
            assert s.cell(1, x, y + 1)[0] & 4095 == 294 and s.cell(0, x, y)[1] == s.cell(0, x, y + 1)[1] == 255, (room, x, y)
        seen, _ = sim.reach(core.Map(ROOT, 'Field_EditorOssuary' + room.title()), [ENTRY[room]])
        assert {(x, y) for y in range(s.H) for x in range(s.W) if s.cell(0, x, y)[1] == 0} <= set(seen), room


def test_no_dark_strip_is_left():
    for room in STONES:
        s = mapfab.Source.get('map_editor_ossuary' + room)
        assert not any(s.cell(1, x, y)[0] & 4095 in (32, 56) for y in range(s.H) for x in range(s.W)), room


def test_the_door_mark_is_on_the_western_tomb_only():
    """Two lines beneath an arch (MsgWeyardOssuaryWestImpression); the cracked lid stays on the guardian's grave."""
    g, v = (mapfab.Source.get('map_editor_ossuary' + n) for n in ('gallery', 'vault'))
    assert [(x, y) for y in range(g.H) for x in range(g.W) if g.cell(1, x, y)[0] & 4095 in (295, 296)] == [(6, 15), (7, 15)]
    assert g.cell(0, 6, 16)[1] == 55
    assert [(x, y) for y in range(v.H) for x in range(v.W) if v.cell(1, x, y)[0] & 4095 == 287] == [(17, 9)]


def test_colours_are_private():
    p = viewer.Project(ROOT)
    assert [i for i, r in enumerate(p.rows) if r[1] == 'Tileset_EditorOssuaryPalette'] == [220, 221]
    assert not p.render(220)[1] and not p.render(221)[1]


def test_east_crypt_slabs_are_flat_and_the_offering_is_lit():
    s = mapfab.Source.get('map_editor_ossuaryvault'); tops = [(x, y) for y in (7, 10) for x in (24, 26, 28)]
    assert len({s.cell(1, x, y)[0] & 4095 for x, y in tops}) == 1 and s.cell(1, 24, 7)[0] & 4095 >= 295
    for x, y in tops:                                              # walked over, as in a church: an old save may stand here
        assert s.cell(0, x, y)[1:] == s.cell(0, x, y + 1)[1:] == (0, 0)
    rows = {e >> 12 for x in range(10, 14) for e in s.d['mt'][s.cell(1, x, 14)[0] & 4095]}
    assert rows == {3}                                             # the candlelit copy of the stone colours
