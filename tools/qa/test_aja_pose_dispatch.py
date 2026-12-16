"""Compile the real rear-pose helper: frame 5 only as the back of the slash's frame 4."""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEADER = ROOT / 'games/tbs/src/field/field/ashfall_rear_facing.h'


def test_aja_rear_only_on_slash_start():
    code = '''#include <assert.h>
typedef unsigned int u32;
typedef int s32;
#include "ashfall_rear_facing.h"
int main(void) {
  int pose, frame, facing, id;
  for (id = 493; id <= 497; ++id)
    for (pose = 0; pose < 7; ++pose)
      for (frame = 0; frame < 256; ++frame)
        for (facing = 0; facing < 2; ++facing) {
          int expected = pose == 2 && frame == 4 && facing;
          assert(!!AshfallAjaUseRear(id | 0x3000, frame, facing, pose) == expected);
          assert(AshfallAjaRearFrame(id | 0x3000, frame, facing, pose) == (expected ? 5 : frame));
        }
  assert(AshfallAjaRearFrame(493, 6, 0x81, 3) == 6);
  assert(AshfallAjaRearFrame(493, 2, 0x81, 2) == 2);
  assert(AshfallAjaRearFrame(493, 4, 0x81, 2) == 5);
  assert(AshfallAjaRearFrame(493, 0, 0x81, 1) == 0);
  assert(AshfallAjaRearFrame(493, 10, 0x81, 1) == 10);
  assert(AshfallAjaRearFrame(493, 8, 0x81, 5) == 8);
  assert(AshfallAjaRearFrame(492, 0, 1, 1) == 0);
  return 0;
}'''
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / 'test.c'
        exe = Path(d) / 'test'
        src.write_text(code)
        subprocess.run(['cc', '-std=gnu89', '-I', str(HEADER.parent), str(src), '-o', str(exe)], check=True)
        subprocess.run([str(exe)], check=True)
    draw = (HEADER.parent / 'sprite_draw.c').read_text()
    assert 'AshfallAjaUseRear(layer->animationId, frame, nativeFacing,\n                                 animation->lastNo)' in draw
