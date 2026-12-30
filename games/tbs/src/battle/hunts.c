/// @file
/// The hunts (Ashfall; the author's yes, 29 December 2026): each creature has
/// one thing of its own that decides its fight.
///
///   Wheelback  a crab in a grain cart. The cart takes most of what is done to
///              it. Six weapon blows break it, and Psynergy barely marks it.
///              Without it the crab is soft, but acts three times a round.
///   Saltpaw    a blind mole. It goes under, where next to nothing reaches it,
///              and comes up beneath whoever is defending then.
///   False Lamp its lamp keeps most of a blow away. A spell of Mercury or
///              Jupiter puts it out for two of its turns.
///   Old Thatch in the air a weapon does four tenths. A spell of Jupiter or
///              Venus brings it down for two of its turns.
///   the Baker  fills the air with flour. Any fire then hurts everybody, itself
///              as well; a spell of Mercury or Jupiter lays the flour.
///
/// In the ROM tail, for the battle bank is full.
#include "battle_internal.h"
#include "heart_campaign.h"
#include "text/msg_ids.h"

#define IS_WHEELBACK(unit) ((unit)->id == ENEMY_ID_FIRST + ENEMY_ROW_WHEELBACK)
/// Two spare bytes of the unit, as in namaris_four.c.
#define CART_BLOWS(unit) ((unit)->paddingBeforeDjinn[0]) ///< blows the cart has taken
#define LAST_SLOT(unit) ((unit)->paddingBeforeDjinn[1])  ///< its last move, plus one
#define CART_HOLDS 6
#define CART_SPLITS 3

/// The first four of its moves are with the cart, the rest without; and never
/// the same place in the list twice running.
static s32 Hunt_WheelbackSlot(struct Unit *unit) {
  s32 slot = (Battle_RandomFar() & 3) + (CART_BLOWS(unit) >= CART_HOLDS ? 4 : 0);

  if (slot + 1 == LAST_SLOT(unit))
    slot ^= 1;
  LAST_SLOT(unit) = slot + 1;
  return slot;
}

/// What the later four are up to: how many of its own turns the lamp stays out
/// or the bird stays down; whether the mole is under, the flour in the air.
#define STATE(unit) ((unit)->paddingBeforeDjinn[0])

/// As a round begins: a mole that went under in the last one may come up now.
void Hunt_RoundStart(void) {
  s32 i;

  for (i = 0; i < 6; i++) {
    struct Unit *unit = Unit_GetFar(FIRST_ENEMY_UNIT + i);

    if (UNIT_KIND(unit) == ENEMY_ID_FIRST + ENEMY_ROW_SALTPAW && STATE(unit) == 1)
      STATE(unit) = 2;
  }
}

static s32 Hunt_Later(struct Unit *unit, s32 row) {
  static const u8 up[] = {0, 1, 2, 3, 4, 4, 4, 1}, lit[] = {0, 1, 2, 3, 0, 1, 2, 1}, dark[] = {4, 5, 4, 6}, air[] = {0, 1, 2, 3, 0, 1, 0, 2}, down[] = {4, 5, 6, 7}, bake[] = {0, 1, 2, 3, 4, 1, 6, 1};
  s32 roll = Battle_RandomFar() & 7, slot;

  switch (row) {
  case ENEMY_ROW_SALTPAW:
    if (STATE(unit)) { /* under since this round: salt thrown from below; since the last: up */
      LAST_SLOT(unit) = 0;
      return STATE(unit) == 2 ? 5 : 0;
    }
    slot = up[roll];
    break;
  case ENEMY_ROW_FALSE_LAMP:
  case ENEMY_ROW_OLD_THATCH:
    if (STATE(unit))
      return row == ENEMY_ROW_FALSE_LAMP ? dark[roll & 3] : down[roll & 3];
    slot = row == ENEMY_ROW_FALSE_LAMP ? lit[roll] : air[roll];
    break;
  default:
    slot = STATE(unit) ? 3 : bake[roll]; /* with the flour up it reaches for the oven */
  }
  if (slot + 1 == LAST_SLOT(unit) && !(row == ENEMY_ROW_BAKER && slot == 3))
    slot = slot == 0 ? 1 : 0;
  LAST_SLOT(unit) = slot + 1;
  return slot;
}

s32 Hunt_ChooseSlot(struct Unit *unit) {
  s32 row = UNIT_KIND(unit) - ENEMY_ID_FIRST;

  if (row >= ENEMY_ROW_SALTPAW)
    return Hunt_Later(unit, row);
  return Hunt_WheelbackSlot(unit);
}
s32 Hunt_Damage(struct Unit *target, s32 targetId, s32 amount, s32 spell) {
  s32 row = UNIT_KIND(target) - ENEMY_ID_FIRST, share = 100;

  if (targetId > ALLY_MAX && amount > 0 && row >= ENEMY_ROW_SALTPAW && row <= ENEMY_ROW_OLD_THATCH) {
    if (row == ENEMY_ROW_SALTPAW)
      share = STATE(target) ? 10 : 115;
    else if (row == ENEMY_ROW_FALSE_LAMP)
      share = STATE(target) ? 130 : 60;
    else
      share = STATE(target) ? 130 : spell ? 90 : 40;
    amount = amount * share / 100;
    return amount < 1 ? 1 : amount;
  }
  if (targetId <= ALLY_MAX || !IS_WHEELBACK(target) || CART_BLOWS(target) >= CART_HOLDS)
    return amount;
  amount = amount * (spell ? 30 : 60) / 100;
  return amount < 1 ? 1 : amount;
}

static void Hunt_Tell(s32 unitId, s32 message) {
  BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
  BattlePlayback_Push(PLAYBACK_UNIT_NAME, unitId);
  BattlePlayback_Push(PLAYBACK_MESSAGE, message);
}

/// Fire, with the flour in the air: a sixth of everybody's HP, an eighth of the
/// Baker's. It fells nobody.
static void Hunt_FlourUp(struct Unit *baker, s32 bakerId) {
  s32 i;

  STATE(baker) = 0;
  Hunt_Tell(bakerId, MsgHuntFlourUp);
  for (i = -1; i < 0 || gBattleWork->partyUnits[i] != BATTLE_UNIT_LIST_END; i++) {
    s32 unitId = i < 0 ? bakerId : gBattleWork->partyUnits[i], damage;
    struct Unit *unit;

    if (unitId == BATTLE_UNIT_REMOVED)
      continue;
    unit = Unit_GetFar(unitId);
    damage = unit->hpMax / (i < 0 ? 8 : 6);
    if (damage >= unit->hp)
      damage = unit->hp - 1;
    if (damage <= 0)
      continue;
    Unit_AddHpFar(unitId, -damage);
    BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
    BattlePlayback_Push(PLAYBACK_HIT, unitId);
    BattlePlayback_Push(PLAYBACK_UNIT_NAME, unitId);
    BattlePlayback_Push(PLAYBACK_NUMBER, damage);
    BattlePlayback_Push(PLAYBACK_MESSAGE, MsgHuntBurned);
    BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, unitId);
  }
}

/// The later four, after each target of each move.
static void Hunt_LaterAfter(struct Unit *target, struct BattleTurn *plan, s32 targetId, s32 damageDealt, s32 spell) {
  s32 actorId = plan->unitId, element = Ability_Get(plan->abilityId)->element, bossId = actorId > ALLY_MAX ? actorId : targetId, row;
  struct Unit *boss;

  if (bossId <= ALLY_MAX)
    return;
  boss = Unit_GetFar(bossId);
  row = UNIT_KIND(boss) - ENEMY_ID_FIRST;
  if (row < ENEMY_ROW_SALTPAW || row > ENEMY_ROW_BAKER || boss->hp <= 0)
    return;
  if (bossId == actorId) {
    if (plan->abilityId == ABILITY_SALTPAW_DIG) {
      STATE(boss) = 1;
      Hunt_Tell(bossId, MsgHuntUnder);
    } else if (plan->abilityId == ABILITY_SALTPAW_COME_UP)
      STATE(boss) = 0;
    else if (targetId != plan->targetIds[plan->targetCount - 1])
      return;
    else if ((row == ENEMY_ROW_FALSE_LAMP || row == ENEMY_ROW_OLD_THATCH) && STATE(boss)) {
      if (--STATE(boss) == 0)
        Hunt_Tell(bossId, row == ENEMY_ROW_FALSE_LAMP ? MsgHuntLampLit : MsgHuntUp);
    }
    else if (plan->abilityId == ABILITY_BAKER_FLOUR) {
      STATE(boss) = 1;
      Hunt_Tell(bossId, MsgHuntFlour);
    } else if (plan->abilityId == ABILITY_BAKER_OVEN_SPIT && STATE(boss))
      Hunt_FlourUp(boss, bossId);
    return;
  }
  if (!spell)
    return;
  if (row == ENEMY_ROW_FALSE_LAMP && !STATE(boss) && (element == ELEMENT_MERCURY || element == ELEMENT_JUPITER)) {
    STATE(boss) = 4;
    Hunt_Tell(bossId, MsgHuntLampOut);
  } else if (row == ENEMY_ROW_OLD_THATCH && !STATE(boss) && (element == ELEMENT_VENUS || element == ELEMENT_JUPITER)) {
    STATE(boss) = 4;
    Hunt_Tell(bossId, MsgHuntDown);
  } else if (row == ENEMY_ROW_BAKER && STATE(boss)) {
    if (element == ELEMENT_MARS)
      Hunt_FlourUp(boss, bossId);
    else if (element == ELEMENT_MERCURY || element == ELEMENT_JUPITER) {
      STATE(boss) = 0;
      Hunt_Tell(bossId, MsgHuntFlourDown);
    }
  }
}

/// Whom the mole comes up beneath: whoever is defending, or whom it chose.
s32 Hunt_Aim(s32 abilityId, s32 target) {
  s32 i;

  if (abilityId == ABILITY_SALTPAW_COME_UP)
    for (i = 0; gBattleWork->partyUnits[i] != BATTLE_UNIT_LIST_END; i++)
      if (gBattleWork->partyUnits[i] != BATTLE_UNIT_REMOVED && Unit_GetFar(gBattleWork->partyUnits[i])->hp > 0 && Unit_GetFar(gBattleWork->partyUnits[i])->defendLevel != 0)
        return Battle_FindTaggedSlotByValue(gBattleWork->partyUnits[i]);
  return target;
}

void Hunt_After(struct Unit *target, struct BattleTurn *plan, s32 targetId, s32 damageDealt, s32 spell) {
  Hunt_LaterAfter(target, plan, targetId, damageDealt, spell);
  if (targetId <= ALLY_MAX || plan->unitId > ALLY_MAX || spell || damageDealt <= 0 || target->hp <= 0 || !IS_WHEELBACK(target) || CART_BLOWS(target) >= CART_HOLDS)
    return;
  CART_BLOWS(target)++;
  if (CART_BLOWS(target) == CART_SPLITS)
    Hunt_Tell(targetId, MsgHuntCartSplits);
  if (CART_BLOWS(target) < CART_HOLDS)
    return;
  target->baseDefense = target->baseDefense * 45 / 100;
  target->baseAgility = target->baseAgility * 3 / 2;
  target->baseActionCount = target->actionsPerRound = 3;
  LAST_SLOT(target) = 0;
  Unit_CalculateFar(targetId);
  Hunt_Tell(targetId, MsgHuntCartBreaks);
  BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, targetId);
}

/// A bit beside those of added_effects.c: what is seen changes once the blow
/// has been, not when it is reckoned.
s32 Hunt_Icons(struct Unit *unit) {
  s32 row = UNIT_KIND(unit) - ENEMY_ID_FIRST;

  return (IS_WHEELBACK(unit) && CART_BLOWS(unit) >= CART_HOLDS) || (row >= ENEMY_ROW_SALTPAW && row <= ENEMY_ROW_OLD_THATCH && STATE(unit)) ? SHOWN_BARE : 0;
}

/// Three sheets have every pose twice: Wheelback's with the cart and without,
/// Saltpaw's above the salt and under it, the False Lamp's lit and dark. Old
/// Thatch, brought down, sits with its wings drawn in.
s32 Hunt_Frame(u32 animationId, s32 frame) {
  s32 i, sheet = animationId & 0xfff;

  if ((sheet == 723 || (sheet >= 767 && sheet <= 769)) && gBattleWork != 0)
    for (i = 0; i < 14; i++)
      if (gBattleWork->addedIcons[i] & SHOWN_BARE)
        return sheet == 769 ? (frame < 6 ? 10 + (frame & 1) : frame) : frame + (sheet == 768 ? 16 : 12);
  return frame;
}
