/// @file
/// The hunts (Ashfall; the author's yes, 29 December 2026): each creature has
/// one thing of its own that decides its fight.
///
///   Wheelback  a crab in a grain cart. The cart takes most of what is done to
///              it. Six weapon blows break it, and Psynergy barely marks it.
///              Without it the crab is soft, but acts three times a round.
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
s32 Hunt_ChooseSlot(struct Unit *unit) {
  s32 slot = (Battle_RandomFar() & 3) + (CART_BLOWS(unit) >= CART_HOLDS ? 4 : 0);

  if (slot + 1 == LAST_SLOT(unit))
    slot ^= 1;
  LAST_SLOT(unit) = slot + 1;
  return slot;
}

s32 Hunt_Damage(struct Unit *target, s32 targetId, s32 amount, s32 spell) {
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

void Hunt_After(struct Unit *target, struct BattleTurn *plan, s32 targetId, s32 damageDealt, s32 spell) {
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
s32 Hunt_Icons(struct Unit *unit) { return IS_WHEELBACK(unit) && CART_BLOWS(unit) >= CART_HOLDS ? SHOWN_BARE : 0; }

/// Its sheet has every pose twice: with the cart, then without.
s32 Hunt_Frame(u32 animationId, s32 frame) {
  s32 i;

  if ((animationId & 0xfff) == 723 && gBattleWork != 0)
    for (i = 0; i < 14; i++)
      if (gBattleWork->addedIcons[i] & SHOWN_BARE)
        return frame + 12;
  return frame;
}
