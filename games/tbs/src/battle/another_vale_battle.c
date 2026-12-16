/// @file
/// The playable prologue's battle rules, and the party it borrows. In the ROM
/// tail beside party_join.c, because the battle bank is full.
///
/// He never acts. What hurts her is the village: a roof falls at the end of
/// each round, and always leaves her at least 1 HP, so the fight cannot be
/// lost or stall. Nothing on the screen names him or says what was done to
/// him, and no fanfare plays.

#include "battle_internal.h"
#include "heart_campaign.h"
#include "text/msg_ids.h"
#include "farcall/game.h"
#include "unit/game/game.h"
#include "farcall/runtime.h"
#include "save_block.h"
#include "songs.h"
#include "another_vale.h"

/// Rounds fought: gBattleWork->unusedAfterEscapes, a byte the engine never reads
/// and party_join.c counts its own battle with.
#define UNIT_NAME_KEPT_IN 7
#define ROOF_DAMAGE_PERCENT 12
/// By the end of these rounds his eye is fixed on her, and then anything ends
/// it, however little was dealt before.
#define ROUND_FACING 4
#define ROUND_ENDING 6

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

/// The end of a round. Called by Battle_Run.
void AnotherVale_RunRoundEnd(void) {
  struct Unit *jenna;
  struct Unit *wiseOne;
  s32 damage;

  if (!AnotherVale_IsBattle())
    return;
  jenna = Unit_GetFar(JENNA);
  wiseOne = Unit_GetFar(FIRST_ENEMY_UNIT);
  gBattleWork->unusedAfterEscapes++;

  damage = jenna->hpMax * ROOF_DAMAGE_PERCENT / 100;
  if (damage > jenna->hp - 1)
    damage = jenna->hp - 1;
  Sound_PlaySongFar(SE_CRASH);
  BattlePlayback_Reset();
  if (damage > 0) {
    Unit_AddHpFar(JENNA, -damage);
    BattlePlayback_Push(PLAYBACK_HIT, JENNA);
    BattlePlayback_Push(PLAYBACK_REFRESH_UNIT, JENNA);
  }
  BattlePlayback_Push(PLAYBACK_MESSAGE, MsgAnotherValeRoof);
  BattlePlayback_RunAll();
  BattlePlayback_Reset();
  BattleMessage_CloseFar();

  // Through Unit_AddHpFar, which keeps the HP gauge in step: the engine refills
  // a unit whose gauge and HP disagree.
  if (gBattleWork->unusedAfterEscapes >= ROUND_ENDING)
    Unit_AddHpFar(FIRST_ENEMY_UNIT, 1 - wiseOne->hp);
  else if (gBattleWork->unusedAfterEscapes >= ROUND_FACING &&
           wiseOne->hp * 3 >= wiseOne->hpMax)
    Unit_AddHpFar(FIRST_ENEMY_UNIT, wiseOne->hpMax / 3 - 1 - wiseOne->hp);
  BattleObject_UpdatePose(FIRST_ENEMY_UNIT);
}

/// The prologue's party: Jenna alone, grown, with her own Fire and enough Mars
/// Djinn for one great summon. Everything changed here is undone by
/// AnotherVale_RestoreNewGame.
void AnotherVale_PrepareParty(void) {
  struct Unit *jenna = Unit_GetFar(JENNA);
  s32 i;

  GameFlag_ClearFar(FLAG_CHILDHOOD);
  for (i = 0; i < JENNA; i++)
    Party_RemoveMemberFar(i);
  Party_AddMemberFar(JENNA);
  gSaveBlock.leaderActorId = JENNA;
  Unit_LevelUpToFar(JENNA, 30);
  for (i = 0; i < 4; i++)
    Djinn_GiveFar(JENNA, 2, i);
  Unit_CalculateFar(JENNA);
  jenna->hp = jenna->hpMax;
  jenna->pp = jenna->ppMax;
  // The prologue never names her: "She casts Flare!". The player's name for
  // Jenna waits in the unused last unit, where AnotherVale_RestoreNewGame
  // finds it.
  for (i = 0; i < 15; i++) {
    static const u8 she[4] = "She";

    ((struct Unit *)Unit_GetFar(UNIT_NAME_KEPT_IN))->name[i] = jenna->name[i];
    jenna->name[i] = i < 4 ? she[i] : 0;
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
