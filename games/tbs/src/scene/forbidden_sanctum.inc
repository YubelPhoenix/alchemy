/* Ritual chamber annex. Four circles must answer in inscription order.
 * Save bits are the only source of truth; an incorrect cast resets an unfinished rite.
 * The guardian uses the reserved formation and a distinct victory entrance. */
static void ForbiddenSanctum_ApplySeal(void) {
  if (GameFlag_Get(FLAG_FORBIDDEN_OPEN))
    MapGrid_CopyMetatileCellsRect(122, 100, 2, 1, 23, 12);
  else
    MapGrid_CopyMetatileCellsRect(120, 100, 2, 1, 23, 12);
}
/* Restore all four visual states from the same saved bits as the seal.
 * State strips are outside the three visible layer windows. */
static void ForbiddenSanctum_ApplyCircles(void) {
  static const s16 cells[4][3] = {
    {9, 27, FLAG_FORBIDDEN_FROST}, {37, 27, FLAG_FORBIDDEN_GROWTH},
    {9, 16, FLAG_FORBIDDEN_MOVE}, {37, 16, FLAG_FORBIDDEN_OPEN}
  };
  /* Dunforge statepack: x=96..99 lit, x=100..103 dark, row 0. */
  static const s16 lamps[4] = {20, 21, 26, 27};
  s32 i;
  for (i = 0; i < 4; i++) {
    s32 lit = GameFlag_Get(FLAG_FORBIDDEN_OPEN) || GameFlag_Get(cells[i][2]);
    MapGrid_CopyMetatileCellsRect(96 + i * 6 + lit * 3, 100, 3, 3, cells[i][0], cells[i][1]);
    MapGrid_CopyMetatileCellsRect((lit ? 96 : 100) + i, 0, 1, 1, lamps[i], 11);
  }
}
static s32 ForbiddenSanctum_Cast(s32 circle) {
  s32 stage;
  if (GameFlag_Get(FLAG_FORBIDDEN_OPEN)) return 0;
  stage = GameFlag_Get(FLAG_FORBIDDEN_MOVE) ? 3 :
          GameFlag_Get(FLAG_FORBIDDEN_GROWTH) ? 2 :
          GameFlag_Get(FLAG_FORBIDDEN_FROST) ? 1 : 0;
  if (circle != stage) {
    GameFlag_Clear(FLAG_FORBIDDEN_FROST);
    GameFlag_Clear(FLAG_FORBIDDEN_GROWTH);
    GameFlag_Clear(FLAG_FORBIDDEN_MOVE);
    ForbiddenSanctum_ApplyCircles();
    return -1;
  }
  if (circle == 0) GameFlag_Set(FLAG_FORBIDDEN_FROST);
  else if (circle == 1) GameFlag_Set(FLAG_FORBIDDEN_GROWTH);
  else if (circle == 2) GameFlag_Set(FLAG_FORBIDDEN_MOVE);
  else {
    GameFlag_Set(FLAG_FORBIDDEN_OPEN);
    ForbiddenSanctum_ApplySeal();
  }
  ForbiddenSanctum_ApplyCircles();
  return 1;
}
static void ForbiddenSanctum_Respond(s32 circle) {
  s32 result = ForbiddenSanctum_Cast(circle);
  if (result > 0) Sound_PlaySong(SE_WARP);
  Event_Start();
  if (result < 0)
    FieldMessage_Show(MsgWeyardSanctumRetryWater, 1);
  else if (GameFlag_Get(FLAG_FORBIDDEN_OPEN))
    FieldMessage_Show(result == 0 ? MsgWeyardSanctumAlreadyOpen : MsgWeyardSanctumOpen, 1);
  else if (circle == 0)
    FieldMessage_Show(MsgWeyardSanctumWaterAnswer, 1);
  else if (circle == 1)
    FieldMessage_Show(MsgWeyardSanctumSeedAnswer, 1);
  else
    FieldMessage_Show(MsgWeyardSanctumStoneAnswer, 1);
  Event_End();
}
static void ForbiddenSanctum_Frost(void) { ForbiddenSanctum_Respond(0); }
static void ForbiddenSanctum_Growth(void) { ForbiddenSanctum_Respond(1); }
static void ForbiddenSanctum_Move(void) { ForbiddenSanctum_Respond(2); }
static void ForbiddenSanctum_Reveal(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 x,z;
  if (!leader) return;
  x=leader->x.part.pixel; z=leader->z.part.pixel;
  if (x >= 560 && x <= 656 && z >= 232 && z <= 312)
    ForbiddenSanctum_Respond(3);
}
static void ForbiddenSanctum_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  GameFlag_Set(FLAG_RETREAT_BLOCKED);
  Sound_PlaySong(MUS_UMBRAL_RIFT);
  ForbiddenSanctum_ApplySeal();
  ForbiddenSanctum_ApplyCircles();
  if (GameFlag_Get(FLAG_FORBIDDEN_PENDING) &&
      GameFlag_Get(FLAG_FORBIDDEN_OPEN) &&
      !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
      gSaveBlock.entrance == 2 && gSaveBlock.sequenceResult == 1)
    GameFlag_Set(FLAG_FORBIDDEN_WON);
  GameFlag_Clear(FLAG_FORBIDDEN_PENDING);
}
static void ForbiddenSanctum_Archive(void) {
  s16 oldSpecial,oldMusic;
  Event_Start();
  if (!GameFlag_Get(FLAG_FORBIDDEN_OPEN)) {
    Event_End(); return;
  }
  if (GameFlag_Get(FLAG_FORBIDDEN_WON)) {
    FieldMessage_Show(MsgWeyardSanctumRecord,1);
    if (GameFlag_Get(FLAG_FORBIDDEN_REWARD))
      FieldMessage_Show(MsgWeyardSanctumEmpty,1);
    else if (PartyInventory_Add(ITEM_PSY_CRYSTAL)==-1)
      FieldMessage_Show(MsgWeyardSanctumFull,1);
    else {
      GameFlag_Set(FLAG_FORBIDDEN_REWARD);
      FieldMessage_Show(MsgWeyardSanctumReward,1);
    }
  } else if (!gFieldWork->encounter && gFieldWork->mode==ACTOR_SYSTEM_MAP && !GameFlag_Get(FLAG_LINK_BATTLE)) {
    FieldMessage_Show(MsgWeyardSanctumWardenWarning,1);
    Event_SetMessageId(MsgWeyardSanctumGuardianChoice);
    Event_OpenMessage(ACTOR_PARTY_LEADER,0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
      oldSpecial=gSaveBlock.special; oldMusic=gSaveBlock.battleMusic;
      Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_FORBIDDEN_SANCTUM,0);
      if (gFieldWork->encounter==FORMATION_FORBIDDEN_SANCTUM_GUARDIAN) {
        gSaveBlock.sequenceResult=0;
        GameFlag_Set(FLAG_FORBIDDEN_PENDING);
        Event_SetAfterBattleDestination((s32)&SceneId_ForbiddenSanctum,2);
        Event_SetDefeatDestination(-1,-1);
        Battle_SetType(BATTLE_TYPE_SCRIPTED);
      } else {
        gFieldWork->encounter=0;gSaveBlock.special=oldSpecial;gSaveBlock.battleMusic=oldMusic;
      }
    }
  }
  Event_End();
}
static const struct SceneEntrance sForbiddenSanctumEntrances[] = {
  {ENTRANCE_DEFAULT,CONDITION_ALWAYS,376,0,632,FACING_NORTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,376,0,104,FACING_NORTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct ActorTemplate sForbiddenSanctumActors[] = {
  {SPRITE_PUDDLE,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(168),0,PIXELS(456),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_SPROUT,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(616),0,PIXELS(456),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_STONE_PILLAR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(168),0,PIXELS(280),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SCENE_TABLE_END},
};
// Examine values use FIND_MESSAGE or an event pointer, not a talk MSGNO.
// Linker-assigned message IDs are not constant expressions for FIND_MESSAGE
// in this toolchain, so use the native event wrapper for both inscriptions.
static void ForbiddenSanctum_ReadInscription(void) {
  Event_Start();
  FieldMessage_Show(MsgWeyardSanctumInscription, 1);
  Event_End();
}
static void ForbiddenSanctum_ReadRevealHint(void) {
  Event_Start();
  FieldMessage_Show(MsgWeyardSanctumRevealHint, 1);
  Event_End();
}
static void ForbiddenSanctum_ReadConvergence(void) {
  Event_Start();
  FieldMessage_Show(MsgWeyardSanctumConvergence, 1);
  Event_End();
}
static void ForbiddenSanctum_ReadSeparation(void) {
  Event_Start();
  FieldMessage_Show(MsgWeyardSanctumSeparation, 1);
  Event_End();
}
static const struct Trigger sForbiddenSanctumTriggers[] = {
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_ReadInscription)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_Archive)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_ReadRevealHint)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),53,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_ReadConvergence)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),54,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_ReadSeparation)},
  {PSYNERGY_ON_ACTOR(ABILITY_FROST),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_Frost)},
  {PSYNERGY_ON_ACTOR(ABILITY_GROWTH),ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_Growth)},
  {PSYNERGY_ON_ACTOR(ABILITY_MOVE),ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_Move)},
  {PSYNERGY_ANYWHERE(ABILITY_REVEAL,PSYNERGY_PHASE_ACTS),0,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_Reveal)},
  {TRIGGERS_END},
};
