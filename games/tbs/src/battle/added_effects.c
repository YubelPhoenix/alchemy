/// @file
/// Four effects the original never had (Ashfall; asked for by a player,
/// tSword_, 27 December 2026; the author's yes, 29 December 2026). Either side
/// can lay them and suffer them, and each has its answer:
///
///   Wither   healing done to the unit is halved. 3 rounds. Restore or Tonic.
///   Brittle  frozen through: blue, still, and it cannot act. The next weapon
///            blow does half as much again and shatters it; after that it
///            moves. Any other hurt leaves it frozen, but fire thaws it, and it
///            thaws by itself at the end of the next round. A boss that learns
///            breaks out when its turn comes.
///   Kindled  it burns at the end of each round, more each time, for 4 rounds.
///            Any Mercury, a blow or a cure, puts it out. It fells nobody.
///   Bond     two allies share what either is dealt, half each, for 4 rounds.
///            The one who takes a share is never felled by it.
///
///   Break    a boss's guard (the author, 29 December 2026: "I did give you
///            permission to take stuff from other jrpgs"). Every hit of the
///            element it resists least, Psynergy, Djinn, summon or a howling
///            weapon, takes one off. At none it is down: it loses its next
///            turn, forgets what it was getting ready for, and takes a third
///            more until the next round ends. Then it stands up, with one more
///            to break than before.
///
/// The moves that lay them are in sAdded, so no ability's own effect is lost.
/// What each unit suffers is in BattleWork.added, zeroed as a battle starts.
/// In the ROM tail, for the battle bank is full.
#include "battle_internal.h"
#include "heart_campaign.h"
#include "text/msg_ids.h"

#define IS_PARTY_UNIT(unitId) ((unitId) >= 0 && (unitId) <= ALLY_MAX)
#define SLOT(unitId) ((unitId) > ALLY_MAX ? (unitId) - FIRST_ENEMY_UNIT + 8 : (unitId))
#define ADDED(unitId) (gBattleWork->added[SLOT(unitId)])
enum { WITHER, BRITTLE, KINDLED, BOND };
#define SHOWN_DOWN 0x80 ///< in addedIcons, beside their four bits
#define WITHER_ROUNDS 3
#define BRITTLE_ROUNDS 1
#define KINDLED_ROUNDS 4
#define BOND_ROUNDS 4
/// Added[BOND]: the partner's slot plus one in the low four bits, the rounds
/// left above them.
#define BOND_WITH(bond) ((bond) & 15)
#define BOND_LEFT(bond) ((bond) >> 4)

#define RIFT_PAIR_SHARE 55

struct Added {
  u16 first, last; ///< abilities
  u8 effect;
  u8 chance; ///< of 100; two thirds of it on a boss that learns, but for Brittle
};
static const struct Added sAdded[] = {
    {24, 32, BRITTLE, 25},   // Frost, Ice and Prism, and what they grow into
    {48, 53, KINDLED, 35},   // Fire and Volcano
    {167, 169, KINDLED, 35}, // Lava Shower
    {177, 177, WITHER, 60},  // Shuriken, Ivan's
    {547, 547, KINDLED, 40}, // Ember Rush, the Horn Raptor's
    {551, 551, BRITTLE, 25}, // Pale Breath, the Wyvern's
    {572, 572, BRITTLE, 25}, // Winter Tax, Maelis's
    {574, 574, KINDLED, 40}, // Crown of Rays, Vaelen's
    {576, 576, WITHER, 100}, // Left Behind, Vaelen's
    {596, 596, KINDLED, 40}, // Red Wheel, Lethe's
    {601, 601, WITHER, 60},  // Last Rites, Nemesis's
    {617, 617, KINDLED, 40}, // Blood Spark, Alecto's
    {622, 622, WITHER, 50},  // Black Spray, Undertow's
    {ABILITY_LAVA_HANDS, ABILITY_LAVA_SPIT, KINDLED, 45}, // Cinderback's
};

static void Added_Tell(s32 unitId, s32 message) {
  BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
  BattlePlayback_Push(PLAYBACK_UNIT_NAME, unitId);
  BattlePlayback_Push(PLAYBACK_MESSAGE, message);
}

static s32 Added_UnitOf(s32 slot) { return slot < 8 ? slot : slot - 8 + FIRST_ENEMY_UNIT; }

/// Whom a unit is bound to, if they still stand; or -1.
static s32 Added_Partner(s32 unitId) {
  s32 bond = ADDED(unitId)[BOND], partner;

  if (bond == 0)
    return -1;
  partner = Added_UnitOf(BOND_WITH(bond) - 1);
  return Unit_GetFar(partner)->hp > 0 ? partner : -1;
}

static void Added_Unbind(s32 unitId) {
  s32 bond = ADDED(unitId)[BOND];

  if (bond != 0) {
    gBattleWork->added[BOND_WITH(bond) - 1][BOND] = 0;
    ADDED(unitId)[BOND] = 0;
  }
}

/// A unit goes down, leaves, or its place is taken by another.
void Added_Clear(s32 unitId) {
  s32 i;

  if (unitId > ALLY_MAX) {
    i = unitId - FIRST_ENEMY_UNIT;
    gBattleWork->breakLeft[i] = gBattleWork->breakFull[i] = gBattleWork->breakDown[i] = gBattleWork->half[i] = 0;
  }

  Pressure_Clear(unitId);
  Added_Unbind(unitId);
  for (i = 0; i < 4; i++)
    ADDED(unitId)[i] = 0;
}

/// Healing about to be done to a unit.
s32 Added_Heal(s32 unitId, s32 amount) {
  if (amount > 1 && ADDED(unitId)[WITHER] != 0)
    amount /= 2;
  return amount;
}

/// Whether a boss is on its feet: what follows is for those fights alone
/// (docs/battle-rules.md; the author's yes, 29 December 2026).
static s32 Added_BossStands(void) {
  s32 i;

  if (gBattleWork->isLink != 0)
    return 0;
  for (i = 0; gBattleWork->enemyIds[i] != BATTLE_UNIT_LIST_END; i++)
    if (gBattleWork->enemyIds[i] != BATTLE_UNIT_REMOVED && Unit_GetFar(gBattleWork->enemyIds[i])->hp > 0 && IS_LEARNING_BOSS(Unit_GetFar(gBattleWork->enemyIds[i])))
      return 1;
  return 0;
}

/// Healing one of the party with Psynergy or an item, before a boss: each time
/// it does a sixth less, down to a half, and it comes back a step for every
/// round nobody heals them.
#define HEAL_STEP 2 ///< two halves: a round takes one off, a cure puts two on and the round it was in one more
s32 Added_HealAgain(s32 unitId, s32 amount) {
  static const u8 share[] = {100, 100, 84, 67, 50, 50, 50, 50};
  s32 used;

  if (!IS_PARTY_UNIT(unitId) || amount <= 1 || !Added_BossStands())
    return amount;
  used = gBattleWork->healed[unitId];
  if (used < 6)
    gBattleWork->healed[unitId] += HEAL_STEP;
  if (used >= 2 && gBattleWork->healTold == 0) {
    gBattleWork->healTold = 1;
    Added_Tell(unitId, MsgAddedHealLess);
  }
  return amount * share[used > 7 ? 7 : used] / 100;
}

/// A weapon howls. If it did last round too, a boss knows what's coming.
void Added_Howl(s32 unitId) {
  if (!IS_PARTY_UNIT(unitId))
    return;
  gBattleWork->howlsAgain = gBattleWork->howled[unitId] != 0;
  gBattleWork->howled[unitId] = 2;
}
s32 Added_HowlShare(s32 unitId, s32 amount) {
  return gBattleWork->howlsAgain != 0 && IS_PARTY_UNIT(unitId) && Added_BossStands() ? amount * 7 / 10 : amount;
}

#define BREAK_FIRST 4
#define BREAK_MOST 7
#define BREAKS(unitId, unit) ((unitId) > ALLY_MAX && IS_LEARNING_BOSS(unit) && gBattleWork->isLink == 0)

/// The element a unit resists least. One who resists all alike has a weak spot too: which one goes by who it is.
static s32 Break_WeakElement(struct Unit *unit) {
  s32 i, weak = 0;

  for (i = 1; i < 4; i++)
    if (unit->element[i].resistance < unit->element[weak].resistance)
      weak = i;
  for (i = 0; i < 4; i++)
    if (unit->element[i].resistance > unit->element[weak].resistance)
      return weak;
  return unit->id & 3;
}

/// A boss has been hit by an ability of this element.
static void Break_Hit(struct Unit *boss, s32 unitId, s32 element) {
  s32 place = unitId - FIRST_ENEMY_UNIT;
  u8 *left = &gBattleWork->breakLeft[place];

  if (!BREAKS(unitId, boss) || element == ELEMENT_NONE || element != Break_WeakElement(boss) || gBattleWork->breakDown[place] != 0)
    return;
  if (gBattleWork->breakFull[place] == 0)
    *left = gBattleWork->breakFull[place] = BREAK_FIRST;
  if (--*left != 0) {
    BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
    BattlePlayback_Push(PLAYBACK_UNIT_NAME, unitId);
    BattlePlayback_Push(PLAYBACK_MESSAGE, *left == 1 ? MsgBreakOne : MsgBreakMore);
    return;
  }
  gBattleWork->breakDown[place] = 3; /* 3: it has yet to lose its turn */
  Four_Broken(boss);
  Half_Stop(unitId);
  Added_Tell(unitId, MsgBreakDown);
}

/// HP damage about to be done to a unit, a weapon's or not. Whatever a partner
/// takes of it is kept for Added_After.
s32 Added_Damage(s32 targetId, s32 amount, s32 spell) {
  gBattleWork->addedShare = 0;
  if (amount <= 0)
    return amount;
  amount = Half_Damage(&gBattleWork->turn, targetId, amount);
  amount = Hunt_Damage(Unit_GetFar(targetId), targetId, amount, spell);
  amount = Pressure_Damage(gBattleWork->turn.unitId, targetId, amount);
  /* "???" and Heart in the Umbral Rift strike with the arts of the Crucible, whose power is fixed: a party just come from the gate fell in four rounds. */
  if (IS_PARTY_UNIT(targetId) && gBattleWork->isLink == 0 && gBattleWork->formation == FORMATION_RIFT_PAIR)
    amount = amount * RIFT_PAIR_SHARE / 100;
  /* Hard (the settings menu): foes hit a quarter harder and take a sixth less. */
  if (gBattleWork->isLink == 0 && GameFlag_GetFar(FLAG_ASHFALL_HARD))
    amount = IS_PARTY_UNIT(targetId) ? amount * 5 / 4 : amount * 5 / 6 + 1;
  if (targetId > ALLY_MAX && gBattleWork->breakDown[targetId - FIRST_ENEMY_UNIT] != 0)
    amount = amount * 4 / 3;
  if (!spell && ADDED(targetId)[BRITTLE] != 0) {
    s32 most = Unit_GetFar(targetId)->hpMax * 7 / 10;

    /* The ice alone never makes a blow one that a whole hero falls to. */
    if (!IS_PARTY_UNIT(targetId) || amount * 3 / 2 <= most)
      amount = amount * 3 / 2;
    else if (amount < most)
      amount = most;
  }
  if (amount > 1 && Added_Partner(targetId) >= 0) {
    gBattleWork->addedShare = amount / 2;
    amount -= amount / 2;
  }
  return amount;
}

/// A foe's lucky double or triple blow (Swift Strike's took 677 of Isaac's 696):
/// however it falls, it takes no more than seven tenths of a hero's HP
/// (docs/battle-rules.md: nobody whole falls to a blow nobody warned of).
s32 Blow_Lucky(struct Unit *actor, s32 targetId, s32 amount, s32 multiplier) {
  s32 most;

  if (multiplier <= 1 || actor->classId != CLASS_NONE || !IS_PARTY_UNIT(targetId))
    return amount;
  most = Unit_GetFar(targetId)->hpMax * 7 / 10;
  return amount > most ? most : amount;
}

static void Added_TakeShare(s32 unitId) {
  struct Unit *unit;
  s32 share = gBattleWork->addedShare, partner = Added_Partner(unitId);

  gBattleWork->addedShare = 0;
  if (share <= 0 || partner < 0)
    return;
  unit = Unit_GetFar(partner);
  if (share >= unit->hp)
    share = unit->hp - 1;
  if (share <= 0)
    return;
  unit->hp -= share;
  Unit_RecalculateGaugesFar(partner);
  BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
  BattlePlayback_Push(PLAYBACK_HIT, partner);
  BattlePlayback_Push(PLAYBACK_UNIT_NAME, partner);
  BattlePlayback_Push(PLAYBACK_NUMBER, share);
  BattlePlayback_Push(PLAYBACK_MESSAGE, MsgAddedShare);
  BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, partner);
}

/// After one target of an ability, a blow or an item has been dealt with.
void Added_After(struct Unit *target, struct BattleTurn *plan, s32 targetId, s32 abilityId, s32 damageDealt, s32 spell) {
  u8 *added = ADDED(targetId);
  struct AbilityDefinition *ability = Ability_Get(abilityId);
  s32 i, chance;

  if (damageDealt > 0)
    Added_TakeShare(targetId);
  Half_After(target, plan, targetId, ability->element, damageDealt, spell);
  Hunt_After(target, plan, targetId, damageDealt, spell);
  Pressure_After(target, plan, targetId, abilityId, damageDealt);
  if (target->hp <= 0) {
    Added_Clear(targetId);
    return;
  }
  if (abilityId == ABILITY_BOND) {
    s32 caster = plan->unitId;

    if (caster == targetId || Unit_GetFar(caster)->hp <= 0) {
      Added_Tell(targetId, MsgNoEffect);
      return;
    }
    Added_Unbind(caster);
    Added_Unbind(targetId);
    ADDED(caster)[BOND] = (SLOT(targetId) + 1) | (BOND_ROUNDS << 4);
    added[BOND] = (SLOT(caster) + 1) | (BOND_ROUNDS << 4);
    Added_Tell(targetId, MsgAddedBond);
    return;
  }
  if (added[WITHER] != 0 && (ability->effect == ABILITY_EFFECT_RESTORE || ability->effect == ABILITY_EFFECT_CURE_ALL)) {
    added[WITHER] = 0;
    Added_Tell(targetId, MsgAddedWitherEnd);
  }
  if (added[KINDLED] != 0 && ability->element == ELEMENT_MERCURY && (damageDealt != 0 || (ability->flags & ABILITY_FORMULA_MASK) == ABILITY_FORMULA_HEAL_HP)) {
    added[KINDLED] = 0;
    Added_Tell(targetId, MsgAddedKindledEnd);
  }
  if (added[BRITTLE] != 0 && damageDealt > 0) {
    if (!spell) {
      added[BRITTLE] = 0;
      Added_Tell(targetId, MsgAddedShatter);
    } else if (ability->element == ELEMENT_MARS) {
      added[BRITTLE] = 0;
      Added_Tell(targetId, MsgAddedBrittleEnd);
    }
  }
  if (damageDealt > 0 && IS_PARTY_UNIT(plan->unitId))
    Break_Hit(target, targetId, ability->element);
  /* Left Behind does no damage: what matters is that it was laid. */
  for (i = 0; i < (s32)(sizeof(sAdded) / sizeof(sAdded[0])); i++) {
    if (abilityId < sAdded[i].first || abilityId > sAdded[i].last)
      continue;
    if (damageDealt <= 0 && sAdded[i].chance < 100)
      return;
    chance = sAdded[i].chance;
    if (IS_LEARNING_BOSS(target) && sAdded[i].effect != BRITTLE)
      chance = chance * 2 / 3;
    if (added[sAdded[i].effect] != 0 || (sAdded[i].effect == BRITTLE && Added_IsOwedTurn(targetId)) || (Battle_RandomFar() & 0xffff) % 100 >= chance)
      return;
    added[sAdded[i].effect] = sAdded[i].effect == WITHER    ? WITHER_ROUNDS + 1
                              : sAdded[i].effect == BRITTLE ? BRITTLE_ROUNDS + 1
                                                            : 1;
    Added_Tell(targetId, sAdded[i].effect == WITHER ? MsgAddedWither : sAdded[i].effect == BRITTLE ? MsgAddedBrittle : MsgAddedKindled);
    return;
  }
}

static void Added_RoundTell(s32 unitId, s32 message) {
  BattleUnit_BuildStatusFlags(unitId, BattleObject_Get(unitId));
  BattleObject_UpdatePose(unitId);
  MessageArgument_PushFar(unitId, MESSAGE_ARGUMENT_ACTOR);
  BattleMessage_ShowAndWaitFar(message);
  BattleMessage_WaitForAdvance();
}

/// The end of a round, for each unit still standing. The round an effect is
/// laid in is not one of its rounds.
void Added_RunRoundEnd(s32 unitId) {
  struct Unit *unit = Unit_GetFar(unitId);
  u8 *added = ADDED(unitId);
  s32 damage, step;

  if (IS_PARTY_UNIT(unitId)) {
    if (gBattleWork->healed[unitId] != 0)
      gBattleWork->healed[unitId]--;
    if (gBattleWork->howled[unitId] != 0)
      gBattleWork->howled[unitId]--;
  }
  if (unit->hp <= 0) {
    Added_Clear(unitId);
    return;
  }
  if (unitId > ALLY_MAX && gBattleWork->breakDown[unitId - FIRST_ENEMY_UNIT] != 0) {
    s32 place = unitId - FIRST_ENEMY_UNIT;

    /* Down until it has lost a turn and that round has ended. */
    if (gBattleWork->breakDown[place] < 3) {
      gBattleWork->breakDown[place] = 0;
      if (gBattleWork->breakFull[place] < BREAK_MOST)
        gBattleWork->breakFull[place]++;
      gBattleWork->breakLeft[place] = gBattleWork->breakFull[place];
      Added_RoundTell(unitId, MsgBreakUp);
    }
  }
  if (added[KINDLED] != 0) {
    step = added[KINDLED];
    /* A hero: 5, 8, 11, 14 of 100. A boss: 1, 1.5, 2, 2.5. */
    damage = IS_LEARNING_BOSS(unit) ? unit->hpMax * (step + 1) / 200 : unit->hpMax * (2 + step * 3) / 100;
    if (damage >= unit->hp)
      damage = unit->hp - 1;
    if (damage > 0) {
      BattlePlayback_Reset();
      BattlePlayback_Push(PLAYBACK_HIT, unitId);
      BattlePlayback_Push(PLAYBACK_UNIT_NAME, unitId);
      BattlePlayback_Push(PLAYBACK_NUMBER, damage);
      BattlePlayback_Push(PLAYBACK_MESSAGE, MsgAddedBurns);
      gBattleWork->playback.pendingSong = SE_IMPACT;
      Unit_AddHpFar(unitId, -damage);
      BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, unitId);
      BattlePlayback_RunAll();
      BattlePlayback_Reset();
    }
    if (++added[KINDLED] > KINDLED_ROUNDS) {
      added[KINDLED] = 0;
      Added_RoundTell(unitId, MsgAddedKindledEnd);
    }
  }
  if (added[WITHER] != 0 && --added[WITHER] == 0)
    Added_RoundTell(unitId, MsgAddedWitherEnd);
  if (added[BRITTLE] != 0 && --added[BRITTLE] == 0)
    Added_RoundTell(unitId, MsgAddedBrittleEnd);
  if (added[BOND] != 0) {
    added[BOND] -= 1 << 4;
    if (Added_Partner(unitId) < 0)
      Added_Unbind(unitId);
    else if (BOND_LEFT(added[BOND]) == 0) {
      added[BOND] = 0;
      Added_RoundTell(unitId, MsgAddedBondEnd);
    }
  }
  Pressure_RunRoundEnd(unitId);
}

s32 Added_Frozen(s32 unitId) { return ADDED(unitId)[BRITTLE] != 0; }

/// A boss has lost a turn to sleep or a stun. One is all it loses: the Cistern
/// Beast stood through a whole fight without a move (29 December 2026). A turn
/// lost so is also the one that being down costs it.
void Added_BossHeld(s32 unitId) {
  struct Unit *unit = Unit_GetFar(unitId);

  if (IS_PARTY_UNIT(unitId))
    gBattleWork->lostTurn[unitId] = 1;
  if (unitId <= ALLY_MAX || !IS_LEARNING_BOSS(unit) || gBattleWork->isLink != 0)
    return;
  unit->sleep = 0;
  unit->stun = 0;
  if (gBattleWork->breakDown[unitId - FIRST_ENEMY_UNIT] == 3)
    gBattleWork->breakDown[unitId - FIRST_ENEMY_UNIT] = 2;
  BattleUnit_BuildStatusFlags(unitId, BattleObject_Get(unitId));
}

/// Whether one of the party has lost a turn and not had one since: nothing
/// freezes, stuns or puts them to sleep until they have (a player's idea,
/// 29 December 2026: the same one mustn't be held for ever).
s32 Added_IsOwedTurn(s32 unitId) { return IS_PARTY_UNIT(unitId) && gBattleWork->isLink == 0 && gBattleWork->lostTurn[unitId] != 0; }

/// A frozen unit's turn has come. 1 when it is lost.
s32 Added_LosesTurn(s32 unitId) {
  if (unitId > ALLY_MAX && gBattleWork->breakDown[unitId - FIRST_ENEMY_UNIT] == 3) {
    gBattleWork->breakDown[unitId - FIRST_ENEMY_UNIT] = 2;
    MessageArgument_PushFar(unitId, MESSAGE_ARGUMENT_ACTOR);
    BattleMessage_ShowAndWaitFar(MsgBreakTurn);
    return 1;
  }
  if (!Added_Frozen(unitId)) {
    s32 lost = Pressure_LosesTurn(unitId);

    if (IS_PARTY_UNIT(unitId))
      gBattleWork->lostTurn[unitId] = lost;
    return lost;
  }
  if (!IS_LEARNING_BOSS(Unit_GetFar(unitId))) {
    MessageArgument_PushFar(unitId, MESSAGE_ARGUMENT_ACTOR);
    BattleMessage_ShowAndWaitFar(MsgAddedFrozen);
    if (IS_PARTY_UNIT(unitId))
      gBattleWork->lostTurn[unitId] = 1;
    return 1;
  }
  ADDED(unitId)[BRITTLE] = 0;
  Added_RoundTell(unitId, MsgAddedBreaksOut);
  return 0;
}

/// What a unit looks like (the author, 29 December 2026: "Like Mia turns blue
/// when frozen and doesn't move until after the hit"). It goes by the icons,
/// not by what the unit suffers: those change when the blow has been seen.
#define SHOWN(object) (gBattleWork->addedIcons[(object) - gBattleWork->objects])

s32 Added_ShownFrozen(struct BattleObject *object) { return SHOWN(object) >> BRITTLE & 1; }

s32 Added_Colour(struct BattleObject *object, s32 own) {
  s32 shown = SHOWN(object);

  if (shown & SHOWN_DOWN && (gFrameCount & 15) < 8) /* down: it flickers */
    return SPRITE_COLOR_GREY;
  if (shown & 1 << BRITTLE)
    return SPRITE_COLOR_BLUE_TINT;
  if (shown & SHOWN_FURIOUS && (gFrameCount & 31) < 12)
    return SPRITE_COLOR_RED_TINT;
  if (shown & 1 << KINDLED && (gFrameCount & 31) < 12)
    return SPRITE_COLOR_RED_TINT;
  if (shown & 1 << WITHER && (gFrameCount & 127) >= 48)
    return SPRITE_COLOR_GREY;
  return own;
}

/// Each frame, for each unit: puts its colour on, unless something else (a
/// flash, a spell) has it coloured now.
void Added_Show(struct BattleObject *object) {
  struct Sprite *body = GetMotionRecord(object->actor, 0);
  s32 now, wanted;

  Pressure_Show(object, SHOWN(object));
  if (body == 0 || body->entries[0] == 0)
    return;
  now = body->entries[0]->colorMode;
  if (now != object->palette && now != SPRITE_COLOR_BLUE_TINT && now != SPRITE_COLOR_RED_TINT && now != SPRITE_COLOR_GREY)
    return;
  wanted = Added_Colour(object, object->palette);
  if (now == wanted)
    return;
  BattleObject_SetColorMode(object->actor, wanted);
  /* However the ice went, it moves again, and in its own colours. */
  if (wanted == SPRITE_COLOR_BLUE_TINT)
    Actor_SetAnimationSpeedFar(object->actor, 0);
  else if (now == SPRITE_COLOR_BLUE_TINT)
    Actor_SetAnimationSpeedFar(object->actor, 15);
}

/// A bit for each effect, for the icons (objects.c).
s32 Added_Icons(s32 unitId) {
  u8 *added = ADDED(unitId);

  return Hunt_Icons(Unit_GetFar(unitId)) | Pressure_Icons(unitId) | (unitId > ALLY_MAX && gBattleWork->breakDown[unitId - FIRST_ENEMY_UNIT] != 0 ? SHOWN_DOWN : 0) | (added[WITHER] != 0) | (added[BRITTLE] != 0) << 1 | (added[KINDLED] != 0) << 2 | (added[BOND] != 0) << 3;
}

/// Bosses who fight side by side keep the same size beside each other while the
/// camera swings round: whoever stood nearer to it was drawn up to a third
/// larger (the author, 30 December 2026, of "???" and Heart: "look at the
/// difference"). Each takes three quarters of the way to what they would all be
/// at the middle of their line. Every frame of a battle, before the sprites are
/// projected.
void Battle_StepEvenSizes(void) {
  struct BattleWork *battle = gBattleWork;
  struct Sprite *record[ENEMY_BATTLE_SIZE];
  s32 own[ENEMY_BATTLE_SIZE], near[ENEMY_BATTLE_SIZE], screen[4];
  s32 i, id, count = 0, middle = 0;

  if (battle == NULL)
    return;
  for (i = 0; i < ENEMY_BATTLE_SIZE && battle->enemyIds[i] != BATTLE_UNIT_LIST_END; i++) {
    struct BattleObject *object;
    struct AnimationMetadata *metadata;

    id = battle->enemyIds[i];
    if (id == BATTLE_UNIT_REMOVED || !IS_LEARNING_BOSS(Unit_GetFar(id)))
      continue;
    object = BattleObject_Get(id);
    if (object == NULL || object->actor == NULL || ((struct BattleActor *)object->actor)->spriteStorageKind != ACTOR_SPRITE_ONE ||
        (record[count] = GetMotionRecord(object->actor, 0)) == NULL)
      continue;
    metadata = Resource_GetMetadataRecordFar(object->resource);
    own[count] = Iwram_MulQ16(metadata->scale << 8, object->scale);
    if (count == 0)
      BattleCamera_ApplyTransform();
    near[count] = Transform_ProjectPoint(&object->actor->x.fixed, screen);
    if (near[count] < 0x1000)
      return; /* behind the camera, or nearly */
    middle += near[count++];
  }
  if (count == 0)
    return;
  middle /= count;
  for (i = 0; i < count; i++)
    record[i]->scale = own[i] * (((near[i] + 3 * middle) << 8) / near[i]) >> 10;
}
