/// @file
/// What makes the players sit up in an ordinary fight (Ashfall; the author's
/// yes, 30 December 2026, after a freeze caught him: "the tension was up there
/// in a good way"). Six things, each laid by a few monsters and each with an
/// answer; no group has more than two of them.
///
///   Grabbed    a big one holds one of the party. They can't act, and lose HP
///              each round, until it has been hurt enough, is put to sleep,
///              frozen or felled, or three rounds are over. Nobody left on
///              their feet beside them: they get free by themselves.
///   In front   a guard who has raised its shield takes every single blow
///              meant for the others. What reaches several goes past it.
///   Stolen     a thief takes a set Djinni off one of the party. It comes back
///              when the thief falls, or when the fight ends, however it ends.
///   Marked     it picks somebody, and only then, a turn later, comes the blow.
///   Help       some call their own kind; the original's Ally Search does it.
///   Furious    the last of a group hits three tenths harder.
///
/// BattleWork.heldGrab and what follows it hold it all, zeroed as a battle starts. In the ROM tail,
/// for the battle bank is full.
#include "battle_internal.h"
#include "heart_campaign.h"
#include "text/msg_ids.h"

#define IS_PARTY_UNIT(unitId) ((unitId) >= 0 && (unitId) <= ALLY_MAX)
#define PLACE(unitId) ((unitId) - FIRST_ENEMY_UNIT)
#define GRAB_ROUNDS 3
#define COVER_ROUNDS 2
#define STOLEN_TURNS 99 ///< far longer than a fight; Pressure_End cuts it short

static void Pressure_Tell(s32 unitId, s32 message) {
  BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
  BattlePlayback_Push(PLAYBACK_UNIT_NAME, unitId);
  BattlePlayback_Push(PLAYBACK_MESSAGE, message);
}

static s32 Pressure_Grabs(s32 abilityId) {
  return abilityId == ABILITY_TRUNK_ROOT_GRIP || abilityId == ABILITY_MAW_GULP || abilityId == ABILITY_DRAKE_DIVE || abilityId == ABILITY_BRIAR_SWALLOW || abilityId == ABILITY_PERSEPHONE_SWALLOW || abilityId == ABILITY_DEEPWING_CARRY || abilityId == ABILITY_LAVA_HANDS;
}
static s32 Pressure_Guards(struct Unit *unit) {
  s32 row = UNIT_KIND(unit) - ENEMY_ID_FIRST;

  return row == ENEMY_ROW_CHOIR_KNIGHT || row == ENEMY_ROW_NERETH_CROWN_ARMOR;
}
static s32 Pressure_Rages(struct Unit *unit) {
  s32 row = UNIT_KIND(unit) - ENEMY_ID_FIRST;

  return row == ENEMY_ROW_SNOW_JACKAL || row == ENEMY_ROW_RITE_KEEPER || row == ENEMY_ROW_NERETH_RAPTOR;
}

static s32 Pressure_CanAct(s32 unitId) {
  struct Unit *unit = Unit_GetFar(unitId);

  return unit->hp > 0 && unit->sleep == 0 && unit->stun == 0 && !Added_Frozen(unitId);
}

/// How many of the enemy's side are on their feet.
static s32 Pressure_Standing(s32 *places) {
  s32 i, standing = 0;

  for (i = 0; gBattleWork->enemyIds[i] != BATTLE_UNIT_LIST_END; i++)
    if (gBattleWork->enemyIds[i] != BATTLE_UNIT_REMOVED && Unit_GetFar(gBattleWork->enemyIds[i])->hp > 0)
      standing++;
  *places = i;
  return standing;
}

/// The place of whoever holds this one of the party, or -1. Nobody holds on
/// asleep, stunned, frozen or down.
static s32 Pressure_HeldBy(s32 unitId) {
  s32 i;

  for (i = 0; i < 6; i++)
    if (gBattleWork->heldGrab[i] == unitId + 1) {
      if (Pressure_CanAct(FIRST_ENEMY_UNIT + i))
        return i;
      gBattleWork->heldGrab[i] = 0;
    }
  return -1;
}
/// One of the party at a time.
static s32 Pressure_AnyHeld(void) {
  s32 i;

  for (i = 0; i <= ALLY_MAX; i++)
    if (Pressure_HeldBy(i) >= 0)
      return 1;
  return 0;
}
s32 Pressure_IsHeld(s32 unitId) { return IS_PARTY_UNIT(unitId) && Pressure_HeldBy(unitId) >= 0; }

/// Puts everybody who is let go, and still on their way, straight back on their
/// own place: a turn is about to begin, and it moves people from where they stand.
static void Pressure_Settle(void) {
  s32 unitId, index;

  for (unitId = 0; unitId <= ALLY_MAX; unitId++) {
    struct BattleObject *object;

    index = gBattleWork->objectIndex[unitId];
    if (index >= 8 || !(gBattleWork->heldAway >> index & 1) || Pressure_HeldBy(unitId) >= 0)
      continue;
    object = &gBattleWork->objects[index];
    gBattleWork->heldAway &= ~(1 << index);
    if (object->actor == 0)
      continue;
    object->actor->x.fixed = object->anchorX;
    object->actor->z.fixed = object->anchorZ;
    object->actor->y.fixed = 0;
  }
}

/// How many of the party are on their feet beside this one.
static s32 Pressure_Beside(s32 unitId) {
  s32 i, beside = 0;

  for (i = 0; gBattleWork->partyUnits[i] != BATTLE_UNIT_LIST_END; i++)
    if (gBattleWork->partyUnits[i] != BATTLE_UNIT_REMOVED && gBattleWork->partyUnits[i] != unitId && Unit_GetFar(gBattleWork->partyUnits[i])->hp > 0)
      beside++;
  return beside;
}

/// Somebody who is held has their turn. 1 when it is lost.
s32 Pressure_LosesTurn(s32 unitId) {
  s32 place;

  if (gBattleWork->isLink == 0)
    Pressure_Settle();
  if (!IS_PARTY_UNIT(unitId) || (place = Pressure_HeldBy(unitId)) < 0)
    return 0;
  MessageArgument_PushFar(unitId, MESSAGE_ARGUMENT_ACTOR);
  if (Pressure_Beside(unitId) == 0) {
    gBattleWork->heldGrab[place] = 0;
    BattleUnit_BuildStatusFlags(unitId, BattleObject_Get(unitId));
    Pressure_Settle();
    BattleMessage_ShowAndWaitFar(MsgPressureFree);
    BattleMessage_WaitForAdvance();
    MessageArgument_ClearAllFar();
    return 0;
  }
  BattleMessage_ShowAndWaitFar(MsgPressureHeld);
  return 1;
}

/// The standby and recovery list's entry of a stolen Djinni.
static struct DjinnRecoveryEntry *Pressure_StolenEntry(s32 place) {
  struct DjinnRecoveryList *list = &((struct DjinnRecoveryTable *)Djinn_GetRecoveryTableFar(DJINN_RECOVERY_PARTY))->list;
  s32 i;

  if (gBattleWork->heldStolenFrom[place] != 0)
    for (i = 0; i < list->count; i++)
      if (list->entries[i].element == gBattleWork->heldStolen[place] >> 5 && list->entries[i].index == (gBattleWork->heldStolen[place] & 31))
        return &list->entries[i];
  return 0;
}

/// Gives a thief's Djinni back, set as it was. Returns the Djinni's ability, or 0.
static s32 Pressure_GiveBack(s32 place) {
  struct DjinnRecoveryEntry *entry = Pressure_StolenEntry(place);
  s32 unitId = gBattleWork->heldStolenFrom[place] - 1, element = gBattleWork->heldStolen[place] >> 5, djinni = gBattleWork->heldStolen[place] & 31;

  gBattleWork->heldStolenFrom[place] = 0;
  if (entry == 0)
    return 0;
  entry->turns = 0;
  Djinn_SetFar(unitId, element, djinni);
  DjinnRecovery_RemoveFar(unitId, element, djinni);
  Unit_CalculateFar(unitId);
  return ABILITY_DJINNI_FIRST + element * DJINN_PER_ELEMENT + djinni;
}

/// A unit has gone down, left, or its place is taken by another.
void Pressure_Clear(s32 unitId) {
  s32 i;

  if (IS_PARTY_UNIT(unitId)) {
    for (i = 0; i < 6; i++) {
      if (gBattleWork->heldGrab[i] == unitId + 1)
        gBattleWork->heldGrab[i] = 0;
      if (gBattleWork->heldMark[i] == unitId + 1)
        gBattleWork->heldMark[i] = 0;
    }
    return;
  }
  i = PLACE(unitId);
  if (i < 0 || i >= 6)
    return;
  Pressure_GiveBack(i);
  gBattleWork->heldGrab[i] = gBattleWork->heldHurt[i] = gBattleWork->heldCover[i] = gBattleWork->heldMark[i] = gBattleWork->heldAngry[i] = 0;
}

/// Every way out of a battle: whatever was taken is back where it was.
void Pressure_End(void) {
  s32 i;

  for (i = 0; i < 6; i++)
    Pressure_GiveBack(i);
}

/// One of the party aims at one foe alone: a guard who has raised its shield
/// and can still move is there first.
void Pressure_StepInFront(struct BattleAction *request, s32 targetMode) {
  s32 place, aimed = request->target & 15;

  if (!IS_PARTY_UNIT(request->unitId) || targetMode != ABILITY_TARGET_FOES || !(request->target & 0x80) || request->range != 1 || gBattleWork->isLink != 0)
    return;
  for (place = 0; gBattleWork->enemyIds[place] != BATTLE_UNIT_LIST_END; place++) {
    s32 unitId = gBattleWork->enemyIds[place];

    if (unitId == BATTLE_UNIT_REMOVED || gBattleWork->heldCover[PLACE(unitId)] == 0 || !Pressure_CanAct(unitId))
      continue;
    if (place == aimed)
      return;
    request->target = (request->target & ~15) | place;
    MessageArgument_ClearAllFar();
    MessageArgument_PushFar(unitId, MESSAGE_ARGUMENT_ACTOR);
    BattleMessage_ShowAndWaitFar(MsgPressureInFront);
    BattleMessage_WaitForAdvance();
    MessageArgument_ClearAllFar();
    return;
  }
}

/// The move that comes only after its warning, and the warning.
static s32 Pressure_Warning(s32 abilityId) {
  return abilityId == ABILITY_HAWK_STOOP ? ABILITY_HAWK_CIRCLE : abilityId == ABILITY_HEADSMAN_EXECUTION ? ABILITY_HEADSMAN_RAISE_AXE : abilityId == ABILITY_BRAND_GORE ? ABILITY_BRAND_PAW : 0;
}

/// What an enemy has picked, or what it does instead: the blow it has been
/// getting ready for, or the warning that must come first.
s32 Pressure_Choose(struct Unit *unit, s32 unitId, s32 abilityId) {
  s32 place = PLACE(unitId), row = UNIT_KIND(unit) - ENEMY_ID_FIRST;

  if (gBattleWork->isLink != 0 || place < 0 || place >= 6)
    return abilityId;
  if (gBattleWork->heldMark[place] != 0) {
    if (Unit_GetFar(gBattleWork->heldMark[place] - 1)->hp > 0)
      return row == ENEMY_ROW_NERETH_HEADSMAN ? ABILITY_HEADSMAN_EXECUTION : row == ENEMY_ROW_BRAND ? ABILITY_BRAND_GORE : ABILITY_HAWK_STOOP;
    gBattleWork->heldMark[place] = 0;
  }
  if (Pressure_Warning(abilityId) != 0)
    return Pressure_Warning(abilityId);
  /* One at a time, and a thief who has something only fights. */
  if ((Pressure_Grabs(abilityId) && Pressure_AnyHeld()) || (abilityId == ABILITY_IMP_SNATCH && gBattleWork->heldStolenFrom[place] != 0))
    return ABILITY_ATTACK;
  return abilityId;
}

/// Whom the blow is for: the one who was marked. Otherwise what was chosen.
s32 Pressure_Aim(s32 unitId, s32 abilityId, s32 target) {
  s32 place = PLACE(unitId), marked;

  if (Pressure_Warning(abilityId) == 0 || place < 0 || place >= 6 || gBattleWork->heldMark[place] == 0)
    return target;
  marked = gBattleWork->heldMark[place] - 1;
  gBattleWork->heldMark[place] = 0;
  return Battle_FindTaggedSlotByValue(marked);
}

/// Damage about to be done by whoever's turn it is.
s32 Pressure_Damage(s32 actorId, s32 targetId, s32 amount) {
  if (amount > 0 && actorId >= FIRST_ENEMY_UNIT && IS_PARTY_UNIT(targetId) && PLACE(actorId) < 6 && gBattleWork->heldAngry[PLACE(actorId)] != 0)
    amount = amount * 13 / 10;
  return amount;
}

static void Pressure_Steal(s32 place, s32 thief, s32 unitId) {
  struct Unit *unit = Unit_GetFar(unitId);
  s32 element, djinni, count = 0, pick;

  for (element = 0; element < ELEMENT_COUNT; element++)
    count += unit->djinnSetCounts[element];
  if (count == 0)
    return;
  pick = (Battle_RandomFar() & 0xffff) % count;
  for (element = 0; element < ELEMENT_COUNT; element++)
    for (djinni = 0; djinni < DJINN_PER_ELEMENT; djinni++) {
      if (!Djinn_IsSetFar(unitId, element, djinni) || pick-- != 0)
        continue;
      Djinn_PutOnStandbyFar(unitId, element, djinni);
      DjinnRecovery_AddStandbyFar(unitId, element, djinni);
      gBattleWork->heldStolenFrom[place] = unitId + 1;
      gBattleWork->heldStolen[place] = element << 5 | djinni;
      Pressure_StolenEntry(place)->turns = STOLEN_TURNS;
      Unit_CalculateFar(unitId);
      BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
      BattlePlayback_Push(PLAYBACK_UNIT_NAME, thief);
      BattlePlayback_Push(PLAYBACK_ABILITY_NAME, ABILITY_DJINNI_FIRST + element * DJINN_PER_ELEMENT + djinni);
      BattlePlayback_Push(PLAYBACK_MESSAGE, MsgPressureStolen);
      BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, unitId);
      return;
    }
}

/// After one target of an ability or a blow has been dealt with.
void Pressure_After(struct Unit *target, struct BattleTurn *plan, s32 targetId, s32 abilityId, s32 damageDealt) {
  s32 actorId = plan->unitId, place;

  if (gBattleWork->isLink != 0)
    return;
  if (targetId >= FIRST_ENEMY_UNIT && (place = PLACE(targetId)) < 6) {
    s32 held = gBattleWork->heldGrab[place] - 1;

    if (target->hp <= 0) {
      s32 back = Pressure_StolenEntry(place) != 0, owner = gBattleWork->heldStolenFrom[place] - 1;

      if (held >= 0) {
        gBattleWork->heldGrab[place] = 0;
        Pressure_Tell(held, MsgPressureFree);
        BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, held);
      }
      if (back) {
        s32 djinni = Pressure_GiveBack(place);

        BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
        BattlePlayback_Push(PLAYBACK_UNIT_NAME, owner);
        BattlePlayback_Push(PLAYBACK_ABILITY_NAME, djinni);
        BattlePlayback_Push(PLAYBACK_MESSAGE, MsgPressureBack);
        BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, owner);
      }
      return;
    }
    if (held >= 0 && damageDealt > 0) {
      s32 share = damageDealt * 100 / target->hpMax + 1;

      gBattleWork->heldHurt[place] = gBattleWork->heldHurt[place] + share > 200 ? 200 : gBattleWork->heldHurt[place] + share;
      if (gBattleWork->heldHurt[place] >= (target->hpMax >= 1800 ? 6 : 18)) {
        gBattleWork->heldGrab[place] = 0;
        Pressure_Tell(held, MsgPressureFree);
        BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, held);
      }
    }
  }
  if (actorId < FIRST_ENEMY_UNIT || (place = PLACE(actorId)) >= 6 || Unit_GetFar(actorId)->hp <= 0)
    return;
  if (targetId == actorId && Pressure_Guards(target) && (abilityId == ABILITY_KNIGHT_SHIELD_WALL || abilityId == ABILITY_ARMOR_ON_GUARD)) {
    gBattleWork->heldCover[place] = COVER_ROUNDS + 1;
    Pressure_Tell(actorId, MsgPressureGuards);
  }
  if (!IS_PARTY_UNIT(targetId) || target->hp <= 0)
    return;
  if (abilityId == ABILITY_HAWK_CIRCLE || abilityId == ABILITY_HEADSMAN_RAISE_AXE || abilityId == ABILITY_BRAND_PAW) {
    gBattleWork->heldMark[place] = targetId + 1;
    Pressure_Tell(targetId, abilityId == ABILITY_HAWK_CIRCLE ? MsgPressureCircles : MsgPressureLooksAt);
  }
  if (damageDealt <= 0)
    return;
  if (Pressure_Grabs(abilityId) && !Pressure_AnyHeld() && Pressure_Beside(targetId) != 0 && !Added_IsOwedTurn(targetId) && !Added_Frozen(targetId)) {
    gBattleWork->heldGrab[place] = targetId + 1;
    gBattleWork->heldGrabLeft[place] = GRAB_ROUNDS + 1;
    gBattleWork->heldHurt[place] = 0;
    Pressure_Tell(targetId, MsgPressureGrabbed);
    BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, targetId);
  }
  if (abilityId == ABILITY_IMP_SNATCH && gBattleWork->heldStolenFrom[place] == 0)
    Pressure_Steal(place, actorId, targetId);
}

static void Pressure_RoundTell(s32 unitId, s32 message) {
  BattleUnit_BuildStatusFlags(unitId, BattleObject_Get(unitId));
  BattleObject_UpdatePose(unitId);
  MessageArgument_PushFar(unitId, MESSAGE_ARGUMENT_ACTOR);
  BattleMessage_ShowAndWaitFar(message);
  BattleMessage_WaitForAdvance();
}

/// The end of a round, for each unit still standing.
void Pressure_RunRoundEnd(s32 unitId) {
  struct Unit *unit = Unit_GetFar(unitId);
  s32 place = PLACE(unitId), held, damage, places;

  if (gBattleWork->isLink != 0 || unitId < FIRST_ENEMY_UNIT || place >= 6 || unit->hp <= 0)
    return;
  if (gBattleWork->heldCover[place] != 0)
    gBattleWork->heldCover[place]--;
  held = gBattleWork->heldGrab[place] - 1;
  if (held >= 0 && Pressure_HeldBy(held) != place) {
    held = -1; /* it was put to sleep, and that opened its hands */
    BattleUnit_BuildStatusFlags(unitId, BattleObject_Get(unitId));
  }
  if (held >= 0 && --gBattleWork->heldGrabLeft[place] == 0) {
    gBattleWork->heldGrab[place] = 0;
    Pressure_RoundTell(held, MsgPressureFree);
  } else if (held >= 0) {
    struct Unit *member = Unit_GetFar(held);

    damage = member->hpMax * 7 / 100;
    if (damage >= member->hp)
      damage = member->hp - 1; /* it fells nobody */
    if (damage > 0) {
      BattlePlayback_Reset();
      BattlePlayback_Push(PLAYBACK_HIT, held);
      BattlePlayback_Push(PLAYBACK_UNIT_NAME, held);
      BattlePlayback_Push(PLAYBACK_NUMBER, damage);
      BattlePlayback_Push(PLAYBACK_MESSAGE, MsgPressureSqueezed);
      gBattleWork->playback.pendingSong = SE_IMPACT;
      Unit_AddHpFar(held, -damage);
      BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, held);
      BattlePlayback_RunAll();
      BattlePlayback_Reset();
    }
  }
  if (gBattleWork->heldAngry[place] == 0 && Pressure_Rages(unit) && Pressure_Standing(&places) == 1 && places > 1) {
    gBattleWork->heldAngry[place] = 1;
    Pressure_RoundTell(unitId, MsgPressureFurious);
  }
}

/// Bits for added_effects.c's picture of a unit: held, furious.
s32 Pressure_Icons(s32 unitId) {
  if (gBattleWork->isLink != 0)
    return 0;
  if (IS_PARTY_UNIT(unitId))
    return Pressure_IsHeld(unitId) ? SHOWN_HELD : 0;
  return PLACE(unitId) < 6 && gBattleWork->heldAngry[PLACE(unitId)] != 0 ? SHOWN_FURIOUS : 0;
}

/// Each frame, for each unit's object: who is held hangs beside whoever holds
/// them, off the ground, and comes back to their own place when it is over.
void Pressure_Show(struct BattleObject *object, s32 shown) {
  s32 index = object - gBattleWork->objects, unitId = -1, i, place;
  struct Actor *actor = object->actor;

  if (gBattleWork->isLink != 0 || index >= 8 || actor == 0)
    return;
  for (i = 0; i <= ALLY_MAX; i++)
    if (gBattleWork->objectIndex[i] == index)
      unitId = i;
  if (unitId < 0)
    return;
  place = shown & SHOWN_HELD ? Pressure_HeldBy(unitId) : -1;
  if (place >= 0) {
    struct BattleObject *holder = BattleObject_Get(FIRST_ENEMY_UNIT + place);

    if (holder == 0 || holder->actor == 0)
      return;
    gBattleWork->heldAway |= 1 << index;
    actor->x.fixed += (holder->actor->x.fixed + (object->anchorX - holder->anchorX) / 4 - actor->x.fixed) / 8;
    actor->z.fixed += (holder->actor->z.fixed + (object->anchorZ - holder->anchorZ) / 4 - actor->z.fixed) / 8;
    actor->y.fixed += (PIXELS(14) + ((gFrameCount >> 3 & 7) < 4 ? PIXELS(1) : 0) - actor->y.fixed) / 8;
  } else if (gBattleWork->heldAway >> index & 1) {
    s32 dx = object->anchorX - actor->x.fixed, dz = object->anchorZ - actor->z.fixed, dy = -actor->y.fixed;

    if (dx < PIXELS(1) && dx > -PIXELS(1) && dz < PIXELS(1) && dz > -PIXELS(1) && dy > -PIXELS(1)) {
      actor->x.fixed = object->anchorX;
      actor->z.fixed = object->anchorZ;
      actor->y.fixed = 0;
      gBattleWork->heldAway &= ~(1 << index);
      return;
    }
    actor->x.fixed += dx / 6;
    actor->z.fixed += dz / 6;
    actor->y.fixed += dy / 6;
  }
}
