/* The Sunken Aqueduct: the old waterworks whose channel once ran to Altin's
 * fields. Two falls pour into stone channels that part the cave into six
 * grounds, and a channel can be walked over only while it is dry. One wheel
 * sends the west fall three ways, two wheels the east fall three ways. Behind
 * the stone door lies the cistern: Move the stone off its outlet, turn the
 * wheel, and it empties toward Altin and lays the way to the far door bare. The
 * maps are drawn by map_factory/aqueduct.py, whose CHANNELS these are. */
enum { AQ_WIDTH = 46, AQ_HEIGHT = 42, AQ_CISTERN_WIDTH = 17, AQ_CISTERN_HEIGHT = 22 };
enum { AQ_WEST_OUT, AQ_WEST_DOWN, AQ_ACROSS, AQ_EAST_DOWN, AQ_EAST_OUT, AQ_TO_ALTIN };
static const struct { u8 channel, x, z, width, height; } sAqueductChannels[] = {
    {AQ_WEST_OUT, 4, 22, 10, 3}, {AQ_ACROSS, 17, 22, 7, 3},    {AQ_ACROSS, 21, 19, 8, 3},   {AQ_EAST_OUT, 32, 19, 10, 3},
    {AQ_WEST_DOWN, 14, 25, 3, 3}, {AQ_WEST_DOWN, 11, 28, 6, 3}, {AQ_WEST_DOWN, 11, 31, 3, 3}, {AQ_EAST_DOWN, 29, 22, 3, 6},
    {AQ_EAST_DOWN, 29, 28, 5, 3}, {AQ_EAST_DOWN, 31, 31, 3, 4}, {AQ_TO_ALTIN, 20, 32, 3, 10},
};
/* Where each wheel sends its fall, in the order it turns. */
static const struct AqueductWheel { u16 low, high; u8 channels[3]; } sAqueductWheels[2] = {
    {FLAG_AQUEDUCT_FIRST_WHEEL, FLAG_AQUEDUCT_FIRST_WHEEL_HIGH, {AQ_WEST_OUT, AQ_WEST_DOWN, AQ_ACROSS}},
    {FLAG_AQUEDUCT_SECOND_WHEEL, FLAG_AQUEDUCT_SECOND_WHEEL_HIGH, {AQ_EAST_DOWN, AQ_ACROSS, AQ_EAST_OUT}},
};
/* What the camera looks at when a channel runs dry, and what is said: by channel. */
static const struct { s16 x, z, dry; } sAqueductViews[] = {
    {152, 376, MSGNO(MsgAqDryWest)},      {216, 456, MSGNO(MsgAqDrySouthWest)}, {352, 352, MSGNO(MsgAqDryMiddle)},
    {504, 440, MSGNO(MsgAqDrySouthEast)}, {584, 328, MSGNO(MsgAqDryEast)},
};
static s32 Aqueduct_Wheel(s32 wheel) {
  if (GameFlag_Get(sAqueductWheels[wheel].high)) return 2;
  return GameFlag_Get(sAqueductWheels[wheel].low) ? 1 : 0;
}
static void Aqueduct_SetWheel(s32 wheel, s32 way) {
  GameFlag_Clear(sAqueductWheels[wheel].low);
  GameFlag_Clear(sAqueductWheels[wheel].high);
  if (way) GameFlag_Set(way == 1 ? sAqueductWheels[wheel].low : sAqueductWheels[wheel].high);
}
/* The dry bed lies in the quarter of the map no layer uses, on the channel's own squares; the corner of the map is nothing, and shut. */
static void Aqueduct_Lay(s32 dry, s32 x, s32 z, s32 width, s32 height, s32 mapWidth, s32 mapHeight) {
  MapGrid_CopyMetatileCellsRect(dry ? mapWidth + x : 0, mapHeight + (dry ? z : 0), width, height, x, mapHeight + z);
  MapGrid_CopyCellAttributeRect(dry ? mapWidth + x : 0, dry ? mapHeight + z : 0, width, height, x, z);
}
static void Aqueduct_Show(void) {
  s32 wet = 1 << sAqueductWheels[0].channels[Aqueduct_Wheel(0)] | 1 << sAqueductWheels[1].channels[Aqueduct_Wheel(1)], i;
  if (GameFlag_Get(FLAG_AQUEDUCT_DRAINED)) wet |= 1 << AQ_TO_ALTIN;
  for (i = 0; i < 11; i++)
    Aqueduct_Lay(!(wet >> sAqueductChannels[i].channel & 1), sAqueductChannels[i].x, sAqueductChannels[i].z, sAqueductChannels[i].width,
                 sAqueductChannels[i].height, AQ_WIDTH, AQ_HEIGHT);
}
static void AqueductSay(s32 character, s32 actor, s32 msg);
/* The camera goes to the channel the water leaves, so that nobody has to guess which one is open now. */
static void Aqueduct_Turn(s32 wheel) {
  s32 old = sAqueductWheels[wheel].channels[Aqueduct_Wheel(wheel)], other = sAqueductWheels[!wheel].channels[Aqueduct_Wheel(!wheel)];
  Event_Start();
  Aqueduct_SetWheel(wheel, (Aqueduct_Wheel(wheel) + 1) % 3);
  Sound_PlaySong(SE_SWITCH);
  WaitFrames(20);
  FieldCamera_MoveWithinMapBounds(PIXELS(sAqueductViews[old].x), -1, PIXELS(sAqueductViews[old].z), 1);
  FieldCamera_WaitForArrival();
  WaitFrames(20);
  Sound_PlaySong(SE_WATER_LEVEL);
  MapGrid_SetShake(PIXELS(1), 0, Q16_ONE);
  WaitFrames(30);
  MapGrid_SetShake(0, 0, 0);
  Aqueduct_Show();
  WaitFrames(30);
  FieldMessage_Show(old == other ? MsgAqStillFull : sAqueductViews[old].dry, 1);
  if (!GameFlag_Get(FLAG_AQUEDUCT_WHEEL_TRIED)) {
    GameFlag_Set(FLAG_AQUEDUCT_WHEEL_TRIED);
    FieldCamera_MoveWithinMapBounds(Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed, -1, Actor_GetById(ACTOR_PARTY_LEADER)->z.fixed, 1);
    FieldCamera_WaitForArrival();
    AqueductSay(GARET, ACTOR_GARET, MsgAqGaretDry);
    BlackmereSay(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_ABOVE, MsgAqIsaacCross);
  }
  Event_End();
}
static void Aqueduct_TurnWest(void) { Aqueduct_Turn(0); }
static void Aqueduct_TurnEast(void) { Aqueduct_Turn(1); }
static void Aqueduct_Tablet(void) {
  Event_Start();
  FieldMessage_Show(GameFlag_Get(FLAG_AQUEDUCT_DRAINED) ? MsgWeyardAqueductRestoredNotice : MsgAqTablet, 1);
  Event_End();
}
/* The cistern. */
enum { AQ_STONE = ACTOR_FIRST_PLACED, AQ_STONE_MOVED, AQ_WHEEL, AQ_STONE_X = 5, AQ_STONE_Z = 14 };
static void Aqueduct_StoneMoved(void) {
  struct Actor *stone = Actor_GetById(AQ_STONE);
  if (!stone || GameFlag_Get(FLAG_AQUEDUCT_OUTLET)) return;
  if (stone->x.part.pixel / 16 == AQ_STONE_X && stone->z.part.pixel / 16 == AQ_STONE_Z) return;
  Event_Start();
  GameFlag_Set(FLAG_AQUEDUCT_OUTLET);
  FieldMessage_Show(MsgAqStoneMoved, 1);
  Event_End();
}
static void Aqueduct_Stone(void) {
  Event_Start();
  FieldMessage_Show(GameFlag_Get(FLAG_AQUEDUCT_OUTLET) ? MsgAqStoneMoved : MsgWeyardAqueductNeedOutlet, 1);
  Event_End();
}
static void Aqueduct_Marks(void) {
  Event_Start();
  GameFlag_Set(FLAG_AQUEDUCT_GAUGE);
  FieldMessage_Show(MsgAqMarks, 1);
  Event_End();
}
static void Aqueduct_LetOut(void) { Aqueduct_Lay(1, 2, 7, 13, 6, AQ_CISTERN_WIDTH, AQ_CISTERN_HEIGHT); }
static void Aqueduct_Empty(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_AQUEDUCT_DRAINED)) FieldMessage_Show(MsgAqMarksLow, 1);
  else if (!GameFlag_Get(FLAG_AQUEDUCT_OUTLET)) FieldMessage_Show(MsgAqWheelStuck, 1);
  else {
    GameFlag_Set(FLAG_AQUEDUCT_DRAINED);
    Sound_PlaySong(SE_WATER_DRAIN);
    MapGrid_SetShake(PIXELS(2), 0, Q16_ONE);
    WaitFrames(60);
    MapGrid_SetShake(0, 0, 0);
    Aqueduct_LetOut();
    WaitFrames(20);
    FieldMessage_Show(MsgAqEmptied, 1);
  }
  Event_End();
}
/* The Cistern Beast: chained behind the door to guard the water, and let out to the river, not killed (approved December 16).
 * Once for everyone, also where both rewards were taken before it existed. */
static void AqueductSay(s32 character,s32 actor,s32 msg) {
 if (GameFlag_Get(FLAG_IN_PARTY(character))) BlackmereSay(actor|SPEAKER_WINDOW_ABOVE,msg);
}
static void AqueductGuardianBattle(void) {
 s16 oldSpecial=gSaveBlock.special, oldMusic=gSaveBlock.battleMusic;
 if (gFieldWork->encounter || gFieldWork->mode != ACTOR_SYSTEM_MAP || GameFlag_Get(FLAG_LINK_BATTLE)) return;
 Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_AQUEDUCT_GUARDIAN,0);
 if (gFieldWork->encounter == FORMATION_CISTERN_BEAST) {
   gSaveBlock.special=(u16)(s32)&ResourceId_MercuryLighthouseBackdrop;
   gSaveBlock.sequenceResult=0;
   GameFlag_Set(FLAG_AQUEDUCT_GUARDIAN_PENDING);
   Event_SetAfterBattleDestination((s32)&SceneId_AqueductRegulator,2);
   Event_SetDefeatDestination(-1,-1);
   Battle_SetType(BATTLE_TYPE_SCRIPTED);
 } else {
   gFieldWork->encounter=0; gSaveBlock.special=oldSpecial; gSaveBlock.battleMusic=oldMusic;
 }
}
static void AqueductGuardian(void) {
 FieldMessage_Show(MsgAqueductGuardianChains,1);
 AqueductSay(GARET,ACTOR_GARET,MsgAqueductGuardianGaret);
 AqueductSay(IVAN,ACTOR_IVAN,MsgAqueductGuardianIvan);
 Event_SetMessageId(MsgAqueductGuardianChoice);
 Event_OpenMessage(ACTOR_PARTY_LEADER,0);
 if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) AqueductGuardianBattle();
}
/* Only a victory on the scripted return entrance clears it. An escape puts the party back at the way in. */
static void AqueductGuardianReturn(void) {
 s32 pending=GameFlag_Get(FLAG_AQUEDUCT_GUARDIAN_PENDING);
 GameFlag_Clear(FLAG_AQUEDUCT_GUARDIAN_PENDING);
 if (!pending || GameFlag_Get(FLAG_KEEP_PARTY_POSITION) || gSaveBlock.entrance!=2) return;
 if (gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) {
   Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(136),PIXELS(296));
   Actor_FaceDirection(ACTOR_PARTY_LEADER,FACING_NORTH,0);
   MapGrid_CenterOnFollowedPoint();
   return;
 }
 GameFlag_Set(FLAG_AQUEDUCT_GUARDIAN_CLEARED);
 Event_Start();
 MapGrid_CenterOnFollowedPoint(); WaitFrames(1);
 Event_StartScreenTransition(); Event_WaitTransitionFrames();
 FieldMessage_Show(MsgAqueductGuardianGone,1);
 AqueductSay(MIA,ACTOR_MIA,MsgAqueductGuardianMia);
 AqueductSay(GARET,ACTOR_GARET,MsgAqueductGuardianGaretAfter);
 FieldMessage_Show(MsgAqueductSecondRecord,1);
 Event_End();
}
static void AqueductReward(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_AQUEDUCT_DRAINED)) FieldMessage_Show(MsgWeyardAqueductNeedDrain,1);
 else if (!GameFlag_Get(FLAG_AQUEDUCT_GUARDIAN_CLEARED)) AqueductGuardian();
 else if (!GameFlag_Get(FLAG_AQUEDUCT_RING_CLAIMED)) {
   FieldMessage_Show(MsgWeyardAqueductMaintenanceRecord,1);
   if (PartyInventory_Add(ITEM_REGULATOR_RING)==-1) FieldMessage_Show(MsgWeyardAqueductRingFull,1);
   else { GameFlag_Set(FLAG_AQUEDUCT_RING_CLAIMED); FieldMessage_Show(MsgWeyardAqueductRingClaimed,1); }
 }
 else if (GameFlag_Get(FLAG_AQUEDUCT_REWARD)) FieldMessage_Show(MsgWeyardAqueductEmpty,1);
 else if (PartyInventory_Add(ITEM_VIAL)==-1) FieldMessage_Show(MsgWeyardAqueductFull,1);
 else { GameFlag_Set(FLAG_AQUEDUCT_REWARD); FieldMessage_Show(MsgWeyardAqueductReward,1); }
 Event_End();
}
/* Saves made in the first, square waterworks come in at the door; whoever had already reached the cistern finds the way there open. */
static void Aqueduct_Arrive(void) {
  if (!GameFlag_Get(FLAG_AQUEDUCT_CAVE_SEEN)) {
    GameFlag_Set(FLAG_AQUEDUCT_CAVE_SEEN);
    Aqueduct_SetWheel(0, 1);
    Aqueduct_SetWheel(1, GameFlag_Get(FLAG_AQUEDUCT_INSPECTED) ? 1 : 2);
    if (GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
      if (GAOL_IS(AqueductGallery)) Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(408), PIXELS(632));
      else Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(136), PIXELS(296));
      Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
      MapGrid_CenterOnFollowedPoint();
    }
  }
  if (GAOL_IS(AqueductGallery)) {
    Aqueduct_Show();
    Gaol_SettleKeptPosition(PIXELS(408), PIXELS(632));
    return;
  }
  GameFlag_Set(FLAG_AQUEDUCT_INSPECTED);
  if (GameFlag_Get(FLAG_AQUEDUCT_DRAINED)) Aqueduct_LetOut();
  Gaol_SettleKeptPosition(PIXELS(136), PIXELS(296));
  AqueductGuardianReturn();
}
static const struct SceneEntrance aqueductGalleryEntrances[] = {
    {1, CONDITION_ALWAYS, 408, 0, 632, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {2, CONDITION_ALWAYS, 616, 0, 232, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END}};
static const struct SceneEntrance aqueductRegulatorEntrances[] = {
    {1, CONDITION_ALWAYS, 136, 0, 312, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    /* Before the far door: back from the Cistern Beast. */
    {2, CONDITION_ALWAYS, 136, 0, 88, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END}};
static const struct ActorTemplate aqueductGalleryActors[] = {
    {SPRITE_MINE_WINCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(616), 0, PIXELS(440), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MINE_WINCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), 0, PIXELS(312), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MINE_WINCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(360), 0, PIXELS(280), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(376), 0, PIXELS(600), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END}};
static const struct ActorTemplate aqueductRegulatorActors[] = {
    {SPRITE_STONE_STATUE, FLAG_AQUEDUCT_OUTLET, MOVEMENT_TYPE_STAND, PIXELS(88), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_STONE_STATUE, IF_FLAG_SET(FLAG_AQUEDUCT_OUTLET), MOVEMENT_TYPE_STAND, PIXELS(72), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MINE_WINCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END}};
static const u32 aqueductGalleryExits[] = {SCENE_EXITS(AqueductGallery), SCENE_EXIT(1, WorldMap, WORLD_MAP_FROM_AQUEDUCT), SCENE_EXIT(2, AqueductRegulator, 1), SCENE_EXITS_END};
static const u32 aqueductRegulatorExits[] = {SCENE_EXITS(AqueductRegulator), SCENE_EXIT(1, AqueductGallery, 2), SCENE_EXITS_END};
static const struct Trigger aqueductGalleryTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2},
    {TRIGGER_TALK, ACTOR_FIRST_PLACED, CONDITION_ALWAYS, EVENT(Aqueduct_TurnWest)},
    {TRIGGER_TALK, ACTOR_FIRST_PLACED + 1, CONDITION_ALWAYS, EVENT(Aqueduct_TurnEast)},
    {TRIGGER_TALK, ACTOR_FIRST_PLACED + 2, CONDITION_ALWAYS, EVENT(Aqueduct_TurnEast)},
    {TRIGGER_TALK, ACTOR_FIRST_PLACED + 3, CONDITION_ALWAYS, EVENT(Aqueduct_Tablet)},
    {TRIGGERS_END}};
static const struct Trigger aqueductRegulatorTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {PSYNERGY_ON_ACTOR(ABILITY_MOVE), AQ_STONE, FLAG_AQUEDUCT_OUTLET, EVENT(Aqueduct_StoneMoved)},
    {TRIGGER_TALK, AQ_STONE, CONDITION_ALWAYS, EVENT(Aqueduct_Stone)},
    {TRIGGER_TALK, AQ_STONE_MOVED, CONDITION_ALWAYS, EVENT(Aqueduct_Stone)},
    {TRIGGER_TALK, AQ_WHEEL, CONDITION_ALWAYS, EVENT(Aqueduct_Empty)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 50, CONDITION_ALWAYS, EVENT(Aqueduct_Marks)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 52, CONDITION_ALWAYS, EVENT(AqueductReward)},
    {TRIGGERS_END}};
