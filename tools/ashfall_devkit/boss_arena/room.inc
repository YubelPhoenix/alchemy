// Demo build only. Scratch bytes belong to a fresh, unsaved session.
// [0..23] unique clears, [24] pending challenge plus one. Zero means none.
#define ARENA_COUNT 24
#define ARENA_WIN ANOTHER_VALE_AFTER_BATTLE
#define ARENA_LOSS ANOTHER_VALE_WALK
struct ArenaFight {
  s32 formation, song, minimum, maximum, prompt;
};
static const struct ArenaFight fights[ARENA_COUNT] = {
@FIGHTS@
};
static const struct SceneEntrance sEntrances[] = {
    {ANOTHER_VALE_FROM_FILE_SCREEN, CONDITION_ALWAYS, 217, 0, 776, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ARENA_WIN, CONDITION_ALWAYS, 217, 0, 776, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ARENA_LOSS, CONDITION_ALWAYS, 217, 0, 776, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const u32 sExits[] = {SCENE_EXITS_END};
static const struct ActorTemplate sActors[] = {{SCENE_TABLE_END}};
static const struct Trigger sTriggers[] = {{TRIGGERS_END}};
static void (*const sPrepareParty)(void) = AnotherVale_PrepareParty;

static s32 ArenaReturn(u8 *state, s32 entrance, s32 result) {
  s32 index = state[ARENA_COUNT] - 1;
  state[ARENA_COUNT] = 0;
  if (index < 0 || index >= ARENA_COUNT || entrance != ARENA_WIN ||
      result < fights[index].minimum || result > fights[index].maximum ||
      state[index])
    return -1;
  state[index] = 1;
  return index;
}

static s32 ArenaNext(const u8 *state, s32 start) {
  s32 n;
  for (n = 0; n < ARENA_COUNT; ++n) {
    if (!state[start])
      return start;
    if (++start == ARENA_COUNT)
      start = 0;
  }
  return -1;
}

static void ArenaLine(s32 message) {
  FieldMessage_Show(message, FIELD_MESSAGE_ZOOM);
}

s32 AnotherVale_Initialize(void) {
  u8 *state = gSaveBlock.unusedAfterPrizes;
  s32 i, cleared, choice, accept;
  s32 pending = state[ARENA_COUNT];
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  GameFlag_Set(FLAG_MENUS_RAISE_TRIGGER);
  Event_Start();
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  if (gSaveBlock.entrance == ANOTHER_VALE_FROM_FILE_SCREEN) {
    for (i = 0; i <= ARENA_COUNT; ++i)
      state[i] = 0;
    pending = 0;
    ArenaLine(MsgArenaWelcome);
  }
  cleared = ArenaReturn(state, gSaveBlock.entrance, gSaveBlock.sequenceResult);
  gSaveBlock.sequenceResult = 0;
  if (cleared >= 0 && fights[cleared].formation == 390) {
    ArenaLine(MsgArenaAfterA);
    ArenaLine(MsgArenaAfterB);
    ArenaLine(MsgArenaAfterC);
  }
  if (pending)
    ArenaLine(cleared >= 0 ? MsgArenaWon : MsgArenaRetry);
  choice = ArenaNext(state, pending > 0 && pending <= ARENA_COUNT ? pending - 1 : 0);
  if (choice < 0) {
    ArenaLine(MsgArenaEnd);
    Event_FinishScreenTransition();
    Event_SetDestination((s32)&SceneId_FileScreen, FILE_SCREEN_FROM_SANCTUM);
    Event_End();
    return 0;
  }
  for (;;) {
    FieldMessage_Show(fights[choice].prompt, FIELD_MESSAGE_ZOOM | FIELD_MESSAGE_KEEP_OPEN);
    accept = FieldYesNo_Ask(1) == 0;
    TextPrinter_CloseFinishedWindows();
    if (accept)
      break;
    choice = ArenaNext(state, choice == ARENA_COUNT - 1 ? 0 : choice + 1);
  }
  if (fights[choice].formation == 390) {
    ArenaLine(MsgArenaBeforeA);
    ArenaLine(MsgArenaBeforeB);
    ArenaLine(MsgArenaBeforeC);
    ArenaLine(MsgArenaBeforeD);
    ArenaLine(MsgArenaBeforeE);
    ArenaLine(MsgArenaBeforeF);
  }
  state[ARENA_COUNT] = choice + 1;
  gSaveBlock.special = (u16)(s32)&ResourceId_AnotherValeBackdrop;
  gSaveBlock.battleMusic = fights[choice].song;
  gSaveBlock.battleType = BATTLE_TYPE_SCRIPTED;
  Event_SetAfterBattleDestination((s32)&SceneId_AnotherVale, ARENA_WIN);
  Event_SetDefeatDestination((s32)&SceneId_AnotherVale, ARENA_LOSS);
  gFieldWork->encounter = fights[choice].formation;
  Event_End();
  return 0;
}

const struct SceneEntrance *Scene_GetEntrances(void) {
  if (gSaveBlock.entrance != ANOTHER_VALE_FROM_FILE_SCREEN)
    sPrepareParty();
  return sEntrances;
}
const u32 *Scene_GetExits(void) { return sExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return sActors; }
const struct Trigger *Scene_GetTriggers(void) { return sTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
