/// @file
/// An enemy's choice of action, BattleAI_ChooseAction.
// Part of battle.c.

#include "../battle_internal.h"
#include "sarah_stage.h"
#include "heart_campaign.h"

/* Exact-count field encounters must not lose or gain enemies through
 * flight or reinforcement.
 * Scope this to the specific scripted battles; vanilla random encounters
 * and Djinni keep their original ability lists and escape behavior. */
static s32 BattleAI_RequiresAllDefeated(s32 formation) {
  if (gSaveBlock.battleType != BATTLE_TYPE_SCRIPTED) return 0;
  switch (formation) {
  case FORMATION_ASH_BARRICADE_AMBUSH:
  case FORMATION_ALTIN_REMNANTS:
  case FORMATION_LAMAKAN_TRAIL_GUARD:
  case FORMATION_GOMA_BRIDGE_GUARD:
  case FORMATION_SURVEY_ALCOVE:
  case FORMATION_SPARE_VERMIN:
  case FORMATION_ALTIN_FLOOD_GUARD:
  case FORMATION_OSSUARY_GUARDIAN:
    return 1;
  case 138: /* Fuchin Ape incident reuses a native formation. */
    return GameFlag_GetFar(FLAG_WEYARD_FUCHIN_APE_PENDING);
  default:
    return 0;
  }
}

/// An enemy's memory of its action choice, kept in Unit.aiActionIndex (0 in
/// every row of enemies.c, so it starts cleared). Only
/// ACTION_STRATEGY_RANDOM_START and ACTION_STRATEGY_IN_ORDER use it.
/// bits: 31..4 unused | 3..1 selection | 0 initialized
struct BattleAIState {
  unsigned initialized
      : 1;                 ///< ACTION_STRATEGY_RANDOM_START has drawn its start
  unsigned selection : 3;  ///< the place in its action list, 0 to 7
  unsigned remaining : 28; ///< not used here
};

/// Chooses an enemy's action (a party member's is chosen in the menu): one of
/// the eight in its definition, picked by its action strategy, with an item
/// instead where its item mask says so, and a target worth the ability. A
/// choice that cannot be made (too little PP, sealed, a forbidden flight, no
/// worthwhile target) picks again; after 18 tries the enemy defends.
/// Called with retry 0 for each enemy as the round is built
/// (Battle_BuildOpponentActions), and with retry 1 at its turn
/// (BattleStaging_DispatchAction). Writes request's command, parameter,
/// target and range; ACTION_STRATEGY_RANDOM_START and
/// ACTION_STRATEGY_IN_ORDER advance the place remembered in
/// Unit.aiActionIndex. Returns nothing.
/// @param retry 0 when the round is built: only a guard is settled now (it
/// must raise before anyone acts); 1 at the enemy's turn: the rest
#ifdef UBFIX
void BattleAI_ChooseAction(struct BattleAction *request, s32 retry) {
#else
s32 BattleAI_ChooseAction(struct BattleAction *request, s32 retry) {
#endif
  u32 selection;
  struct BattleAIState *selectionMemory;
  struct EnemyDefinition *enemy;
  s32 itemsAllowed;
  s32 failedChoices;
  s32 needsChoice;
  s8 *actionStrategy;
  u8 *itemActionMask;
  s16 command;
  s32 allyTarget;
  s32 opponentTarget;
  s32 allyIsParty;
  s32 opponentIsParty;
  struct ItemDefinition *item;
  s32 useItem;
  s8 strategyKind;
  s32 corvusCalls;
  struct AbilityDefinition *itemAction;
  struct AbilityDefinition *ability;
  struct Unit *unit;
  s32 abilityId;
  s32 flags;
  u8 effect;
  u8 targetMode;
  s32 punish;
  s32 sarahVault;

  /// Picks a place in the action list from a 0-255 roll and eight weights:
  /// the first place whose running total passes the roll, else place 0.
  s32 BattleEnemy_SelectWeightedAction(u8 *weights) {
    s32 roll;
    s32 total;
    s32 selectedAction;
    s32 actionIndex;

    roll = Battle_RandomFar() & 0xff;
    total = weights[0];
    selectedAction = 0;
    actionIndex = 0;
    if (roll >= total) {
      while (++actionIndex <= 7) {
        total += weights[actionIndex];
        if (roll < total) {
          selectedAction = actionIndex;
          break;
        }
      }
    }
    return selectedAction;
  }

  unit = Unit_GetFar(request->unitId);
  needsChoice = itemsAllowed = 1;
  failedChoices = 0;
  // ACTION_STRATEGY_NEXT_PICK's first pick is place 0, and
  // ACTION_STRATEGY_SAME would keep this -1 as its place; no row of
  // enemies.c uses either.
  selection = -1U;
  // A party member chooses in the menu.
  if (unit->classId != CLASS_NONE)
    return;
  if (retry != 0 && request->command != COMMAND_ENEMY_ABILITY)
    return;

  enemy = (struct EnemyDefinition *)Enemy_GetDefinitionFar(UNIT_KIND(unit));
  selectionMemory = (struct BattleAIState *)&unit->aiActionIndex;
  actionStrategy = &enemy->actionStrategy;
  itemActionMask = &enemy->itemActions;
  sarahVault = unit->id == ENEMY_ID_FIRST + ENEMY_ROW_SARAH &&
      !GameFlag_GetFar(FLAG_DARK_SARAH_STAGE_BIT0) &&
      !GameFlag_GetFar(FLAG_DARK_SARAH_STAGE_BIT1);

  // Ash Jenna, the super boss of Vale, punishes a summon rush (see
  // BattleTurnOrder_Sort, which also lets her act first that round): she says
  // so and answers with Annihilation (one party member falls) instead of her usual move. She does it
  // once; after that she fights as before.
  punish = 0;
  if (retry != 0 && unit->id == ENEMY_ID_FIRST + ENEMY_ASH_JENNA_VALE &&
      (unit->aiActionIndex & AI_PUNISHED) == 0 &&
      ((unit->aiActionIndex & AI_RUSH) != 0 ||
       BattleDjinn_CountStandby(0, 0) >= PUNISH_RUSH_DJINN)) {
    unit->aiActionIndex = (unit->aiActionIndex | AI_PUNISHED) & ~AI_RUSH;
    BattleMessage_ShowAndWaitFar(MsgDarkAshValePunish);
    BattleMessage_WaitForAdvance();
    MessageArgument_ClearAllFar();
    punish = 1;
  }

  // A place in the action list, by the enemy's strategy.
select_again:
  // Only the introductory spar teaches an ordered, announced rhythm.
  corvusCalls = retry != 0 && failedChoices == 0 && BossHelp_Places(unit) != 0;
  strategyKind = sarahVault ? ACTION_STRATEGY_IN_ORDER : *actionStrategy;
  switch (strategyKind) {
  // The three weight tables are in battle_data.s.
  case ACTION_STRATEGY_EVEN:
    selection = BattleEnemy_SelectWeightedAction(
        gBattleAI_ActionWeights[ACTION_STRATEGY_EVEN]);
    break;
  case ACTION_STRATEGY_FALLING:
    selection = BattleEnemy_SelectWeightedAction(
        gBattleAI_ActionWeights[ACTION_STRATEGY_FALLING]);
    break;
  case ACTION_STRATEGY_FIRST_FAVOURED:
    selection = BattleEnemy_SelectWeightedAction(
        gBattleAI_ActionWeights[ACTION_STRATEGY_FIRST_FAVOURED]);
    break;
  case ACTION_STRATEGY_RANDOM_START:
    if (selectionMemory->initialized == 0) {
      selectionMemory->selection = Battle_RandomFar();
      selectionMemory->initialized = 1;
    }
    // fall through
  case ACTION_STRATEGY_IN_ORDER:
    // It moves on only at the enemy's turn, wrapping from 7 to 0 in its three
    // bits.
    selection = selectionMemory->selection;
    if (retry != 0) {
      // The arena lists no longer reserve a basic attack slot. A rejected
      // move gets a plain strike below, without eating another cycle slot.
      if (failedChoices != 0)
        selection = 0;
      else
        selectionMemory->selection = selection + !corvusCalls;
    }
    break;
  case ACTION_STRATEGY_NEXT_PICK:
    selection++;
    break;
  case ACTION_STRATEGY_SAME:
    break;
  }

  // The optional super bosses think about their pick (boss_ai.c). A boss's
  // intent applies to the first pick of a turn; its limits to every pick, so
  // a re-pick after a refused move obeys them too. This only reads the battle:
  // what the boss did is recorded after its turn was staged. Any other enemy
  // gets its pick back unchanged. Ash Jenna's punish pick is never touched.
  if (retry != 0 && punish == 0) {
    if (failedChoices == 0)
      BossAI_WraithAwaken(unit, request->unitId);
    selection = BossAI_ChooseSlot(unit, selection, failedChoices == 0);
    if (failedChoices == 0)
      selection = BossAI_Unused(unit, request->unitId, selection);
  }

#ifdef ASHFALL_DIAG_BATTLE
  // Diagnostic ROM only: Aja walks her eight places in order, one a turn, so
  // a capture sees every technique; the campaign Heart uses her plain attack
  // (place 2, ABILITY_ATTACK in enemies.c; place 3 is Avalanche), the motion
  // reference.
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA) {
    selection = selectionMemory->selection & 7;
    if (retry != 0)
      selectionMemory->selection = selection + 1;
  } else if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART_CAMPAIGN) {
    selection = 2;
  }
#endif
  // A place marked for an item: use the first item held, if any. Once an
  // item is refused, later picks take the place's ability instead.
  useItem = (*itemActionMask >> selection) & 1;
  useItem &= itemsAllowed;
  abilityId = enemy->abilities[selection];
  // Keep the ordered cycle moving when the healing window is closed.
  if (unit->hp * 5 >= unit->hpMax * 2 || (unit->aiActionIndex & ARENA_HEAL_USED)) {
    if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA_XIAN && abilityId == ARENA_RECOVERY)
      abilityId = enemy->abilities[5];
    if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_MAELIS && abilityId == ARENA_PLY_WELL)
      abilityId = enemy->abilities[4];
  }
  // The wardens who answer Corvus: one breaks armor, one uses water, one
  // heals him and one shields him (a player's wish, 27 December 2026).
  // Both retain their usual attacks in the other slots.
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_SALT_WARDEN &&
      BOSS_WARDENS(unit) != 0 && (selection & 1)) {
    static const u16 sWardenMoves[] = {109, 34, 94, 107};

    abilityId = sWardenMoves[(BOSS_WARDENS(unit) - 1) & 3];
  }
  // Jezera stops holding back below 35 percent: Demon Night for the wings.
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_JEZERA && abilityId == 443 &&
      unit->hp * 100 < unit->hpMax * 35 && unit->pp >= 12)
    abilityId = 161;
  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_SARAH) {
    // The last stage uses all eight techniques in the arena enemy row.
    s32 stage = (GameFlag_GetFar(FLAG_DARK_SARAH_STAGE_BIT0) != 0) |
                ((GameFlag_GetFar(FLAG_DARK_SARAH_STAGE_BIT1) != 0) << 1);
    if (stage != 3)
      abilityId = gSarahStages[stage].abilities[selection & 7];
    // A Potion only when badly hurt (below 40 percent), half the time;
    // never otherwise, whatever the place.
    useItem = itemsAllowed && unit->hp * 100 < unit->hpMax * 40 &&
              (Battle_RandomFar() & 1);
  }
  if (failedChoices && (strategyKind == ACTION_STRATEGY_IN_ORDER ||
                        strategyKind == ACTION_STRATEGY_RANDOM_START ||
                        failedChoices >= 2)) {
    abilityId = ABILITY_ATTACK;
    useItem = 0;
  }
  // An empty place beside a boss who has helpers: it spends its turn filling it.
  if (corvusCalls) {
    abilityId = ABILITY_ALLY_SEARCH;
    useItem = 0;
  }
  // The four of Namaris: what she prepared last turn (namaris_four.c).
  if (retry != 0 && failedChoices == 0 && Four_Release(unit) != 0) {
    abilityId = Four_Release(unit);
    useItem = 0;
  }
  // What it has been getting ready for since it fell to half (boss_halfway.c).
  if (retry != 0 && failedChoices == 0) {
    s32 half = Half_Release(unit, request->unitId);

    if (half != 0) {
      abilityId = half;
      useItem = 0;
    }
  }
  // Ashfall: a grab, a theft or a warned blow (pressure.c).
  if (retry != 0 && useItem == 0)
    abilityId = Pressure_Choose(unit, request->unitId, abilityId);
  if (punish != 0) {
    abilityId = ABILITY_ANNIHILATION;
    useItem = 0;
  }
  // Preserve the early Bilibin balance pending intended-party native tests.
  // Later Ash Jenna fights share the signature weapon's native 35% proc.
  if (retry != 0 && failedChoices == 0 && !useItem &&
      IS_ASH_JENNA_ENEMY(unit->id) &&
      unit->id != ENEMY_ID_FIRST + ENEMY_ROW_ASH_JENNA_BILIBIN &&
      (abilityId == ABILITY_ATTACK || abilityId == ABILITY_SEVERE_BLOW) &&
      (Battle_RandomFar() & 0xffff) < (35 * 65536 / 100))
    abilityId = ABILITY_VENGEANCE;
  request->command = COMMAND_ENEMY_ABILITY;
  if (useItem != 0 && retry != 0) {
    if (!(INVENTORY_ITEM_ID_MASK & unit->inventory[0])) {
      useItem = 0;
      if (enemy->targetStrategy == TARGET_STRATEGY_MOST_HP) {
        request->command = COMMAND_ITEM;
        // The parameter is the ability Can't Use, yet COMMAND_ITEM reads its
        // parameter as an inventory slot (BattleTurn_Build): slot 509, 1,018
        // bytes past the unit's inventory. For the first three enemies that
        // is the twelfth inventory slot of the enemy three places on, which no
        // enemy fills, so the item is the empty one and the enemy defends
        // (MsgActorDefends); for the others it lies past the enemy units.
        // XXX: what a fourth to sixth enemy's turn shows; a Brigand or Rat
        // Fighter (TARGET_STRATEGY_MOST_HP, item places) in such a place, out
        // of items, would show it.
        request->parameter = ABILITY_CANT_USE;
        return;
      }
    }
    if (useItem != 0) {
      item = Item_GetDirectFar(unit->inventory[0]);
      // Only an item that is used up, whose ability's flags are exactly
      // ABILITY_FORMULA_HEAL_HP or ABILITY_FORMULA_EFFECT, with no higher bit
      // set.
      if (item->useType == ITEM_USE_CONSUMED) {
        itemAction = Ability_Get(item->abilityId);
        abilityId = item->abilityId;
        request->command = COMMAND_ITEM;
        flags = itemAction->flags;
        // The Vault thieves and Sarah carry ordinary player-usable items.
        // Their formula has use-location bits too. Sarah's Potion in
        // particular is usable in the field AND in battle; classify its
        // healing formula without changing other enemies' item policies.
        if ((unit->id == ENEMY_BANDIT || unit->id == ENEMY_THIEF ||
             unit->id == ENEMY_ID_FIRST + ENEMY_ROW_SARAH) &&
            (flags & ABILITY_USABLE_IN_BATTLE))
          flags &= ABILITY_FORMULA_MASK;
        request->parameter = 0;
        switch (flags) {
        case ABILITY_FORMULA_HEAL_HP:
        case ABILITY_FORMULA_EFFECT:
          break;
        default:
          useItem = 0;
          break;
        }
      } else {
        useItem = 0;
      }
    }
    if (useItem == 0)
      itemsAllowed = 0;
  }

  if (needsChoice != 0) {
    // A guard or a flight becomes its own command, aimed at the user itself.
    ability = Ability_Get(abilityId);
    effect = ability->effect;
    if ((effect == ABILITY_EFFECT_FLEE ||
         effect == ABILITY_EFFECT_CALL_ALLY ||
         effect == ABILITY_EFFECT_CALL_HELP) && request->command != COMMAND_ITEM &&
        BattleAI_RequiresAllDefeated(
            ((struct BattleWork *)HEAP_SLOT_BLOCK(HEAP_SLOT_BATTLE))->formation)) {
      abilityId = ABILITY_ATTACK;
      ability = Ability_Get(abilityId);
      effect = ability->effect;
    }
    switch (effect) {
    case ABILITY_EFFECT_DEFEND:
      request->command = COMMAND_DEFEND;
      request->target = Battle_FindTaggedSlotByValue(request->unitId);
      break;
    case ABILITY_EFFECT_TOTAL_DEFENSE:
      request->command = COMMAND_TOTAL_DEFENSE;
      request->target = Battle_FindTaggedSlotByValue(request->unitId);
      break;
    case ABILITY_EFFECT_FLEE:
      request->command = COMMAND_FLEE;
      request->target = Battle_FindTaggedSlotByValue(request->unitId);
      break;
    }

    // As the round is built, only a guard is kept; anything else waits for
    // the enemy's turn.
    if (retry == 0) {
      switch (request->command) {
      case COMMAND_DEFEND:
      case COMMAND_TOTAL_DEFENSE:
        // A guard kept here is already committed and is not re-picked on
        // dispatch. Consume that slot once, or the Survey Golem never
        // progresses beyond the guard in its authored cycle.
        if (strategyKind == ACTION_STRATEGY_IN_ORDER ||
            strategyKind == ACTION_STRATEGY_RANDOM_START)
          selectionMemory->selection = selection + 1;
        break;
      default:
        goto done;
      }
    }

    // Psynergy: an enemy whose strategy is not TARGET_STRATEGY_MOST_HP avoids
    // it without the PP, and with TARGET_STRATEGY_RANDOM also while sealed.
    if (request->command != COMMAND_ITEM &&
        Ability_IsPsynergy(abilityId) != 0) {
      request->command = COMMAND_PSYNERGY;
      request->parameter = abilityId;
      if ((ability->ppCost > unit->pp &&
           enemy->targetStrategy != TARGET_STRATEGY_MOST_HP) ||
          (unit->psySeal != 0 &&
           enemy->targetStrategy == TARGET_STRATEGY_RANDOM))
        goto next_candidate;
    }
    // A sealed boss has only its weapon: spells it casts without PP are
    // refused as well (players' report, 26 December 2026).
    if (unit->psySeal != 0 && IS_LEARNING_BOSS(unit) &&
        request->command == COMMAND_ENEMY_ABILITY && abilityId != ABILITY_ATTACK &&
        !corvusCalls) {
      u32 formula = ability->flags & ABILITY_FORMULA_MASK;
      if (formula != ABILITY_FORMULA_ATTACK && formula != ABILITY_FORMULA_ATTACK_MULTIPLIED)
        goto next_candidate;
    }

    // A challenged enemy won't flee, and at its turn it no longer chooses a
    // guard (guards are settled as the round is built): both pick again.
    command = request->command;
    if ((command == COMMAND_FLEE && (u8)unit->challenge != 0) ||
        (retry != 0 &&
         (command == COMMAND_DEFEND || command == COMMAND_TOTAL_DEFENSE)))
      goto next_candidate;

    if (command == COMMAND_ENEMY_ABILITY) {
      request->parameter = abilityId;
      if (abilityId == ABILITY_ATTACK)
        request->command = COMMAND_ATTACK;
    }

    // The target. With no one listed on the side (TARGET_PICK_SIDE_EMPTY) a
    // random place is taken instead, on the unit's own side for both modes
    // (allyIsParty and opponentIsParty both test the unit); with no one worth
    // it (TARGET_PICK_NONE) the enemy picks again. A mode no ability has (3, or
    // one above ABILITY_TARGET_SELF) targets the user, but 3 leaves the choice
    // open, so the enemy picks again after it too.
    request->range = ability->range;
    targetMode = ability->targetMode;
    switch (targetMode) {
    case ABILITY_TARGET_ALLIES:
    case ABILITY_TARGET_SELF:
      // Spasm is the Beast's warning, not merely a useful self-heal.
      // Preserve the warning even when the party has dealt no damage.
      if ((unit->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART ||
           unit->id == ENEMY_ID_FIRST + 165) && abilityId == ARENA_POTENT_CURE) {
        struct Unit *patient = BossAI_HeartPatient(unit);
        s32 i;
        allyTarget = TARGET_PICK_NONE;
        for (i = 0; gBattleWork->enemyIds[i] != BATTLE_UNIT_LIST_END; i++) {
          s32 id = gBattleWork->enemyIds[i];
          if (id != BATTLE_UNIT_REMOVED && Unit_GetFar(id) == patient) {
            allyTarget = Battle_FindTaggedSlotByValue(id);
            break;
          }
        }
      } else if ((unit->id == ENEMY_ID_FIRST + ENEMY_ROW_CISTERN_BEAST &&
                  abilityId == ABILITY_SPASM) ||
                 (unit->id == ENEMY_ID_FIRST + ENEMY_ASH_JENNA_VALE && abilityId == ARENA_HEALING_AURA) ||
                 (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_MAELIS && abilityId == ARENA_PLY_WELL) ||
                 (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_AJA_XIAN && abilityId == ARENA_RECOVERY) ||
                 abilityId >= ABILITY_MAKARIA_STILL_HEART)
        allyTarget = Battle_FindTaggedSlotByValue(request->unitId);
      else
        allyTarget = BattleAI_ChooseTarget(request->unitId, ability);
      if (allyTarget == TARGET_PICK_SIDE_EMPTY) {
        allyIsParty = 0;
        if (request->unitId <= (u32)ALLY_MAX)
          allyIsParty = 1;
        allyTarget = BattleAI_ChooseRandomTarget(allyIsParty);
      }
      if (allyTarget != TARGET_PICK_NONE) {
        request->target = allyTarget;
        needsChoice = 0;
      }
      break;
    case ABILITY_TARGET_FOES:
      // Ashfall: a warning does nothing yet, so nobody seems worth it; anybody is.
      if (abilityId == ABILITY_HAWK_CIRCLE || abilityId == ABILITY_HEADSMAN_RAISE_AXE || abilityId == ABILITY_BRAND_PAW)
        opponentTarget = BattleAI_ChooseRandomTarget(1);
      else
        opponentTarget = BattleAI_ChooseTarget(request->unitId, ability);
      if (opponentTarget == TARGET_PICK_SIDE_EMPTY) {
        opponentIsParty = 0;
        if (request->unitId <= (u32)ALLY_MAX)
          opponentIsParty = 1;
        opponentTarget = BattleAI_ChooseRandomTarget(opponentIsParty);
      }
      if (opponentTarget != TARGET_PICK_NONE) {
        request->target = Hunt_Aim(abilityId, Pressure_Aim(request->unitId, abilityId, opponentTarget));
        needsChoice = 0;
      }
      break;
    case 3:
      request->target = Battle_FindTaggedSlotByValue(request->unitId);
      break;
    default:
      opponentTarget = Battle_FindTaggedSlotByValue(request->unitId);
      request->target = opponentTarget;
      needsChoice = 0;
      break;
    }
  }
  // As the round is built, one pick is all.
  if (retry == 0)
    needsChoice = 0;
next_candidate:
  // On the 18th failed pick, defend.
  if (needsChoice != 0 && failedChoices > 16) {
    request->command = COMMAND_DEFEND;
    needsChoice = 0;
  }
  failedChoices++;
  if (needsChoice != 0)
    goto select_again;
done:
  return;
}
