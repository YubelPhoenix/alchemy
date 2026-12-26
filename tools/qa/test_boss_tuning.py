"""Campaign boss tables and live C selectors. Host tests only."""
import re
import sys
from pathlib import Path

from test_pass295_continuity import run_c

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/battleforge'))
import battleforge as bf

TBS = ROOT / 'games/tbs'
BATTLE = TBS / 'src/battle/battle'
AI = (BATTLE / 'boss_ai.c').read_text()
ENEMY = (BATTLE / 'enemy_ai.c').read_text()
HEADER = (TBS / 'include/heart_campaign.h').read_text()


def section(source, start, end):
    i = source.index(start)
    return source[i:source.index(end, i)]


def test_campaign_tables():
    data = bf.load()
    abilities = bf.parse_array(TBS / 'src/game/abilities.c', 'gAbilityDefinitions')
    ids = {key: int(value, 0) for key, value in re.findall(
        r'(ABILITY_\w+)\s*=\s*(0x\w+|\d+)', (TBS / 'include/ability_ids.h').read_text())}
    rows = {}
    for i in (169, 170, 186, 187, 188, 189, 191, 192, 193, 194, 200,
              206, 208, 209, 210, 212, 215, 217, 218, 219):
        entry = data['enemies'][i]['fields']
        moves = [ids.get(x, x) for x in entry['abilities']]
        rows[i] = moves
        assert len(moves) == 8 and len(set(moves)) >= 6, i
        for move in moves:
            action = abilities[move]['fields']
            assert 'ABILITY_USABLE_IN_BATTLE' in action['flags'], (i, move)
            assert action.get('ppCost', 0) <= entry.get('pp', 0), (i, move)
    for i in (186, 192, 200, 208, 209, 217, 218, 219):
        assert len(set(rows[i])) == 8, (i, rows[i])
    for i, slot in ((169, 2), (189, 0), (191, 1), (192, 0), (215, 3)):
        assert rows[i][slot] == ids['ABILITY_ATTACK']
    assert rows[189][2:4] == rows[189][6:] == [490, 35]
    assert rows[200][5:7] == [507, ids['ABILITY_VEYRA_LAST_LIGHT']]
    assert data['formations'][346]['fields']['memberIds'] == [118, 116]
    assert data['enemies'][118]['fields']['hp'] == 145


def test_guard_and_moth_choices():
    run_c(HEADER + """
#include <assert.h>
typedef int s32;
typedef unsigned u32;
#define ENEMY_ID_FIRST 8
struct Unit { int id, hp, hpMax, aiActionIndex; };
struct BossPartyView { int buffed; };
static int rolls[2], cursor, support;
static int Battle_RandomFar(void) { return rolls[cursor++ & 1]; }
static void BossAI_GuardSide(int *hurt, int *plain, int mode) {
  *hurt = support & 1;
  *plain = support & 2;
}
static void BossAI_ViewParty(struct BossPartyView *view) { view->buffed = support; }
""" + section(AI, 'enum GuardSlot', 'STATIC_ASSERT((GUARD_WAIT_BITS')
          + section(AI, 'enum MothSlot', 'STATIC_ASSERT(((MOTH_LIT_BITS')
          + section(AI, 'static s32 BossAI_GuardChooseSlot', '/// Whom a guard')
          + section(AI, 'static s32 BossAI_MothChooseSlot', '/// The dive') + """
int main(void) {
  struct Unit unit = {0, 49, 100, 0};
  for (int row = 217; row <= 219; ++row) {
    unit.id = ENEMY_ID_FIRST + row;
    int seen = 0;
    assert(BossAI_GuardChooseSlot(&unit, 0) == GUARD_ATTACK);
    for (int wait = 0; wait < 2; ++wait) {
      unit.aiActionIndex = wait << GUARD_WAIT_SHIFT(1);
      for (support = 0; support < 4; ++support)
        for (rolls[0] = 0; rolls[0] < 256; ++rolls[0])
          for (rolls[1] = 0; rolls[1] < 256; ++rolls[1]) {
            int slot = BossAI_GuardChooseSlot(&unit, 1);
            assert(slot >= 0 && slot < 8);
            seen |= 1 << slot;
          }
    }
    assert(seen == 255);
  }
  cursor = support = 0;
  unit.aiActionIndex = 0;
  int seen = 0;
  for (rolls[1] = 0; rolls[1] < 256; ++rolls[1])
    seen |= 1 << BossAI_MothChooseSlot(&unit, 1);
  assert((seen & 112) == 112);
  rolls[0] = rolls[1] = 0;
  unit.aiActionIndex = MOTH_LIT_BITS;
  assert(BossAI_MothChooseSlot(&unit, 1) == MOTH_LAMP_DIVE);
  support = 1;
  assert(BossAI_MothChooseSlot(&unit, 1) == MOTH_LIGHTS_OUT);
  assert(BossAI_MothChooseSlot(&unit, 0) == MOTH_ATTACK);
}
""")


def test_committed_defense_and_venus():
    formation = (BATTLE / 'formation.c').read_text()
    run_c(HEADER + """
#include <assert.h>
#define ENEMY_ID_FIRST 8
#define FIRST_ENEMY_UNIT 8
#define ENEMY_MENARDI 126
#define ENEMY_ROW_SARAH 135
#define ACTION_STRATEGY_IN_ORDER 1
typedef int s32;
struct Unit { int id, level, baseHp, hpMax, hp, basePp, ppMax, pp,
              baseAttack, baseDefense, baseAgility, baseLuck; };
static struct Unit live;
static struct Unit *Unit_GetFar(int id) { assert(id == 8); return &live; }
static void Unit_CalculateFar(int id) { assert(id == 8); }
static struct Battle { int isLink, formation; } state, *gBattleWork = &state;
static void spawn(int recordId, int kind) {
  struct Battle *battle = &state;
  int memberOrEnemyIndex = 0, enemyKinds[] = {kind};
""" + section(formation, '      if (recordId == FORMATION_VENUS_PAIR', '      if (levelAdjustment') + """
}
static int commit(int id, int selection, int strategyKind) {
  struct Unit *unit = &live;
  struct Memory { unsigned selection:3; } memory = {selection}, *selectionMemory = &memory;
  unit->id = id;
""" + section(ENEMY, '        if (strategyKind == ACTION_STRATEGY_IN_ORDER', '        break;') + """
  return memory.selection;
}
int main(void) {
  live.hp = 145;
  spawn(6, 126);
  spawn(382, 140);
  spawn(346, 124);
  state.isLink = 1;
  spawn(346, 126);
  assert(live.hp == 145);
  state.isLink = 0;
  spawn(346, 126);
  assert(live.hp == 2600 && live.level == 38 && live.pp == 230);
  assert(commit(126, 5, 1) == 5);
  state.formation = 346;
  assert(commit(126, 5, 1) == 6);
  assert(commit(8 + ENEMY_ROW_SWORDSWOMAN, 5, 1) == 6);
  assert(commit(8 + ENEMY_ROW_GAOL_CAPTAIN, 7, 1) == 0);
  assert(commit(8 + ENEMY_ROW_NYTHERA_SENTINEL, 2, 1) == 3);
  assert(commit(8 + ENEMY_ROW_AJA_KALAY, 1, 1) == 2);
  assert(commit(8 + ENEMY_ROW_SARAH, 5, 0) == 5);
}
""")
