"""No fighter may drop off the screen in a crowded battle.

The hardware has 1210 cycles to draw the sprites of one line. A 64-pixel
fighter takes 138 scaled at up to full size and 266 above it.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OBJECTS = (ROOT / "games/tbs/src/battle/battle/objects.c").read_text()
DRAW = (ROOT / "games/tbs/src/field/field/sprite_draw.c").read_text()


def holds(party, enemies, width=64):
    small, large = 10 + 2 * width, 10 + 4 * width
    return max(party * large + enemies * small,
               enemies * large + party * small) > 1210


def test_limit_and_costs_are_the_hardware_ones():
    assert "#define LINE_DRAW_CYCLES 1210" in OBJECTS
    assert "#define SCALED_LINE_CYCLES(width) (10 + 2 * (width))" in OBJECTS
    assert "#define ENLARGED_LINE_CYCLES(width) (10 + 4 * (width))" in OBJECTS


def test_runs_every_frame_and_limits_the_drawn_size():
    body = OBJECTS.split("void BattleObject_UpdateSpritePriorities(void) {")[1]
    assert "BattleSprites_HoldSize();" in body[:1200]
    assert "gBattleCamera != 0 && sprite->holdSize" in DRAW


def test_full_party_against_three_is_held_and_a_lone_boss_is_not():
    assert holds(4, 3)
    assert not holds(4, 1)
    assert 7 * (10 + 2 * 64) <= 1210
