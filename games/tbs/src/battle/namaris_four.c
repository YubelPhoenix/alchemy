// Makaria, Keres, Melinoe and Alecto, the four of Namaris (Ashfall, 29 December
// 2026). Out of the battle bank, which is full (as party_join.c is); boss_ai.c,
// enemy_ai.c and target_exec.c call it.
#include "battle_internal.h"

// Undertow, of the Drowned Reach's drains, is the fifth: it fights the same way.

#define FOUR_AIM_STOCK (-1)
#define IS_PARTY_UNIT(unitId) ((unitId) >= 0 && (unitId) <= ALLY_MAX)

static struct Unit *Four_FindRow(s32 row) {
  s32 index;

  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++)
    if (gBattleWork->enemyIds[index] != BATTLE_UNIT_REMOVED && Unit_GetFar(gBattleWork->enemyIds[index])->id == ENEMY_ID_FIRST + row)
      return Unit_GetFar(gBattleWork->enemyIds[index]);
  return 0;
}

/// Where a move is in her list, or -1.
static s32 Four_RequestSlot(struct Unit *unit, struct BattleAction *request) {
  struct EnemyDefinition *enemy = (struct EnemyDefinition *)Enemy_GetDefinitionFar(UNIT_KIND(unit));
  s32 slot;

  if (request->command != COMMAND_ENEMY_ABILITY && request->command != COMMAND_PSYNERGY)
    return -1;
  for (slot = 0; slot < 8; slot++)
    if (enemy->abilities[slot] == request->parameter)
      return slot;
  return -1;
}

#define IS_FOUR_ID(id) ((id) >= ENEMY_ID_FIRST + ENEMY_ROW_MAKARIA && (id) <= ENEMY_ID_FIRST + ENEMY_ROW_UNDERTOW)
#define FOUR_ROW(unit) ((unit)->id - ENEMY_ID_FIRST - ENEMY_ROW_MAKARIA)
enum { FOUR_MAKARIA, FOUR_KERES, FOUR_MELINOE, FOUR_ALECTO, FOUR_UNDERTOW };
/// Slots as in enemies.c, rows 221 to 224. The last of each is what she
/// prepares; what comes of it is not in her list.
enum { MAKARIA_LEECH, MAKARIA_ASURA, MAKARIA_OMEN, MAKARIA_BLESSING, MAKARIA_GAIA, MAKARIA_STILL, MAKARIA_MEASURE, FOUR_PREPARE,
       KERES_SONIC = 0, KERES_CYCLONE, KERES_QUICK, KERES_DASH, KERES_TEMPEST, KERES_LIGHT, KERES_CROSSWIND,
       MELINOE_LEECH = 0, MELINOE_STAR, MELINOE_SEAL, MELINOE_FROTH, MELINOE_HOWL, MELINOE_BORROW, MELINOE_DAWN,
       ALECTO_DIVER = 0, ALECTO_VORPAL, ALECTO_BERSERK, ALECTO_PYROCLASM, ALECTO_SUPERNOVA, ALECTO_REPRISAL, ALECTO_SPARK,
       UNDERTOW_JAWS = 0, UNDERTOW_DRAG, UNDERTOW_FROTH, UNDERTOW_PRISM, UNDERTOW_SPRAY, UNDERTOW_COIL, UNDERTOW_GROW };
/// aiActionIndex: rounds before a move comes again, two bits a slot, from bit
/// 4; then who last cast (Melinoe), three bits, the party place plus one.
#define FOUR_WAIT(slot) (4 + (slot) * 2)
#define FOUR_CASTER_SHIFT 20
#define FOUR_CASTER_BITS (7u << FOUR_CASTER_SHIFT)
/// Two spare bytes of the unit: the moves she has shown, and what she is doing.
#define FOUR_SEEN(unit) ((unit)->paddingBeforeDjinn[0])
#define FOUR_STATE(unit) ((unit)->paddingBeforeDjinn[1])
#define FOUR_CHARGE 7u  ///< who is marked, the unit plus one; 7 nobody in particular
#define FOUR_STANCE 8u  ///< Still Heart or Red Reprisal is up
/// Either was begun this round. She acts twice a round when alone: what she
/// prepares waits until the party has had a whole round to answer, and a stance
/// lasts to the end of the next.
#define FOUR_FRESH 16u
static const u8 sFourWait[5][8] = {
    {2, 1, 3, 2, 2, 3, 2, 3},
    {1, 2, 1, 1, 2, 2, 2, 3},
    {2, 2, 3, 1, 3, 2, 3, 3},
    {1, 1, 3, 2, 2, 3, 2, 3},
    {1, 1, 1, 1, 3, 3, 3, 3}};
static const u8 sFourWeight[5][8] = {
    {4, 3, 2, 2, 3, 3, 4, 7},
    {4, 3, 3, 3, 2, 3, 3, 6},
    {3, 3, 2, 4, 2, 5, 3, 6},
    {3, 3, 2, 3, 3, 4, 4, 6},
    {4, 4, 3, 3, 3, 2, 3, 7}};
static const u16 sFourRelease[5] = {ABILITY_MAKARIA_FINAL_MERCY, ABILITY_KERES_FATAL_PURSUIT,
                                    ABILITY_MELINOE_PHANTOM_REQUIEM, ABILITY_ALECTO_CRIMSON_JUDGMENT,
                                    ABILITY_UNDERTOW_FLOOD};

static s32 Four_Raised(struct Unit *member) {
  return (member->attackStage > 0 ? member->attackStage : 0) + (member->defenseStage > 0 ? member->defenseStage : 0) +
         (member->agilityStage > 0 ? member->agilityStage : 0) + (member->resistanceStage > 0 ? member->resistanceStage : 0);
}

/// Everyone's round: waits run down.
void Four_BeginRound(void) {
  s32 row, slot;

  Half_BeginRound();
  for (row = ENEMY_ROW_MAKARIA; row <= ENEMY_ROW_UNDERTOW; row++) {
    struct Unit *unit = Four_FindRow(row);

    if (unit == 0 || unit->hp <= 0)
      continue;
    for (slot = 0; slot < 8; slot++)
      if (unit->aiActionIndex & (3u << FOUR_WAIT(slot)))
        unit->aiActionIndex -= 1u << FOUR_WAIT(slot);
    if (FOUR_STATE(unit) & FOUR_FRESH)
      FOUR_STATE(unit) &= ~FOUR_FRESH;
    else
      FOUR_STATE(unit) &= ~FOUR_STANCE;
  }
}

/// A turn that was really taken, by anyone.
void Four_NoteTurn(struct BattleAction *request) {
  struct Unit *unit = Unit_GetFar(request->unitId), *melinoe;
  s32 slot;

  if (IS_PARTY_UNIT(request->unitId)) {
    melinoe = Four_FindRow(ENEMY_ROW_MELINOE);
    if (melinoe != 0 && (request->command == COMMAND_PSYNERGY || request->command == COMMAND_SUMMON || request->command == COMMAND_DJINN))
      melinoe->aiActionIndex = (melinoe->aiActionIndex & ~FOUR_CASTER_BITS) | ((u32)((request->unitId + 1) & 7) << FOUR_CASTER_SHIFT);
    return;
  }
  if (!IS_FOUR_ID(unit->id))
    return;
  slot = Four_RequestSlot(unit, request);
  if (slot != FOUR_PREPARE && !(FOUR_STATE(unit) & FOUR_FRESH))
    FOUR_STATE(unit) &= ~FOUR_CHARGE; // spent, or broken off
  if (slot >= 0) {
    FOUR_SEEN(unit) |= 1 << slot;
    unit->aiActionIndex &= ~(3u << FOUR_WAIT(slot));
    unit->aiActionIndex |= (u32)sFourWait[FOUR_ROW(unit)][slot] << FOUR_WAIT(slot);
  }
}

/// What she prepared last turn, or 0. Whoever was marked and has fallen since
/// is let go.
s32 Four_Release(struct Unit *unit) {
  s32 marked;

  if (!IS_FOUR_ID(unit->id))
    return 0;
  marked = FOUR_STATE(unit) & FOUR_CHARGE;
  if (marked == 0 || (FOUR_STATE(unit) & FOUR_FRESH))
    return 0;
  if (marked != FOUR_CHARGE && Unit_GetFar(marked - 1)->hp <= 0) {
    FOUR_STATE(unit) &= ~FOUR_CHARGE;
    return 0;
  }
  return sFourRelease[FOUR_ROW(unit)];
}

/// Which of her moves make sense now, a bit for each.
static u32 Four_Useful(struct Unit *unit) {
  u32 useful = 0xff;
  s32 index, hurt = 0, whole = 0, raised = 0, held = 0, unsealed = 0, sighted = 0, unhaunted = 0, pp = 0, standing = 0, other = 0;
  s32 mine = unit->hp * 100 / unit->hpMax;

  for (index = 0; gBattleWork->partyUnits[index] != BATTLE_UNIT_LIST_END; index++) {
    struct Unit *member = Unit_GetFar(gBattleWork->partyUnits[index]);

    if (member->hp <= 0)
      continue;
    standing++;
    if (member->hp * 100 < member->hpMax * 55)
      hurt = 1;
    if (member->hp * 100 > member->hpMax * 60)
      whole = 1;
    if (Four_Raised(member) != 0)
      raised = 1;
    if (member->stun != 0 || member->sleep != 0 || member->psySeal != 0)
      held = 1;
    else
      unsealed = 1;
    if (member->delusion == 0)
      sighted = 1;
    if (member->haunt == 0)
      unhaunted = 1;
    if (member->pp > 15)
      pp = 1;
  }
  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++) {
    s32 id = gBattleWork->enemyIds[index];

    if (id != BATTLE_UNIT_REMOVED && Unit_GetFar(id)->hp > 0 && IS_FOUR_ID(Unit_GetFar(id)->id) &&
        (FOUR_STATE(Unit_GetFar(id)) & FOUR_CHARGE) != 0)
      other = 1;
  }
#define FOUR_NOT(slot) useful &= ~(1u << (slot))
  if (other)
    FOUR_NOT(FOUR_PREPARE);
  switch (FOUR_ROW(unit)) {
  case FOUR_MAKARIA:
    if (mine > 92)
      FOUR_NOT(MAKARIA_LEECH);
    if (!unhaunted)
      FOUR_NOT(MAKARIA_OMEN);
    if (mine > 85)
      FOUR_NOT(MAKARIA_STILL);
    if (!whole)
      FOUR_NOT(MAKARIA_MEASURE);
    if (!hurt)
      FOUR_NOT(FOUR_PREPARE);
    break;
  case FOUR_KERES:
    if (standing < 2) {
      FOUR_NOT(KERES_CROSSWIND);
      FOUR_NOT(FOUR_PREPARE);
    }
    break;
  case FOUR_MELINOE:
    if (!pp)
      FOUR_NOT(MELINOE_LEECH);
    if (!sighted)
      FOUR_NOT(MELINOE_STAR);
    if (held || !unsealed)
      FOUR_NOT(MELINOE_SEAL);
    if (held)
      FOUR_NOT(MELINOE_HOWL);
    if (!raised)
      FOUR_NOT(MELINOE_BORROW);
    if ((unit->aiActionIndex & FOUR_CASTER_BITS) == 0)
      FOUR_NOT(FOUR_PREPARE);
    break;
  case FOUR_UNDERTOW:
    if (unit->defenseStage > 0)
      FOUR_NOT(UNDERTOW_COIL);
    if (mine > 60)
      FOUR_NOT(UNDERTOW_GROW);
    if (!sighted)
      FOUR_NOT(UNDERTOW_SPRAY);
    break;
  default:
    if (unit->attackStage > 0)
      FOUR_NOT(ALECTO_BERSERK);
    if (mine < 25)
      FOUR_NOT(ALECTO_SPARK);
    if (mine > 75)
      FOUR_NOT(FOUR_PREPARE);
    break;
  }
#undef FOUR_NOT
  return useful;
}

/// Her move: by weight, among what is useful and rested. One she hasn't shown
/// comes four times as readily, so that all eight are seen.
s32 Four_ChooseSlot(struct Unit *unit, s32 firstPick) {
  u32 useful;
  s32 slot, total = 0, weight[8], roll, row = FOUR_ROW(unit);

  if (!firstPick)
    return row == FOUR_MAKARIA ? MAKARIA_ASURA : row == FOUR_KERES ? KERES_DASH : row == FOUR_MELINOE ? MELINOE_STAR : row == FOUR_UNDERTOW ? UNDERTOW_DRAG : ALECTO_VORPAL;
  useful = Four_Useful(unit);
  for (slot = 0; slot < 8; slot++) {
    weight[slot] = 0;
    if (!((useful >> slot) & 1) || ((unit->aiActionIndex >> FOUR_WAIT(slot)) & 3) != 0)
      continue;
    weight[slot] = sFourWeight[row][slot] * (((FOUR_SEEN(unit) >> slot) & 1) ? 1 : 4);
    total += weight[slot];
  }
  if (total == 0)
    return row == FOUR_MAKARIA ? MAKARIA_ASURA : row == FOUR_KERES ? KERES_DASH : row == FOUR_MELINOE ? MELINOE_FROTH : row == FOUR_UNDERTOW ? UNDERTOW_JAWS : ALECTO_VORPAL;
  roll = (Battle_RandomFar() & 0xffff) % total;
  for (slot = 0; slot < 7 && roll >= weight[slot]; slot++)
    roll -= weight[slot];
  return slot;
}

/// Whom she goes for: each move has its own reason. Whoever is defending is
/// mostly left alone, but not once marked.
s32 Four_ChooseTarget(struct Unit *user, struct AbilityDefinition *action, const s32 *unitIds, s32 count) {
  s32 i, best = FOUR_AIM_STOCK, bestScore = -10000, marked = FOUR_STATE(user) & FOUR_CHARGE;
  s32 move = action - Ability_Get(0);

  if (marked != 0 && marked != FOUR_CHARGE && move == sFourRelease[FOUR_ROW(user)]) {
    for (i = 0; i < count; i++)
      if (unitIds[i] == marked - 1)
        return i;
    return FOUR_AIM_STOCK;
  }
  if (action->targetMode != ABILITY_TARGET_FOES)
    return FOUR_AIM_STOCK;
  for (i = 0; i < count; i++) {
    struct Unit *member = Unit_GetFar(unitIds[i]);
    s32 score, share;

    if (member->hp <= 0 || member->hpMax <= 0)
      continue;
    share = member->hp * 100 / member->hpMax;
    switch (move) {
    case ABILITY_MAKARIA_LAST_MEASURE: score = member->hp; break;
    case 220: score = share; break;                                            // Life Leech
    case 236: score = member->def; break;                                      // Asura cuts Defense in half
    case 214: score = member->haunt != 0 ? -500 : member->atk; break;          // Bad Omen
    case ABILITY_MAKARIA_MERCY_MARK: score = 100 - share; break;
    case ABILITY_KERES_FIRST_LIGHT: score = member->agi; break;
    case 232: score = member->resistanceStage * 100 + share; break;            // Cyclone Slash
    case ABILITY_KERES_SET_SPEAR: score = 100 - share + (Battle_RandomFar() & 63); break;
    case 221: score = member->pp; break;                                       // Psy Leech
    case 238: score = member->delusion != 0 ? -500 : member->atk; break;       // Shining Star
    case 233: score = member->psySeal != 0 ? -500 : member->ppMax; break;      // Psyphon Seal
    case ABILITY_MELINOE_BORROWED_LIGHT: score = Four_Raised(member); break;
    case ABILITY_MELINOE_ECHO: score = unitIds[i] + 1 == (s32)((user->aiActionIndex & FOUR_CASTER_BITS) >> FOUR_CASTER_SHIFT); break;
    case ABILITY_ALECTO_BLOOD_SPARK: score = member->defendLevel != 0 ? 200 : 100 - share; break; // no guard helps
    default: score = (Battle_RandomFar() & 63) + (100 - share) / 3; break;
    }
    if (member->defendLevel != 0 && move != ABILITY_ALECTO_BLOOD_SPARK && move != ABILITY_MELINOE_ECHO)
      score -= 60;
    if (score > bestScore) {
      bestScore = score;
      best = i;
    }
  }
  return best;
}

/// What a blow comes to, once everything else is reckoned: hers, and Still
/// Heart, which turns a spell. `spell` is 0 for a weapon's blow.
s32 Four_Damage(struct Unit *actor, struct Unit *target, struct BattleTurn *plan, s32 targetId, s32 amount, s32 spell) {
  s32 marked;

  if (amount <= 0)
    return amount;
  if (target->id == ENEMY_ID_FIRST + ENEMY_ROW_MAKARIA && spell && (FOUR_STATE(target) & FOUR_STANCE))
    return 1;
  if (!IS_FOUR_ID(actor->id) || !IS_PARTY_UNIT(targetId))
    return amount;
  marked = (FOUR_STATE(actor) & FOUR_CHARGE) - 1;
  switch (plan->abilityId) {
  case ABILITY_MAKARIA_LAST_MEASURE:
    amount = target->hp / (target->defendLevel != 0 ? 4 : 2);
    break;
  case ABILITY_MAKARIA_FINAL_MERCY:
    amount += amount * (target->hpMax - target->hp) / target->hpMax;
    break;
  case ABILITY_KERES_FATAL_PURSUIT:
    if (targetId == marked)
      amount = amount * 3 / 2;
    else if (marked >= 0 && marked != (s32)FOUR_CHARGE - 1 && Unit_GetFar(marked)->defendLevel != 0)
      amount = amount / 6;
    else
      amount = amount * 3 / 4;
    break;
  case ABILITY_ALECTO_CRIMSON_JUDGMENT:
    amount += amount * (actor->hpMax - actor->hp) / (actor->hpMax * 3);
    break;
  case ABILITY_ALECTO_BLOOD_SPARK:
    if (target->defendLevel != 0)
      amount *= 2;
    break;
  }
  /* Only what she has warned of can fell someone who was whole. */
  if (plan->abilityId != sFourRelease[FOUR_ROW(actor)] && amount > target->hpMax * 7 / 10)
    amount = target->hpMax * 7 / 10;
  return amount < 1 ? 1 : amount;
}

static void Four_Tell(s32 unitId, s32 message) {
  BattlePlayback_Push(PLAYBACK_UNIT_NAME, unitId);
  BattlePlayback_Push(PLAYBACK_MESSAGE, message);
}

/// After one target of an ability has been dealt with: stances, marks, and what
/// each move does besides.
void Four_After(struct Unit *actor, struct Unit *target, struct BattleTurn *plan, s32 targetId, s32 damageDealt, s32 spell) {
  s32 amount, i;

  if (target->id == ENEMY_ID_FIRST + ENEMY_ROW_MAKARIA && spell && damageDealt > 0 && (FOUR_STATE(target) & FOUR_STANCE) && target->hp > 0) {
    FOUR_STATE(target) &= ~FOUR_STANCE;
    amount = target->hpMax / 12;
    if (amount > target->hpMax - target->hp)
      amount = target->hpMax - target->hp;
    target->hp += amount;
    Unit_RecalculateGaugesFar(targetId);
    Four_Tell(targetId, MsgFourDrinks);
    BattlePlayback_Push(PLAYBACK_UNIT_NAME, targetId);
    BattlePlayback_Push(PLAYBACK_NUMBER, amount);
    BattlePlayback_Push(PLAYBACK_MESSAGE, MsgHpRecover);
  }
  if (target->id == ENEMY_ID_FIRST + ENEMY_ROW_ALECTO && !spell && damageDealt > 0 && IS_PARTY_UNIT(plan->unitId) &&
      (FOUR_STATE(target) & FOUR_STANCE) && target->hp > 0 && actor->hp > 0) {
    FOUR_STATE(target) &= ~FOUR_STANCE;
    amount = Battle_CalculateAttackDamageFar(target->atk, actor->def, 0, 0) * 3 / 2 + (Battle_RandomFar() & 7);
    if (amount >= actor->hp)
      amount = actor->hp - 1;
    if (amount > 0) {
      Four_Tell(targetId, MsgFourReprisal);
      actor->hp -= amount;
      Unit_RecalculateGaugesFar(plan->unitId);
      BattlePlayback_Push(PLAYBACK_HIT, plan->unitId);
      BattlePlayback_Push(PLAYBACK_UNIT_NAME, plan->unitId);
      BattlePlayback_Push(PLAYBACK_NUMBER, amount);
      BattlePlayback_Push(PLAYBACK_MESSAGE, MsgDmgEmphP);
      BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, plan->unitId);
    }
  }
  /* The water Undertow has drawn up is water: the party's Mercury freezes it, and it does not come. */
  if (target->id == ENEMY_ID_FIRST + ENEMY_ROW_UNDERTOW && IS_PARTY_UNIT(plan->unitId) && spell && damageDealt > 0 && target->hp > 0 &&
      (FOUR_STATE(target) & FOUR_CHARGE) != 0 && Ability_Get(plan->abilityId)->element == ELEMENT_MERCURY) {
    FOUR_STATE(target) &= ~(FOUR_CHARGE | FOUR_FRESH);
    BattlePlayback_Push(PLAYBACK_MESSAGE, MsgUnderFroze);
  }
  if (!IS_FOUR_ID(actor->id))
    return;
  switch (plan->abilityId) {
  case ABILITY_UNDERTOW_RISING_WATER:
    FOUR_STATE(actor) |= FOUR_CHARGE | FOUR_FRESH;
    BattlePlayback_Push(PLAYBACK_MESSAGE, MsgUnderTellRising);
    break;
  case ABILITY_UNDERTOW_GROW_BACK:
    amount = actor->hpMax / 14;
    if (amount > actor->hpMax - actor->hp)
      amount = actor->hpMax - actor->hp;
    actor->hp += amount;
    Unit_RecalculateGaugesFar(plan->unitId);
    BattlePlayback_Push(PLAYBACK_MESSAGE, MsgUnderGrew);
    BattlePlayback_Push(PLAYBACK_UNIT_NAME, plan->unitId);
    BattlePlayback_Push(PLAYBACK_NUMBER, amount);
    BattlePlayback_Push(PLAYBACK_MESSAGE, MsgHpRecover);
    break;
  case ABILITY_MAKARIA_STILL_HEART:
    FOUR_STATE(actor) |= FOUR_STANCE | FOUR_FRESH;
    Four_Tell(plan->unitId, MsgFourTellStill);
    break;
  case ABILITY_ALECTO_RED_REPRISAL:
    FOUR_STATE(actor) |= FOUR_STANCE | FOUR_FRESH;
    Four_Tell(plan->unitId, MsgFourTellReprisal);
    break;
  case ABILITY_ALECTO_RAISE_BLADE:
    FOUR_STATE(actor) |= FOUR_CHARGE | FOUR_FRESH;
    Four_Tell(plan->unitId, MsgFourTellJudgment);
    break;
  case ABILITY_MAKARIA_MERCY_MARK:
  case ABILITY_KERES_SET_SPEAR:
  case ABILITY_MELINOE_ECHO:
    if (target->hp <= 0)
      break;
    FOUR_STATE(actor) = (FOUR_STATE(actor) & ~FOUR_CHARGE) | ((targetId + 1) & 7) | FOUR_FRESH;
    Four_Tell(targetId, plan->abilityId == ABILITY_MAKARIA_MERCY_MARK ? MsgFourTellMercy
                        : plan->abilityId == ABILITY_KERES_SET_SPEAR  ? MsgFourTellPursuit
                                                                      : MsgFourTellEcho);
    break;
  case ABILITY_KERES_FIRST_LIGHT:
    if (actor->agilityStage < 2) {
      actor->agilityStage++;
      actor->agilityTurns = 5;
      Unit_CalculateFar(plan->unitId);
    }
    break;
  case ABILITY_MELINOE_BORROWED_LIGHT:
    if (Four_Raised(target) == 0)
      break;
#define FOUR_TAKE(stage, turns)                                                \
  if (target->stage > 0) {                                                     \
    actor->stage = actor->stage + target->stage > 4 ? 4 : actor->stage + target->stage; \
    actor->turns = 5;                                                          \
    target->stage = 0;                                                         \
    target->turns = 0;                                                         \
  }
    FOUR_TAKE(attackStage, attackTurns)
    FOUR_TAKE(defenseStage, defenseTurns)
    FOUR_TAKE(resistanceStage, resistanceTurns)
    FOUR_TAKE(agilityStage, agilityTurns)
#undef FOUR_TAKE
    Unit_CalculateFar(plan->unitId);
    Unit_CalculateFar(targetId);
    Four_Tell(targetId, MsgFourBorrowed);
    break;
  case ABILITY_MELINOE_FALSE_DAWN:
    if (targetId == plan->targetIds[plan->targetCount - 1]) {
      struct DjinnRecoveryList *list = &((struct DjinnRecoveryTable *)Djinn_GetRecoveryTableFar(DJINN_RECOVERY_PARTY))->list;
      s32 later = 0;

      for (i = 0; i < list->count; i++)
        if (list->entries[i].turns > 0 && list->entries[i].turns < 6) {
          list->entries[i].turns++;
          later = 1;
        }
      if (later)
        BattlePlayback_Push(PLAYBACK_MESSAGE, MsgFourDawn);
    }
    break;
  case ABILITY_MELINOE_PHANTOM_REQUIEM:
    if (targetId + 1 == (FOUR_STATE(actor) & (s32)FOUR_CHARGE) && target->hp > 0 && target->defendLevel == 0 && target->pp > 0) {
      amount = target->ppMax / 3;
      if (amount > target->pp)
        amount = target->pp;
      target->pp -= amount;
      Unit_RecalculateGaugesFar(targetId);
      BattlePlayback_Push(PLAYBACK_NUMBER, amount);
      Four_Tell(targetId, MsgFourEchoTakes);
    }
    break;
  case ABILITY_ALECTO_BLOOD_SPARK:
    amount = actor->hpMax / 12;
    if (actor->hp > amount) {
      actor->hp -= amount;
      Unit_RecalculateGaugesFar(plan->unitId);
      BattlePlayback_Push(PLAYBACK_MESSAGE, MsgFourCost);
    }
    break;
  }
}

/// Its guard is broken: whatever it was getting ready for does not come.
void Four_Broken(struct Unit *unit) {
  if (IS_FOUR_ID(unit->id))
    FOUR_STATE(unit) &= ~(FOUR_CHARGE | FOUR_FRESH | FOUR_STANCE);
}

/// Jezera's wings and her Demon Night have a power that fits a party of level
/// 19 and up; she is met beside Vault, at level 8 at most (the author,
/// 29 December 2026). Until then she strikes with as much as fits.
s32 Boss_YoungPower(struct Unit *unit, s32 power) {
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_JEZERA && unit->level < 19)
    return power * unit->level / 22;
  return power;
}

/// Bosses who don't fight alone (the author, 29 December 2026: "All our fights
/// are generally 4vs1"). When a place beside one is empty, and it did not call
/// last round, it spends a turn filling it, until `most` have come.
struct BossHelp {
  s16 boss, helper;
  u8 places, most; ///< most: 7 at the very most, the bits BOSS_WARDENS has
  u8 share;        ///< the percent of its HP a newcomer comes with
};
static const struct BossHelp sBossHelp[] = {
    {ENEMY_ROW_CORVUS, ENEMY_ROW_SALT_WARDEN, 2, CORVUS_WARDENS_MAX, 60},
    {ENEMY_ROW_UNDERTOW, ENEMY_ROW_DRAIN_URCHIN, 2, 3, 80},
    {ENEMY_ROW_CISTERN_BEAST, 56, 2, 2, 100}, /* Man o' War */
    {ENEMY_ROW_GAOL_CAPTAIN, ENEMY_ROW_GAOL_GUARD, 2, 2, 80},
    {ENEMY_ROW_ROYAL_SENTINEL, ENEMY_ROW_NERETH_CROWN_ARMOR, 2, 2, 80},
    {ENEMY_ROW_SALTMAW, ENEMY_ROW_SALT_LOUSE, 2, 3, 80},
    {ENEMY_ROW_LAMP_MOTH, ENEMY_ROW_SOOT_MOTH, 2, 4, 80},
};

static const struct BossHelp *BossHelp_Of(struct Unit *unit) {
  s32 i;

  for (i = 0; i < (s32)(sizeof(sBossHelp) / sizeof(sBossHelp[0])); i++)
    if (unit->id == ENEMY_ID_FIRST + sBossHelp[i].boss)
      return &sBossHelp[i];
  return 0;
}

/// The enemies.c row of what comes when it calls, or -1.
s32 BossHelp_Row(struct Unit *unit) {
  const struct BossHelp *help = BossHelp_Of(unit);

  return help == 0 ? -1 : help->helper;
}
s32 BossHelp_Share(struct Unit *unit) { return BossHelp_Of(unit)->share; }

/// How many places beside it can be filled now.
s32 BossHelp_Places(struct Unit *unit) {
  const struct BossHelp *help = BossHelp_Of(unit);
  s32 index, places;

  if (help == 0 || (BOSS_WIND(unit) & BOSS_CALLED))
    return 0;
  places = help->places;
  for (index = 0; gBattleWork->enemyIds[index] != BATTLE_UNIT_LIST_END; index++) {
    if (gBattleWork->enemyIds[index] == BATTLE_UNIT_REMOVED)
      continue;
    if (Unit_GetFar(gBattleWork->enemyIds[index])->id == ENEMY_ID_FIRST + help->helper &&
        Unit_GetFar(gBattleWork->enemyIds[index])->hp > 0)
      places--;
  }
  if (places > help->most - BOSS_WARDENS(unit))
    places = help->most - BOSS_WARDENS(unit);
  return places > 0 ? places : 0;
}

/* Where the feet are in each cell of Achlys, Lethe and the four of Namaris,
 * from the middle: each pose is moved so that she stands over her shadow (the
 * author, 29 December 2026: "Lethe and Achlys arent centered on their shadow").
 * The shadow is the ground's own, so a pose can't carry it along. */
static s32 Battle_StandsOverShadow(u32 animationId) {
  animationId &= 0xfff;
  return animationId == 649 || animationId == 650 ||
         (animationId >= 669 && animationId <= 672) || animationId == 775 || animationId == 776;
}
s32 Battle_FeetOffsetX(u32 animationId, s32 frame) {
  static const s8 feet[8][20] = {
      {6, -3, 6, -3, 6, -3, -1, 8, 12, -2, 4, -4, 4, -4, 4, -4, 0, 3, 6, -3}, // Achlys
      {10, -9, 10, -9, 10, -9, 10, -9, 17, -16, 4, -4, 4, -4, 4, -4, 14, -13, 10, -9}, // Lethe
      {12, -4, 12, -4, 12, -4, -5, -3, 5, -7, -1, -4, -1, -4, -1, -4, 3, -4, 12, -4}, // Makaria
      {0, -7, 0, -7, 0, -7, 4, -3, 7, -12, 4, -7, 4, -7, 4, -7, 2, -7, 0, -7}, // Keres
      {4, -4, 4, -4, 4, -4, 2, -2, 8, -7, -3, -4, -3, -4, -3, -4, 3, -4, 4, -4}, // Melinoe
      {6, -6, 6, -6, 6, -6, 0, -4, 8, -7, 1, -6, 1, -6, 1, -6, 2, -6, 6, -6}, // Alecto
      {10, -8, 10, -8, 10, -8, -4, -8, 11, -13, 8, -8, 8, -8, 8, -8, 0, -4, 10, -8}, // Kaelen
      {2, -2, 2, -2, 2, -2, -2, -4, 4, -4, 0, -4, 0, -4, 0, -4, 0, -4, 2, -2}, // Persephone: she hangs over hers
  };
  s32 who = animationId & 0xfff;

  if (!Battle_StandsOverShadow(animationId) || frame < 0 || frame >= 20)
    return 0;
  return feet[who >= 775 ? who - 769 : who >= 669 ? who - 667 : who - 649][frame];
}
