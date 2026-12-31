/// @file
/// Tactical choices for the optional super bosses (Ashfall). Each boss has its
/// own switch, so one can be turned off without touching the others.
///
/// The rules every boss follows:
///  - A chooser only reads the battle. What a boss did is recorded by
///    BossAI_NoteTurn after its turn was really staged, so a move that was
///    refused, or a turn that failed, changes nothing.
///  - A boss's memory is bits 4..29 of its Unit.aiActionIndex; bits 0..3 are
///    the stock action cycle's and 30..31 Ash Jenna's rush (AI_RUSH,
///    AI_PUNISHED), which nothing here touches.
///  - The per-round bits are cleared by BossAI_BeginRound, once a round.
// Its own object, in the open end of the ROM: the battle's bank is full.

#include "../battle_internal.h"
#include "sarah_stage.h"
#include "heart_campaign.h"

/// Set a switch to 0 to give that boss back the stock AI.
#define BOSS_AI_KEGARE 1
#define BOSS_AI_ASH_JENNA 1
#define BOSS_AI_HEART 1

/// Unit.aiActionIndex bits no boss may use: the stock action cycle's
/// (BattleAIState) and Ash Jenna's rush flags (AI_PUNISHED, AI_RUSH).
#define BOSS_RESERVED_BITS (0xfu | AI_PUNISHED | AI_RUSH)
/// Every boss records the party place it last aimed at, plus one (0 none),
/// in bits 28..26.
#define BOSS_LAST_AIM_SHIFT 26
#define BOSS_LAST_AIM_BITS (7u << BOSS_LAST_AIM_SHIFT)

/// The unit of the enemy in row `row` of enemies.c, or 0 when it is not in
/// this battle.
static struct Unit *BossAI_FindRow(s32 row) {
  s32 index;
  s32 unitId;
  struct Unit *unit;
  s32 id = ENEMY_ID_FIRST + row;
  s32 alias = id;
  if (row == ENEMY_ROW_MYSTERY_LEADER)
    alias = ENEMY_ID_FIRST + ENEMY_ROW_MYSTERY_CAMPAIGN;
  else if (row == ENEMY_ROW_HEART)
    alias = ENEMY_ID_FIRST + 165;

  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END;
       index++) {
    unitId = gBattleWork->enemyIds[index];
    if (unitId == BATTLE_UNIT_REMOVED)
      continue;
    unit = Unit_GetFar(unitId);
    if (unit->id == id || unit->id == alias)
      return unit;
  }
  return 0;
}

// ---------------------------------------------------------------------------
// Bosses that learn (Ashfall, 24 December 2026): a trick works on a boss once.
// Every enemy with BOSS_LEARN_HP or more:
//  - takes less from each summon that follows another (one a round is always
//    whole), so four heroes' Djinn can't be poured out at once;
//  - shakes off sleep, stun, charm, confusion and seals for a while after one
//    has held it;
//  - sees through Total Defense used round after round;
//  - can't go from above half its HP to nothing in one round, once a battle.
// ---------------------------------------------------------------------------
/// Percent of its damage a summon does, by the summons before it.
static const u8 sBossSummonShare[] = {100, 65, 45, 35, 30, 25};

s32 BossLearn_SummonDamage(struct Unit *boss, s32 amount) {
  s32 taken;

  if (!IS_LEARNING_BOSS(boss) || gBattleWork->isLink != 0)
    return amount;
  taken = BOSS_SUMMONS(boss);
  if (taken > 5)
    taken = 5;
  if (BOSS_SUMMONS(boss) < 9)
    BOSS_SUMMONS(boss)++;
  return amount * sBossSummonShare[taken] / 100;
}

/// The damage a boss takes at `hp`, held back once a battle when a single
/// round would take it from above half to nothing: the blow that would have
/// felled it, or nearly, leaves a fifth, and what follows in that round
/// glances off and can't fell it.
s32 BossLearn_HoldOn(struct Unit *boss, s32 hp, s32 amount) {
  s32 left;

  if (!IS_LEARNING_BOSS(boss) || gBattleWork->isLink != 0 || amount <= 0 ||
      (BOSS_WIND(boss) & (BOSS_STOOD_TALL | BOSS_WIND_SPENT)) != BOSS_STOOD_TALL)
    return amount;
  left = boss->hpMax / 5;
  if (BOSS_WIND(boss) & BOSS_HELD_ON) {
    amount = amount / 8 + 1;
    return amount >= hp ? hp - 1 : amount;
  }
  if (hp - amount >= left)
    return amount;
  BOSS_WIND(boss) |= BOSS_HELD_ON;
  return hp > left ? hp - left : 1;
}

/// One replacement per escort while its commander is still standing.
/// Use the same unit slot so formations cannot grow past their sprite budget.
s32 BossLearn_Relief(struct Unit *unit) {
  struct Unit *leader;
  if (unit->id != ENEMY_ID_FIRST + ENEMY_ROW_DRILL_KEEPER ||
      (BOSS_WIND(unit) & BOSS_RELIEVED))
    return 0;
  leader = BossAI_FindRow(ENEMY_ROW_DRESK);
  if (leader == 0 || leader->hp <= 0)
    return 0;
  BOSS_WIND(unit) |= BOSS_RELIEVED;
  return unit->hpMax * 7 / 10;
}

/// How many places beside Corvus he can fill now: none while two wardens
/// stand, once six have answered, or the round after he last called.
s32 BossAI_CorvusPlaces(struct Unit *unit) {
  s32 index, places = 2;

  if (unit->id != ENEMY_ID_FIRST + ENEMY_ROW_CORVUS)
    return 0;
  if (BOSS_WIND(unit) & BOSS_CALLED)
    return 0;
  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++) {
    if (gBattleWork->enemyIds[index] == BATTLE_UNIT_REMOVED)
      continue;
    if (Unit_GetFar(gBattleWork->enemyIds[index])->id == ENEMY_ID_FIRST + ENEMY_ROW_SALT_WARDEN &&
        Unit_GetFar(gBattleWork->enemyIds[index])->hp > 0)
      places--;
  }
  if (places > CORVUS_WARDENS_MAX - BOSS_WARDENS(unit))
    places = CORVUS_WARDENS_MAX - BOSS_WARDENS(unit);
  return places > 0 ? places : 0;
}

/// What Total Defense divides damage by: a tenth gets through at first, a
/// quarter the second round running, then half.
s32 BossLearn_GuardDivisor(void) {
  s32 index, unitId, rounds = 0;

  if (gBattleWork->isLink == 0) {
    for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++) {
      struct Unit *unit;

      unitId = gBattleWork->enemyIds[index];
      if (unitId == BATTLE_UNIT_REMOVED)
        continue;
      unit = Unit_GetFar(unitId);
      if (IS_LEARNING_BOSS(unit) && unit->hp != 0) {
        rounds = BOSS_GUARDS(unit) & ~BOSS_GUARD_NOW;
        BOSS_GUARDS(unit) |= BOSS_GUARD_NOW;
        break;
      }
    }
  }
  return rounds == 0 ? 10 : rounds == 1 ? 4 : 2;
}

static void BossLearn_BeginRound(void) {
  s32 index, unitId;

  if (gBattleWork->isLink != 0)
    return;
  // The battle's luck ran in one fixed order from power-on; the moment the
  // round's orders were given now has a part in it.
  gBattleRandomSeed ^= gFrameCount * 0x9e3779b1U;
  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++) {
    struct Unit *unit;

    unitId = gBattleWork->enemyIds[index];
    if (unitId == BATTLE_UNIT_REMOVED)
      continue;
    unit = Unit_GetFar(unitId);
    if (!IS_LEARNING_BOSS(unit))
      continue;
    if (BOSS_SUMMONS(unit) != 0)
      BOSS_SUMMONS(unit)--;
    if (BOSS_WARY(unit) != 0)
      BOSS_WARY(unit)--;
    if (BossHelp_Row(unit) >= 0)
      BOSS_WIND(unit) &= BOSS_WIND(unit) & BOSS_CALLED_NOW ? ~BOSS_CALLED_NOW : ~BOSS_CALLED;
    if (BOSS_WIND(unit) & BOSS_HELD_ON)
      BOSS_WIND(unit) = BOSS_WIND_SPENT | (BOSS_WIND(unit) & ~7);
    BOSS_WIND(unit) &= ~BOSS_STOOD_TALL;
    if (unit->hp > unit->hpMax / 2)
      BOSS_WIND(unit) |= BOSS_STOOD_TALL;
    if (BOSS_GUARDS(unit) & BOSS_GUARD_NOW) {
      BOSS_GUARDS(unit) &= ~BOSS_GUARD_NOW;
      if (BOSS_GUARDS(unit) < 2)
        BOSS_GUARDS(unit)++;
    } else if (BOSS_GUARDS(unit) != 0)
      BOSS_GUARDS(unit)--;
  }
}

/// Where the enemy's staged request sits in its action list, or -1 when it is
/// not a move of its list. A plain Attack is looked up as ABILITY_ATTACK.
static s32 BossAI_RequestSlot(struct Unit *unit, struct BattleAction *request) {
  struct EnemyDefinition *enemy =
      (struct EnemyDefinition *)Enemy_GetDefinitionFar(UNIT_KIND(unit));
  s32 abilityId = request->parameter;
  s32 slot;

  if (request->command == COMMAND_ATTACK)
    abilityId = ABILITY_ATTACK;
  else if (request->command != COMMAND_ENEMY_ABILITY &&
           request->command != COMMAND_PSYNERGY)
    return -1;
  for (slot = 0; slot < 8; slot++) {
    if (enemy->abilities[slot] == abilityId)
      return slot;
  }
  return -1;
}

/// Kegare's eight attacks and status effects, matching enemies.c.
enum KegareSlot {
  KEGARE_FREEZE_PRISM = 0,
  KEGARE_ICE_BLESSING = 1,
  KEGARE_STORM_BLESSING = 2,
  KEGARE_ANNIHILATION = 3,
  KEGARE_DEMON_NIGHT = 4,
  KEGARE_PSY_DRAIN = 5,
  KEGARE_BIND = 6,
  KEGARE_PURE_PLY = 7
};

// Bits 18-19 count successful healing turns separately for each boss.
#define ARENA_HEAL_COUNT_SHIFT 18
#define ARENA_CAN_HEAL(m) ((((m) >> ARENA_HEAL_COUNT_SHIFT) & 3) < 2)
/// The old heavy-attack streak was recorded but never used to choose a move.
#define KEGARE_HEAL_WAIT_SHIFT 10
#define KEGARE_ANNIHILATION_THIS_ROUND_BIT (1u << 13)
#define KEGARE_DRAIN_USED_BIT (1u << 14)
#define KEGARE_BIND_USED_BIT (1u << 15)
#define KEGARE_BITS ((7u << KEGARE_HEAL_WAIT_SHIFT) | \
                     KEGARE_ANNIHILATION_THIS_ROUND_BIT | \
                     KEGARE_DRAIN_USED_BIT | KEGARE_BIND_USED_BIT)
STATIC_ASSERT((KEGARE_BITS & BOSS_RESERVED_BITS) == 0);
STATIC_ASSERT((KEGARE_BITS & BOSS_LAST_AIM_BITS) == 0);
/// She may heal (Pure Ply) only below this
/// percent of her HP, and then not again for this many of her actions after a
/// heal that was really cast.
#define KEGARE_HEAL_BELOW_PERCENT 40
#define KEGARE_HEAL_WAIT 3
/// Out of 256: how often a turn of hers is Annihilation when one is allowed.
#define KEGARE_ANNIHILATION_CHANCE 48
/// Out of 256: how often she keeps the stock choice instead of her own plan.
#define KEGARE_MISTAKE_CHANCE 51
/// Out of 256: how often she aims at the member who is most open.
#define KEGARE_AIM_CHANCE 102

/// A party member Kegare can exploit: HP under half, Defense lowered (the
/// member's own, by anyone), or unable to act. Nobody who is down counts.
static s32 BossAI_MemberIsOpen(struct Unit *member) {
  return member->hp != 0 &&
         (member->hp * 2 < member->hpMax || member->defenseStage < 0 ||
          member->sleep != 0 || member->stun != 0);
}

/// Start Kegare's round; cooldown is already counted by staged actions.
static void BossAI_KegareBeginRound(void) {
#if BOSS_AI_KEGARE
  struct Unit *kegare = BossAI_FindRow(ENEMY_ROW_KEGARE);
  if (kegare != 0)
    kegare->aiActionIndex &= ~(KEGARE_ANNIHILATION_THIS_ROUND_BIT |
                               KEGARE_DRAIN_USED_BIT | KEGARE_BIND_USED_BIT);
#endif
}

/// Only staged actions affect Kegare's healing and once-a-round limits.
static void BossAI_KegareNoteTurn(struct BattleAction *request, s32 result) {
#if BOSS_AI_KEGARE
  struct Unit *unit;
  u32 memory;
  u32 wait;
  s32 slot;

  if (result != 0 || request->unitId == BATTLE_UNIT_LIST_END)
    return;
  unit = Unit_GetFar(request->unitId);
  if (unit->id != ENEMY_ID_FIRST + ENEMY_ROW_KEGARE)
    return;
  slot = BossAI_RequestSlot(unit, request);
  if (slot < 0)
    return;
  memory = unit->aiActionIndex;
  wait = (memory >> KEGARE_HEAL_WAIT_SHIFT) & 7;
  if (wait != 0)
    wait--;
  if (slot == KEGARE_PURE_PLY) {
    memory += 1u << ARENA_HEAL_COUNT_SHIFT;
    wait = KEGARE_HEAL_WAIT;
  }
  if (slot == KEGARE_ANNIHILATION)
    memory |= KEGARE_ANNIHILATION_THIS_ROUND_BIT;
  if (slot == KEGARE_PSY_DRAIN)
    memory |= KEGARE_DRAIN_USED_BIT;
  if (slot == KEGARE_BIND)
    memory |= KEGARE_BIND_USED_BIT;
  memory &= ~((7u << KEGARE_HEAL_WAIT_SHIFT) | BOSS_LAST_AIM_BITS);
  memory |= wait << KEGARE_HEAL_WAIT_SHIFT;
  if ((request->target & 0x180) == 0x100)
    memory |= (u32)(((request->target & 7) + 1) & 7)
              << BOSS_LAST_AIM_SHIFT;
  unit->aiActionIndex = memory;
#endif
}

/// Keep Pure Ply at critical HP, but break stalling with early offense.
static s32 BossAI_KegareChooseSlot(struct Unit *unit, s32 slot, s32 firstPick) {
#if BOSS_AI_KEGARE
  static const u8 pressure[4] = {KEGARE_FREEZE_PRISM, KEGARE_ICE_BLESSING,
                                 KEGARE_STORM_BLESSING, KEGARE_DEMON_NIGHT};
  u32 memory = unit->aiActionIndex;
  s32 roll = Battle_RandomFar() & 0xff;
  s32 roll2 = Battle_RandomFar() & 0xff;
  s32 mayHeal = ARENA_CAN_HEAL(memory) && ((memory >> KEGARE_HEAL_WAIT_SHIFT) & 7) == 0 &&
                unit->hp * 100 < unit->hpMax * KEGARE_HEAL_BELOW_PERCENT;
  if (firstPick) {
    if (mayHeal && (unit->hp * 100 < unit->hpMax * 35 || roll2 < 116))
      slot = KEGARE_PURE_PLY;
    else if ((memory & KEGARE_ANNIHILATION_THIS_ROUND_BIT) == 0 &&
             roll < KEGARE_ANNIHILATION_CHANCE)
      slot = KEGARE_ANNIHILATION;
    else if ((memory & KEGARE_DRAIN_USED_BIT) == 0 && roll2 < 24)
      slot = KEGARE_PSY_DRAIN;
    else if ((memory & KEGARE_BIND_USED_BIT) == 0 && roll2 < 48)
      slot = KEGARE_BIND;
    else
      slot = pressure[roll2 & 3];
  }
  if (slot == KEGARE_PURE_PLY && !mayHeal)
    slot = KEGARE_ICE_BLESSING;
  else if (slot == KEGARE_ANNIHILATION &&
           (memory & KEGARE_ANNIHILATION_THIS_ROUND_BIT))
    slot = KEGARE_STORM_BLESSING;
  else if (slot == KEGARE_PSY_DRAIN && (memory & KEGARE_DRAIN_USED_BIT))
    slot = KEGARE_ICE_BLESSING;
  else if (slot == KEGARE_BIND && (memory & KEGARE_BIND_USED_BIT))
    slot = KEGARE_DEMON_NIGHT;
#endif
  return slot;
}

/// Kegare's aim at foes: some of the time she goes for the most open of the
/// members her move can reach (low HP, low Mercury resistance, lowered
/// Defense), leaves one who is guarding alone, and never aims at the member
/// she aimed at last when another is there. Otherwise the stock random pick.
/// Returns the index in unitIds to aim at, or -1 for the stock pick. Only
/// reads the battle.
static s32 BossAI_KegareChooseTarget(const s32 *unitIds,
                                     const s32 *targetPositions, s32 count,
                                     s32 userId) {
#if BOSS_AI_KEGARE
  struct Unit *user = Unit_GetFar(userId);
  struct Unit *member;
  s32 last;
  s32 index;
  s32 best = -1;
  s32 bestScore = -10000;
  s32 score;

  if (user->id != ENEMY_ID_FIRST + ENEMY_ROW_KEGARE || userId <= ALLY_MAX)
    return -1;
  if ((Battle_RandomFar() & 0xff) >= KEGARE_AIM_CHANCE)
    return -1;
  last = (s32)((user->aiActionIndex >> BOSS_LAST_AIM_SHIFT) & 7) - 1;
  for (index = 0; index < count; index++) {
    member = Unit_GetFar(unitIds[index]);
    if (member->hp == 0 || member->hpMax <= 0)
      continue;
    if (count > 1 && last >= 0 && (targetPositions[index] & 7) == last)
      continue;
    score = 1000 - (member->hp * 1000) / member->hpMax;
    score += (100 - member->element[ELEMENT_MERCURY].resistance) * 2;
    if (member->defenseStage < 0)
      score += 200;
    if (member->defendLevel != 0)
      score -= 600;
    if (score > bestScore) {
      bestScore = score;
      best = index;
    }
  }
  return best;
#else
  return -1;
#endif
}

/// What a boss can see of the party at the start of a round, which is the
/// result of everything that has already happened.
struct BossPartyView {
  s32 alive;       ///< members not down
  s32 down;        ///< members down
  s32 unavailable; ///< members down, asleep or stunned
  s32 haunted;     ///< living members with an evil spirit on them
  s32 buffed;      ///< living members with a raised Attack, Defense or
                   ///< Resistance stage
  s32 pp;          ///< combined PP of living party members
  s32 sealed;      ///< living party members with Psynergy sealed
  s32 hp;          ///< all members' HP
  s32 hpMax;       ///< all members' maximum HP
};

/// Fills a view of the party from the battle's lists and units.
static void BossAI_ViewParty(struct BossPartyView *view) {
  struct BattleWork *work = gBattleWork;
  struct Unit *member;
  s32 index;

  view->alive = view->down = view->unavailable = view->haunted = 0;
  view->buffed = view->pp = view->sealed = view->hp = view->hpMax = 0;
  for (index = 0; work->partyUnits[index] != BATTLE_UNIT_LIST_END; index++) {
    if (work->partyUnits[index] == BATTLE_UNIT_REMOVED)
      continue;
    member = Unit_GetFar(work->partyUnits[index]);
    view->hp += member->hp;
    view->hpMax += member->hpMax;
    if (member->hp == 0) {
      view->down++;
      view->unavailable++;
      continue;
    }
    view->alive++;
    view->pp += member->pp;
    if (member->psySeal != 0)
      view->sealed++;
    if (member->sleep != 0 || member->stun != 0)
      view->unavailable++;
    if (member->haunt != 0)
      view->haunted++;
    if (member->attackStage > 0 || member->defenseStage > 0 ||
        member->resistanceStage > 0)
      view->buffed++;
  }
}

/// Aims away from the party place the boss aimed at last, when it has a
/// choice: one of the other candidates, at random. Returns the index, or
/// BOSS_AIM_STOCK when there is nothing to avoid.
static s32 BossAI_AimAwayFromLast(struct Unit *user, const s32 *targetPositions,
                                  s32 count) {
  s32 last = (s32)((user->aiActionIndex >> BOSS_LAST_AIM_SHIFT) & 7) - 1;
  s32 others[6];
  s32 otherCount = 0;
  s32 index;

  if (last < 0 || count < 2)
    return BOSS_AIM_STOCK;
  for (index = 0; index < count && otherCount < 6; index++) {
    if ((targetPositions[index] & 7) != last)
      others[otherCount++] = index;
  }
  if (otherCount == 0)
    return BOSS_AIM_STOCK;
  return others[(Random16() * otherCount) >> 16];
}

/// Select the living party member with the most PP. Bind skips sealed targets.
static s32 BossAI_AimAtPp(const s32 *unitIds, s32 count, s32 unsealed) {
  s32 index;
  s32 best = BOSS_AIM_STOCK;
  s32 value = 0;
  for (index = 0; index < count; index++) {
    struct Unit *member = Unit_GetFar(unitIds[index]);
    if (member->hp == 0 || member->pp <= 0 ||
        (unsealed && member->psySeal != 0))
      continue;
    if (member->pp > value) {
      value = member->pp;
      best = index;
    }
  }
  return best;
}

/// Records the party place a boss just aimed at, for the next aim.
static u32 BossAI_RememberAim(u32 memory, struct BattleAction *request) {
  memory &= ~BOSS_LAST_AIM_BITS;
  if ((request->target & 0x180) == 0x100)
    memory |= (u32)(((request->target & 7) + 1) & 7) << BOSS_LAST_AIM_SHIFT;
  return memory;
}

/// Vale Ash Jenna: destructive fire, a dangerous physical finish and one late heal.
enum AshSlot {
  ASH_MELTDOWN = 0,
  ASH_HEAT_FLASH = 1,
  ASH_PYROCLASM = 2,
  ASH_SUPERNOVA = 3,
  ASH_ANNIHILATION = 4,
  ASH_SEVERE_BLOW = 5,
  ASH_DEMON_FIRE = 6,
  ASH_HEALING_AURA = 7
};
#define ASH_STARTED_BIT (1u << 4)
#define ASH_MELTDOWN_THIS_ROUND_BIT (1u << 5)
#define ASH_ANNIHILATION_SHIFT 6
#define ASH_BREAK_SHIFT 8
#define ASH_TURNS_SHIFT 10
#define ASH_HEAL_USED_BIT (1u << 12)
#define ASH_SEVERE_USED_BIT (1u << 13)
#define ASH_BITS (0x3ff0u)
STATIC_ASSERT((ASH_BITS & BOSS_RESERVED_BITS) == 0);
STATIC_ASSERT((ASH_BITS & BOSS_LAST_AIM_BITS) == 0);
#define ASH_ANNIHILATION_CHANCE 40
#define ASH_BREAK_AFTER_ROUNDS 2

/// Ash Jenna's memory brought up to date at the start of a round.
static void BossAI_AshBeginRound(void) {
#if BOSS_AI_ASH_JENNA
  struct Unit *ash = BossAI_FindRow(ENEMY_ASH_JENNA_VALE);
  u32 memory;
  u32 since, wait;

  if (ash == 0)
    return;
  memory = ash->aiActionIndex;
  since = (memory >> ASH_BREAK_SHIFT) & 3;
  if ((memory & ASH_STARTED_BIT) && since < 3)
    since++;
  memory &= ~(ASH_MELTDOWN_THIS_ROUND_BIT | (3u << ASH_ANNIHILATION_SHIFT) |
              (3u << ASH_BREAK_SHIFT) | (3u << ASH_TURNS_SHIFT) |
              ASH_SEVERE_USED_BIT);
  wait = (ash->aiActionIndex >> ASH_ANNIHILATION_SHIFT) & 3;
  if (wait)
    memory |= (wait - 1) << ASH_ANNIHILATION_SHIFT;
  memory |= ASH_STARTED_BIT | (since << ASH_BREAK_SHIFT);
  ash->aiActionIndex = memory;
#endif
}

/// Records Ash Jenna's turn when it was really staged.
static void BossAI_AshNoteTurn(struct Unit *unit,
                               struct BattleAction *request) {
#if BOSS_AI_ASH_JENNA
  u32 memory = unit->aiActionIndex;
  u32 count = (memory >> ASH_TURNS_SHIFT) & 3;
  s32 slot = BossAI_RequestSlot(unit, request);

  if (slot < 0 && request->command != COMMAND_ENEMY_ABILITY &&
      request->command != COMMAND_PSYNERGY && request->command != COMMAND_ATTACK)
    return;
  if (count < 3)
    count++;
  memory &= ~(3u << ASH_TURNS_SHIFT);
  memory |= count << ASH_TURNS_SHIFT;
  if (slot == ASH_MELTDOWN || slot == ASH_HEAT_FLASH) {
    memory &= ~(3u << ASH_BREAK_SHIFT);
    if (slot == ASH_MELTDOWN)
      memory |= ASH_MELTDOWN_THIS_ROUND_BIT;
  } else if (slot == ASH_ANNIHILATION) {
    // No second execution this round or the next, even below half HP.
    memory &= ~(3u << ASH_ANNIHILATION_SHIFT);
    memory |= 2u << ASH_ANNIHILATION_SHIFT;
  }
  if (slot == ASH_SEVERE_BLOW || request->parameter == ABILITY_VENGEANCE)
    memory |= ASH_SEVERE_USED_BIT;
  if (slot == ASH_HEALING_AURA)
    memory |= ASH_HEAL_USED_BIT;
  unit->aiActionIndex = BossAI_RememberAim(memory, request);
#endif
}

/// Attack from the opening turn, with a deadlier second phase.
static s32 BossAI_AshChooseSlot(struct Unit *unit, s32 slot, s32 firstPick) {
#if BOSS_AI_ASH_JENNA
  static const u8 pressure[4] = {ASH_PYROCLASM, ASH_HEAT_FLASH,
                                 ASH_SUPERNOVA, ASH_PYROCLASM};
  u32 memory = unit->aiActionIndex;
  u32 turns = (memory >> ASH_TURNS_SHIFT) & 3;
  u32 since = (memory >> ASH_BREAK_SHIFT) & 3;
  u32 done = (memory >> ASH_ANNIHILATION_SHIFT) & 3;
  s32 roll = Battle_RandomFar() & 0xff;
  s32 roll2 = Battle_RandomFar() & 0xff;
  struct BossPartyView view;
  s32 late = unit->hp * 2 < unit->hpMax;
  BossAI_ViewParty(&view);
  if (!firstPick)
    return ASH_HEAT_FLASH;
  if (!(memory & ASH_HEAL_USED_BIT) && unit->hp * 5 < unit->hpMax * 2 &&
      unit->pp >= 11 && !unit->psySeal)
    return ASH_HEALING_AURA;
  if (view.alive > 1 && done == 0 &&
      roll < (late ? 56 : ASH_ANNIHILATION_CHANCE))
    return ASH_ANNIHILATION;
  if (turns == 0 && (memory & ASH_MELTDOWN_THIS_ROUND_BIT) == 0 &&
      (!(memory & ASH_STARTED_BIT) || since >= ASH_BREAK_AFTER_ROUNDS) &&
      roll2 < 56)
    return ASH_MELTDOWN;
  if (view.alive > 0 && view.down <= 1 &&
      (memory & ASH_SEVERE_USED_BIT) == 0 && roll2 < 104)
    return ASH_SEVERE_BLOW;
  if (view.alive > 0 && view.haunted * 2 < view.alive && roll2 < 132)
    return ASH_DEMON_FIRE;
  slot = pressure[roll2 & 3];
#endif
  return slot;
}

/// Ash Jenna's aim: never the party place she aimed at last when there is
/// another. She does not look at who is weak or at what was commanded.
static s32 BossAI_AshChooseTarget(struct Unit *user, const s32 *targetPositions,
                                  s32 count) {
#if BOSS_AI_ASH_JENNA
  return BossAI_AimAwayFromLast(user, targetPositions, count);
#else
  return BOSS_AIM_STOCK;
#endif
}

/// Suhalla Ash Jenna (enemy row 0, formation 387), not the Vale superboss.
/// Limit repeated area fire and repeated curses/debuffs per round. A refused
/// or interrupted move spends no budget; all substitute moves are existing
/// ordinary attacks. Keep the two actions, damage and stats unchanged.
#define ASH_GATE_ROW 0
#define ASH_GATE_AREA_USED (1u << 4)
#define ASH_GATE_CURSE_USED (1u << 5)
#define ASH_GATE_BREAK_USED (1u << 6)
#define ASH_GATE_BITS (ASH_GATE_AREA_USED | ASH_GATE_CURSE_USED | ASH_GATE_BREAK_USED)
STATIC_ASSERT((ASH_GATE_BITS & (BOSS_RESERVED_BITS | BOSS_LAST_AIM_BITS)) == 0);

static u32 BossAI_AshGateSlotBit(s32 slot) {
  switch (slot) {
  case 0: return ASH_GATE_CURSE_USED; // Demon Fire
  case 1: return ASH_GATE_BREAK_USED; // Meltdown
  case 4: case 5: case 6: case 7:
    return ASH_GATE_AREA_USED; // Eruption / Inferno / Pyroclasm / Fire Blessing
  default: return 0;
  }
}

static void BossAI_AshGateBeginRound(void) {
  struct Unit *ash = BossAI_FindRow(ASH_GATE_ROW);
  if (ash != 0) ash->aiActionIndex &= ~ASH_GATE_BITS;
}

static void BossAI_AshGateNoteTurn(struct Unit *unit, struct BattleAction *request) {
  unit->aiActionIndex |= BossAI_AshGateSlotBit(BossAI_RequestSlot(unit, request));
}

static s32 BossAI_AshGateChooseSlot(struct Unit *unit, s32 slot) {
  if (unit->aiActionIndex & BossAI_AshGateSlotBit(slot))
    return 2; // plain Attack, even on a retry after a refused move
  return slot;
}

/// She spreads Demon Fire's curse to another living, unguarded member.
/// Meltdown opens the strongest intact defense, then plain attacks exploit
/// an existing break. Guarding removes the intentional preference; the
/// stock fallback remains available when no suitable target exists.
static s32 BossAI_AshGateChooseTarget(struct AbilityDefinition *action,
                                     const s32 *unitIds, s32 count) {
  s32 i;
  s32 best = BOSS_AIM_STOCK;
  if (action->range != 1 || action->targetMode != ABILITY_TARGET_FOES ||
      (action->flags & ABILITY_FORMULA_MASK) != ABILITY_FORMULA_ATTACK)
    return best;
  for (i = 0; i < count; i++) {
    struct Unit *member = Unit_GetFar(unitIds[i]);
    if (member->hp <= 0 || member->defendLevel) continue;
    if (action->effect == ABILITY_EFFECT_HAUNT && !member->haunt)
      return i;
    if (action->effect == ABILITY_EFFECT_DEFENSE_DOWN_2 &&
        member->defenseStage >= 0 &&
        (best < 0 || member->def > Unit_GetFar(unitIds[best])->def))
      best = i;
    if (action->effect == ABILITY_EFFECT_NONE && member->defenseStage < 0 &&
        (best < 0 || member->defenseStage < Unit_GetFar(unitIds[best])->defenseStage))
      best = i;
  }
  return best;
}

/// Heart: immediate pressure, no warning or payoff rounds.
enum HeartSlot {
 HEART_DARK_BLESSING=0, HEART_POTENT_CURE=1, HEART_DRAGON_DRIVER=2,
 HEART_DEATH_PLUNGE=3, HEART_HEARTRENDER=4, HEART_OUTER_SPACE=5,
 HEART_ANNIHILATION=6, HEART_SEVERE_BLOW=7
};
#define HEART_ANNIHILATION_USED_BIT (1u << 16)
#define HEART_HEARTRENDER_USED_BIT (1u << 17)
#define HEART_BITS (HEART_ANNIHILATION_USED_BIT | HEART_HEARTRENDER_USED_BIT)
STATIC_ASSERT((HEART_BITS & BOSS_RESERVED_BITS) == 0);
STATIC_ASSERT((HEART_BITS & BOSS_LAST_AIM_BITS) == 0);
#define HEART_WAIT_SHIFT 20
#define HEART_WAIT_MASK (7u << HEART_WAIT_SHIFT)

// Only a living partner with a lower HP fraction takes priority.
struct Unit *BossAI_HeartPatient(struct Unit *heart) {
  struct Unit *other = 0;
  if (heart->id == ENEMY_ID_FIRST + 165)
    other = BossAI_FindRow(ENEMY_RIFT_MYSTERY_LEADER - ENEMY_ID_FIRST);
  if (other && other->hp > 0 && other->hp * heart->hpMax < heart->hp * other->hpMax)
    return other;
  return heart;
}

static void BossAI_HeartBeginRound(void) {
#if BOSS_AI_HEART
 struct Unit *heart=BossAI_FindRow(ENEMY_ROW_HEART);
 if (heart != 0) {
   heart->aiActionIndex &= ~HEART_BITS;
   if (heart->aiActionIndex & HEART_WAIT_MASK)
     heart->aiActionIndex -= 1u << HEART_WAIT_SHIFT;
 }
#endif
}
static void BossAI_HeartNoteTurn(struct Unit *unit, struct BattleAction *request) {
#if BOSS_AI_HEART
 s32 slot=BossAI_RequestSlot(unit,request);
 u32 memory=unit->aiActionIndex;
 if (slot == HEART_POTENT_CURE) {
   memory += 1u << ARENA_HEAL_COUNT_SHIFT;
   // Block the rest of this round and three complete rounds.
   memory |= 4u << HEART_WAIT_SHIFT;
 }
 if (slot==HEART_ANNIHILATION) memory |= HEART_ANNIHILATION_USED_BIT;
 if (slot==HEART_HEARTRENDER) memory |= HEART_HEARTRENDER_USED_BIT;
 unit->aiActionIndex=BossAI_RememberAim(memory,request);
#endif
}
static s32 BossAI_HeartChooseSlot(struct Unit *unit,s32 slot,s32 firstPick) {
#if BOSS_AI_HEART
 u32 memory=unit->aiActionIndex;
 struct BossPartyView view;
 s32 roll=Battle_RandomFar() & 0xff;
 s32 late=unit->hp*2<=unit->hpMax;
 BossAI_ViewParty(&view);
 if (!firstPick) return HEART_DEATH_PLUNGE;
 if (ARENA_CAN_HEAL(memory) && !(memory & HEART_WAIT_MASK) &&
     unit->pp >= 10 && !unit->psySeal) {
   struct Unit *patient = BossAI_HeartPatient(unit);
   if (patient->hp * 5 < patient->hpMax * 2)
     return HEART_POTENT_CURE;
 }
 if (view.alive>1 && !(memory & HEART_ANNIHILATION_USED_BIT) &&
     roll<(late?43:32)) return HEART_ANNIHILATION;
 if (roll<(late?112:99)) return HEART_OUTER_SPACE;
 if (roll<(late?161:148)) return HEART_DEATH_PLUNGE;
 if (roll<189) return HEART_DRAGON_DRIVER;
 if (roll<220) return HEART_DARK_BLESSING;
 if (!(memory & HEART_HEARTRENDER_USED_BIT) && roll<233) return HEART_HEARTRENDER;
 if (roll<245) return HEART_SEVERE_BLOW;
 return HEART_DARK_BLESSING;
#else
 return slot;
#endif
}

/// Heart's aim: avoid targets already asleep or stunned for disabling moves.
/// Otherwise rotate targets when possible.
static s32 BossAI_HeartChooseTarget(struct Unit *user,
                                    struct AbilityDefinition *action,
                                    const s32 *unitIds,
                                    const s32 *targetPositions, s32 count) {
#if BOSS_AI_HEART
  s32 last = (s32)((user->aiActionIndex >> BOSS_LAST_AIM_SHIFT) & 7) - 1;
  s32 allowed[6];
  s32 allowedCount = 0;
  s32 index;
  struct Unit *member;
  s32 hard = action->effect == ABILITY_EFFECT_STUN ||
             action->effect == ABILITY_EFFECT_INSTANT_DEATH;

  if (action->effect == ABILITY_EFFECT_DRAIN_PP)
    return BossAI_AimAtPp(unitIds, count, 0);
  if (!hard)
    return BossAI_AimAwayFromLast(user, targetPositions, count);
  for (index = 0; index < count && allowedCount < 6; index++) {
    member = Unit_GetFar(unitIds[index]);
    if (member->hp == 0 || member->sleep != 0 || member->stun != 0)
      continue;
    allowed[allowedCount++] = index;
  }
  if (allowedCount == 0)
    return BOSS_AIM_NONE;
  if (allowedCount > 1 && last >= 0) {
    s32 kept[6];
    s32 keptCount = 0;

    for (index = 0; index < allowedCount; index++) {
      if ((targetPositions[allowed[index]] & 7) != last)
        kept[keptCount++] = allowed[index];
    }
    if (keptCount > 0) {
      s32 i;

      for (i = 0; i < keptCount; i++)
        allowed[i] = kept[i];
      allowedCount = keptCount;
    }
  }
  return allowed[(Random16() * allowedCount) >> 16];
#else
  return BOSS_AIM_STOCK;
#endif
}

/// Heart's leader tests Isaac alone. The slots must match enemies.c row 164:
/// Gotterkanone, Kaiserdammerung, P-Vortex, Explosion, Glepnir, EX Gotterkanone,
/// EX Sternbrecher, Ransnetz. None is Psynergy, so nothing about her fighting
/// gives her away. All but Kaiserdammerung keep the numbers of the move they
/// replaced (Break, Grand Gaia, Psy Drain, Quick Strike, Avalanche,
/// Rockslide); Kaiserdammerung, in Demon Night's slot, is her late finisher.
/// No instant death or Psynergy seal in this solo fight.
enum MysterySlot {
  MYSTERY_GOTTERKANONE = 0,
  MYSTERY_P_STORM = 1,
  MYSTERY_P_VORTEX = 2,
  MYSTERY_EXPLOSION = 3,
  MYSTERY_GLEPNIR = 4,
  MYSTERY_EX_GOTTERKANONE = 5,
  MYSTERY_STERNBRECHER = 6,
  MYSTERY_RANSNETZ = 7
};
/// Two turns must pass between Glepnir's drains; P-Vortex also has a short
/// cooldown.
/// These bits are independent of the stock action cycle and other boss memory.
#define MYSTERY_SUMMON_USED (1u << 10)
#define MYSTERY_GLEPNIR_WAIT_SHIFT 4
#define MYSTERY_VORTEX_WAIT_SHIFT 6
#define MYSTERY_BITS ((3u << MYSTERY_GLEPNIR_WAIT_SHIFT) | \
                      (3u << MYSTERY_VORTEX_WAIT_SHIFT))
STATIC_ASSERT((MYSTERY_BITS & BOSS_RESERVED_BITS) == 0);
STATIC_ASSERT((MYSTERY_BITS & BOSS_LAST_AIM_BITS) == 0);
STATIC_ASSERT((MYSTERY_ENRAGED & (BOSS_RESERVED_BITS | BOSS_LAST_AIM_BITS |
                                  MYSTERY_BITS)) == 0);

STATIC_ASSERT((MYSTERY_SUMMON_USED & (MYSTERY_ENRAGED | MYSTERY_BITS |
               BOSS_RESERVED_BITS | BOSS_LAST_AIM_BITS)) == 0);

/// Count down tactical-move cooldowns once per round, not once per re-pick.
static void BossAI_MysteryTickCooldowns(struct Unit *unit) {
  u32 memory;
  u32 glepnirWait;
  u32 vortexWait;
  if (unit == 0)
    return;
  memory = unit->aiActionIndex;
  glepnirWait = (memory >> MYSTERY_GLEPNIR_WAIT_SHIFT) & 3;
  vortexWait = (memory >> MYSTERY_VORTEX_WAIT_SHIFT) & 3;
  if (glepnirWait != 0)
    glepnirWait--;
  if (vortexWait != 0)
    vortexWait--;
  memory &= ~MYSTERY_BITS;
  memory |= (glepnirWait << MYSTERY_GLEPNIR_WAIT_SHIFT) |
            (vortexWait << MYSTERY_VORTEX_WAIT_SHIFT);
  unit->aiActionIndex = memory;
}

static void BossAI_MysteryBeginRound(void) {
  BossAI_MysteryTickCooldowns(BossAI_FindRow(ENEMY_ROW_MYSTERY_LEADER));
  // The paired commander has her own cooldowns; never alias her to the solo duel.
  BossAI_MysteryTickCooldowns(BossAI_FindRow(ENEMY_RIFT_MYSTERY_LEADER - ENEMY_ID_FIRST));
}

/// Only a move that actually executes starts its cooldown.
static void BossAI_MysteryNoteTurn(struct Unit *unit,
                                   struct BattleAction *request) {
  u32 memory = unit->aiActionIndex;
  s32 slot = BossAI_RequestSlot(unit, request);
  if (slot < 0 && request->command != COMMAND_ENEMY_ABILITY &&
      request->command != COMMAND_PSYNERGY && request->command != COMMAND_ATTACK)
    return;
  if (slot == MYSTERY_P_STORM)
    memory |= MYSTERY_SUMMON_USED;
  if (slot == MYSTERY_GLEPNIR) {
    memory &= ~(3u << MYSTERY_GLEPNIR_WAIT_SHIFT);
    memory |= 3u << MYSTERY_GLEPNIR_WAIT_SHIFT;
  } else if (slot == MYSTERY_P_VORTEX) {
    memory &= ~(3u << MYSTERY_VORTEX_WAIT_SHIFT);
    memory |= 2u << MYSTERY_VORTEX_WAIT_SHIFT;
  }
  unit->aiActionIndex = BossAI_RememberAim(memory, request);
}

/// Frames the screen stays white, then frames it fades back, one level of
/// REG_BLDY each.
#define MYSTERY_AWAKEN_HOLD 6
#define MYSTERY_AWAKEN_FADE 16
/// The camera's shake, in 1/65536 turns of yaw: about 6 pixels of the
/// background at first, easing to nothing as the white fades.
#define MYSTERY_AWAKEN_SHAKE 0x200
/// Frames of stillness before she speaks.
#define MYSTERY_AWAKEN_PAUSE 24

/// Her turn into her second phase, the first time she acts at or below half
/// HP: a thunderclap, the whole screen white, and under the white her
/// backdrop snaps to crimson (MYSTERY_ENRAGED, which mystery_backdrop.c
/// waits for); then the white fades while the camera shakes and settles, a
/// moment of stillness, and her line. The shake swings the camera's yaw,
/// which moves the background and every battler together; the yaw and the
/// blend registers are put back after.
static void BossAI_MysteryAwaken(struct Unit *unit) {
  struct BattleCamera *camera = HEAP_SLOT_BLOCK(HEAP_SLOT_CAMERA);
  u16 savedBlend = REG_BLDCNT;
  u16 baseYaw = camera->yaw;
  s32 frame, level, shake;

  Sound_PlaySongFar(SE_THUNDER);
  REG_BLDCNT = BLDCNT_TGT1_ALL | BLDCNT_EFFECT_LIGHTEN;
  REG_BLDY = 16;
  unit->aiActionIndex |= MYSTERY_ENRAGED;
  for (frame = 0; frame < MYSTERY_AWAKEN_HOLD + MYSTERY_AWAKEN_FADE; frame++) {
    level = 16;
    if (frame >= MYSTERY_AWAKEN_HOLD)
      level = 16 - (frame - MYSTERY_AWAKEN_HOLD + 1) * 16 / MYSTERY_AWAKEN_FADE;
    REG_BLDY = level;
    shake = MYSTERY_AWAKEN_SHAKE * (MYSTERY_AWAKEN_HOLD + MYSTERY_AWAKEN_FADE -
                                    frame) /
            (MYSTERY_AWAKEN_HOLD + MYSTERY_AWAKEN_FADE);
    if (frame & 1)
      shake = -shake;
    camera->yaw = baseYaw + shake;
    WaitFrames(1);
  }
  camera->yaw = baseYaw;
  REG_BLDY = 0;
  REG_BLDCNT = savedBlend;
  WaitFrames(MYSTERY_AWAKEN_PAUSE);
}

/// Solo combat: spend most turns dealing damage, not draining an empty PP pool.
/// Below half HP the commander increases pressure rather than gaining a
/// chance to kill Isaac instantly: Kaiserdammerung, her finisher, comes only then. A rejected choice always becomes damage.
static s32 BossAI_MysteryChooseSlot(struct Unit *unit,s32 slot,s32 firstPick) {
 u32 memory=unit->aiActionIndex;
 s32 roll=Battle_RandomFar() & 0xff;
 s32 late=unit->hp*2<=unit->hpMax;
 struct BossPartyView view;
 BossAI_ViewParty(&view);
 // Ashfall's "You're not alone" (party_join.c): her Kaiserdammerung turn,
 // which leaves Isaac at 1 HP before Mia breaks free.
 if (PartyJoin_TakeBrinkTurn()) return MYSTERY_P_STORM;
 // The first time she falls below half HP she stops holding back, and says
 // so, after the screen flashes and her backdrop snaps to crimson.
 if (late && firstPick && (memory & MYSTERY_ENRAGED) == 0) {
   BossAI_MysteryAwaken(unit);
   unit->actionsPerRound = 2; /* no longer holding back */
   memory = unit->aiActionIndex;
   // Give the transformation reveal the same protected reading time.
   PartyJoin_SayKeyLine(MsgMysteryEnraged);
   PartyJoin_SayKeyLine(MsgMysteryEnragedContinuation);
   MessageArgument_ClearAllFar();
 }
 if (!firstPick) return MYSTERY_RANSNETZ;
 if (late && !(memory & MYSTERY_SUMMON_USED))
   return MYSTERY_P_STORM;
 if (view.buffed && ((memory>>MYSTERY_VORTEX_WAIT_SHIFT)&3)==0 && roll<24)
   return MYSTERY_P_VORTEX;
 if (view.pp>=16 && ((memory>>MYSTERY_GLEPNIR_WAIT_SHIFT)&3)==0 &&
     roll>=24 && roll<36) return MYSTERY_GLEPNIR;
 if (late) {
   if (roll<100) return MYSTERY_EXPLOSION;
   if (roll<169) return MYSTERY_STERNBRECHER;
   if (roll<210) return MYSTERY_GOTTERKANONE;
   if (roll<237) return MYSTERY_EX_GOTTERKANONE;
   return MYSTERY_RANSNETZ;
 }
 if (roll<75) return MYSTERY_EXPLOSION;
 if (roll<132) return MYSTERY_STERNBRECHER;
 if (roll<187) return MYSTERY_GOTTERKANONE;
 if (roll<225) return MYSTERY_RANSNETZ;
 if (roll<245) return MYSTERY_EX_GOTTERKANONE;
 return MYSTERY_RANSNETZ;
}

/// The Rift commander supports Heart by dismantling group buffs while Heart
/// is still standing. Rejected actions and unavailable utility fall back to
/// an existing uncosted attack. The solo awakening and rescue never run here.
static s32 BossAI_RiftCommanderChooseSlot(struct Unit *unit, s32 slot, s32 firstPick) {
  struct BossPartyView view;
  struct Unit *heart;
  u32 memory = unit->aiActionIndex;
  s32 vortexReady = ((memory >> MYSTERY_VORTEX_WAIT_SHIFT) & 3) == 0;
  s32 glepnirReady = ((memory >> MYSTERY_GLEPNIR_WAIT_SHIFT) & 3) == 0;
  if (!firstPick)
    return MYSTERY_RANSNETZ;
  BossAI_ViewParty(&view);
  if (unit->hp * 2 <= unit->hpMax && !(memory & MYSTERY_SUMMON_USED))
    return MYSTERY_P_STORM;
  if (slot == MYSTERY_P_STORM)
    return MYSTERY_RANSNETZ;
  heart = BossAI_FindRow(165);
  if (heart != 0 && heart->hp > 0 && view.buffed >= 2 && vortexReady)
    return MYSTERY_P_VORTEX;
  if (slot == MYSTERY_P_VORTEX && (!view.buffed || !vortexReady))
    return MYSTERY_RANSNETZ;
  if (slot == MYSTERY_GLEPNIR && (view.pp < 16 || !glepnirReady))
    return MYSTERY_RANSNETZ;
  return slot;
}

/// The Wraith fights the full party alone. Slots match enemy row 166.
enum WraithSlot {
  WRAITH_THUNDERSTORM = 0, WRAITH_ASURA = 1, WRAITH_CYCLONE_SLASH = 2,
  WRAITH_HEALING_GUST = 3, WRAITH_ANNIHILATION = 4, WRAITH_DEATH_SIZE = 5,
  WRAITH_IMPACT = 6, WRAITH_BREAK = 7
};
#define WRAITH_DEATH_USED_BIT (1u << 6)
#define WRAITH_UTILITY_USED_BIT (1u << 5)
// Persistent preference, toggled only when a death strike actually stages.
#define WRAITH_NEXT_DEATH_SIZE_BIT (1u << 7)
// A staged death strike reserves the following round for other attacks.
#define WRAITH_DEATH_RECOVERY_BIT (1u << 8)
// Limit recovery to one successful Healing Gust cast per round.
#define WRAITH_HEAL_USED_BIT (1u << 9)
// PP costs of the five Psynergy slots (abilities.c).
#define WRAITH_THUNDERSTORM_PP 39
#define WRAITH_HEALING_GUST_PP 14
#define WRAITH_ANNIHILATION_PP 18
#define WRAITH_IMPACT_PP 7
#define WRAITH_BREAK_PP 5
STATIC_ASSERT(((WRAITH_DEATH_USED_BIT | WRAITH_UTILITY_USED_BIT |
                WRAITH_NEXT_DEATH_SIZE_BIT | WRAITH_DEATH_RECOVERY_BIT |
                WRAITH_HEAL_USED_BIT | WRAITH_AWAKENED_BIT) &
               (BOSS_RESERVED_BITS | BOSS_LAST_AIM_BITS)) == 0);

static void BossAI_WraithBeginRound(void) {
  struct Unit *unit = BossAI_FindRow(ENEMY_ROW_VENGEFUL_WRAITH);
  if (unit != 0) {
    u32 memory = unit->aiActionIndex;
    unit->aiActionIndex = memory & ~(WRAITH_DEATH_USED_BIT |
        WRAITH_UTILITY_USED_BIT | WRAITH_DEATH_RECOVERY_BIT |
        WRAITH_HEAL_USED_BIT);
    if (memory & WRAITH_DEATH_USED_BIT)
      unit->aiActionIndex |= WRAITH_DEATH_RECOVERY_BIT;
  }
}

static void BossAI_WraithNoteTurn(struct Unit *unit,
                                 struct BattleAction *request) {
  s32 slot = BossAI_RequestSlot(unit, request);
  if (slot == WRAITH_HEALING_GUST)
    unit->aiActionIndex |= WRAITH_HEAL_USED_BIT;
  if (slot == WRAITH_IMPACT || slot == WRAITH_BREAK)
    unit->aiActionIndex |= WRAITH_UTILITY_USED_BIT;
  if (slot == WRAITH_ANNIHILATION || slot == WRAITH_DEATH_SIZE) {
    unit->aiActionIndex |= WRAITH_DEATH_USED_BIT;
    if (slot == WRAITH_ANNIHILATION)
      unit->aiActionIndex |= WRAITH_NEXT_DEATH_SIZE_BIT;
    else
      unit->aiActionIndex &= ~WRAITH_NEXT_DEATH_SIZE_BIT;
  }
}

/// A solo swordswoman must force the party to respond every round.
/// Alternate the two death strikes while multiple opponents stand, with
/// a recovery round after each staged strike. Other turns use Jupiter
/// attacks, sword techniques or useful support.
static s32 BossAI_WraithChooseSlot(struct Unit *unit, s32 firstPick) {
  struct BossPartyView view;
  u32 memory = unit->aiActionIndex;
  s32 roll;
  s32 late = (memory & WRAITH_AWAKENED_BIT) != 0;
  if (!firstPick)
    return WRAITH_ASURA;
  BossAI_ViewParty(&view);
  if (view.alive > 1 && !(memory & (WRAITH_DEATH_USED_BIT |
                                     WRAITH_DEATH_RECOVERY_BIT))) {
    // Death Size is an uncosted enemy strike; even when sealed she can
    // use her sword. Annihilation may be refused while Psynergy is sealed.
    if (unit->psySeal != 0 || unit->pp < WRAITH_ANNIHILATION_PP ||
        (memory & WRAITH_NEXT_DEATH_SIZE_BIT))
      return WRAITH_DEATH_SIZE;
    return WRAITH_ANNIHILATION;
  }
  roll = Battle_RandomFar() & 0xff;
  if (unit->psySeal != 0)
    return roll < 128 ? WRAITH_ASURA : WRAITH_CYCLONE_SLASH;
  if (view.alive > 1) {
    if (!(memory & WRAITH_UTILITY_USED_BIT)) {
      if (view.buffed && unit->pp >= WRAITH_BREAK_PP && roll < 64)
        return WRAITH_BREAK;
      if (!late && unit->attackStage <= 0 && unit->pp >= WRAITH_IMPACT_PP &&
          roll >= 64 && roll < 88)
        return WRAITH_IMPACT;
    }
    if (roll < (late ? 152 : 96) && unit->pp >= WRAITH_THUNDERSTORM_PP)
      return WRAITH_THUNDERSTORM;
    if (late && unit->hp * 2 <= unit->hpMax && roll >= 152 && roll < 176 &&
        unit->pp >= WRAITH_HEALING_GUST_PP &&
        !(memory & WRAITH_HEAL_USED_BIT))
      return WRAITH_HEALING_GUST;
    // Keep an affordable sword alternative even after PP drain.
    if (roll < 224)
      return WRAITH_CYCLONE_SLASH;
    return WRAITH_ASURA;
  }
  // Against the last survivor, keep up physical pressure rather than
  // using instant death or spending a turn on buffs.
  return roll < 160 ? WRAITH_ASURA : WRAITH_CYCLONE_SLASH;
}

/// Menardi Atropos, independent of Wraith; slot order matches row 167.
/// The English battle bank has extra linker padding reserved for this AI.
enum AtroposSlot {
  ATROPOS_DEATH_SIZE = 0, ATROPOS_ANNIHILATION, ATROPOS_SEVERE_BLOW,
  ATROPOS_IMPACT, ATROPOS_BREAK, ATROPOS_PYROCLASM, ATROPOS_DRAGON_DRIVER,
  ATROPOS_SUPERNOVA
};
#define ATROPOS_DEATH_USED (1u << 6)
#define ATROPOS_UTILITY_USED (1u << 5)
#define ATROPOS_NEXT_DEATH_SIZE (1u << 7)
#define ATROPOS_SEVERE_USED (1u << 8)
#define ATROPOS_EXECUTION_RECOVERY (1u << 9)
#define ATROPOS_ROUND_BITS (ATROPOS_DEATH_USED | ATROPOS_UTILITY_USED | ATROPOS_SEVERE_USED)
STATIC_ASSERT(((ATROPOS_ROUND_BITS | ATROPOS_NEXT_DEATH_SIZE |
                ATROPOS_EXECUTION_RECOVERY) &
               (BOSS_RESERVED_BITS | BOSS_LAST_AIM_BITS)) == 0);

static void BossAI_AtroposBeginRound(void) {
  struct Unit *unit = BossAI_FindRow(ENEMY_ROW_MENARDI_ATROPOS);
  if (unit != 0) {
    u32 memory = unit->aiActionIndex;
    unit->aiActionIndex = memory & ~(ATROPOS_ROUND_BITS | ATROPOS_EXECUTION_RECOVERY);
    if (memory & (ATROPOS_DEATH_USED | ATROPOS_SEVERE_USED))
      unit->aiActionIndex |= ATROPOS_EXECUTION_RECOVERY;
  }
}

static void BossAI_AtroposNoteTurn(struct Unit *unit, struct BattleAction *request) {
  s32 slot = BossAI_RequestSlot(unit, request);
  if (slot == ATROPOS_IMPACT || slot == ATROPOS_BREAK)
    unit->aiActionIndex |= ATROPOS_UTILITY_USED;
  if (slot == ATROPOS_SEVERE_BLOW)
    unit->aiActionIndex |= ATROPOS_SEVERE_USED;
  if (slot == ATROPOS_ANNIHILATION || slot == ATROPOS_DEATH_SIZE) {
    unit->aiActionIndex |= ATROPOS_DEATH_USED;
    if (slot == ATROPOS_ANNIHILATION)
      unit->aiActionIndex |= ATROPOS_NEXT_DEATH_SIZE;
    else
      unit->aiActionIndex &= ~ATROPOS_NEXT_DEATH_SIZE;
  }
}

static s32 BossAI_AtroposChooseSlot(struct Unit *unit, s32 firstPick) {
  struct BossPartyView view;
  u32 memory = unit->aiActionIndex;
  s32 roll;
  s32 late = unit->hp * 2 <= unit->hpMax;
  /* At the Lava Altar the party is far from the Rift's level: she reaches for a death seldom, and never before she is hurt. */
  s32 altar = GameFlag_GetFar(FLAG_ALTAR_PENDING);
  // Dragon Driver is the uncosted enemy-ability fallback.
  if (!firstPick)
    return ATROPOS_DRAGON_DRIVER;
  BossAI_ViewParty(&view);
  roll = Battle_RandomFar() & 0xff;
  // Death strikes and the one-HP strike share a round budget and a recovery
  // round. Only staged actions count. Her normal Mars pressure remains active.
  if (view.alive > 1 && !(memory & (ATROPOS_DEATH_USED | ATROPOS_SEVERE_USED |
                                     ATROPOS_EXECUTION_RECOVERY))) {
    if (roll < (altar ? late ? 56 : 0 : late ? 128 : 96)) {
      if (unit->psySeal || unit->pp < 18 || (memory & ATROPOS_NEXT_DEATH_SIZE))
        return ATROPOS_DEATH_SIZE;
      return ATROPOS_ANNIHILATION;
    }
    if (roll < (altar ? 72 : 160))
      return ATROPOS_SEVERE_BLOW;
  }
  if (unit->psySeal)
    return ATROPOS_DRAGON_DRIVER;
  if (view.alive > 1 && !(memory & ATROPOS_UTILITY_USED)) {
    if (view.buffed && unit->pp >= 5 && roll >= 64 && roll < 112)
      return ATROPOS_BREAK;
    if (!late && unit->attackStage <= 0 && unit->pp >= 7 && roll >= 112 && roll < 136)
      return ATROPOS_IMPACT;
  }
  if (unit->pp >= 29 && roll < (late ? 176 : 160))
    return ATROPOS_PYROCLASM;
  if (unit->pp >= 31 && roll < 224)
    return ATROPOS_SUPERNOVA;
  return ATROPOS_DRAGON_DRIVER;
}

/// One-way phase transition, on the Wraith's next actual action selection.
/// Keep the same HP pool and action count, and leave all other enemies alone.
void BossAI_WraithAwaken(struct Unit *unit, s32 unitId) {
  u16 blend;
  s32 frame;
  if (unit->id != ENEMY_ID_FIRST + ENEMY_ROW_VENGEFUL_WRAITH ||
      unit->hp <= 0 || unit->hp * 2 > unit->hpMax ||
      (unit->aiActionIndex & WRAITH_AWAKENED_BIT))
    return;
  unit->aiActionIndex |= WRAITH_AWAKENED_BIT;
  unit->baseAttack += unit->baseAttack / 5;
  unit->baseAgility += unit->baseAgility / 4;
  Unit_CalculateFar(unitId);
  blend = REG_BLDCNT;
  Sound_PlaySongFar(SE_THUNDER);
  REG_BLDCNT = BLDCNT_TGT1_ALL | BLDCNT_EFFECT_LIGHTEN;
  for (frame = 12; frame > 0; frame--) {
    REG_BLDY = frame;
    WaitFrames(1);
  }
  REG_BLDY = 0;
  REG_BLDCNT = blend;
  WaitFrames(12);
}

/// The Lamp Moth. What it does on the ledges it does here: it goes for light.
/// Whoever used Mars Psynergy or a Mars Djinni last is dived at until somebody
/// else makes fire. It undoes raised stats once a round at most, blinds those
/// who can still see, and below half its HP has two actions a round.
enum MothSlot { MOTH_LAMP_DIVE = 0, MOTH_WING_DUST, MOTH_LIGHTS_OUT, MOTH_ATTACK };
#define MOTH_LIT_SHIFT 4 ///< the party's unit id that made fire last, plus one
#define MOTH_LIT_BITS (15u << MOTH_LIT_SHIFT)
#define MOTH_DIVED (1u << 8)
#define MOTH_DUSTED (1u << 9)
#define MOTH_OUT_WAIT_SHIFT 10
#define MOTH_OUT_WAIT_BITS (3u << MOTH_OUT_WAIT_SHIFT)
STATIC_ASSERT(((MOTH_LIT_BITS | MOTH_DIVED | MOTH_DUSTED | MOTH_OUT_WAIT_BITS) &
               (BOSS_RESERVED_BITS | BOSS_LAST_AIM_BITS)) == 0);

static void BossAI_MothBeginRound(void) {
  struct Unit *unit = BossAI_FindRow(ENEMY_ROW_LAMP_MOTH);
  u32 memory;

  if (unit == 0)
    return;
  memory = unit->aiActionIndex & ~(MOTH_DIVED | MOTH_DUSTED);
  if (memory & MOTH_OUT_WAIT_BITS)
    memory -= 1u << MOTH_OUT_WAIT_SHIFT;
  unit->aiActionIndex = memory;
  if (unit->hp * 2 <= unit->hpMax)
    unit->baseActionCount = unit->actionsPerRound = 2;
}

/// Anyone's staged action: fire is remembered, and by whom.
static void BossAI_MothWatch(struct BattleAction *request) {
  struct Unit *moth = BossAI_FindRow(ENEMY_ROW_LAMP_MOTH);
  struct AbilityDefinition *action;

  if (moth == 0 || request->unitId > ALLY_MAX)
    return;
  if (request->command == COMMAND_PSYNERGY)
    action = Ability_Get(request->parameter);
  else if (request->command == COMMAND_DJINN)
    action = Ability_Get(Djinn_GetAbilityIdFar(request->parameter >> 8 & 15, request->parameter & 0xff));
  else
    return;
  if (action != 0 && action->element == ELEMENT_MARS && action->targetMode == ABILITY_TARGET_FOES)
    moth->aiActionIndex = (moth->aiActionIndex & ~MOTH_LIT_BITS) | (u32)((request->unitId + 1) & 15) << MOTH_LIT_SHIFT;
}

static void BossAI_MothNoteTurn(struct Unit *unit, struct BattleAction *request) {
  s32 slot = BossAI_RequestSlot(unit, request);

  if (slot == MOTH_LAMP_DIVE)
    unit->aiActionIndex |= MOTH_DIVED;
  if (slot == MOTH_WING_DUST)
    unit->aiActionIndex |= MOTH_DUSTED;
  if (slot == MOTH_LIGHTS_OUT)
    unit->aiActionIndex |= 3u << MOTH_OUT_WAIT_SHIFT;
}

/// One of the moves from slot `first` to the eighth.
static s32 BossAI_Spread(s32 first) { return first + (Battle_RandomFar() & 0xff) % (8 - first); }

static s32 BossAI_MothChooseSlot(struct Unit *unit, s32 firstPick) {
  struct BossPartyView view;
  u32 memory = unit->aiActionIndex;
  s32 roll;

  if (!firstPick)
    return MOTH_ATTACK;
  BossAI_ViewParty(&view);
  roll = Battle_RandomFar() & 0xff;
  if (view.buffed && !(memory & MOTH_OUT_WAIT_BITS) && roll < 176)
    return MOTH_LIGHTS_OUT;
  roll = Battle_RandomFar() & 0xff;
  if ((memory & MOTH_LIT_BITS) && !(memory & MOTH_DIVED) && roll < 184)
    return MOTH_LAMP_DIVE;
  if (!(memory & MOTH_DUSTED) && roll < 128)
    return MOTH_WING_DUST;
  return BossAI_Spread(MOTH_ATTACK);
}

/// The dive finds the fire, wherever its maker stands.
static s32 BossAI_MothChooseTarget(struct Unit *moth, struct AbilityDefinition *action, const s32 *unitIds, s32 count) {
  s32 lit = (s32)((moth->aiActionIndex & MOTH_LIT_BITS) >> MOTH_LIT_SHIFT) - 1, i;

  if (lit < 0 || action->range != 1 || (action->flags & ABILITY_FORMULA_MASK) != ABILITY_FORMULA_ATTACK_MULTIPLIED)
    return BOSS_AIM_STOCK;
  for (i = 0; i < count; i++)
    if (unitIds[i] == lit && Unit_GetFar(lit)->hp > 0)
      return i;
  return BOSS_AIM_STOCK;
}

/// Vaelen's guard (Ashfall, 25 December 2026). Each has her own work, so that who is dealt with first matters:
///  - Achlys gives the orders. She calls one of the party a traitor (the strongest who isn't accused yet), and until she names another
///    the whole guard goes after that one.
///  - Lethe goes for whoever is nearest to falling, and lames whoever is quickest.
///  - Nemesis swears the others on, and strikes heaviest; hurt, she takes it out of the party.
/// When one of them has fallen, those who are left act twice a round.
/// Slots as in enemies.c, rows 217 to 219.
enum GuardSlot { GUARD_ATTACK = 4, ACHLYS_RANKS = 0, ACHLYS_TREASON, ACHLYS_CULL, ACHLYS_FEET,
                 LETHE_TWIN = 0, LETHE_WHEEL, LETHE_HAMSTRING,
                 NEMESIS_OATH = 0, NEMESIS_PRICE, NEMESIS_TIDE, NEMESIS_RITES };
/// Rounds before a move comes again, two bits to each of the first four slots.
#define GUARD_WAIT_SHIFT(slot) (4 + (slot) * 2)
#define GUARD_WAIT_BITS (0xffu << 4)
STATIC_ASSERT((GUARD_WAIT_BITS & (BOSS_RESERVED_BITS | BOSS_LAST_AIM_BITS)) == 0);
#define IS_GUARD_ID(id) ((id) >= ENEMY_ID_FIRST + ENEMY_ROW_ACHLYS && (id) <= ENEMY_ID_FIRST + ENEMY_ROW_NEMESIS)
/// By guard and slot: the wait after using it.
static const u8 sGuardWait[3][4] = {{3, 3, 1, 3}, {1, 2, 2, 0}, {3, 2, 2, 2}};

/// Her side as she sees it: how many have fallen, and whether anyone standing is badly hurt or without `raised` (1 Defense, 2 Attack).
static s32 BossAI_GuardSide(s32 *hurt, s32 *plain, s32 raised) {
  s32 index, unitId, fallen = 0;

  *hurt = *plain = 0;
  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++) {
    struct Unit *unit;

    unitId = gBattleWork->enemyIds[index];
    if (unitId == BATTLE_UNIT_REMOVED) {
      fallen++;
      continue;
    }
    unit = Unit_GetFar(unitId);
    if (unit->hp <= 0) {
      fallen++;
      continue;
    }
    if (unit->hp * 100 < unit->hpMax * 55)
      *hurt = 1;
    if ((raised == 1 ? unit->defenseStage : unit->attackStage) <= 0)
      *plain = 1;
  }
  return fallen;
}

static void BossAI_GuardBeginRound(void) {
  s32 row, slot, hurt, plain;

  for (row = ENEMY_ROW_ACHLYS; row <= ENEMY_ROW_NEMESIS; row++) {
    struct Unit *unit = BossAI_FindRow(row);

    if (unit == 0 || unit->hp <= 0)
      continue;
    for (slot = 0; slot < 4; slot++)
      if (unit->aiActionIndex & (3u << GUARD_WAIT_SHIFT(slot)))
        unit->aiActionIndex -= 1u << GUARD_WAIT_SHIFT(slot);
    if (BossAI_GuardSide(&hurt, &plain, 1) != 0)
      unit->baseActionCount = unit->actionsPerRound = 2;
  }
}

static void BossAI_GuardNoteTurn(struct Unit *unit, struct BattleAction *request) {
  s32 slot = BossAI_RequestSlot(unit, request);

  if (slot >= 0 && slot < 4 && !(unit->id == ENEMY_ID_FIRST + ENEMY_ROW_LETHE && slot == 3)) {
    unit->aiActionIndex &= ~(3u << GUARD_WAIT_SHIFT(slot));
    unit->aiActionIndex |= (u32)sGuardWait[unit->id - ENEMY_ID_FIRST - ENEMY_ROW_ACHLYS][slot] << GUARD_WAIT_SHIFT(slot);
    if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_ACHLYS && slot == ACHLYS_TREASON)
      unit->aiActionIndex = BossAI_RememberAim(unit->aiActionIndex, request); // the accused
  }
}

static s32 BossAI_GuardChooseSlot(struct Unit *unit, s32 firstPick) {
  s32 hurt, plain, roll = Battle_RandomFar() & 0xff, roll2 = Battle_RandomFar() & 0xff;
  u32 memory = unit->aiActionIndex;
#define GUARD_READY(slot) (((memory >> GUARD_WAIT_SHIFT(slot)) & 3) == 0)

  if (!firstPick)
    return GUARD_ATTACK;
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_ACHLYS) {
    BossAI_GuardSide(&hurt, &plain, 1);
    if (GUARD_READY(ACHLYS_TREASON) && roll < 116)
      return ACHLYS_TREASON;
    if (hurt && GUARD_READY(ACHLYS_FEET) && roll2 < 150)
      return ACHLYS_FEET;
    if (plain && GUARD_READY(ACHLYS_RANKS) && roll2 < 110)
      return ACHLYS_RANKS;
    return GUARD_READY(ACHLYS_CULL) && roll2 < 128 ? ACHLYS_CULL : BossAI_Spread(4);
  }
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_LETHE) {
    if (GUARD_READY(LETHE_HAMSTRING) && roll < 64)
      return LETHE_HAMSTRING;
    if (GUARD_READY(LETHE_WHEEL) && roll < 128)
      return LETHE_WHEEL;
    return GUARD_READY(LETHE_TWIN) && roll2 < 150 ? LETHE_TWIN : BossAI_Spread(3);
  }
  BossAI_GuardSide(&hurt, &plain, 2);
  if (unit->hp * 100 < unit->hpMax * 60 && GUARD_READY(NEMESIS_PRICE) && roll < 96)
    return NEMESIS_PRICE;
  if (plain && GUARD_READY(NEMESIS_OATH) && roll < 128)
    return NEMESIS_OATH;
  if (GUARD_READY(NEMESIS_RITES) && roll2 < (unit->hp * 2 < unit->hpMax ? 170 : 100))
    return NEMESIS_RITES;
  return GUARD_READY(NEMESIS_TIDE) && roll2 < 170 ? NEMESIS_TIDE : BossAI_Spread(4);
#undef GUARD_READY
}

/// Whom a guard goes after: the one Achlys has accused, while she stands. Achlys accuses the strongest who isn't accused already. With nobody
/// accused, Lethe takes the one with the least left, and for Hamstring the quickest. Three times in four; whoever is guarding is left alone.
static s32 BossAI_GuardChooseTarget(struct Unit *user, struct AbilityDefinition *action, const s32 *unitIds, const s32 *targetPositions, s32 count) {
  struct Unit *achlys = BossAI_FindRow(ENEMY_ROW_ACHLYS);
  s32 i, best = BOSS_AIM_STOCK, bestScore = -1, accused = -1;
  s32 accusing = user == achlys && action->effect == ABILITY_EFFECT_DEFENSE_DOWN;

  if (action->range != 1)
    return BOSS_AIM_STOCK;
  if (achlys != 0 && achlys->hp > 0)
    accused = (s32)((achlys->aiActionIndex >> BOSS_LAST_AIM_SHIFT) & 7) - 1;
  if (!accusing && (Battle_RandomFar() & 0xff) >= 192)
    return BOSS_AIM_STOCK;
  if (!accusing && accused >= 0)
    for (i = 0; i < count; i++)
      if ((targetPositions[i] & 7) == accused && Unit_GetFar(unitIds[i])->hp > 0)
        return i;
  if (!accusing && user->id != ENEMY_ID_FIRST + ENEMY_ROW_LETHE)
    return BOSS_AIM_STOCK;
  for (i = 0; i < count; i++) {
    struct Unit *member = Unit_GetFar(unitIds[i]);
    s32 score;

    if (member->hp <= 0 || member->hpMax <= 0 || (accusing ? count > 1 && (targetPositions[i] & 7) == accused : member->defendLevel != 0))
      continue;
    score = accusing ? member->atk : action->effect == ABILITY_EFFECT_AGILITY_DOWN ? member->agi : 1000 - member->hp * 1000 / member->hpMax;
    if (score > bestScore) {
      bestScore = score;
      best = i;
    }
  }
  return best;
}

/// The king's soldiers, three together (enemies.c, row 220). One shuts a member of the party in (Surround: slower), and the rest go for
/// whoever is slowed. One left alone surrounds nobody. The order to hit harder is given while someone on their side still lacks it.
enum SoldierSlot { SOLDIER_SURROUND, SOLDIER_ORDER, SOLDIER_ATTACK };
#define IS_KINGS_SOLDIER(unit) ((unit)->id == ENEMY_ID_FIRST + ENEMY_ROW_KINGS_SOLDIER)
static s32 BossAI_SoldiersStanding(void) {
  s32 index, unitId, standing = 0;

  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++) {
    unitId = gBattleWork->enemyIds[index];
    if (unitId != BATTLE_UNIT_REMOVED && IS_KINGS_SOLDIER(Unit_GetFar(unitId)) && Unit_GetFar(unitId)->hp > 0)
      standing++;
  }
  return standing;
}

static void BossAI_SoldiersBeginRound(void) {
  s32 index, unitId, slot;

  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++) {
    struct Unit *unit;

    unitId = gBattleWork->enemyIds[index];
    if (unitId == BATTLE_UNIT_REMOVED || !IS_KINGS_SOLDIER(unit = Unit_GetFar(unitId)))
      continue;
    for (slot = 0; slot < SOLDIER_ATTACK; slot++)
      if (unit->aiActionIndex & (3u << GUARD_WAIT_SHIFT(slot)))
        unit->aiActionIndex -= 1u << GUARD_WAIT_SHIFT(slot);
  }
}

static void BossAI_SoldierNoteTurn(struct Unit *unit, struct BattleAction *request) {
  s32 slot = BossAI_RequestSlot(unit, request);

  if (slot == SOLDIER_SURROUND || slot == SOLDIER_ORDER)
    unit->aiActionIndex |= 3u << GUARD_WAIT_SHIFT(slot);
}

static s32 BossAI_SoldierChooseSlot(struct Unit *unit) {
  s32 hurt, plain, roll = Battle_RandomFar() & 0xff;

  BossAI_GuardSide(&hurt, &plain, 2);
  if ((unit->aiActionIndex >> GUARD_WAIT_SHIFT(SOLDIER_SURROUND) & 3) == 0 && roll < 120 && BossAI_SoldiersStanding() > 1)
    return SOLDIER_SURROUND;
  if (plain && (unit->aiActionIndex >> GUARD_WAIT_SHIFT(SOLDIER_ORDER) & 3) == 0 && roll >= 216)
    return SOLDIER_ORDER;
  return SOLDIER_ATTACK + (Battle_RandomFar() & 0xff) % 6; // his blade, one way or another
}

/// Whoever has been shut in, three times in four; not one who is guarding.
static s32 BossAI_SoldierChooseTarget(struct AbilityDefinition *action, const s32 *unitIds, s32 count) {
  s32 i;

  if (action->range == 1 && action->targetMode == ABILITY_TARGET_FOES && (Battle_RandomFar() & 0xff) < 192)
    for (i = 0; i < count; i++) {
      struct Unit *member = Unit_GetFar(unitIds[i]);

      if (member->hp > 0 && member->agilityStage < 0 && member->defendLevel == 0)
        return i;
    }
  return BOSS_AIM_STOCK;
}

/// Starts a round for the bosses: their per-round memory is cleared and their
/// view of the party brought up to date. Called once a round by
/// BattleTurnOrder_Sort, before anyone acts.
void BossAI_BeginRound(void) {
  BossLearn_BeginRound();
  BossAI_KegareBeginRound();
  BossAI_AshBeginRound();
  BossAI_AshGateBeginRound();
  BossAI_HeartBeginRound();
  BossAI_MysteryBeginRound();
  BossAI_WraithBeginRound();
  BossAI_AtroposBeginRound();
  BossAI_MothBeginRound();
  BossAI_GuardBeginRound();
  BossAI_SoldiersBeginRound();
  Four_BeginRound();
}

/// Records a turn that was really staged (result 0). Called by
/// BattleStaging_DispatchAction after the turn, with the request it settled.
/// A turn that failed changes nothing.
void BossAI_NoteTurn(struct BattleAction *request, s32 result) {
  struct Unit *unit;

  BossAI_KegareNoteTurn(request, result);
  if (result != 0 || request->unitId == BATTLE_UNIT_LIST_END)
    return;
  BossAI_MothWatch(request);
  Four_NoteTurn(request);
  unit = Unit_GetFar(request->unitId);
  if ((unit->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA_XIAN &&
       request->parameter == ARENA_RECOVERY) ||
      (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_MAELIS && request->parameter == ARENA_PLY_WELL))
    unit->aiActionIndex |= ARENA_HEAL_USED;
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_LAMP_MOTH)
    BossAI_MothNoteTurn(unit, request);
  else if (IS_GUARD_ID(unit->id))
    BossAI_GuardNoteTurn(unit, request);
  else if (IS_KINGS_SOLDIER(unit))
    BossAI_SoldierNoteTurn(unit, request);
  else if (unit->id == ENEMY_ID_FIRST + ENEMY_ASH_JENNA_VALE)
    BossAI_AshNoteTurn(unit, request);
  else if (unit->id == ENEMY_ID_FIRST + ASH_GATE_ROW)
    BossAI_AshGateNoteTurn(unit, request);
  else if ((unit->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART || unit->id == ENEMY_ID_FIRST + 165))
    BossAI_HeartNoteTurn(unit, request);
  else if (IS_MYSTERY_SOLO_ID(unit->id) || unit->id == ENEMY_RIFT_MYSTERY_LEADER)
    BossAI_MysteryNoteTurn(unit, request);
  else if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_VENGEFUL_WRAITH)
    BossAI_WraithNoteTurn(unit, request);
  else if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_MENARDI_ATROPOS)
    BossAI_AtroposNoteTurn(unit, request);
}

/// A boss's pick of a place in its action list. Returns slot unchanged for
/// every other enemy, without drawing a random number. Called by
/// BattleAI_ChooseAction at an enemy's turn; firstPick is 0 on a re-pick after
/// a refused move.
s32 BossAI_ChooseSlot(struct Unit *unit, s32 slot, s32 firstPick) {
  struct Unit *other;

  /* ??? and Heart together act once a round each; whoever is left acts twice. */
  if (unit->id == ENEMY_RIFT_MYSTERY_LEADER || unit->id == ENEMY_ID_FIRST + 165) {
    other = BossAI_FindRow(unit->id == ENEMY_RIFT_MYSTERY_LEADER ? 165 : ENEMY_RIFT_MYSTERY_LEADER - ENEMY_ID_FIRST);
    if (other == 0 || other->hp <= 0)
      unit->actionsPerRound = 2;
    else if (unit->id == ENEMY_ID_FIRST + 165) {
      /* She keeps her two greatest blows until she stands alone. */
      slot = BossAI_HeartChooseSlot(unit, slot, firstPick);
      return slot == HEART_OUTER_SPACE || slot == 2 ? HEART_DEATH_PLUNGE : slot;
    }
  }
  /* A grown boss left alone against four doesn't stand and take it: twice a round. */
  if (IS_LEARNING_BOSS(unit) && !IS_MYSTERY_SOLO_ID(unit->id) && (BossHelp_Row(unit) >= 0 ? unit->level >= 17 : unit->level >= 28 && unit->actionsPerRound < 2)) {
    s32 index, left = 0;

    for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++)
      if (gBattleWork->enemyIds[index] != BATTLE_UNIT_REMOVED && Unit_GetFar(gBattleWork->enemyIds[index])->hp > 0)
        left++;
    if (left == 1)
      unit->actionsPerRound = 2;
    else if (BossHelp_Row(unit) >= 0 && unit->id != ENEMY_ID_FIRST + ENEMY_ROW_CORVUS && unit->id != ENEMY_ID_FIRST + ENEMY_ROW_UNDERTOW)
      unit->actionsPerRound = 1; /* its company makes up the turns */
  }
  /* Vaelen, the last enemy of Nereth: below half she stops being patient. */
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_VAELEN && unit->hp * 2 <= unit->hpMax)
    unit->actionsPerRound = 3;
  // Suhalla Heart pursues Isaac personally. Later Dark Blessing slots
  // become a normal strike if Isaac is alive and at or below one third HP.
  // Keep the opening debuff pair and all retry picks unchanged; never
  // pressure a downed or absent Isaac. No extra actions or new abilities.
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART_CAMPAIGN &&
      firstPick && (slot == 5 || slot == 7)) {
    s32 index;
    for (index = 0; gBattleWork->partyUnits[index] != BATTLE_UNIT_LIST_END;
         index++) {
      if (gBattleWork->partyUnits[index] == ISAAC) {
        struct Unit *isaac = Unit_GetFar(ISAAC);
        if (isaac->hp > 0 && isaac->hp * 3 <= isaac->hpMax)
          return 2;  // Campaign list: ABILITY_ATTACK.
        break;
      }
    }
  }
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE)
    return BossAI_KegareChooseSlot(unit, slot, firstPick);
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ASH_JENNA_VALE)
    return BossAI_AshChooseSlot(unit, slot, firstPick);
  if (unit->id == ENEMY_ID_FIRST + ASH_GATE_ROW)
    return BossAI_AshGateChooseSlot(unit, slot);
  if ((unit->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART || unit->id == ENEMY_ID_FIRST + 165))
    return BossAI_HeartChooseSlot(unit, slot, firstPick);
  if (unit->id == ENEMY_RIFT_MYSTERY_LEADER)
    return BossAI_RiftCommanderChooseSlot(unit, slot, firstPick);
  if (IS_MYSTERY_SOLO_ID(unit->id))
    return BossAI_MysteryChooseSlot(unit, slot, firstPick);
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_VENGEFUL_WRAITH)
    return BossAI_WraithChooseSlot(unit, firstPick);
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_MENARDI_ATROPOS)
    return BossAI_AtroposChooseSlot(unit, firstPick);
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_LAMP_MOTH)
    return BossAI_MothChooseSlot(unit, firstPick);
  if (IS_GUARD_ID(unit->id))
    return BossAI_GuardChooseSlot(unit, firstPick);
  if ((unit)->id >= ENEMY_ID_FIRST + ENEMY_ROW_MAKARIA && (unit)->id <= ENEMY_ID_FIRST + ENEMY_ROW_UNDERTOW)
    return Four_ChooseSlot(unit, firstPick);
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_WHEELBACK || (unit->id == ENEMY_ID_WIDE && unit->enemyId >= ENEMY_ID_FIRST + ENEMY_ROW_SALTPAW && unit->enemyId <= ENEMY_ID_FIRST + ENEMY_ROW_CINDERBACK))
    return Hunt_ChooseSlot(unit);
  if (IS_KINGS_SOLDIER(unit))
    return BossAI_SoldierChooseSlot(unit);
  return slot;
}

/// The chief can coordinate a strike only while another hired thief can
/// actually follow his orders. There are two copies of row 179 in this
/// formation: scan all slots rather than asking FindRow for the first one.
static s32 BossAI_AltinChiefHasCrew(void) {
  s32 i;
  for (i = 0; gBattleWork->enemyIds[i] != BATTLE_UNIT_LIST_END; i++) {
    s32 id = gBattleWork->enemyIds[i];
    struct Unit *member;
    if (id == BATTLE_UNIT_REMOVED) continue;
    member = Unit_GetFar(id);
    if (member->id == ENEMY_ID_FIRST + ENEMY_ROW_ALTIN_HIRED_THIEF &&
        member->hp > 0 && !member->sleep && !member->stun)
      return 1;
  }
  return 0;
}

/// Altin's hired crew exploits an exposed casualty while its leader can
/// direct them. A defensive command, recovery or incapacitating the chief
/// removes this preference. Never choose an invalid candidate or change the
/// stock choice for other enemies, area abilities or non-damaging actions.
static s32 BossAI_AltinCrewTarget(const s32 *unitIds, s32 count) {
  struct Unit *chief = BossAI_FindRow(ENEMY_ROW_ALTIN_THIEF_CHIEF);
  s32 best = BOSS_AIM_STOCK;
  s32 i;
  if (!chief || chief->hp <= 0 || chief->sleep || chief->stun)
    return best;
  for (i = 0; i < count; i++) {
    struct Unit *member = Unit_GetFar(unitIds[i]);
    if (member->hp <= 0 || member->hpMax <= 0 || member->defendLevel ||
        (member->hp * 2 > member->hpMax && member->defenseStage >= 0))
      continue;
    if (best < 0 || member->hp * Unit_GetFar(unitIds[best])->hpMax <
        Unit_GetFar(unitIds[best])->hp * member->hpMax)
      best = i;
  }
  return best;
}

/// A boss's aim at foes, from the candidates BattleAI_ChooseTarget settled.
/// Returns the index to aim at, BOSS_AIM_STOCK for the stock random pick, or
/// BOSS_AIM_NONE when no candidate is fit. Other units get BOSS_AIM_STOCK
/// without drawing a random number.
s32 BossAI_ChooseTarget(s32 userId, struct AbilityDefinition *action,
                        const s32 *unitIds, const s32 *targetPositions,
                        s32 count) {
  struct Unit *user = Unit_GetFar(userId);
  s32 i;

  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_LAMP_MOTH && userId > ALLY_MAX)
    return BossAI_MothChooseTarget(user, action, unitIds, count);
  if (IS_GUARD_ID(user->id) && userId > ALLY_MAX)
    return BossAI_GuardChooseTarget(user, action, unitIds, targetPositions, count);
  if (((user)->id >= ENEMY_ID_FIRST + ENEMY_ROW_MAKARIA && (user)->id <= ENEMY_ID_FIRST + ENEMY_ROW_UNDERTOW) && userId > ALLY_MAX)
    return Four_ChooseTarget(user, action, unitIds, count);
  if (IS_KINGS_SOLDIER(user) && userId > ALLY_MAX)
    return BossAI_SoldierChooseTarget(action, unitIds, count);

  // Sarah's rematches: read the opening rather than changing the pike
  // repertoire. Vault retains the announced introductory rhythm and aim.
  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_SARAH &&
      userId > ALLY_MAX && action->targetMode == ABILITY_TARGET_FOES &&
      action->range == 1 &&
      (action->flags & ABILITY_FORMULA_MASK) == ABILITY_FORMULA_ATTACK_MULTIPLIED &&
      (GameFlag_GetFar(FLAG_DARK_SARAH_STAGE_BIT0) ||
       GameFlag_GetFar(FLAG_DARK_SARAH_STAGE_BIT1))) {
    s32 best = BOSS_AIM_STOCK;
    s32 bestScore = -1;
    for (i = 0; i < count; i++) {
      struct Unit *member = Unit_GetFar(unitIds[i]);
      s32 score;
      if (member->hp <= 0 || member->defendLevel != 0)
        continue;
      if (action->effect == ABILITY_EFFECT_ATTACK_DOWN && member->attackStage >= 0)
        score = member->atk;
      else if (action->effect == ABILITY_EFFECT_DEFENSE_DOWN && member->defenseStage >= 0)
        score = member->def;
      else if (action->effect == ABILITY_EFFECT_NONE && action->power == 18 &&
               member->defenseStage < 0)
        score = -member->defenseStage;
      else
        continue;
      if (score > bestScore) {
        bestScore = score;
        best = i;
      }
    }
    if (best >= 0)
      return best;
  }

  // Xian Aja tests whether the convoy can protect a weakened companion.
  // Cyclone Slash lowers resistance; Swift Strike seeks that opening.
  // Defend still mitigates the blow: do not redirect away from a guard.
  if ((user->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA_XIAN ||
       user->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA_KALAY) &&
      userId > ALLY_MAX && action->targetMode == ABILITY_TARGET_FOES &&
      action->range == 1 && action->element == ELEMENT_JUPITER &&
      (action->flags & ABILITY_FORMULA_MASK) == ABILITY_FORMULA_ATTACK &&
      action->effect == ABILITY_EFFECT_TRIPLE_BLOW_1_IN_4) {
    s32 best = BOSS_AIM_STOCK;
    for (i = 0; i < count; i++) {
      struct Unit *member = Unit_GetFar(unitIds[i]);
      if (member->hp <= 0 || member->resistanceStage >= 0)
        continue;
      if (best < 0 || member->resistanceStage <
          Unit_GetFar(unitIds[best])->resistanceStage)
        best = i;
    }
    if (best >= 0)
      return best;
  }

  // The chief joins the crew's pressure with either a plain strike or his
  // existing Slice. When both accomplices are down or disabled, his stock
  // weighted choice returns. No ability, action count or damage is changed.
  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_ALTIN_THIEF_CHIEF &&
      userId > ALLY_MAX && action->targetMode == ABILITY_TARGET_FOES &&
      action->range == 1 && BossAI_AltinChiefHasCrew() &&
      (((action->flags & ABILITY_FORMULA_MASK) == ABILITY_FORMULA_ATTACK &&
        action->effect == ABILITY_EFFECT_NONE) ||
       ((action->flags & ABILITY_FORMULA_MASK) == ABILITY_FORMULA_ATTACK_MULTIPLIED &&
        action->effect == ABILITY_EFFECT_DOUBLE_BLOW_60)))
    return BossAI_AltinCrewTarget(unitIds, count);

  // The relief ambush uses dedicated row 179 with random stock targeting.
  // Only single-target physical strikes are coordinated; other moves and
  // other encounters use their existing rules.
  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_ALTIN_HIRED_THIEF &&
      userId > ALLY_MAX && action->range == 1 &&
      (action->flags & ABILITY_FORMULA_MASK) == ABILITY_FORMULA_ATTACK &&
      action->effect == ABILITY_EFFECT_NONE)
    return BossAI_AltinCrewTarget(unitIds, count);

  // Suhalla Heart pursues Isaac with direct strikes, but Heartrender
  // suppresses the most dangerous physical attacker. Native targeting has
  // already filtered effect eligibility; use current attack, including
  // buffs/debuffs, and prefer Isaac only on a tie. No extra RNG or actions.
  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART_CAMPAIGN &&
      userId > ALLY_MAX && action->range == 1 &&
      action->targetMode == ABILITY_TARGET_FOES) {
    if (action->effect == ABILITY_EFFECT_ATTACK_DOWN_2) {
      s32 best = BOSS_AIM_STOCK;
      for (i = 0; i < count; i++) {
        struct Unit *member = Unit_GetFar(unitIds[i]);
        if (member->hp <= 0)
          continue;
        if (best < 0 || member->atk > Unit_GetFar(unitIds[best])->atk ||
            (member->atk == Unit_GetFar(unitIds[best])->atk &&
             unitIds[i] == ISAAC))
          best = i;
      }
      if (best >= 0)
        return best;
    } else {
      for (i = 0; i < count; i++) {
        if (unitIds[i] == ISAAC)
          return i;
      }
    }
  }

  // Lalivero Kegare pressures a healer who can still cast. Keep the
  // opening Hail Prism random; aim only the late Hail at active Mia.
  // The stock ordered action index has advanced to 7 before targeting.
  // Guard still mitigates damage, and all other moves retain their aim.
  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE_CAMPAIGN &&
      userId > ALLY_MAX && action->targetMode == ABILITY_TARGET_FOES &&
      action->range == 3 && action->element == ELEMENT_MERCURY &&
      (action->flags & ABILITY_FORMULA_MASK) == ABILITY_FORMULA_DAMAGE &&
      action->power == 90 && ((user->aiActionIndex >> 1) & 7) == 7) {
    for (i = 0; i < count; i++) {
      struct Unit *member = Unit_GetFar(unitIds[i]);
      if (unitIds[i] == MIA && member->hp > 0 && member->pp > 0 &&
          !member->psySeal)
        return i;
    }
  }

  // The campaign double follows a successful seal with a direct blow at
  // Mia. Restoring her Psynergy removes this priority. Other party members,
  // area attacks and the optional superboss keep their original targeting.
  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE_CAMPAIGN &&
      userId > ALLY_MAX && action->range == 1 &&
      (action->flags & ABILITY_FORMULA_MASK) == ABILITY_FORMULA_ATTACK &&
      action->effect != ABILITY_EFFECT_DRAIN_PP &&
      action->effect != ABILITY_EFFECT_SEAL) {
    for (i = 0; i < count; i++) {
      struct Unit *member = Unit_GetFar(unitIds[i]);
      if (unitIds[i] == MIA && member->hp > 0 && member->psySeal) {
        s32 j;
        s32 best = -1;
        // Defending the sealed healer counters the follow-up. If another
        // exposed living foe is reachable, strike the most injured one.
        if (member->defendLevel != 0) {
          for (j = 0; j < count; j++) {
            struct Unit *other = Unit_GetFar(unitIds[j]);
            if (unitIds[j] == MIA || other->hp <= 0 || other->hpMax <= 0 ||
                other->defendLevel != 0)
              continue;
            if (best < 0 || other->hp * Unit_GetFar(unitIds[best])->hpMax <
                Unit_GetFar(unitIds[best])->hp * other->hpMax)
              best = j;
          }
        }
        return best >= 0 ? best : i;
      }
    }
  }

  // Kegare tries to silence the healer whose identity she stole.
  // Only prefer Mia for single-target Psynergy denial, never force a dead,
  // empty-PP or already sealed target. Other attacks retain stock aim.
  if ((user->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE_CAMPAIGN ||
       user->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE_MOGALL ||
       user->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE_ALTIN) &&
      userId > ALLY_MAX && action->range == 1 &&
      (action->effect == ABILITY_EFFECT_DRAIN_PP ||
       action->effect == ABILITY_EFFECT_SEAL)) {
    for (i = 0; i < count; i++) {
      struct Unit *member = Unit_GetFar(unitIds[i]);
      if (unitIds[i] == MIA && member->hp > 0 && member->pp > 0 &&
          (action->effect != ABILITY_EFFECT_SEAL || !member->psySeal))
        return i;
    }
    return BossAI_AimAtPp(unitIds, count,
                          action->effect == ABILITY_EFFECT_SEAL);
  }

  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE) {
    if (action->effect == ABILITY_EFFECT_DRAIN_PP ||
        action->effect == ABILITY_EFFECT_SEAL)
      return BossAI_AimAtPp(unitIds, count,
                            action->effect == ABILITY_EFFECT_SEAL);
    return BossAI_KegareChooseTarget(unitIds, targetPositions, count, userId);
  }
  if (user->id == ENEMY_ID_FIRST + ASH_GATE_ROW && userId > ALLY_MAX)
    return BossAI_AshGateChooseTarget(action, unitIds, count);
  if (user->id == ENEMY_ID_FIRST + ENEMY_ASH_JENNA_VALE &&
      userId > ALLY_MAX) {
    if (action->effect == ABILITY_EFFECT_DRAIN_PP)
      return BossAI_AimAtPp(unitIds, count, 0);
    return BossAI_AshChooseTarget(user, targetPositions, count);
  }
  if (user->id == ENEMY_RIFT_MYSTERY_LEADER && userId > ALLY_MAX &&
      action->effect == ABILITY_EFFECT_DRAIN_PP)
    return BossAI_AimAtPp(unitIds, count, 0);
  if (IS_MYSTERY_SOLO_ID(user->id) &&
      userId > ALLY_MAX) {
    if (action->effect == ABILITY_EFFECT_DRAIN_PP ||
        action->effect == ABILITY_EFFECT_SEAL)
      return BossAI_AimAtPp(unitIds, count,
                            action->effect == ABILITY_EFFECT_SEAL);
    return BossAI_AimAwayFromLast(user, targetPositions, count);
  }
  if ((user->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART || user->id == ENEMY_ID_FIRST + 165) && userId > ALLY_MAX)
    return BossAI_HeartChooseTarget(user, action, unitIds, targetPositions,
                                    count);
  return BOSS_AIM_STOCK;
}

/// A boss who has just picked something she has already shown tries a move
/// nobody has seen instead, more often than not, until all of them are out.
s32 BossAI_Unused(struct Unit *unit, s32 unitId, s32 slot) {
  u8 *shown = &gBattleWork->bossShownMoves[unitId & 7];
  s32 row = UNIT_KIND(unit) - ENEMY_ID_FIRST, fresh, i;

  if (row == ENEMY_ROW_VENGEFUL_WRAITH)
    fresh = unit->hp * 2 <= unit->hpMax ? 0x4f : 0x47;
  else if (row == ENEMY_ROW_HEART)
    fresh = 0xfd;
  else if (unit->id == ENEMY_RIFT_MYSTERY_LEADER || row == ENEMY_ROW_MYSTERY_LEADER)
    fresh = 0xfd;
  else if (row == ENEMY_ROW_LETHE)
    fresh = 0xff;
  else if (row == ENEMY_ROW_ACHLYS)
    fresh = 0xf6;
  else if (row == ENEMY_ROW_NEMESIS)
    fresh = 0xff;
  else if (row == 165) {
    /* Beside ??? she keeps her two greatest blows until she stands alone. */
    struct Unit *other = BossAI_FindRow(ENEMY_RIFT_MYSTERY_LEADER - ENEMY_ID_FIRST);
    fresh = other == 0 || other->hp <= 0 ? 0xfd : 0xd9;
  }
  else
    return slot;
  if ((fresh & ~*shown) == 0)
    *shown = 0; /* all of them seen: round again, so that no move is forgotten late in a long fight */
  fresh &= ~*shown;
  if ((*shown >> slot) & 1 && fresh != 0 && (Battle_RandomFar() & 0xff) < 176) {
    i = Battle_RandomFar() & 7;
    while (!((fresh >> i) & 1))
      i = (i + 1) & 7;
    slot = i;
  }
  *shown |= 1 << slot;
  return slot;
}
