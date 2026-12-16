#ifndef ANOTHER_VALE_H
#define ANOTHER_VALE_H

/// @file
/// The playable prologue, "Another Vale" (scene/another_vale.c and
/// battle/another_vale_battle.c).

#include "types.h"

struct BattlePlaybackQueue;
struct BattleAction;
struct BattleTurn;

/// SceneId_AnotherVale's entrances.
enum {
  ANOTHER_VALE_FROM_FILE_SCREEN = 1,
  ANOTHER_VALE_AFTER_BATTLE = 2
};

/// The random seed from just before the File Screen made the new game, kept in
/// four save bytes that no code names; a new save block clears them.
#define ANOTHER_VALE_SEED (*(u32 *)gSaveBlock.unusedAfterStartStamp)

s32 AnotherVale_IsBattle(void);
s32 AnotherVale_HidesMessage(const struct BattlePlaybackQueue *queue,
                             s32 message);
s32 AnotherVale_PrepareRound(struct BattleAction *actions);
enum { WISE_BARRIER_PHYSICAL = 9, WISE_BARRIER_PSYNERGY, WISE_BARRIER_METEOR };
void AnotherVale_BarrierImpact(s32 unitId, s32 reaction);
s32 AnotherVale_AbsorbTarget(const struct BattleTurn *plan, s32 targetId);
s32 AnotherVale_Finished(void);
void AnotherVale_RunRoundEnd(void);
void AnotherVale_PrepareParty(void);
void AnotherVale_RestoreNewGame(void);

#endif
