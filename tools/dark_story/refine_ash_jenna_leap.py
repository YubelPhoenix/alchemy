#!/usr/bin/env python3
"""Native TLA Jenna front/rear leap adapted to Ash Jenna's shared palette.
Only two airborne cells change; the native sword pixels are preserved.
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GRAPHICS = ROOT / 'games/tbs/src/graphics'
BODY = GRAPHICS / 'sprite/spr_513.png'
SWORD = ROOT / 'games/tla/src/graphics/sprite/spr_516.png'
DEST = GRAPHICS / 'monster/slime.png'
CLOTH = {9:88, 18:217, 37:217, 38:218, 39:45, 46:45, 47:46,
         74:218, 80:13, 81:45, 82:88, 89:88, 90:89, 110:217,
         116:13, 117:87, 118:87, 123:219, 124:130, 126:131,
         153:87, 154:87, 159:222, 160:14, 161:130, 167:173,
         168:131, 190:87, 196:14, 197:130, 202:130, 203:173}


def candidate(sheet, native, sword):
    assert sheet.mode == native.mode == sword.mode == 'P'
    assert sheet.getpalette()[:672] == native.getpalette()[:672] == sword.getpalette()[:672]
    pixels = np.array(sheet)
    source = np.array(native)
    weapons = np.array(sword)
    assert pixels.shape == (1024, 64)
    lookup = np.arange(256, dtype=np.uint8)
    for old, new in CLOTH.items():
        lookup[old] = new
    for dest, src in ((14, 6), (15, 7)):
        body = source[src*64:(src+1)*64]
        blade = weapons[src*64:(src+1)*64] != 0
        pose = lookup[body]
        pose[blade] = body[blade]
        if src == 6:
            assert body[16,31] == 218 and not blade[16,31]
            pose[16,31] = 44
        assert np.array_equal(pose != 0, body != 0)
        assert np.array_equal(pose[blade], body[blade])
        assert int(pose.max()) <= 223
        # Stored facing the way her crouch and slash do, so the leap never has to be turned over (sprite_draw.c).
        pixels[dest*64:(dest+1)*64] = pose[:, ::-1]
    result = Image.fromarray(pixels, 'P')
    result.putpalette(sheet.getpalette())
    return result


if __name__ == '__main__':
    candidate(Image.open(DEST), Image.open(BODY), Image.open(SWORD)).save(DEST)
