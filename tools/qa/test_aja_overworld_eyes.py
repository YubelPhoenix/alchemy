"""Aja's heterochromia on her overworld sprite: right eye red, left eye blue.

Her front frames show her right eye on the viewer's left; the profile facing
right shows her right (red) eye, the profile facing left her left (blue) eye.
SPR_072 uses the eight-direction kind, which never mirrors a frame.
"""
from pathlib import Path
from PIL import Image

GFX = Path(__file__).resolve().parents[2] / 'games/tbs/src/graphics/sprite'
RED, BLUE = 46, 122


def colours(frame):
    f = Image.open(GFX / 'spr_072.png').crop((0, frame * 32, 32, frame * 32 + 32))
    return {c: [(x, y) for y in range(32) for x in range(32) if f.getpixel((x, y)) == c] for c in (RED, BLUE)}


def test_front_views():
    for frame in range(0, 28, 4):
        c = colours(frame)
        # each eye two pixels tall, no black left in it, a pixel of skin between
        assert len(c[RED]) == len(c[BLUE]) == 2, frame
        (rx, ry), (rx2, ry2) = sorted(c[RED], key=lambda p: p[1])
        (bx, by), (bx2, by2) = sorted(c[BLUE], key=lambda p: p[1])
        assert rx == rx2 and bx == bx2 and ry2 == ry + 1 and by2 == by + 1, frame
        assert ry == by and bx - rx == 2, frame


def test_profiles():
    for pose in range(7):
        right, back, left = colours(pose * 4 + 1), colours(pose * 4 + 2), colours(pose * 4 + 3)
        assert right[RED] and not right[BLUE]
        assert left[BLUE] and not left[RED]
        assert not back[RED] and not back[BLUE]


def test_eight_direction_kind_without_mirroring():
    row = next(l for l in (GFX / 'sprites.tsv').read_text().splitlines() if l.startswith('SPR_072\t'))
    assert row.split('\t')[4] == '8'
