"""Overworld art contract; no native scene acceptance implied."""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
GFX = ROOT / 'games/tbs/src/graphics/sprite'

def frame(sheet, n):
    return sheet.crop((0,n*32,32,n*32+32))

def test_aja_front_swing_is_reciprocal():
    s=Image.open(GFX/'spr_072.png')
    for i,j in [(4,16),(8,20),(12,24),(16,4),(20,8),(24,12)]:
        expected=frame(s,j).crop((7,18,12,27)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        assert frame(s,i).crop((20,18,25,27)).tobytes()==expected.tobytes()
    assert len({frame(s,i).crop((20,18,25,27)).tobytes() for i in range(4,28,4)})==6

def test_ash_jenna_native_walk_frame_order():
    s=Image.open(GFX/'spr_094.png')
    assert s.size==(32,1056) and s.mode=='P'
    for direction in range(3):
        steps=[frame(s,i+direction) for i in (30,15,18,21,24,27)]
        assert len({f.tobytes() for f in steps})==6
        assert all(f.getbbox() for f in steps)
