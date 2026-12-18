#ifndef ANOTHER_VALE_H
#define ANOTHER_VALE_H

/// @file
/// The playable prologue, "Another Vale" (scene/another_vale.c and
/// battle/another_vale_battle.c).

#include "types.h"

struct BattlePlaybackQueue;
struct BattleAction;
struct BattleTurn;

/// Only the pause key can request a prologue skip during exploration.
#define ANOTHER_VALE_SKIP_REQUEST 251

/// SceneId_AnotherVale's entrances.
enum {
  ANOTHER_VALE_FROM_FILE_SCREEN = 1,
  ANOTHER_VALE_AFTER_BATTLE = 2, ///< the fires go out
  ANOTHER_VALE_WALK = 3,
  ANOTHER_VALE_WALK_ASK = 4, ///< START stopped the shot before: ask
  ANOTHER_VALE_WATCH = 5,    ///< the ash, the pond, him, the battle
  ANOTHER_VALE_WATCH_ASK = 6,
  ANOTHER_VALE_SILENCE = 7,
  ANOTHER_VALE_SILENCE_ASK = 8,
  ANOTHER_VALE_WATCH_FALLBACK = 9 ///< safe wide-shot fallback on blocked route
};

/// The random seed from just before the File Screen made the new game, kept in
/// four save bytes that no code names; a new save block clears them.
#define ANOTHER_VALE_SEED (*(u32 *)gSaveBlock.unusedAfterStartStamp)

s32 AnotherVale_IsBattle(void);
s32 AnotherVale_HidesMessage(const struct BattlePlaybackQueue *queue,
                             s32 message);
enum { WISE_BARRIER_PHYSICAL = 9, WISE_BARRIER_PSYNERGY, WISE_BARRIER_METEOR };
void AnotherVale_BarrierImpact(s32 unitId, s32 reaction);
s32 AnotherVale_AbsorbTarget(const struct BattleTurn *plan, s32 targetId);
s32 AnotherVale_AbsorbDamage(const struct BattleTurn *plan, s32 targetId, s32 amount);
s32 AnotherVale_Finished(void);
void AnotherVale_RunRoundEnd(void);
void AnotherVale_PrepareParty(void);
void AnotherVale_RestoreNewGame(void);

#endif
