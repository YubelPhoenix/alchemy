/// @file
/// The playable prologue's battle rules, and the party it borrows. In the ROM
/// tail beside party_join.c, because the battle bank is full.
///
/// He never acts. What hurts her is the village: a roof falls at the end of
/// later rounds. Exhaustion leads to the same aftermath, not defeat. Nothing on the screen names him or says what was done to
/// him, and no fanfare plays.

#include "battle_internal.h"
#include "heart_campaign.h"
#include "text/msg_ids.h"
#include "farcall/game.h"
#include "farcall/field.h"
#include "unit/game/game.h"
#include "farcall/runtime.h"
#include "save_block.h"
#include "songs.h"
#include "another_vale.h"
#include "sprite_ids.h"

/// Rounds fought: gBattleWork->unusedAfterEscapes, a byte the engine never reads
/// and party_join.c counts its own battle with.
#define UNIT_NAME_KEPT_IN 7
#define ROOF_DAMAGE_PERCENT 12
#define ROOF_CHUNKS 3
#define ROOF_FALL_FRAMES 22
#define ROOF_SHAKE_FRAMES 12
#define ROOF_SETTLE_FRAMES 22
#define ROOF_CLEAR_FRAME 7
#define ROOF_START_HEIGHT 80
#define ROOF_SHAKE_YAW 0x100
/// The low bits count completed rounds; the high bit records the final
/// summon reaching the barrier, not damage or defeat.
#define ROUND_BENDING 3
#define ROUND_OFFER 6
#define ROUND_FORCE 9
#define SUMMON_METEOR_INDEX 14
#define FINAL_SUMMON_PASSED 0x80
#define ROUND_COUNT_MASK 0x7f
#define MARS_DJINN_COUNT 4
#define DEPARTURE_HOLD_FRAMES 36
#define DEPARTURE_RISE_FRAMES 80
#define DEPARTURE_START_SPEED (Q16_ONE / 2)
#define DEPARTURE_SPEED_GAIN (3 * Q16_ONE)
#define BARRIER_BENDING_REACTION_OFFSET 3
#define BARRIER_CRITICAL_REACTION_OFFSET 5

static s32 AnotherVale_Round(void) {
  return (gBattleWork->unusedAfterEscapes & ROUND_COUNT_MASK) + 1;
}

s32 AnotherVale_IsBattle(void) {
  return gBattleWork->formation == FORMATION_ANOTHER_VALE;
}

/// Nothing is written about the Wise One. Called by BattlePlayback_Push for a
/// message: true if the last name pushed for it is an enemy's.
s32 AnotherVale_HidesMessage(const struct BattlePlaybackQueue *queue,
                             s32 message) {
  s32 i;

  if (!AnotherVale_IsBattle())
    return 0;
  // "She's Fire Power rises": one line less rather than bad grammar.
  if (message >= MsgEarthPowerUp && message < MsgEarthPowerUp + ELEMENT_COUNT)
    return 1;
  for (i = queue->count - 1; i >= 0; i--) {
    switch (queue->opcodes[i]) {
    case PLAYBACK_UNIT_NAME:
      return queue->operands[i] > ALLY_MAX;
    case PLAYBACK_MESSAGE:
    case PLAYBACK_MESSAGE_NO_WAIT:
    case PLAYBACK_CLEAR_ARGUMENTS:
      return 0;
    }
  }
  return 0;
}

/// Keep the final summon available even if earlier summons used the Djinn.
/// This is temporary prologue state, never Isaac's inventory.
static void AnotherVale_OfferMeteor(void) {
  s32 i;
  for (i = 0; i < MARS_DJINN_COUNT; i++) {
    Djinn_PutOnStandbyFar(JENNA, ELEMENT_MARS, i);
    DjinnRecovery_AddStandbyFar(JENNA, ELEMENT_MARS, i);
  }
  Unit_CalculateFar(JENNA);
}

/// Returns one when the ordinary command menu should be bypassed.
s32 AnotherVale_PrepareRound(struct BattleAction *actions) {
  s32 round;
  if (!AnotherVale_IsBattle())
    return 0;
  round = AnotherVale_Round();
  if (round == ROUND_OFFER || round >= ROUND_FORCE)
    AnotherVale_OfferMeteor();
  if (round < ROUND_FORCE)
    return 0;
  actions[0].unitId = JENNA;
  actions[0].command = COMMAND_SUMMON;
  actions[0].parameter = SUMMON_METEOR_INDEX;
  actions[0].target = 0x80;
  actions[0].range = Ability_Get(ABILITY_METEOR)->range;
  return 1;
}

/// Run only the shell layer, not a body pose or a damage flash. Far access
/// lets the native multi-impact animations use this same actor-bound layer.
void AnotherVale_BarrierImpact(s32 unitId, s32 reaction) {
  struct BattleObject *object;
  struct Sprite *body;
  s32 i;
  if (!AnotherVale_IsBattle() || unitId != FIRST_ENEMY_UNIT)
    return;
  // Each ordinary impact returns to the current damaged idle loop, not the
  // pristine shell. Meteor has its own one-way fragmentation animation.
  if (reaction == WISE_BARRIER_PHYSICAL || reaction == WISE_BARRIER_PSYNERGY) {
    if (AnotherVale_Round() >= ROUND_OFFER)
      reaction += BARRIER_CRITICAL_REACTION_OFFSET;
    else if (AnotherVale_Round() >= ROUND_BENDING)
      reaction += BARRIER_BENDING_REACTION_OFFSET;
  }
  object = GetBattleObjectSlotFar(unitId);
  if (object == 0 || object->actor == 0)
    return;
  body = GetMotionRecordFar(object->actor, 0);
  if (body == 0)
    return;
  for (i = 0; i < body->count; i++) {
    struct SpriteAnim *layer = body->entries[i];
    if (layer != 0 && layer->animationId == SPRITE_WISE_ONE_BARRIER) {
      SpriteAnim_StartFar(layer, reaction);
      body->dirty = 1;
      return;
    }
  }
}

/// The Wise One's barrier absorbs all ordinary outcomes, including statuses.
/// A final Meteor reaching the target marks passage without injury or defeat.
s32 AnotherVale_AbsorbTarget(const struct BattleTurn *plan, s32 targetId) {
  if (!AnotherVale_IsBattle() || targetId != FIRST_ENEMY_UNIT)
    return 0;
  if (plan->unitId == JENNA && plan->command == COMMAND_SUMMON &&
      plan->abilityId == ABILITY_METEOR && AnotherVale_Round() >= ROUND_OFFER) {
    gBattleWork->unusedAfterEscapes |= FINAL_SUMMON_PASSED;
    AnotherVale_BarrierImpact(targetId, WISE_BARRIER_METEOR);
  } else {
    AnotherVale_BarrierImpact(targetId, plan->command == COMMAND_ATTACK &&
        plan->abilityId != ABILITY_VENGEANCE ? WISE_BARRIER_PHYSICAL : WISE_BARRIER_PSYNERGY);
  }
  return 1;
}

/// Called only after the native action staging has completed.
s32 AnotherVale_Finished(void) {
  if (!AnotherVale_IsBattle())
    return 0;
  if (gBattleWork->unusedAfterEscapes & FINAL_SUMMON_PASSED) {
    // End the music with his eye closure, after Meteor staging.
    struct BattleObject *object = BattleObject_Get(FIRST_ENEMY_UNIT);
    struct Actor *actor = object == NULL ? NULL : object->actor;
    Sound_PlaySongFar(MUS_SILENCE);
    if (actor != NULL) {
      s32 i;
      s32 startHeight;
      Actor_SelectAnimationFar(actor, WISE_ONE_POSE_EYE_CLOSES);
      WaitFrames(DEPARTURE_HOLD_FRAMES);
      // Voluntary ascent, not a damage flash or defeated-enemy dissolve.
      actor->frozen = 1;
      actor->velocityX = actor->velocityY = actor->velocityZ = 0;
      startHeight = actor->y.fixed;
      for (i = 0; i < DEPARTURE_RISE_FRAMES; i++) {
        // Begin gently, then accelerate continuously. The summed displacement
        // remains exactly 160 pixels over the original 80 frames.
        actor->y.fixed = startHeight + (i + 1) * DEPARTURE_START_SPEED +
            i * (i + 1) * (DEPARTURE_SPEED_GAIN / 2) /
                (DEPARTURE_RISE_FRAMES - 1);
        WaitFrames(1);
      }
      Actor_SetSpriteColorFar(actor, SPRITE_COLOR_HIDDEN);
    }
    WaitFrames(24);
    return 1;
  }
  return Unit_GetFar(JENNA)->hp == 0;
}

/// Native debris belongs to the village, not to the Wise One. The rock
/// sprites are temporary projected actors; they never enter the unit list.
static void AnotherVale_RoofCollapse(void) {
  static const s8 offsetsX[ROOF_CHUNKS] = {0, -16, 12};
  static const s8 offsetsZ[ROOF_CHUNKS] = {0, 8, -8};
  struct BattleObject *object = BattleObject_Get(JENNA);
  struct Actor *debris[ROOF_CHUNKS];
  struct Actor *dust[ROOF_CHUNKS];
  struct BattleCamera *camera = HEAP_SLOT_BLOCK(HEAP_SLOT_CAMERA);
  u16 originalYaw = camera->yaw;
  s32 i, frame, height, elapsed;

  BattleMessage_CloseFar();
  BattleMessage_ShowAndWaitFar(MsgAnotherValeRoof);
  Sound_PlaySongFar(SE_RUMBLE);
  if (object == NULL || object->actor == NULL) {
    WaitFrames(16);
    Sound_PlaySongFar(SE_CRASH);
    return;
  }
  WaitFrames(8);
  for (i = 0; i < ROOF_CHUNKS; i++) {
    dust[i] = NULL;
    debris[i] = Actor_CreateFar(SPRITE_ROCK,
        object->actor->x.fixed + offsetsX[i] * Q16_ONE,
        ROOF_START_HEIGHT * Q16_ONE,
        object->actor->z.fixed + offsetsZ[i] * Q16_ONE);
    if (debris[i] != NULL) {
      debris[i]->frozen = 1;
      debris[i]->velocityX = debris[i]->velocityY = debris[i]->velocityZ = 0;
      debris[i]->scaleX = debris[i]->scaleY = i == 0 ? Q16_ONE : 3 * Q16_ONE / 4;
      Actor_SetSpriteFlagsFar(debris[i], 0);
      // Native grey tumbling rock animation used during Vale's storm.
      Actor_SelectAnimationFar(debris[i], 3);
    }
  }
  for (frame = 0; frame <= ROOF_FALL_FRAMES + 4; frame++) {
    for (i = 0; i < ROOF_CHUNKS; i++) {
      if (debris[i] == NULL)
        continue;
      elapsed = frame - i * 2;
      if (elapsed < 0)
        elapsed = 0;
      if (elapsed > ROOF_FALL_FRAMES)
        elapsed = ROOF_FALL_FRAMES;
      height = ROOF_START_HEIGHT - elapsed * elapsed * ROOF_START_HEIGHT /
          (ROOF_FALL_FRAMES * ROOF_FALL_FRAMES);
      debris[i]->y.fixed = height * Q16_ONE;
      if (frame == ROOF_FALL_FRAMES + i * 2) {
        dust[i] = Actor_CreateFar(SPRITE_DUST_PUFF, debris[i]->x.fixed, 0,
            debris[i]->z.fixed);
        if (dust[i] != NULL) {
          dust[i]->frozen = 1;
          dust[i]->velocityX = dust[i]->velocityY = dust[i]->velocityZ = 0;
          dust[i]->scaleX = dust[i]->scaleY = 3 * Q16_ONE / 2;
          Actor_SetSpriteFlagsFar(dust[i], 0);
          Actor_SelectAnimationFar(dust[i], 1);
          Actor_SetSpriteColorFar(dust[i], SPRITE_COLOR_GREY);
        }
      }
    }
    if (frame == ROOF_FALL_FRAMES)
      Sound_PlaySongFar(SE_CRASH);
    WaitFrames(1);
  }
  for (frame = 0; frame < ROOF_SETTLE_FRAMES; frame++) {
    s32 shake = frame < ROOF_SHAKE_FRAMES
        ? ROOF_SHAKE_YAW * (ROOF_SHAKE_FRAMES - frame) / ROOF_SHAKE_FRAMES : 0;
    camera->yaw = originalYaw + ((frame & 1) ? -shake : shake);
    for (i = 0; i < ROOF_CHUNKS; i++) {
      if (dust[i] != NULL) {
        // Let the native puff disperse away from its own impact point.
        dust[i]->x.fixed += offsetsX[i] * (Q16_ONE / 32);
        dust[i]->z.fixed += offsetsZ[i] * (Q16_ONE / 32);
      }
      if (debris[i] == NULL)
        continue;
      // Settle under the dust; clear the rocks individually rather than
      // deleting all three in the same frame. Keep the allocation fallback.
      debris[i]->x.fixed += offsetsX[i] * (Q16_ONE / 16);
      debris[i]->z.fixed += offsetsZ[i] * (Q16_ONE / 16);
      if (dust[i] != NULL && frame == ROOF_CLEAR_FRAME + i * 2) {
        Actor_ReleaseFar(debris[i]);
        debris[i] = NULL;
      }
    }
    WaitFrames(1);
  }
  camera->yaw = originalYaw;
  for (i = 0; i < ROOF_CHUNKS; i++) {
    if (debris[i] != NULL)
      Actor_ReleaseFar(debris[i]);
    if (dust[i] != NULL)
      Actor_ReleaseFar(dust[i]);
  }
}

/// The end of a round. The existing renderer reads the target's HP bands
/// as eye-pose selectors, not physical damage. Never take that proxy to zero.
void AnotherVale_RunRoundEnd(void) {
  struct Unit *jenna;
  struct Unit *wiseOne;
  s32 damage;

  if (!AnotherVale_IsBattle())
    return;
  jenna = Unit_GetFar(JENNA);
  wiseOne = Unit_GetFar(FIRST_ENEMY_UNIT);
  gBattleWork->unusedAfterEscapes++;

  if (AnotherVale_Round() >= ROUND_BENDING &&
      wiseOne->hp * 3 >= wiseOne->hpMax * 2)
    Unit_AddHpFar(FIRST_ENEMY_UNIT, wiseOne->hpMax / 2 - wiseOne->hp);
  if (AnotherVale_Round() >= ROUND_OFFER &&
      wiseOne->hp * 3 >= wiseOne->hpMax)
    Unit_AddHpFar(FIRST_ENEMY_UNIT, wiseOne->hpMax / 3 - 1 - wiseOne->hp);
  BattleObject_UpdatePose(FIRST_ENEMY_UNIT);
  // Reuse the native shell's existing reaction pulses at the two phase
  // boundaries. This does not injure the Wise One or break the barrier.
  if (AnotherVale_Round() == ROUND_BENDING || AnotherVale_Round() == ROUND_OFFER) {
    AnotherVale_BarrierImpact(FIRST_ENEMY_UNIT,
        AnotherVale_Round() == ROUND_BENDING ? WISE_BARRIER_PHYSICAL : WISE_BARRIER_PSYNERGY);
    WaitFrames(24);
  }

  if (gBattleWork->unusedAfterEscapes < ROUND_BENDING)
    return;
  damage = jenna->hpMax * ROOF_DAMAGE_PERCENT / 100;
  if (damage > jenna->hp)
    damage = jenna->hp;
  AnotherVale_RoofCollapse();
  BattlePlayback_Reset();
  if (damage > 0) {
    Unit_AddHpFar(JENNA, -damage);
    BattlePlayback_Push(PLAYBACK_HIT, JENNA);
    BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, JENNA);
  }
  // The hazard text is already visible; wait for its acknowledgement.
  BattlePlayback_Push(PLAYBACK_MESSAGE, -1);
  BattlePlayback_RunAll();
  BattlePlayback_Reset();
  BattleMessage_CloseFar();
}

/// The prologue's party: Jenna alone, grown, with her own Fire and enough Mars
/// Djinn for one great summon. Everything changed here is undone by
/// AnotherVale_RestoreNewGame.
void AnotherVale_PrepareParty(void) {
  struct Unit *jenna = Unit_GetFar(JENNA);
  s32 weaponSlot;
  s32 i;

  GameFlag_ClearFar(FLAG_CHILDHOOD);
  for (i = 0; i < JENNA; i++)
    Party_RemoveMemberFar(i);
  Party_AddMemberFar(JENNA);
  gSaveBlock.leaderActorId = JENNA;
  Unit_LevelUpToFar(JENNA, 30);
  // Temporary native light blade; the new-game restore clears this inventory.
  weaponSlot = Inventory_AddItemFar(JENNA, ITEM_TISIPHONE_EDGE);
  if (weaponSlot >= 0)
    Inventory_EquipFar(JENNA, weaponSlot);
  for (i = 0; i < 4; i++)
    Djinn_GiveFar(JENNA, 2, i);
  Unit_CalculateFar(JENNA);
  // These permanent-list entries survive Djinn class changes in this battle
  // only. RestoreNewGame rebuilds the normal campaign from scratch.
  Unit_LearnPsynergyFar(JENNA, ABILITY_AURA);
  Unit_LearnPsynergyFar(JENNA, ABILITY_HEALING_AURA);
  Unit_LearnPsynergyFar(JENNA, ABILITY_COOL_AURA);
  jenna->hp = jenna->hpMax;
  jenna->pp = jenna->ppMax;
  // The prologue never names her: "The girl casts Flare!". The player's name for
  // Jenna waits in the unused last unit, where AnotherVale_RestoreNewGame
  // finds it.
  for (i = 0; i < 15; i++) {
    static const u8 she[] = "The girl";

    ((struct Unit *)Unit_GetFar(UNIT_NAME_KEPT_IN))->name[i] = jenna->name[i];
    jenna->name[i] = i < sizeof(she) ? she[i] : 0;
  }
}

/// Puts back exactly the game the File Screen had made: a new save block with
/// the names and window colours the player chose, in childhood. No part of the
/// prologue's party, Djinn, flags or steps survives it.
void AnotherVale_RestoreNewGame(void) {
  u8 names[8][15];
  u32 seed = ANOTHER_VALE_SEED;
  s32 hue = gSaveBlock.windowColor[0];
  s32 brightness = gSaveBlock.windowColor[1];
  s32 i;
  s32 k;

  for (i = 0; i < 8; i++)
    for (k = 0; k < 15; k++)
      names[i][k] = ((struct Unit *)Unit_GetFar(
                         i == JENNA ? UNIT_NAME_KEPT_IN : i))->name[k];
  // The File Screen's own seed again (ANOTHER_VALE_SEED), so that everyone's
  // starting statistics are rolled as they were, and the next roll follows on.
  gRandomSeed = seed;
  SaveBlock_InitializeDefaultsFar();
  for (i = 0; i < UNIT_NAME_KEPT_IN; i++)
    for (k = 0; k < 15; k++)
      ((struct Unit *)Unit_GetFar(i))->name[k] = names[i][k];
  gSaveBlock.windowColor[0] = hue;
  gSaveBlock.windowColor[1] = brightness;
  Party_StartChildhood();
}
