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
    assert aja[0] == ('2', heart[0][1]) == ('2', '15')
    # the approved turning slash and its final hold are unchanged
    assert aja[1:] == [('4', '3'), ('28', '3'), ('30', '3'), ('32', '6')]


def test_stops_short_of_the_target_like_heart():
    body = (SRC / 'battle/battle/motion.c').read_text().split('void BattleMotion_ApproachTarget(', 1)[1].split('\n}\n', 1)[0]
    assert 'ENEMY_ROW_AJA' not in body and 'gBattleCamera' not in body
    assert 's32 percent = 75;' in body


def test_returns_in_idle():
    body = (SRC / 'battle/battle/motion.c').read_text().split('void BattleMotion_ReturnToSpot(', 1)[1].split('\n}\n', 1)[0]
    aja = body.split('ENEMY_ROW_AJA', 1)[1].split('}', 1)[0]
    assert 'POSE_LEAP' in aja and 'Actor_SelectAnimationFar(actor, POSE_STANDING)' in aja
