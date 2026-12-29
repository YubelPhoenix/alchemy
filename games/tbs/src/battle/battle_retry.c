/// @file
/// A lost fight can be tried again at once (Ashfall; the author, 29 December
/// 2026: "Ok I like that"). Everything the party had when it began, HP, PP,
/// items, coins, Djinn and flags, is kept while it runs, and put back: a loss
/// costs nothing but the time. The gear and the Djinn can be changed first.
/// Saying no leaves the loss as it always was.
///
/// What is kept lies in gOverlayArea: no scene's code is loaded during a battle,
/// and SequenceManager_Run loads it again after. In the ROM tail.
#include "battle_internal.h"
#include "another_vale.h"
#include "farcall/menu.h"
#include "farcall/window.h"
#include "scene.h"
#include "text/msg_ids.h"
#include "unit/runtime/runtime.h"
#include "unit/window/screens.h"
#include "unit/window/window.h"

/// The flags and the save block, which the units, the items and the Djinn are in.
#define KEPT_BYTES (0x200 + sizeof(struct SaveBlock))
struct Retry {
  s32 answer; ///< RETRY_NO, RETRY_NOW or RETRY_GEAR
  u32 kept[KEPT_BYTES / 4];
};
#define RETRY ((struct Retry *)&gOverlayArea)
#define BATTLE_OUTCOME_LOST -1 ///< as in encounter.c
enum { RETRY_NO, RETRY_NOW, RETRY_GEAR };

static void Retry_Copy(u32 *to, const u32 *from) {
  u32 i;

  for (i = 0; i < KEPT_BYTES / 4; i++)
    to[i] = from[i];
}

/// As SequenceManager_Run does between two scenes.
static void Retry_Reset(void) {
  Task_ResetAll();
  Irq_SetHandler(IRQ_HBLANK, 0, 0);
  Irq_SetHandler(IRQ_VCOUNT, 0, 0);
  InitHeap();
  DebugText_Clear();
  VramCache_Reset();
}

/// The party has just lost, and the battle's windows are still there.
void Retry_Ask(void) {
  RETRY->answer = RETRY_NO;
  if (gBattleWork->isLink != 0 || AnotherVale_IsBattle() || GameFlag_GetFar(FLAG_IN_BATTLE_ARENA) != 0 || GameFlag_GetFar(FLAG_DJINN_LESSON) != 0 || gSaveBlock.defeatScene != -1)
    return; /* a loss the story goes on from */
  BattleMessage_ShowAndWaitFar(MsgRetryAsk);
  if (YesNoMenu_RunAtFar(11, 13, YES) != YES)
    return;
  BattleMessage_ShowAndWaitFar(MsgRetryGear);
  RETRY->answer = YesNoMenu_RunAtFar(11, 13, NO) == YES ? RETRY_GEAR : RETRY_NOW;
}

/// The Djinn and item screens, with nothing behind them, until it is left.
static void Retry_Gear(void) {
  struct FieldWork *work = AllocHeapSlotEwram(HEAP_SLOT_FIELD, sizeof(struct FieldWork));
  s32 chosen = 0, djinn = Party_SumDjinnCountsFar(-1) != 0;

  Iwram_ClearWords(work, sizeof(struct FieldWork));
  ActorSystem_InitializeFar(ACTOR_SYSTEM_MAP);
  WindowSystem_InitFieldFar();
  WaitFrames(1);
  Palette_LoadBasicSpriteColors();
  REG_DISPCNT &= ~(DISPCNT_BG1_ON | DISPCNT_BG2_ON | DISPCNT_BG3_ON); /* nothing behind the windows */
  REG_BLDCNT = 0; /* the battle's fade has made everything black */
  REG_BLDY = 0;
  for (;;) {
    PartyStatus_OpenAndWait();
    IconMenu_Open();
    if (djinn)
      IconMenu_AddIcon(COMMAND_ICON_DJINN);
    IconMenu_AddIcon(COMMAND_ICON_ITEM);
    IconMenu_AddIcon(COMMAND_ICON_STATUS);
    IconMenu_Center(17, 7, 0);
    chosen = IconMenu_Run(chosen);
    IconMenu_Close();
    PartyStatus_CloseWithMenu();
    if (chosen < 0)
      return;
    switch (chosen + !djinn) {
    case 0: DjinnMenu_RunFar(); break;
    case 1: ItemMenu_RunFar(); break;
    default: StatusScreen_RunFar(); break;
    }
  }
}

/// A battle, as many times as the player wants it.
s32 Battle_RunUntilDone(s32 formation) {
  s32 result;

  for (;;) {
    Retry_Copy(RETRY->kept, (u32 *)gGameFlagBytes);
    RETRY->answer = RETRY_NO;
    result = Battle_RunFar(formation);
    if (result != BATTLE_OUTCOME_LOST || RETRY->answer == RETRY_NO)
      return result;
    Retry_Copy((u32 *)gGameFlagBytes, RETRY->kept);
    Retry_Reset();
    if (RETRY->answer == RETRY_GEAR) {
      Retry_Gear();
      Retry_Reset();
    }
  }
}
