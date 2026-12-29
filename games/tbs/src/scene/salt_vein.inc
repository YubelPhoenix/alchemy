/* The Salt-Vein Catacombs, the old mine under Tilly's floor in Mirehaven. She
 * hid Bleakwatch's runaways there; six went further in and never came back up.
 * Salt has grown across the galleries and Douse melts it, but in two of them it
 * has grown round a cracked door frame and is all that holds the roof: those
 * come down for good, and the way round stays open. The six got out. The map is
 * drawn by map_factory/salt_vein.py. */
#define SALT_VEIN_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_SaltVein)
enum { SALT_MAW = ACTOR_FIRST_PLACED, SALT_CAIRN, SALT_PEOPLE };
enum { SALT_FROM_FIGHT = 9, SALT_ENTER = 93, SALT_AFTER };
enum { SALT_CELLS = 62, SALT_FLOOR_X = 28, SALT_FLOOR_Z = 18 };
enum { SALT_HALF, SALT_LOW, SALT_DAMP, SALT_FELL, SALT_SQUARES = 6 };

/* The walls of salt in the order of their flags: left square, far row, width,
 * and whether a frame stands in it. As salt_vein.py's PLUGS. */
static const struct { u8 x, z, width, propped; } sSaltWalls[] = {
    {12, 46, 5, 0}, {37, 45, 3, 0}, {29, 32, 3, 1}, {9, 32, 3, 0}, {51, 34, 3, 1}, {28, 22, 5, 0}, {51, 12, 3, 0},
};
/* The pictures lie in the quarter of the map no layer uses, three rows to a wall. */
static void Salt_Show(s32 wall, s32 picture) {
  MapGrid_CopyCellsLayered(SALT_CELLS + picture * SALT_SQUARES, SALT_CELLS + wall * 3, sSaltWalls[wall].width, 3,
                           sSaltWalls[wall].x, SALT_CELLS + sSaltWalls[wall].z - 1);
}
static void Salt_Open(s32 wall) {
  Salt_Show(wall, SALT_DAMP);
  MapGrid_CopyCellAttributes(SALT_FLOOR_X, SALT_FLOOR_Z, sSaltWalls[wall].width, 1, sSaltWalls[wall].x, sSaltWalls[wall].z);
  MapGrid_CopyCellAttributes(SALT_FLOOR_X, SALT_FLOOR_Z, sSaltWalls[wall].width, 1, sSaltWalls[wall].x, sSaltWalls[wall].z + 1);
}
/* The wall the leader stands at. */
static s32 Salt_Here(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 x = leader->x.fixed >> 20, z = leader->z.fixed >> 20, i;
  for (i = 0; i < 6; i++)
    if (x >= sSaltWalls[i].x - 1 && x <= sSaltWalls[i].x + sSaltWalls[i].width && z >= sSaltWalls[i].z - 2 && z <= sSaltWalls[i].z + 3) break;
  return i;
}
static void Salt_Look(void) {
  s32 wall = Salt_Here();
  Event_Start();
  if (!sSaltWalls[wall].propped) Bleak_Say(-1, MsgSaltWall);
  else Bleak_Say(-1, GameFlag_Get(FLAG_SALT_CAMP_WEST + wall) ? MsgSaltFallen : MsgSaltProp);
  Event_End();
}
/* The last one lets its water into the pool, and what slept there wakes. */
static void Salt_Wake(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  Sound_PlaySong(SE_STONE_RUMBLE);
  MapGrid_SetShake(PIXELS(2), 0, Q16_ONE);
  Event_WaitFrames(60);
  MapGrid_SetShake(0, 0, 0);
  Stair_Say(ACTOR_GARET, MsgSaltGaretNoise);
  Stair_Say(ACTOR_IVAN, MsgSaltIvanWater);
  FieldCamera_MoveWithinMapBounds(PIXELS(552), -1, PIXELS(216), 1);
  FieldCamera_WaitForArrival();
  Actor_ConfigureSpriteColor(SALT_MAW, SPRITE_COLOR_BLUE_TINT);
  Actor_SetPosition(SALT_MAW, PIXELS(480), PIXELS(192));
  Sound_PlaySong(SE_SPLASH);
  Event_WaitFrames(50);
  Actor_SetSpeed(SALT_MAW, PIXELS(1), PIXELS(1) / 4);
  Actor_WalkTo(SALT_MAW, 592, 250);
  Event_WaitFrames(24);
  Actor_ConfigureSpriteColor(SALT_MAW, SPRITE_COLOR_NORMAL);
  Actor_WaitForMoveById(SALT_MAW);
  Actor_ShowEmote(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 30);
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_SALTMAW;
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethSaltBackdrop;
    gSaveBlock.battleMusic = MUS_NERETH_BOSS;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_SALT_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_SaltVein, SALT_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
}
static void Salt_Melt(void) {
  s32 wall = Salt_Here();
  if (GameFlag_Get(FLAG_SALT_CAMP_WEST + wall)) return;
  Event_Start();
  Sound_PlaySong(SE_WATER_DRAIN);
  Salt_Show(wall, SALT_HALF);
  Event_WaitFrames(22);
  Salt_Show(wall, SALT_LOW);
  Event_WaitFrames(22);
  GameFlag_Set(FLAG_SALT_CAMP_WEST + wall);
  if (sSaltWalls[wall].propped) {
    Salt_Show(wall, SALT_DAMP);
    Sound_PlaySong(SE_STONE_RUMBLE);
    MapGrid_SetShake(PIXELS(3), 0, Q16_ONE);
    Event_WaitFrames(40);
    Sound_PlaySong(SE_HEAVY_IMPACT);
    Salt_Show(wall, SALT_FELL);
    Event_WaitFrames(30);
    MapGrid_SetShake(0, 0, 0);
    if (!GameFlag_Get(wall == 2 ? FLAG_SALT_EAST : FLAG_SALT_MIDDLE)) {
      Stair_Say(ACTOR_GARET, MsgSaltGaretFell);
      Stair_Say(ACTOR_MIA, MsgSaltMiaSorry);
      Stair_Say(ACTOR_PARTY_LEADER, MsgSaltIsaacRound);
    }
  } else {
    Salt_Open(wall);
    if (wall == 6 && !GameFlag_Get(FLAG_SALT_WON)) Salt_Wake();
  }
  Event_End();
}
static void Salt_Enter(void) {
  Event_Start();
  GameFlag_Set(FLAG_SALT_ENTERED);
  Stair_Say(ACTOR_MIA, MsgSaltMiaWalls);
  Stair_Say(ACTOR_GARET, MsgSaltGaretRoof);
  Stair_Say(ACTOR_PARTY_LEADER, MsgSaltIsaacFirst);
  Event_End();
}
static void Salt_Letters(void) {
  Event_Start();
  Bleak_Say(-1, MsgSaltLetters);
  Stair_Say(ACTOR_IVAN, MsgSaltIvanTaught);
  Stair_Say(ACTOR_GARET, MsgSaltGaretHere);
  Stair_Say(ACTOR_MIA, MsgSaltMiaDays);
  Event_End();
}
/* Cairn, a Djinni, kept out of the way while the beast had the pool. */
static void Salt_CairnComesOut(void) {
  if (GameFlag_Get(FLAG_SALT_WON) && !GameFlag_Get(FLAG_DJINNI(DJINNI_CAIRN))) Actor_SetPosition(SALT_CAIRN, PIXELS(392), PIXELS(184));
}
static void Salt_CairnJoins(void) { Djinn_JoinParty(SALT_CAIRN, ELEMENT_VENUS, DJINNI_INDEX(DJINNI_CAIRN)); }
static void Salt_Won(void) {
  Event_Start();
  GameFlag_Clear(FLAG_SALT_PENDING);
  GameFlag_Set(FLAG_SALT_WON);
  Salt_CairnComesOut();
  Stair_Say(ACTOR_GARET, MsgSaltGaretThat);
  Stair_Say(ACTOR_PARTY_LEADER, MsgSaltIsaacSlept);
  Event_End();
}
static void Salt_Note(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_SALT_NOTE)) Bleak_Say(-1, MsgSaltRubbleAfter);
  else {
    Bleak_Say(-1, MsgSaltRubble);
    Bleak_Say(-1, MsgSaltNoteOne);
    Bleak_Say(-1, MsgSaltNoteTwo);
    Bleak_Say(-1, MsgSaltNoteThree);
    Event_WaitFrames(30);
    Stair_Say(ACTOR_MIA, MsgSaltMiaOut);
    Stair_Say(ACTOR_PARTY_LEADER, MsgSaltIsaacTake);
    GameFlag_Set(FLAG_SALT_NOTE);
  }
  Event_End();
}
static void Salt_Task(void) {
  if (gFieldWork->busy || gFieldWork->raisedTrigger || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN)) return;
  if (GameFlag_Get(FLAG_SALT_PENDING)) gFieldWork->raisedTrigger = SALT_AFTER;
  else if (!GameFlag_Get(FLAG_SALT_ENTERED)) gFieldWork->raisedTrigger = SALT_ENTER;
}
static void Salt_Initialize(void) {
  s32 i;
  GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA); /* Mirehaven's, and this is the same area */
  if (gSaveBlock.entrance != SALT_FROM_FIGHT || (gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99)) { /* the result counts the beaten, called helpers too */
    if (GameFlag_Get(FLAG_SALT_PENDING)) GameFlag_Clear(FLAG_SALT_LAST); /* not beaten: the wall has grown back */
    GameFlag_Clear(FLAG_SALT_PENDING);
  }
  Actor_SetSpriteFlags(Actor_Get(SALT_MAW), 0); /* no round shadow under something that wide */
  for (i = 0; i < 7; i++)
    if (GameFlag_Get(FLAG_SALT_CAMP_WEST + i)) {
      if (sSaltWalls[i].propped) Salt_Show(i, SALT_FELL);
      else Salt_Open(i);
    }
  Salt_CairnComesOut();
  Task_Add(Salt_Task, TASK_PASS_FRAME);
}

/* Tilly, once the nine have been fed. */
static void Salt_TalkTilly(void) {
  if (GameFlag_Get(FLAG_SALT_TOLD)) Bleak_Say(MIRE_TILLY, MsgSaltTillyAfter);
  else if (GameFlag_Get(FLAG_SALT_NOTE)) {
    Stair_Say(ACTOR_PARTY_LEADER, MsgSaltIsaacFound);
    Event_WaitFrames(90);
    Bleak_Say(MIRE_TILLY, MsgSaltTillyTooth);
    Bleak_Say(MIRE_TILLY, MsgSaltTillyPlate);
    Stair_Say(ACTOR_GARET, MsgSaltGaretStop);
    Bleak_Say(MIRE_TILLY, MsgSaltTillyKeep);
    GameFlag_Set(FLAG_SALT_TOLD);
  } else if (GameFlag_Get(FLAG_SALT_ASKED)) Bleak_Say(MIRE_TILLY, MsgSaltTillyWaits);
  else {
    Bleak_Say(MIRE_TILLY, MsgMireTillyFloor);
    Bleak_Say(MIRE_TILLY, MsgSaltTillyHid);
    Bleak_Say(MIRE_TILLY, MsgSaltTillySix);
    Stair_Say(ACTOR_MIA, MsgSaltMiaLook);
    Bleak_Say(MIRE_TILLY, MsgSaltTillyHobb);
    Stair_Say(ACTOR_PARTY_LEADER, MsgSaltIsaacWe);
    Bleak_Say(MIRE_TILLY, MsgSaltTillyKnow);
    GameFlag_Set(FLAG_SALT_ASKED);
  }
}
static void Salt_Hatch(void) {
  Event_Start();
  Bleak_TurnBack(MsgSaltNotYet);
  Event_End();
}

static const struct SceneEntrance sSaltEntrances[] = {
    BLEAK_IN(1, 376, 844, FACING_SOUTH), BLEAK_IN(SALT_FROM_FIGHT, 840, 236, FACING_WEST), {SCENE_TABLE_END},
};
static const u32 sSaltExits[] = {
    SCENE_EXITS(SaltVein),
    SCENE_EXIT(1, MirehavenRooms, 6),
    SCENE_EXITS_END,
};
static const struct ActorTemplate sSaltActors[] = {
    MERCY_PERSON(SPRITE_SALTMAW, -64, 256, FACING_SOUTH),
    {VENUS_DJINNI, FLAG_DJINNI(DJINNI_CAIRN), MOVEMENT_TYPE_STAND, PIXELS(-64), 0, PIXELS(184), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {SCENE_TABLE_END},
};
#define SALT_WALL(n) \
  {EXAMINE_TRIGGER(EXAMINE_SILENT), n, CONDITION_ALWAYS, EVENT(Salt_Look)}, \
  {PSYNERGY_TRIGGER(PSYNERGY_PHASE_AFTER_CAST) | ABILITY_DOUSE << 8, n, CONDITION_ALWAYS, EVENT(Salt_Melt)}
static const struct Trigger sSaltTriggers[] = {
    {TRIGGER_EXIT | EXIT_STYLE_STAIRS_UP, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_RAISED, SALT_ENTER, CONDITION_ALWAYS, EVENT(Salt_Enter)},
    {TRIGGER_RAISED, SALT_AFTER, CONDITION_ALWAYS, EVENT(Salt_Won)},
    {TRIGGER_TALK, SALT_CAIRN, CONDITION_ALWAYS, EVENT(Salt_CairnJoins)},
    SALT_WALL(50), SALT_WALL(51), SALT_WALL(52), SALT_WALL(53), SALT_WALL(54), SALT_WALL(55), SALT_WALL(56),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSaltBeds))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSaltTable))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, CONDITION_ALWAYS, EVENT(Salt_Letters)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 43, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSaltMarks))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 44, CONDITION_ALWAYS, EVENT(Salt_Note)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 45, FLAG_SALT_COAT, FIND_ITEM(ITEM_SALTWEAVE_COAT)},
    {TRIGGERS_END},
};
