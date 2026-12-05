"""Source-level guard for Aja's native shared approach; not a playback test."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[2] / 'games/tbs'


def test_aja_grounded_shared_approach():
    body = (ROOT / 'src/battle/battle/motion.c').read_text().split('void BattleMotion_ApproachTarget(', 1)[1].split('void BattleMotion_RestartLeap(', 1)[0]
    assert 's32 percent = 75;' in body
    assert 's32 stepX = percent * dx / 100;' in body
    assert 's32 stepZ = percent * dz / 100;' in body
    assert 'gBattleCamera' not in body
    assert re.search(r'if \(Unit_GetFar\(unitId\)->id == ENEMY_ID_FIRST \+ ENEMY_ROW_AJA\)\s+initialVelocityY = 0;', body)
    assert 'actor->snapToTarget = 1;' in body
    assert 'Actor_SetMoveTargetFar(actor, x, 0, z);' in body
    assert 'speed = (speed << 8) / travelDivisor;' in body


def test_aja_only_rush_timing():
    for name, routine, old, wait in [('burst_sequence', 'BattleMotion_ApproachTargetFar', 4, 13), ('rushing_strike', 'BattleAnim_SetApproachMotion', 10, 5)]:
        src = (ROOT / f'src/battle_anim/parts/{name}.c').read_text()
        branch = src.split('if (Unit_GetFar(work->args->user)->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA)', 1)[1].split('}', 2)
        assert re.search(routine + r'\(work->args->user, work->args->targets\[0\], 15(?:, 0)?\);', branch[0])
        assert f'WaitFrames({wait});' in branch[0]
        assert re.search(routine + rf'\(work->args->user, work->args->targets\[0\], {old}(?:, 0)?\);', branch[1])
