"""Veylan entrance geometry: the inn has one door, the warehouse two leaves."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/ashfall_devkit/map_factory'), str(ROOT / 'tools/qa/collision')]
import mapfab
import core
import sim


def test_visible_inn_threshold_and_flanking_walls():
    m = core.Map(str(ROOT), 'Field_FabPortVeylan')
    assert [m.cell(x, 12)['behavior'] for x in (18, 19, 20)] == [0, 2, 0]
    assert all(m.cell(x, 11)['behavior'] == 255 for x in (18, 19, 20))
    assert sim.edge(m, 19, 13, 'N')
    assert [m.cell(x, 11)['behavior'] for x in (7, 8)] == [1, 1]
    text = (ROOT / 'games/tbs/src/scene/northroad_scene_tables.inc').read_text()
    assert '{ 3, CONDITION_ALWAYS, 312, 0, 216,' in text.split('sNorthroadPortVeylanEntrances[] = {')[1].split('};')[0]
    assert 'SCENE_EXIT(2, NorthroadVeylanLodging, 1)' in text
    assert 'SCENE_EXIT(1, NorthroadPortVeylan, 3)' in text


def test_factory_recipe_preserves_threshold_geometry():
    p = ROOT / 'tools/ashfall_devkit/map_factory/specs/port_veylan.json'
    builder = mapfab.Builder(json.loads(p.read_text()))
    builder.build()
    actual = {(x, y): builder.m.layers[0][y * 36 + x][1] for y in range(30) for x in range(36)
              if 1 <= builder.m.layers[0][y * 36 + x][1] <= 239}
    installed = mapfab.Source.get('fab_port_veylan')
    expected = {(x, y): installed.cell(0, x, y)[1] for y in range(30) for x in range(36)
                if 1 <= installed.cell(0, x, y)[1] <= 239}
    assert actual == expected == {(7, 11): 1, (8, 11): 1, (19, 12): 2, (9, 28): 3,
                                   (10, 28): 3, (3, 11): 4, (22, 9): 5, (4, 27): 6}
