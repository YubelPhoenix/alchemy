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
    assert 'IS_AJA_ENEMY(Unit_GetFar(plan->unitId)->id)' in branch
    assert set(re.findall(r'plan->abilityId == (0x[0-9a-f]+)', branch)) == {'0x1c8', '0x1d4', '0x1d7'}
    assert '(mode & CAST_ENEMY)' in branch
    assert 'POSE_STANDING' in branch.split('} else {', 1)[0]
    assert 'POSE_CAST' not in branch.split('} else {', 1)[0]
    assert 'POSE_CAST' in branch.split('} else {', 1)[1]
    approach = (ROOT / 'battle_anim/parts/projectiles.c').read_text().split('void BattleAnim_SetApproachMotion(', 1)[1]
    assert 'IS_ASHFALL_SWORD_LEAP_ENEMY(Unit_GetFar(id)->id)' in approach
    assert 'BattleMotion_ApproachTargetFar(id, targetId, frames, 0);' in approach


def test_xian_swift_strike_uses_resistance_opening():
    """Compile the live targeting branch with native-shaped host doubles."""
    from test_pass295_continuity import run_c

    source = (ROOT / 'battle/battle/boss_ai.c').read_text()
    branch = source.split('  // Xian Aja tests whether', 1)[1]
    branch = branch[branch.index('  if ((user->id'):branch.index('  // The chief joins')]
    run_c('''#include <assert.h>
typedef int s32;
enum { ENEMY_ID_FIRST=8, ENEMY_ROW_AJA_XIAN=183, ENEMY_ROW_AJA_KALAY=186, ALLY_MAX=7,
       ABILITY_TARGET_FOES=1, ELEMENT_JUPITER=3,
       ABILITY_FORMULA_MASK=15, ABILITY_FORMULA_ATTACK=3,
       ABILITY_EFFECT_TRIPLE_BLOW_1_IN_4=23, BOSS_AIM_STOCK=-1 };
struct Unit { int id, hp, resistanceStage, defendLevel; };
struct AbilityDefinition { int targetMode, range, element, flags, effect; };
static struct Unit units[129];
static struct Unit *Unit_GetFar(int i) { return &units[i]; }
static int choose(int userId, struct AbilityDefinition *action,
                  const int *unitIds, int count) {
  struct Unit *user = Unit_GetFar(userId);
  int i;
''' + branch + '''  return BOSS_AIM_STOCK;
}
int main(void) {
  struct AbilityDefinition swift = {1, 1, 3, 3, 23};
  int ids[] = {0, 1, 2, 3};
  units[128].id = 191;
  for (int i = 0; i < 4; ++i) units[i].hp = 100;
  assert(choose(128, &swift, ids, 4) == -1);
  units[1].resistanceStage = -2;
  units[2].resistanceStage = -4;
  assert(choose(128, &swift, ids, 4) == 2);
  units[2].defendLevel = 1;
  assert(choose(128, &swift, ids, 4) == 2);
  units[2].hp = 0;
  assert(choose(128, &swift, ids, 4) == 1);
  units[1].resistanceStage = 0;
  assert(choose(128, &swift, ids, 4) == -1);
  units[2].hp = 100;
  assert(choose(128, &swift, ids, 2) == -1);
  swift.range = 2;
  assert(choose(128, &swift, ids, 4) == -1);
  swift.range = 1; swift.element = 0;
  assert(choose(128, &swift, ids, 4) == -1);
  swift.element = 3; swift.effect = 0;
  assert(choose(128, &swift, ids, 4) == -1);
  swift.effect = 23; units[128].id = 176;
  assert(choose(128, &swift, ids, 4) == -1);
  return 0;
}''')
    defs = (ROOT / 'game/abilities.c').read_text().split('gAbilityDefinitions[] = {', 1)[1]
    definitions = re.findall(r'// ([^\n]+)\s*\n\s*\{([^{}]*)\}', defs)
    assert definitions[0xe8][0] == 'Cyclone Slash'
    assert 'ABILITY_EFFECT_RESISTANCE_DOWN_2' in definitions[0xe8][1]
    assert definitions[0x1d7][0] == 'Swift Strike'
    assert 'ABILITY_EFFECT_TRIPLE_BLOW_1_IN_4' in definitions[0x1d7][1]
