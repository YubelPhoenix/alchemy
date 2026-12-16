"""Check the exact structural donor harvest; not a native climb test."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import observatory_ankohl as a
from PIL import Image


def test_ankohl_module(tmp_path):
    m=a.extract(tmp_path)
    assert m['scene_row']==193 and m['rect']==(0,0,30,24)
    assert m['report']['unresolved_tile_words']==0
    assert 0<m['report']['tiles']<=1024 and 0<m['report']['palette_rows']<=14
    assert len(m['shape_definitions'])==17
    assert m['original_layers'][2][2:4]==[12,12]
    assert len(m['layers'])==2
    for layer in m['layers']:
        assert len(layer)==24 and all(len(row)==30 for row in layer)
        assert all(0<=word<=65535 for row in layer for cell in row for word in cell)
    assert any(v for row in m['source_terrain']['grid_shape'] for v in row)
    assert max(v for row in m['source_terrain']['shape_grid'] for v in row)<17
    assert any(v==255 for row in m['source_terrain']['grid_collision'] for v in row)
    assert Image.open(tmp_path/'tower-preview.png').size==(480,384)
