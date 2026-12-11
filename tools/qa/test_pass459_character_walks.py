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
    assert s.size==(32,1408) and s.mode=='P'
    for direction in range(4):
        steps=[frame(s,i+direction) for i in (40,20,24,28,32,36)]
        assert len({f.tobytes() for f in steps})==6
        assert all(f.getbbox() for f in steps)


def test_ash_jenna_left_eye_only():
    s=Image.open(GFX/'spr_094.png')
    for step in range(11):
        front,right,back,left = [frame(s,step*4+d) for d in range(4)]
        assert [front.getpixel((17,y)) for y in (13,14)] == [2,48]
        assert all(front.getpixel((14,y)) not in (2,48) for y in (13,14))
        assert [left.getpixel((10,y)) for y in (13,14)] == [2,48]
        # Every other left-profile pixel equals the mirrored right profile.
        expected = right.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        expected.putpixel((10,13),2)
        expected.putpixel((10,14),48)
        assert expected.tobytes() == left.tobytes()
    row=next(l for l in (GFX/'sprites.tsv').read_text().splitlines() if l.startswith('SPR_094\t'))
    assert row.split('\t')[4]=='8'
    table=(GFX/'spr_094.tsv').read_text().splitlines()[-1].split('\t')[1]
    assert list(map(int,table.split())) == [s*4+d for s in range(11) for d in (0,1,1,1,2,3,3,3)]
