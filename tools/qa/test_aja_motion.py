"""Aja retains her native sword pose timing and alignment during a real leap.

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


def test_scoped_leap_pose_sequences():
    wraith, aja, jenna = leap(491), leap(493), leap(477)
    assert wraith == [('2', '15'), ('4', '6')]
    assert aja == [('34', '14'), ('4', '7')]
    assert jenna == [('14', '15'), ('4', '6')]  # R581 native airborne pose through landing
    stage = (SRC / 'battle/battle/staging.c').read_text()
    assert stage.count('? ASHFALL_SWORD_LEAP_FRAMES') == 2


def test_stops_short_of_the_target_like_heart():
    body = (SRC / 'battle/battle/motion.c').read_text().split('void BattleMotion_ApproachTarget(', 1)[1].split('\n}\n', 1)[0]
    # no camera-relative destination (the old 32 px foreground override)
    assert 'gBattleCamera' not in body and 'eye[' not in body and '32 * 65536' not in body
    assert 'x = target->x.fixed - AJA_STRIKE_STANDOFF;' in body
    assert 'z = target->z.fixed;' in body
    assert 'initialVelocityY = gravity * (travelDivisor - 1) / 2;' in body


def test_returns_with_a_short_hop_then_idle():
    body = (SRC / 'battle/battle/motion.c').read_text().split('void BattleMotion_ReturnToSpot(', 1)[1].split('\n}\n', 1)[0]
    assert 'sprite->lastNo == SWORD_RETREAT_POSE' in body
    assert 'sprite->lastNo == POSE_LEAP' in body
    assert 'actor->y.fixed == 0' in body
    assert 'Actor_SelectAnimationFar(actor, SWORD_RETREAT_POSE)' in body
    assert 'WaitFrames(ASHFALL_SWORD_LEAP_FRAMES + SWORD_LANDING_FRAMES + 1)' in body
    staging = (SRC / 'battle/battle/staging.c').read_text()
    assert 'BattleMotion_ReturnToSpot(work.effect.user);\n    Actor_SelectAnimationFar(object, POSE_STANDING);' in staging
    assert 'Actor_SelectAnimationFar(actor, POSE_STANDING)' in body
    for sprite in (477, 493):
        anim = [line for line in (SRC / f'graphics/sprite/spr_{sprite}.tsv').read_text().splitlines() if line.startswith('anim')]
        assert sum(int(d) for d in re.findall(r'frame \d+ (\d+)', anim[6])) == 18
        assert anim[6].endswith('play 1')
    gravity = 0x7000
    heights = [n * gravity * (15 - n) // 2 for n in range(16)]
    assert heights[0] == heights[-1] == 0
    assert 12 <= max(heights) / 65536 < 13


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
int main(void) { int n; for (n = 0; n < 36; n++) printf("%d\\n", (int)AshfallAjaGroundOffsetY(493 | 0x3000, n));
  return AshfallAjaGroundOffsetY(484, 2) != 0; }'''
    with tempfile.TemporaryDirectory() as d:
        src, exe = Path(d) / 't.c', Path(d) / 't'
        src.write_text(code)
        subprocess.run(['cc', '-std=gnu89', '-I', str(SRC / 'field/field'), str(src), '-o', str(exe)], check=True)
        offsets = [int(v) for v in subprocess.run([str(exe)], check=True, capture_output=True, text=True).stdout.split()]
    idle = lowest(0)
    for n in (2, 4, 28, 30, 32, 34, 35):
        assert lowest(n) + offsets[n] == idle, n
    assert all(offsets[n] == 0 for n in [0, 6, 8] + list(range(10, 27, 2)))


def test_run_and_strike_face_like_heart():
    """Heart's dash and strike face right; Aja's are drawn facing left, so the
    battle mirrors exactly those two frames (and the rear frame standing for 4)."""
    head = (SRC / 'field/field/ashfall_rear_facing.h').read_text()
    body = head.split('static s32 AshfallAjaMirrorsLeap(', 1)[1].split('}', 1)[0]
    assert '493' in body and all(f'frameBase == {n}' in body for n in (2, 4, 28, 30, 32, 34))
    draw = (SRC / 'field/field/sprite_draw.c').read_text()
    assert 'AshfallAjaMirrorsLeap(layer->animationId, layer->frameBase))\n      facing ^= 0x80;' in draw


def test_aja_ground_shadow_is_independent_of_pose_offsets():
    objects = (SRC / 'battle/battle/objects.c').read_text()
    scope = objects.split('if (IS_AJA_ENEMY(Unit_GetFar(unitId)->id) &&', 1)[1]
    branch = scope.split('} else if ((spriteId = battleObject->shadow) != 0)', 1)[0]
    assert '(battleObject->resource & SPRITE_ID_MASK) == 493' in branch
    assert 'record->flags |= SPRITE_FLAG_SHADOW;' in branch
    assert 'battleObject->shadowEntry = 0;' in branch
    draw = (SRC / 'field/field/sprite_draw.c').read_text()
    assert 'SET_VECTOR(ground, point[0], 0, point[2]);' in draw
    assert 'canvas -=' not in draw


def test_aja_retreat_has_lower_arc_and_standing_landing():
    motion = (SRC / 'battle/battle/motion.c').read_text()
    assert '#define AJA_RETREAT_GRAVITY 0x4000' in motion
    assert '#define SWORD_RETREAT_GRAVITY 0x7000' in motion
    assert 'retreatGravity = aja ? AJA_RETREAT_GRAVITY : SWORD_RETREAT_GRAVITY;' in motion
    assert 'WaitFrames(ASHFALL_SWORD_LEAP_FRAMES);\n          Actor_SelectAnimationFar(actor, POSE_STANDING);' in motion
    heights = [n * 0x4000 * (15 - n) // 2 for n in range(16)]
    assert heights[0] == heights[-1] == 0
    assert max(heights) == 7 * 65536
