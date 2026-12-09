/* Buried Observatory candidate: persistent lens activation, reciprocal stairs,
 * and native one-time summit treasure. Guardian chest gate; mechanical puzzles pending. */
static void Observatory_DesertEnter(void) {
  s32 answer;
  if (gSaveBlock.sceneId != (s32)&SceneId_SuhallaDesertSouth ||
      !GameFlag_Get(FLAG_DARK_HEART_BEATEN)) return;
  Event_Start();
  Event_SetMessageId(MsgObservatoryDesertEntry);
  Event_OpenMessage(ACTOR_PARTY_LEADER,0);
  answer=Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0);
  Event_End();
  if (answer==0) Event_SetDestination((s32)&SceneId_ObservatoryHall,1);
}
static void Observatory_SetLens(s32 flag) {
  if (GameFlag_Get(flag)) return;
  GameFlag_Set(flag);
  if (GameFlag_Get(FLAG_OBSERVATORY_MOVE) && GameFlag_Get(FLAG_OBSERVATORY_FORCE) &&
      GameFlag_Get(FLAG_OBSERVATORY_REVEAL)) GameFlag_Set(FLAG_OBSERVATORY_ALIGNED);
  Sound_PlaySong(SE_WARP);
  Event_Start();
  FieldMessage_Show(GameFlag_Get(FLAG_OBSERVATORY_ALIGNED)?MsgObservatoryLensesOpen:MsgObservatoryLensSet,1);
  Event_End();
}
static void Observatory_Move(void) { Observatory_SetLens(FLAG_OBSERVATORY_MOVE); }
static void Observatory_Force(void) { Observatory_SetLens(FLAG_OBSERVATORY_FORCE); }
static void Observatory_Reveal(void) {
  struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
  if (leader && leader->x.part.pixel>=248 && leader->x.part.pixel<=312 &&
      leader->z.part.pixel>=408 && leader->z.part.pixel<=456)
    Observatory_SetLens(FLAG_OBSERVATORY_REVEAL);
}
/* Keep the native chest marker and reward path. The preceding silent
 * examine intercept is selected only until the guardian is defeated. */
static void Observatory_Guardian(void) {
  s16 oldSpecial,oldMusic;
  if (!GameFlag_Get(FLAG_OBSERVATORY_ALIGNED) ||
      GameFlag_Get(FLAG_OBSERVATORY_GUARD_WON) ||
      gFieldWork->encounter || gFieldWork->mode!=ACTOR_SYSTEM_MAP ||
      GameFlag_Get(FLAG_LINK_BATTLE)) return;
  Event_Start();
  Event_SetMessageId(MsgObservatoryGuardianChoice);
  Event_OpenMessage(ACTOR_PARTY_LEADER,0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
    oldSpecial=gSaveBlock.special; oldMusic=gSaveBlock.battleMusic;
    Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_OBSERVATORY,0);
    if (gFieldWork->encounter==FORMATION_OBSERVATORY_GUARDIAN) {
      gSaveBlock.sequenceResult=0;
      GameFlag_Set(FLAG_OBSERVATORY_GUARD_PENDING);
      Event_SetAfterBattleDestination((s32)&SceneId_ObservatorySummit,2);
      Event_SetDefeatDestination(-1,-1);
      Battle_SetType(BATTLE_TYPE_SCRIPTED);
    } else {
      gFieldWork->encounter=0;gSaveBlock.special=oldSpecial;gSaveBlock.battleMusic=oldMusic;
    }
  }
  Event_End();
}
static void Observatory_Initialize(void) {
  /* Existing saves may already hold the original chest reward. */
  if (GameFlag_Get(FLAG_OBSERVATORY_REWARD) ||
      (GameFlag_Get(FLAG_OBSERVATORY_GUARD_PENDING) &&
       GameFlag_Get(FLAG_OBSERVATORY_ALIGNED) &&
       !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
       gSaveBlock.sceneId==(s32)&SceneId_ObservatorySummit &&
       gSaveBlock.entrance==2 && gSaveBlock.sequenceResult==1))
    GameFlag_Set(FLAG_OBSERVATORY_GUARD_WON);
  GameFlag_Clear(FLAG_OBSERVATORY_GUARD_PENDING);
}
static const struct SceneEntrance sObservatoryHallEntrances[]={
  {1,CONDITION_ALWAYS,280,0,472,FACING_NORTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,280,0,72,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct SceneEntrance sObservatorySummitEntrances[]={
  {1,CONDITION_ALWAYS,248,0,328,FACING_NORTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,328,0,228,FACING_NORTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct ActorTemplate sObservatoryHallActors[]={
  {SPRITE_STONE_PILLAR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(136),0,PIXELS(232),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_STONE_PILLAR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(440),0,PIXELS(248),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_SIGNPOST,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(264),0,PIXELS(456),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SCENE_TABLE_END},
};
static const struct ActorTemplate sObservatorySummitActors[]={{SCENE_TABLE_END}};
static const struct Trigger sObservatoryHallTriggers[]={
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_OBSERVATORY_ALIGNED),2},
  {TRIGGER_TALK,ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgObservatoryLensHint)},
  {PSYNERGY_ON_ACTOR(ABILITY_MOVE),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(Observatory_Move)},
  {PSYNERGY_ON_ACTOR(ABILITY_FORCE),ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,EVENT(Observatory_Force)},
  {PSYNERGY_ANYWHERE(ABILITY_REVEAL,PSYNERGY_PHASE_ACTS),0,CONDITION_ALWAYS,EVENT(Observatory_Reveal)},
  {TRIGGERS_END},
};
static const struct Trigger sObservatorySummitTriggers[]={
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,MSGNO(MsgObservatoryRecord)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),101,FLAG_OBSERVATORY_GUARD_WON,EVENT(Observatory_Guardian)},
  {EXAMINE_TRIGGER(EXAMINE_CHEST),101,FLAG_OBSERVATORY_REWARD,FIND_ITEM(ITEM_ASTRAL_CIRCLET)},
  {TRIGGERS_END},
};
