"""Finite source/trajectory contracts for the two scoped sword users."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[2] / 'games/tbs'


def test_scoped_sword_arc():
    body = (ROOT / 'src/battle/battle/motion.c').read_text().split('void BattleMotion_ApproachTarget(', 1)[1].split('void BattleMotion_RestartLeap(', 1)[0]
    assert 'x = target->x.fixed - AJA_STRIKE_STANDOFF;' in body
    assert 'z = target->z.fixed;' in body
    assert 's32 stepX = percent * dx / 100;' in body
    assert 's32 stepZ = percent * dz / 100;' in body
    assert 'gBattleCamera' not in body
    assert 'IS_ASHFALL_SWORD_LEAP_ENEMY(Unit_GetFar(unitId)->id)' in body
    assert 'initialVelocityY = gravity * (travelDivisor - 1) / 2;' in body
    assert 'if (!aja && actor->y.fixed == 0' in body
    assert 'WaitFrames(JENNA_PREPARE_FRAMES);' in body
    assert 'AJA_PREPARE_FRAMES' not in body
    assert 'speed = (speed << 9) / (2 * travelDivisor - ramp + 1);' in body
    assert 'actor->snapToTarget = 1;' in body
    assert 'Actor_SetMoveTargetFar(actor, x, 0, z);' in body
    assert 'speed = (speed << 8) / travelDivisor;' in body
    # The native gravity update happens after the first upward frame.
    frames = 15
    for gravity, low, high in ((0xf000, 26, 27), (0xc000, 20, 22)):
        velocity = gravity * (frames - 1) // 2
        heights = [n * velocity - gravity * n * (n - 1) // 2
                   for n in range(frames + 1)]
        assert heights[0] == heights[-1] == 0
        assert all(y > 0 for y in heights[1:-1])
        assert low < max(heights) / 65536 < high


def test_scoped_effect_contact_timing():
    for name, routine, old, wait in [
        ('burst_sequence', 'BattleMotion_ApproachTargetFar', 4, '2'),
        ('rushing_strike', 'BattleAnim_SetApproachMotion', 10, 'RUSHING_STRIKE_FRAME'),
        ('annihilation', 'BattleMotion_ApproachTargetFar', 4, 'ANNIHILATION_IMPACT_FRAME'),
    ]:
        src = (ROOT / f'src/battle_anim/parts/{name}.c').read_text()
        branch = src.split('if (IS_ASHFALL_SWORD_LEAP_ENEMY(Unit_GetFar(work->args->user)->id))', 1)[1].split('}', 2)
        assert re.search(routine + r'\(work->args->user, work->args->targets\[0\],\s+ASHFALL_SWORD_LEAP_FRAMES(?:, 0)?\);', branch[0])
        assert f'WaitFrames(ASHFALL_SWORD_LEAP_FRAMES - {wait});' in branch[0]
        assert re.search(routine + rf'\(work->args->user, work->args->targets\[0\],\s*{old}(?:, 0)?\);', branch[1])


def test_scope_excludes_wraith_and_other_records():
    import subprocess, tempfile
    code = """#include <assert.h>
#include "enemy_ids.h"
int main(void) {
  int id;
  for (id = 0; id < 256; id++) {
    int expected = id == ENEMY_ID_FIRST || id == ENEMY_ID_FIRST + 92 ||
                   id == ENEMY_ID_FIRST + 168 || id == ENEMY_ID_FIRST + 183 ||
                   id == ENEMY_ID_FIRST + 185 || id == ENEMY_ID_FIRST + 186;
    assert(!!IS_ASHFALL_SWORD_LEAP_ENEMY(id) == expected);
  }
  assert(!IS_ASHFALL_SWORD_LEAP_ENEMY(ENEMY_ID_FIRST + ENEMY_ROW_VENGEFUL_WRAITH));
  return 0;
}
"""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'scope.c'; exe = Path(d) / 'scope'; p.write_text(code)
        subprocess.run(['cc', '-I', str(ROOT / 'include'), str(p), '-o', str(exe)], check=True)
        subprocess.run([str(exe)], check=True)
