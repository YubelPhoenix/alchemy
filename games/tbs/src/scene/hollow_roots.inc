/* The root hollow is reached only after Tret restores Kolima. All progression
 * states are saved flags; the interior has authored lighting, not outdoor tint. */
static void HollowRoots_Enter(void) {
  s32 answer;
  if (gSaveBlock.sceneId != (s32)&SceneId_KolimaForestGlade ||
      !GameFlag_Get(FLAG_KOLIMA_CURSE_LIFTED)) return;
  Event_Start();
  Event_SetMessageId(MsgHollowRootsEntry);
  Event_OpenMessage(ACTOR_PARTY_LEADER,0);
  answer=Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0);
  Event_End();
  if (answer==0) Event_SetDestination((s32)&SceneId_HollowRootsF1,1);
}
static void HollowRoots_ApplyCrossing(void) {
  if (!GameFlag_Get(FLAG_HOLLOW_ROOTS_CROSSING)) return;
  MapGrid_CopyMetatileCellsRect(104,0,1,1,30,16);
  MapGrid_CopyMetatileCellsRect(105,0,1,1,82,16);
  MapGrid_CopyMetatileCellsRect(106,0,1,1,30,50);
}
static void HollowRoots_ApplyGuardianGate(void) {
  if (GameFlag_Get(FLAG_HOLLOW_ROOTS_WON))
    MapGrid_CopyMetatileCellsRect(104,0,3,1,24,26);
}
static void HollowRoots_MoveWeight(s32 flag,s32 actor,s32 message) {
  if (GameFlag_Get(flag)) return;
  Event_Start();
  GameFlag_Set(flag);
  Import_ActorSetPosition(actor,-64,-64);
  Sound_PlaySong(SE_WARP);
  FieldMessage_Show(message,1);
  Event_End();
}
static void HollowRoots_West(void) { HollowRoots_MoveWeight(FLAG_HOLLOW_ROOTS_WEST,ACTOR_FIRST_PLACED,MsgHollowRootsWest); }
static void HollowRoots_East(void) { HollowRoots_MoveWeight(FLAG_HOLLOW_ROOTS_EAST,ACTOR_FIRST_PLACED+1,MsgHollowRootsEast); }
static void HollowRoots_Frost(void) {
  if (GameFlag_Get(FLAG_HOLLOW_ROOTS_CROSSING)) return;
  Event_Start();
  if (!GameFlag_Get(FLAG_HOLLOW_ROOTS_WEST) || !GameFlag_Get(FLAG_HOLLOW_ROOTS_EAST))
    FieldMessage_Show(MsgHollowRootsFrostWait,1);
  else {
    GameFlag_Set(FLAG_HOLLOW_ROOTS_CROSSING);
    Import_ActorSetPosition(ACTOR_FIRST_PLACED+2,-64,-64);
    HollowRoots_ApplyCrossing();
    Sound_PlaySong(SE_WARP);
    FieldMessage_Show(MsgHollowRootsCross,1);
  }
  Event_End();
}
static void HollowRoots_Guardian(void) {
  s16 oldSpecial,oldMusic;
  if (!GameFlag_Get(FLAG_HOLLOW_ROOTS_CROSSING) || GameFlag_Get(FLAG_HOLLOW_ROOTS_WON) ||
      gFieldWork->encounter || gFieldWork->mode!=ACTOR_SYSTEM_MAP || GameFlag_Get(FLAG_LINK_BATTLE)) return;
  Event_Start();
  Event_SetMessageId(MsgHollowRootsGuardian);
  Event_OpenMessage(ACTOR_PARTY_LEADER,0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
    oldSpecial=gSaveBlock.special; oldMusic=gSaveBlock.battleMusic;
    Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_HOLLOW_ROOTS,2);
    if (gFieldWork->encounter==FORMATION_HOLLOW_ROOTS_GUARDIAN) {
      gSaveBlock.sequenceResult=0;
      GameFlag_Set(FLAG_HOLLOW_ROOTS_PENDING);
      Event_SetAfterBattleDestination((s32)&SceneId_HollowRootsF3,3);
      Event_SetDefeatDestination(-1,-1);
      Battle_SetType(BATTLE_TYPE_SCRIPTED);
    } else {
      gFieldWork->encounter=0;gSaveBlock.special=oldSpecial;gSaveBlock.battleMusic=oldMusic;
    }
  }
  Event_End();
}
static void HollowRoots_Reward(void) {
  if (!GameFlag_Get(FLAG_HOLLOW_ROOTS_WON)) return;
  Event_Start();
  if (GameFlag_Get(FLAG_HOLLOW_ROOTS_REWARD)) FieldMessage_Show(MsgHollowRootsDone,1);
  else if (PartyInventory_GiveItem(ITEM_FUR_BOOTS,0)==-1) FieldMessage_Show(MsgHollowRootsFull,1);
  else {
    GameFlag_Set(FLAG_HOLLOW_ROOTS_REWARD);
    FieldMessage_Show(MsgHollowRootsReward,1);
  }
  Event_End();
}
static void HollowRoots_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  Sound_PlaySong(MUS_TRET_TREE);
  if (gSaveBlock.sceneId == (s32)&SceneId_HollowRootsF2) HollowRoots_ApplyCrossing();
  if (gSaveBlock.sceneId == (s32)&SceneId_HollowRootsF3) {
    if (GameFlag_Get(FLAG_HOLLOW_ROOTS_PENDING) && GameFlag_Get(FLAG_HOLLOW_ROOTS_CROSSING) &&
        !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) && gSaveBlock.entrance==3 && gSaveBlock.sequenceResult==1) {
      GameFlag_Set(FLAG_HOLLOW_ROOTS_WON);
      Import_ActorSetPosition(ACTOR_FIRST_PLACED,-64,-64);
    }
    GameFlag_Clear(FLAG_HOLLOW_ROOTS_PENDING);
    HollowRoots_ApplyGuardianGate();
  }
}
static const struct SceneEntrance sHollowRootsF1Entrances[]={
  {1,CONDITION_ALWAYS,168,0,120,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,472,0,88,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct SceneEntrance sHollowRootsF2Entrances[]={
  {1,CONDITION_ALWAYS,168,0,104,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,680,0,72,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct SceneEntrance sHollowRootsF3Entrances[]={
  {1,CONDITION_ALWAYS,168,0,120,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {3,CONDITION_ALWAYS,408,0,344,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct ActorTemplate sHollowRootsF1Actors[]={ {SCENE_TABLE_END} };
static const struct ActorTemplate sHollowRootsF2Actors[]={
  {SPRITE_STONE_PILLAR,FLAG_HOLLOW_ROOTS_WEST,MOVEMENT_TYPE_STAND,PIXELS(200),0,PIXELS(312),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_STONE_PILLAR,FLAG_HOLLOW_ROOTS_EAST,MOVEMENT_TYPE_STAND,PIXELS(408),0,PIXELS(344),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_PUDDLE,FLAG_HOLLOW_ROOTS_CROSSING,MOVEMENT_TYPE_STAND,PIXELS(488),0,PIXELS(280),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_SIGNPOST,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(152),0,PIXELS(136),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SCENE_TABLE_END},
};
static const struct ActorTemplate sHollowRootsF3Actors[]={
  {SPRITE_STONE_STATUE,FLAG_HOLLOW_ROOTS_WON,MOVEMENT_TYPE_STAND,PIXELS(408),0,PIXELS(328),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_STUMP,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(392),0,PIXELS(504),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SCENE_TABLE_END},
};
static const struct Trigger sHollowRootsF1Triggers[]={
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {TRIGGER_EXIT,2,CONDITION_ALWAYS,2},
  {TRIGGERS_END},
};
static const struct Trigger sHollowRootsF2Triggers[]={
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_HOLLOW_ROOTS_CROSSING),2},
  {PSYNERGY_ON_ACTOR(ABILITY_MOVE),ACTOR_FIRST_PLACED,FLAG_HOLLOW_ROOTS_WEST,EVENT(HollowRoots_West)},
  {PSYNERGY_ON_ACTOR(ABILITY_MOVE),ACTOR_FIRST_PLACED+1,FLAG_HOLLOW_ROOTS_EAST,EVENT(HollowRoots_East)},
  {PSYNERGY_ON_ACTOR(ABILITY_FROST),ACTOR_FIRST_PLACED+2,FLAG_HOLLOW_ROOTS_CROSSING,EVENT(HollowRoots_Frost)},
  {TRIGGER_TALK,ACTOR_FIRST_PLACED+3,CONDITION_ALWAYS,MSGNO(MsgHollowRootsHint)},
  {TRIGGERS_END},
};
static const struct Trigger sHollowRootsF3Triggers[]={
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_HOLLOW_ROOTS_WON),2},
  {TRIGGER_TALK,ACTOR_FIRST_PLACED,FLAG_HOLLOW_ROOTS_WON,EVENT(HollowRoots_Guardian)},
  {TRIGGER_TALK,ACTOR_FIRST_PLACED+1,IF_FLAG_SET(FLAG_HOLLOW_ROOTS_WON),EVENT(HollowRoots_Reward)},
  {TRIGGERS_END},
};
