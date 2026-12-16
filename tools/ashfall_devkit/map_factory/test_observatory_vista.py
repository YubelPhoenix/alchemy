"""Verify native-format art export, not runtime navigation or art approval."""
from pathlib import Path
import sys
import json
from PIL import Image, ImageChops
sys.path.insert(0,str(Path(__file__).parent))
import observatory_vista as v
from observatory_ankohl import LADDER_RECT


def test_vista_separate_native_plane(tmp_path):
    report=v.build(tmp_path)
    tower=json.loads((tmp_path/'tower.json').read_text())
    assert tuple(tower['rect'])==LADDER_RECT and len(tower['layers'])==2
    assert report['background_scroll']==[12,12] and report['background_priority']==3
    assert report['registered'] is False
    assert report['route_contract']['requires']=='FLAG_OBSERVATORY_ALIGNED'
    assert report['route_contract']['native_climb_verified'] is False
    assert report['combined']['tiles']<=900 # leave at least 124 slots for final props and ladder adaptation
    assert report['combined']['palette_rows']<=14
    pal=list(Image.open(tmp_path/'palette.png').convert('RGB').getdata())
    sheets=[Image.open(tmp_path/f'tiles_{c}.png') for c in 'ab']
    layers=report['background_metatiles'];assert len(layers)==24 and all(len(r)==30 for r in layers)
    decoded=Image.new('RGB',(480,384));flips=0
    for y,row in enumerate(layers):
        for x,cell in enumerate(row):
            assert len(cell)==4
            for i,word in enumerate(cell):
                index=word&1023;row_id=word>>12
                assert index<report['combined']['tiles'] and row_id<report['combined']['palette_rows']
                tile_no=index%512; sx=tile_no%32*8;sy=tile_no//32*8
                tile=sheets[index//512].crop((sx,sy,sx+8,sy+8))
                if word&1024:tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT);flips+=1
                if word&2048:tile=tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM);flips+=1
                pixels=list(tile.getdata());assert all(0<p<16 for p in pixels)
                rgb=Image.new('RGB',(8,8));rgb.putdata([pal[row_id*16+p] for p in pixels])
                decoded.paste(rgb,(x*16+i%2*8,y*16+i//2*8))
    assert flips>0
    assert ImageChops.difference(decoded,Image.open(tmp_path/'suhalla-vista.png').convert('RGB')).getbbox() is None
    # Foreground word indices must still refer to the preserved tower prefix.
    for layer in tower['layers']:
        for row in layer:
            for cell in row:
                for word in cell:
                    assert word&1023<report['tower_tiles']
