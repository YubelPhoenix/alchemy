"""Eight distinct existing zero-PP actions, with Aja-only physical staging."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'games/tbs/src'
MOVES = [(1, 'Attack'), (0xd2, 'Terra Strike'), (0xe8, 'Cyclone Slash'),
         (0xe1, 'Barrage'), (0x1c8, 'Brute Force'), (0x1d4, 'Onslaught'),
         (0x1d7, 'Swift Strike'), (0x1fb, 'Stand Ready')]


def test_aja_stock_melee_only():
    row = (ROOT / 'game/enemies.c').read_text().split('// Row 168: Aja,', 1)[1].split('// Row 169:', 1)[0]
    moves = re.search(r'\.abilities\s*=\s*\{([^}]+)\}', row).group(1).split(',')
    ids = [1 if x.strip() == 'ABILITY_ATTACK' else int(x, 0) for x in moves]
    assert ids == [i for i, _ in MOVES]
    assert len(set(ids)) == 8
    assert '.actionStrategy = ACTION_STRATEGY_EVEN' in row
    assert '.pp = 0,' in row
    src = (ROOT / 'game/abilities.c').read_text().split('gAbilityDefinitions[] = {', 1)[1]
    defs = re.findall(r'// ([^\n]+)\s*\n\s*\{([^{}]*)\}', src)
    stages = (ROOT / 'battle/ability_staging.c').read_text().split('gAbilityStaging[] = {', 1)[1].split('};', 1)[0]
    rows = re.findall(r'^\s*([^,\n]+),\s*// ([^\n]+)', stages, re.M)
    for i, name in MOVES:
        actual, body = defs[i]
        assert actual == name
        assert not re.search(r'\.ppCost\s*=\s*[1-9]', body)
        if i in (0xd2, 0xe8, 0xe1):
            assert rows[i] == ('STAGING_ATTACK', name)
            assert 'ABILITY_FORMULA_ATTACK' in body
        elif i in (0x1c8, 0x1d4, 0x1d7):
            assert rows[i] == ('0', name)
            assert 'ABILITY_FORMULA_ATTACK' in body
        elif i == 0x1fb:
            assert 'ABILITY_EFFECT_DEFEND' in body
            assert 'ABILITY_TARGET_SELF' in body


def test_aja_rushes_skip_only_their_cast_prelude():
    stage = (ROOT / 'battle/battle/staging.c').read_text()
    branch = stage.split('/* Aja\'s three stock rush/burst techniques', 1)[1].split('if (plan->targetIds[0]', 1)[0]
    assert 'Unit_GetFar(plan->unitId)->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA' in branch
    assert set(re.findall(r'plan->abilityId == (0x[0-9a-f]+)', branch)) == {'0x1c8', '0x1d4', '0x1d7'}
    assert '(mode & CAST_ENEMY)' in branch
    assert 'POSE_STANDING' in branch.split('} else {', 1)[0]
    assert 'POSE_CAST' not in branch.split('} else {', 1)[0]
    assert 'POSE_CAST' in branch.split('} else {', 1)[1]
    approach = (ROOT / 'battle_anim/parts/projectiles.c').read_text().split('void BattleAnim_SetApproachMotion(', 1)[1]
    assert 'Unit_GetFar(id)->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA' in approach
    assert 'BattleMotion_ApproachTargetFar(id, targetId, frames, 0);' in approach
