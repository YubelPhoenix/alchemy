"""R581: only the leap pair and its script may change."""
from pathlib import Path
import hashlib
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/dark_story'))
from refine_ash_jenna_leap import candidate, BODY, SWORD, DEST


def test_leap_scope_and_native_palette():
    with Image.open(DEST) as sheet:
        assert sheet.mode == 'P' and sheet.size == (64, 1024)
        assert hashlib.sha256(sheet.crop((0, 0, 64, 896)).tobytes()).hexdigest() == 'e45abf0cf3ec375edcc322600cdfaf667969537242df5dc3b72b9f58343ecd3c'
        assert hashlib.sha256(bytes(sheet.getpalette())).hexdigest() == '56365008e21ae788a5c9462fd31eb21c9841e96e756b3d94e8113155853de169'
        native = Image.open(BODY)
        weapon = Image.open(SWORD)
        assert candidate(sheet, native, weapon).tobytes() == sheet.tobytes()
        pixels = np.array(sheet)
        for dst, src in ((14, 6), (15, 7)):
            pose = pixels[dst*64:(dst+1)*64][:, ::-1]      # stored facing the way her crouch and slash do
            source = np.array(native)[src*64:(src+1)*64]
            blade = np.array(weapon)[src*64:(src+1)*64] != 0
            assert np.array_equal(pose != 0, source != 0)
            assert np.array_equal(pose[blade], source[blade])
        assert pixels[14*64+16,63-31] == 44
        assert not np.array_equal(pixels[14*64:15*64], pixels[15*64:16*64])


def test_leap_retains_grounded_strike_and_anticipation():
    rows = (ROOT / 'games/tbs/src/graphics/sprite/spr_477.tsv').read_text().splitlines()
    assert rows[2] == 'anim\tframe 14 15, frame 4 6, hold'
    assert rows[7] == 'anim\tframe 2 4, hold'
    assert rows[6] == 'anim\tframe 2 3, frame 14 9, frame 2 3, frame 14 3, play 1'


def test_leap_front_or_back_by_angle_and_side_by_camera():
    import subprocess
    import tempfile
    field = ROOT / 'games/tbs/src/field/field'
    code = '''#include <assert.h>
typedef unsigned int u32;
typedef int s32;
#include "ashfall_rear_facing.h"
int main(void) {
  int id, frame;
  for (id = 470; id <= 515; ++id)
    for (frame = 0; frame < 36; ++frame)
      assert(!!AshfallJennaUsesNativeLeap(id | 0x3000, frame) ==
             (id == 477 && frame == 14));
  return 0;
}'''
    with tempfile.TemporaryDirectory() as d:
        src, exe = Path(d) / 'test.c', Path(d) / 'test'
        src.write_text(code)
        subprocess.run(['cc', '-std=gnu89', '-I', str(field), str(src), '-o', str(exe)], check=True)
        subprocess.run([str(exe)], check=True)
    draw = (field / 'sprite_draw.c').read_text()
    assert 'if (AshfallJennaUsesNativeLeap(layer->animationId, frame)) {\n            ' in draw and 'facing |= gAnimationFacing_FrontBackSwapped[dir >> 13] & 7;' in draw
    import re
    table = (field.parent / 'facing.c').read_text().split('gAnimationFacing_FrontBackSwapped[8] = {')[1].split('}')[0]
    actual = [int(x, 16) for x in re.findall(r'0x[0-9a-f]+', table)]
    assert actual == [0x80, 0x80, 0, 0, 1, 1, 0x81, 0x81]
