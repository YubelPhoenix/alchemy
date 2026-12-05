"""Aja's melee motion follows Heart's: run-up length, stop point, return pose.

BattleStaging_RunAttack takes the run-up length from the first command of the
attacker's POSE_LEAP animation and starts the hit 8 frames before it ends, so
that command decides both approach speed and damage timing.
"""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / 'games/tbs/src'


def leap(sprite):
    lines = [l for l in (SRC / f'graphics/sprite/spr_{sprite}.tsv').read_text().splitlines() if l.startswith('anim')]
    return re.findall(r'frame (\d+) (\d+)', lines[2])


def test_run_up_matches_heart():
    heart, aja = leap(484), leap(493)
    # Heart's shape: a 15-frame dash, then one strike frame held 6 frames
    assert [d for _, d in aja] == [d for _, d in heart] == ['15', '6']
    assert [f for f, _ in aja] == ['2', '4']


def test_stops_short_of_the_target_like_heart():
    body = (SRC / 'battle/battle/motion.c').read_text().split('void BattleMotion_ApproachTarget(', 1)[1].split('\n}\n', 1)[0]
    # no camera-relative destination (the old 32 px foreground override)
    assert 'gBattleCamera' not in body and 'eye[' not in body and '32 * 65536' not in body
    assert 's32 percent = 75;' in body
    # Aja's only special case: a grounded approach (no hop), as Heart's
    if 'ENEMY_ROW_AJA' in body:
        aja = body.split('ENEMY_ROW_AJA', 1)[1].split(';', 1)[0]
        assert 'initialVelocityY = 0' in aja


def test_returns_in_idle():
    body = (SRC / 'battle/battle/motion.c').read_text().split('void BattleMotion_ReturnToSpot(', 1)[1].split('\n}\n', 1)[0]
    aja = body.split('ENEMY_ROW_AJA', 1)[1].split('}', 1)[0]
    assert 'POSE_LEAP' in aja and 'Actor_SelectAnimationFar(actor, POSE_STANDING)' in aja


def test_attack_frames_meet_the_floor():
    """The draw offset brings every attack frame's lowest row to the idle's."""
    import subprocess, tempfile
    from PIL import Image
    sheet = Image.open(SRC / 'graphics/monster/aja.png')

    def lowest(n):
        a = sheet.crop((0, n * 64, 64, n * 64 + 64)).tobytes()
        return max(y for y in range(64) if any(a[y * 64:(y + 1) * 64]))
    code = '''#include <stdio.h>
typedef unsigned int u32;
typedef int s32;
#include "ashfall_rear_facing.h"
int main(void) { int n; for (n = 0; n < 34; n++) printf("%d\\n", (int)AshfallAjaGroundOffsetY(493 | 0x3000, n));
  return AshfallAjaGroundOffsetY(484, 2) != 0; }'''
    with tempfile.TemporaryDirectory() as d:
        src, exe = Path(d) / 't.c', Path(d) / 't'
        src.write_text(code)
        subprocess.run(['cc', '-std=gnu89', '-I', str(SRC / 'field/field'), str(src), '-o', str(exe)], check=True)
        offsets = [int(v) for v in subprocess.run([str(exe)], check=True, capture_output=True, text=True).stdout.split()]
    idle = lowest(0)
    for n in (2, 4, 28, 30, 32):
        assert lowest(n) + offsets[n] == idle, n
    assert all(offsets[n] == 0 for n in [0, 6, 8] + list(range(10, 27, 2)))


def test_run_and_strike_face_like_heart():
    """Heart's dash and strike face right; Aja's are drawn facing left, so the
    battle mirrors exactly those two frames (and the rear frame standing for 4)."""
    head = (SRC / 'field/field/ashfall_rear_facing.h').read_text()
    body = head.split('static s32 AshfallAjaMirrorsLeap(', 1)[1].split('}', 1)[0]
    assert '493' in body and 'frameBase == 2 || frameBase == 4' in body
    draw = (SRC / 'field/field/sprite_draw.c').read_text()
    assert 'AshfallAjaMirrorsLeap(layer->animationId, layer->frameBase))\n      facing ^= 0x80;' in draw
