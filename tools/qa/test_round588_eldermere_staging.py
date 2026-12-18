"""R588 current-source regressions for the two author-reported Eldermere defects."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/ashfall_devkit/scene'), str(ROOT / 'tools/qa/collision')]
import core
import eventforge
import sim

EVIDENCE = ROOT / 'docs/round588-evidence'
SCENE = ROOT / 'games/tbs/src/scene'


def test_shop_threshold_matches_visible_door_and_return():
    m = core.Map(str(ROOT), 'Field_FabEldermere')
    assert m.cell(23, 28)['behavior'] == 0  # no hidden entrance below the window
    assert m.cell(24, 28)['behavior'] == m.cell(25, 28)['behavior'] == 6
    assert m.cell(26, 28)['behavior'] == 255  # keep solid adjacent building footprint
    assert sim.edge(m, 25, 29, 'N')
    t = (SCENE / 'northroad_scene_tables.inc').read_text()
    e = t.split('sNorthroadEldermereEntrances[] = {')[1].split('SCENE_TABLE_END')[0]
    assert '{ 6, CONDITION_ALWAYS, 408, 0, 472,' in e
    assert 'SCENE_EXIT(6, NorthroadEldermereIn05, 1)' in t
    assert 'SCENE_EXIT(1, NorthroadEldermere, 6)' in t.split('sNorthroadEldermereIn05Exits[] = {')[1].split('};')[0]


def test_resident_walks_use_safe_segments_and_eventforge_output():
    source = (SCENE / 'northroad.c').read_text()
    for branch in ('Named', 'Sealed'):
        event = json.loads((EVIDENCE / f'{branch}-event.json').read_text())
        walkable = eventforge.map_walkable(event['map'])
        assert eventforge.check(event, walkable=walkable) == []
        assert eventforge.to_c(event).strip() in source
        pos = event['staging']['positions'].copy()
        for beat in event['beats']:
            if 'walk' in beat:
                actor, target = beat['walk'], beat['to']
                assert math.dist(pos[actor], target) <= 80  # avoid overflowing Q16 squared distance
                pos[actor] = target
