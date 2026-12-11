"""Exact current map and Eventforge body, not natural acceptance."""
from pathlib import Path
import json, sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/map_factory'))
sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/scene'))
import mapfab, eventforge

def test_forecourt_floor_and_existing_exit():
    s = mapfab.Source.get('map_180')
    assert (s.W,s.H)==(50,45)
    for y in range(36,40):
        for x in range(22,30):
            assert s.cell(0,x,y)[1:]==(0,0)
    for y in range(33,41):
        assert s.cell(0,30,y)[1]==255
    for x in range(23,31):
        assert s.cell(0,x,40)[1]==255
    assert {(x,y) for x in range(s.W) for y in range(s.H) if s.cell(0,x,y)[1]==1}=={(x,40) for x in range(18,23)}

def test_audience_beats_match_eventforge_without_nested_control():
    ev=json.loads((ROOT/'docs/rift-redevelopment/throne-pass458-audience-beats.json').read_text())
    assert not eventforge.check(ev)
    generated=eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0].replace('PIXELS(352), -1,', 'PIXELS(352), PIXELS(12),')
    source=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()
    body=source.split('// Eventforge: establishing shot; inline because this audience owns the event.\n')[1].split('  if (GameFlag_Get(FLAG_DARK_MYSTERY_DONE)')[0]
    assert body==generated
    assert 'Event_Start' not in body and 'Event_End' not in body
