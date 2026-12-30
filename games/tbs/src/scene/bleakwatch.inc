/* Bleakwatch, the salt town of the Hollow Lands, and its four rooms. Every
 * house owes the sea wall its salt; one that cannot pay sends somebody "to
 * work inland", and letters come back. One man writes all the letters. This is
 * the story's first part: Wen's letters, the old raker's, and Corvus. It shares
 * LowerWorld's overlay. The maps are drawn by map_factory/bleakwatch.py and
 * bleakwatch_rooms.py. */
#define BLEAKWATCH_X 6160
#define BLEAKWATCH_Z 2736
#define BLEAKWATCH_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_Bleakwatch)
#define BLEAK_ROOMS_ARE_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_BleakwatchRooms)
enum { BLEAK_RAKER = ACTOR_FIRST_PLACED, BLEAK_RAKER_WOMAN, BLEAK_OLD_RAKER, BLEAK_WARDEN, BLEAK_WARDEN_AFTER, BLEAK_DOOR_CORVUS,
  BLEAK_CROWD_CORVUS, BLEAK_CROWD_MAUD, BLEAK_CROWD_WEN, BLEAK_CROWD_INNKEEPER, BLEAK_CROWD_SELLER, BLEAK_CROWD_HARROW, BLEAK_CROWD_HARROW_MOTHER };
enum { BLEAK_READ_ALOUD = 90 };
enum { BLEAK_CORVUS = ACTOR_FIRST_PLACED, BLEAK_MAUD, BLEAK_WEN, BLEAK_SELLER, BLEAK_INNKEEPER, BLEAK_CALE };
enum { BLEAK_CALE_HOME = 91 };

static void Mire_GiveLetter(void); /* mirehaven.inc */
static void Bleak_Say(s32 actor, s32 message) {
  Event_SetMessageId(message);
  Event_ShowMessageAndWait(actor, 0);
}
static void Bleak_TalkWen(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_WEN, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_CALE_HOME)) Bleak_Say(BLEAK_WEN, MsgHomeAfterWen);
  else if (GameFlag_Get(FLAG_BLEAK_TOLD)) Bleak_Say(BLEAK_WEN, MsgAfterWen);
  else if (GameFlag_Get(FLAG_THRESH_AWAY)) Bleak_Say(BLEAK_WEN, MsgWeighWenAway);
  else if (GameFlag_Get(FLAG_WEIGH_FREED)) {
    Bleak_Say(BLEAK_WEN, MsgWeighWenAsk);
    Stair_Say(ACTOR_PARTY_LEADER, MsgWeighWenIsaac);
    Bleak_Say(BLEAK_WEN, MsgWeighWenTell);
  } else if (GameFlag_Get(FLAG_BLEAK_KNOWN)) {
    Bleak_Say(BLEAK_WEN, MsgBleakWenAsks);
    Stair_Say(ACTOR_PARTY_LEADER, MsgBleakWenIsaac);
  } else if (GameFlag_Get(FLAG_BLEAK_LETTERS)) Bleak_Say(BLEAK_WEN, MsgBleakWenOrder);
  else {
    Bleak_Say(BLEAK_WEN, MsgBleakWenLetters);
    Stair_Say(ACTOR_PARTY_LEADER, MsgBleakIsaacNine);
    Bleak_Say(BLEAK_WEN, MsgBleakWenName);
    Actor_FaceActor(BLEAK_MAUD, BLEAK_WEN, 4);
    Event_WaitFrames(20);
    Bleak_Say(BLEAK_MAUD, MsgBleakMaudEnough);
    GameFlag_Set(FLAG_BLEAK_LETTERS);
  }
  Event_End();
}
enum { BLEAK_HEAP = ACTOR_FIRST_PLACED + 13 };
HUNT_SCENE(Saltpaw_, HUNT_SALTPAW, BLEAK_HEAP)
static void Bleak_TalkMaud(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_MAUD, ACTOR_PARTY_LEADER, 4);
  if (!Saltpaw_Talk(BLEAK_MAUD)) Bleak_Say(BLEAK_MAUD, GameFlag_Get(FLAG_CALE_HOME) ? MsgHomeAfterMaud : GameFlag_Get(FLAG_BLEAK_TOLD) ? MsgAfterMaud : GameFlag_Get(FLAG_WEIGH_FREED) ? MsgWeighMaudAfter : GameFlag_Get(FLAG_BLEAK_KNOWN) ? MsgBleakMaudKnew : MsgBleakMaud);
  Event_End();
}
/* His daughter's letter, beside what Wen has shown them. */
static void Bleak_TalkOldRaker(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_OLD_RAKER, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_BLEAK_TOLD)) {
    if (GameFlag_Get(FLAG_MIRE_DELIVERED)) Bleak_Say(BLEAK_OLD_RAKER, MsgAfterOldNan);
    else if (!GameFlag_Get(FLAG_MIRE_LETTER)) Bleak_Say(BLEAK_OLD_RAKER, MsgAfterOldNoNan);
    else {
      Bleak_Say(BLEAK_OLD_RAKER, MsgAfterOldNew);
      Stair_Say(ACTOR_PARTY_LEADER, MsgAfterIsaacNew);
      GameFlag_Set(FLAG_MIRE_DELIVERED);
    }
  } else if (GameFlag_Get(FLAG_MIRE_DELIVERED)) Bleak_Say(BLEAK_OLD_RAKER, MsgMireOldAfter);
  else if (GameFlag_Get(FLAG_MIRE_LETTER)) Mire_GiveLetter();
  else if (GameFlag_Get(FLAG_WEIGH_FREED)) Bleak_Say(BLEAK_OLD_RAKER, MsgWeighOldAfter);
  else if (GameFlag_Get(FLAG_BLEAK_SAME_HAND)) Bleak_Say(BLEAK_OLD_RAKER, MsgBleakOldAfter);
  else if (!GameFlag_Get(FLAG_BLEAK_LETTERS)) Bleak_Say(BLEAK_OLD_RAKER, MsgBleakOldRaker);
  else {
    Bleak_Say(BLEAK_OLD_RAKER, MsgBleakOldLetter);
    Stair_Say(ACTOR_MIA, MsgBleakMiaHand);
    Stair_Say(ACTOR_PARTY_LEADER, MsgBleakIsaacWho);
    Bleak_Say(BLEAK_OLD_RAKER, MsgBleakOldCorvus);
    Stair_Say(ACTOR_GARET, MsgBleakGaretUp);
    GameFlag_Set(FLAG_BLEAK_SAME_HAND);
  }
  Event_End();
}
static void Bleak_TalkCorvus(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_CORVUS, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_WEIGH_FREED)) Bleak_Say(BLEAK_CORVUS, MsgWeighCorvusAfter);
  else if (!GameFlag_Get(FLAG_BLEAK_SAME_HAND)) Bleak_Say(BLEAK_CORVUS, MsgBleakCorvus);
  else if (GameFlag_Get(FLAG_BLEAK_ASKED)) Bleak_Say(BLEAK_CORVUS, MsgBleakCorvusBusy);
  else {
    Stair_Say(ACTOR_PARTY_LEADER, MsgBleakIsaacCale);
    Bleak_Say(BLEAK_CORVUS, MsgBleakCorvusWorking);
    Stair_Say(ACTOR_PARTY_LEADER, MsgBleakIsaacWhere);
    Bleak_Say(BLEAK_CORVUS, MsgBleakCorvusOne);
    Stair_Say(ACTOR_IVAN, MsgBleakIvanThinking);
    GameFlag_Set(FLAG_BLEAK_ASKED);
  }
  Event_End();
}
static void Bleak_ReadCorvus(void) {
  Event_Start();
  Bleak_Say(BLEAK_CORVUS, GameFlag_Get(FLAG_BLEAK_ASKED) ? MsgBleakMindLetter : MsgBleakMindSacks);
  if (GameFlag_Get(FLAG_BLEAK_ASKED) && !GameFlag_Get(FLAG_BLEAK_KNOWN)) {
    Stair_Say(ACTOR_IVAN, MsgBleakIvanCale);
    Stair_Say(ACTOR_PARTY_LEADER, MsgBleakIsaacThen);
    Stair_Say(ACTOR_GARET, MsgBleakGaretGate);
    GameFlag_Set(FLAG_BLEAK_KNOWN);
  }
  Event_End();
}
/* A door that stays shut is stood on, and would ask again every frame: say it, and step back off it. */
static void Bleak_TurnBack(s32 message) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  Bleak_Say(-1, message);
  Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1));
  Actor_WalkTo(ACTOR_PARTY_LEADER, leader->x.fixed >> 16, ((leader->z.fixed >> 16) & ~15) + 24);
  Actor_WaitForMoveById(ACTOR_PARTY_LEADER);
}
/* The warden at the gate goes in with the others once the letters are known,
 * and stands by an open gate when it is over. */
static void Bleak_Gate(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_BLEAK_KNOWN)) {
    if (!GameFlag_Get(FLAG_WEIGH_ENTERED)) Bleak_Say(-1, MsgWeighGateOpen);
    Event_SetExitRequest(6);
  } else Bleak_TurnBack(MsgBleakGate);
  Event_End();
}
static void Bleak_TalkSeller(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_SELLER, ACTOR_PARTY_LEADER, 4);
  Bleak_Say(BLEAK_SELLER, GameFlag_Get(FLAG_BLEAK_TOLD) ? MsgAfterSeller : MsgBleakSeller);
  Shop_Run(41, BLEAK_SELLER);
  Event_End();
}
static void Bleak_TalkInnkeeper(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_INNKEEPER, ACTOR_PARTY_LEADER, 4);
  Bleak_Say(BLEAK_INNKEEPER, GameFlag_Get(FLAG_BLEAK_TOLD) ? GameFlag_Get(FLAG_GRAIN_AGREED) ? MsgAfterInnkeeper : MsgGrainInnWaits : MsgBleakInnkeeper);
  Inn_CheckIn(INN_MOONLIGHT_VILLAGE, BLEAK_INNKEEPER);
  Event_End();
}

/* 1 is the road; 2 the hall, 3 Maud's house, 4 the store and 5 the inn, on both maps. */
/* Everybody in the square, and the letter read out. Corvus's sentence is to go
 * to every door; from then on he is found at one or another of them. */
static const s16 sBleakDoors[4][2] = {{136, 376}, {136, 284}, {552, 346}, {440, 252}};
static void Bleak_SquareTask(void) {
  if (GameFlag_Get(FLAG_BLEAK_GATHERED) && !gFieldWork->busy && !gFieldWork->raisedTrigger && !GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS))
    gFieldWork->raisedTrigger = BLEAK_READ_ALOUD;
}
/* Cale comes in behind the party, the first time they are in his mother's house after finding him. */
static void Bleak_HomeTask(void) {
  if (!GameFlag_Get(FLAG_CALE_HOME) && !gFieldWork->busy && !gFieldWork->raisedTrigger && !GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS))
    gFieldWork->raisedTrigger = BLEAK_CALE_HOME;
}
static void Bleak_RoomsInitialize(void) {
  s32 home = GameFlag_Get(FLAG_CALE_HOME);
  if (home) return;
  Actor_SetPosition(BLEAK_CALE, PIXELS(-32), PIXELS(16));
  if (GameFlag_Get(FLAG_CALE_FOUND) && GameFlag_Get(FLAG_BLEAK_TOLD) && gSaveBlock.entrance == 3) Task_Add(Bleak_HomeTask, TASK_PASS_FRAME);
}
static void Bleak_CaleHome(void) {
  Event_Start();
  Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1));
  Actor_WalkTo(ACTOR_PARTY_LEADER, 344, 120);
  Actor_WaitForMoveById(ACTOR_PARTY_LEADER);
  Actor_WalkTo(ACTOR_PARTY_LEADER, 326, 120); /* out of the doorway */
  Actor_WaitForMoveById(ACTOR_PARTY_LEADER);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_EAST, 4);
  Actor_FaceActor(BLEAK_WEN, ACTOR_PARTY_LEADER, 4);
  Bleak_Say(BLEAK_WEN, MsgHomeWenFind);
  Stair_Say(ACTOR_PARTY_LEADER, MsgHomeIsaacFound);
  Actor_SetPosition(BLEAK_CALE, PIXELS(344), PIXELS(166));
  Actor_SetSpeed(BLEAK_CALE, PIXELS(1), PIXELS(1));
  Actor_WalkTo(BLEAK_CALE, 344, 120);
  Actor_WaitForMoveById(BLEAK_CALE);
  Actor_FaceDirection(BLEAK_CALE, FACING_EAST, 0);
  Actor_FaceActor(BLEAK_MAUD, BLEAK_CALE, 0);
  Event_WaitFrames(30);
  Bleak_Say(BLEAK_WEN, MsgHomeWenCale);
  Actor_SetSpeed(BLEAK_WEN, PIXELS(2), PIXELS(1));
  Actor_WalkTo(BLEAK_WEN, 424, 121); /* round the table to him */
  Actor_WaitForMoveById(BLEAK_WEN);
  Actor_WalkTo(BLEAK_WEN, 364, 121);
  Actor_WaitForMoveById(BLEAK_WEN);
  Event_WaitFrames(20);
  Bleak_Say(BLEAK_CALE, MsgHomeCaleTall);
  Bleak_Say(BLEAK_WEN, MsgHomeWenRed);
  Bleak_Say(BLEAK_CALE, MsgHomeCaleSun);
  Event_WaitFrames(20);
  Bleak_Say(BLEAK_MAUD, MsgHomeMaudLook);
  Actor_SetSpeed(BLEAK_MAUD, PIXELS(1), PIXELS(1));
  Actor_WalkTo(BLEAK_MAUD, 360, 74);
  Actor_WaitForMoveById(BLEAK_MAUD);
  Actor_WalkTo(BLEAK_MAUD, 354, 99);
  Actor_WaitForMoveById(BLEAK_MAUD);
  Actor_FaceActor(BLEAK_CALE, BLEAK_MAUD, 0);
  Actor_FaceActor(BLEAK_MAUD, BLEAK_CALE, 40);
  Bleak_Say(BLEAK_CALE, MsgHomeCaleSorry);
  Event_WaitFrames(20);
  Bleak_Say(BLEAK_MAUD, MsgHomeMaudCoat);
  Bleak_Say(BLEAK_WEN, MsgHomeWenName);
  Event_WaitFrames(40);
  Actor_FaceActor(BLEAK_MAUD, ACTOR_PARTY_LEADER, 10);
  Bleak_Say(BLEAK_MAUD, MsgHomeMaudThanks);
  Stair_Say(ACTOR_PARTY_LEADER, MsgHomeIsaacGlad);
  GameFlag_Set(FLAG_CALE_HOME);
  Event_End();
}
static void Bleak_Initialize(void) {
  Saltpaw_Arrive();
  if (GameFlag_Get(FLAG_BLEAK_GATHERED)) {
    Actor_SetPosition(BLEAK_OLD_RAKER, PIXELS(240), PIXELS(318));
    Actor_SetPosition(BLEAK_RAKER, PIXELS(368), PIXELS(344));
    Actor_SetPosition(BLEAK_RAKER_WOMAN, PIXELS(388), PIXELS(330));
    Task_Add(Bleak_SquareTask, TASK_PASS_FRAME);
  } else if (GameFlag_Get(FLAG_BLEAK_TOLD)) {
    const s16 *door = sBleakDoors[gPlayTimeFrames >> 12 & 3]; /* about a minute at each */
    Actor_SetPosition(BLEAK_DOOR_CORVUS, PIXELS(door[0]), PIXELS(door[1]));
  }
}
static void Bleak_ReadAloud(void) {
  s32 i;
  Event_Start();
  for (i = BLEAK_RAKER; i <= BLEAK_RAKER_WOMAN; i++) Actor_FaceDirection(i, FACING_WEST, 0);
  Bleak_Say(BLEAK_CROWD_INNKEEPER, MsgSquareInnkeeper);
  Actor_SetSpeed(BLEAK_CROWD_WEN, PIXELS(2), PIXELS(1));
  Actor_WalkTo(BLEAK_CROWD_WEN, 262, 286);
  Actor_WaitForMoveById(BLEAK_CROWD_WEN);
  Actor_FaceActor(BLEAK_CROWD_MAUD, BLEAK_CROWD_WEN, 0);
  Bleak_Say(BLEAK_CROWD_WEN, MsgSquareWen);
  Bleak_Say(BLEAK_CROWD_MAUD, MsgSquareMaudHere);
  Actor_FaceActor(BLEAK_CROWD_MAUD, ACTOR_PARTY_LEADER, 10);
  Bleak_Say(BLEAK_CROWD_MAUD, MsgSquareMaudRead);
  Stair_Say(ACTOR_PARTY_LEADER, MsgSquareIsaacLetter);
  Stair_Say(ACTOR_PARTY_LEADER, MsgSquareIsaacNobody);
  Bleak_Say(BLEAK_RAKER_WOMAN, MsgSquareRakerWoman);
  for (i = BLEAK_CROWD_MAUD; i <= BLEAK_CROWD_HARROW_MOTHER; i++) Actor_FaceActor(i, BLEAK_CROWD_CORVUS, 0);
  for (i = BLEAK_RAKER; i <= BLEAK_OLD_RAKER; i++) Actor_FaceActor(i, BLEAK_CROWD_CORVUS, 0);
  Event_WaitFrames(40);
  Bleak_Say(BLEAK_CROWD_CORVUS, MsgSquareCorvusWrote);
  Bleak_Say(BLEAK_CROWD_SELLER, MsgSquareSeller);
  Bleak_Say(BLEAK_CROWD_CORVUS, MsgSquareCorvusAsked);
  Stair_Say(ACTOR_PARTY_LEADER, MsgSquareIsaacNine);
  if (GameFlag_Get(FLAG_MIRE_LETTER) && !GameFlag_Get(FLAG_MIRE_DELIVERED)) {
    Actor_FaceActor(BLEAK_OLD_RAKER, ACTOR_PARTY_LEADER, 0);
    Actor_FaceActor(ACTOR_PARTY_LEADER, BLEAK_OLD_RAKER, 10);
    Stair_Say(ACTOR_PARTY_LEADER, MsgSquareIsaacNan);
    Bleak_Say(BLEAK_OLD_RAKER, MsgSquareOldNan);
    Stair_Say(ACTOR_PARTY_LEADER, MsgSquareIsaacAlive);
    GameFlag_Set(FLAG_MIRE_DELIVERED);
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 10);
  }
  Bleak_Say(BLEAK_CROWD_INNKEEPER, MsgSquareInnkeeperEat);
  Stair_Say(ACTOR_GARET, MsgSquareGaretShip);
  Bleak_Say(BLEAK_RAKER, MsgSquareRakerWall);
  Bleak_Say(BLEAK_CROWD_HARROW, MsgSquareHarrowWall);
  Event_WaitFrames(40);
  Actor_WalkTo(BLEAK_CROWD_WEN, 292, 316);
  Actor_WaitForMoveById(BLEAK_CROWD_WEN);
  Actor_FaceActor(BLEAK_CROWD_WEN, BLEAK_CROWD_CORVUS, 0);
  Actor_FaceActor(BLEAK_CROWD_CORVUS, BLEAK_CROWD_WEN, 10);
  Bleak_Say(BLEAK_CROWD_WEN, MsgSquareWenDead);
  Event_WaitFrames(30);
  Bleak_Say(BLEAK_CROWD_CORVUS, MsgSquareCorvusSorry);
  Event_WaitFrames(30);
  Bleak_Say(BLEAK_CROWD_WEN, MsgSquareWenName);
  Event_WaitFrames(40);
  Bleak_Say(BLEAK_CROWD_MAUD, MsgSquareMaudDoors);
  Event_WaitFrames(30);
  GameFlag_Clear(FLAG_BLEAK_GATHERED);
  GameFlag_Clear(FLAG_THRESH_AWAY);
  GameFlag_Set(FLAG_BLEAK_TOLD);
  GameFlag_Set(FLAG_LAID_TABLE_DUE);
  Event_SetExitRequest(7);
  Event_End();
}
#define BLEAK_IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
static const struct SceneEntrance sBleakEntrances[] = {
    BLEAK_IN(1, 200, 632, FACING_NORTH), BLEAK_IN(2, 424, 250, FACING_SOUTH), BLEAK_IN(3, 120, 282, FACING_SOUTH),
    BLEAK_IN(4, 536, 346, FACING_SOUTH), BLEAK_IN(5, 120, 378, FACING_SOUTH), BLEAK_IN(6, 288, 120, FACING_SOUTH), BLEAK_IN(7, 312, 344, FACING_NORTH), BLEAK_IN(8, 352, 148, FACING_NORTH), {SCENE_TABLE_END},
};
static const struct SceneEntrance sBleakRoomEntrances[] = {
    BLEAK_IN(2, 128, 206, FACING_NORTH), BLEAK_IN(3, 336, 146, FACING_NORTH), BLEAK_IN(4, 144, 456, FACING_NORTH),
    BLEAK_IN(5, 416, 456, FACING_NORTH), {SCENE_TABLE_END},
};
static const u32 sBleakExits[] = {
    SCENE_EXITS(Bleakwatch),
    SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_BLEAKWATCH)),
    SCENE_EXIT(2, BleakwatchRooms, 2), SCENE_EXIT(3, BleakwatchRooms, 3), SCENE_EXIT(4, BleakwatchRooms, 4), SCENE_EXIT(5, BleakwatchRooms, 5),
    SCENE_EXIT(6, Weighhouse, 1), SCENE_EXIT(7, Bleakwatch, 7), SCENE_EXIT(8, LaidTable, 1),
    SCENE_EXITS_END,
};
static const u32 sBleakRoomExits[] = {
    SCENE_EXITS(BleakwatchRooms),
    SCENE_EXIT(2, Bleakwatch, 2), SCENE_EXIT(3, Bleakwatch, 3), SCENE_EXIT(4, Bleakwatch, 4), SCENE_EXIT(5, Bleakwatch, 5),
    SCENE_EXITS_END,
};
static const struct ActorTemplate sBleakActors[] = {
    MERCY_PERSON(SPRITE_NERETH_RAKER, 88, 480, FACING_WEST),
    MERCY_PERSON(SPRITE_NERETH_RAKER_WOMAN, 568, 376, FACING_EAST),
    MERCY_PERSON(SPRITE_NERETH_OLD_RAKER, 264, 312, FACING_SOUTH),
    {SPRITE_NERETH_SALT_WARDEN, FLAG_BLEAK_KNOWN, MOVEMENT_TYPE_STAND, PIXELS(312), 0, PIXELS(132), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {SPRITE_NERETH_SALT_WARDEN, IF_FLAG_SET(FLAG_WEIGH_FREED), MOVEMENT_TYPE_STAND, PIXELS(312), 0, PIXELS(132), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {SPRITE_NERETH_CORVUS, IF_FLAG_SET(FLAG_BLEAK_TOLD), MOVEMENT_TYPE_STAND, PIXELS(136), 0, PIXELS(376), FACING_NORTH, TALK_FACING_PARTY, 0},
#define GATHERED(sprite, x, z, facing) \
  {sprite, IF_FLAG_SET(FLAG_BLEAK_GATHERED), MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_PARTY, 0}
    GATHERED(SPRITE_NERETH_CORVUS, 312, 296, FACING_SOUTH),
    GATHERED(SPRITE_NERETH_MAUD, 284, 292, FACING_SOUTH),
    GATHERED(SPRITE_NERETH_WEN, 128, 282, FACING_EAST),
    GATHERED(SPRITE_NERETH_INNKEEPER, 376, 312, FACING_WEST),
    GATHERED(SPRITE_NERETH_SALT_SELLER, 352, 296, FACING_SOUTHWEST),
    GATHERED(SPRITE_NERETH_SALT_WARDEN, 244, 350, FACING_EAST),
    GATHERED(SPRITE_NERETH_HARROW_MOTHER, 264, 364, FACING_NORTHEAST),
    HUNT_CREATURE(SPRITE_HUNT_SALT_HEAP),
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sBleakRoomActors[] = {
    {SPRITE_NERETH_CORVUS, FLAG_THRESH_FOLLOWED, MOVEMENT_TYPE_STAND, PIXELS(128), 0, PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {SPRITE_NERETH_MAUD, FLAG_THRESH_AWAY, MOVEMENT_TYPE_STAND, PIXELS(392), 0, PIXELS(74), FACING_SOUTH, TALK_FACING_PARTY, 0},
    MERCY_PERSON(SPRITE_NERETH_WEN, 424, 104, FACING_WEST),
    MERCY_PERSON(SPRITE_NERETH_SALT_SELLER, 144, 376, FACING_SOUTH),
    MERCY_PERSON(SPRITE_NERETH_INNKEEPER, 424, 392, FACING_SOUTH),
    MERCY_PERSON(SPRITE_NERETH_CALE, 344, 72, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct Trigger sBleakTriggers[] = {
    {TRIGGER_EXIT, 1, FLAG_LAID_TABLE_DUE, 1}, {TRIGGER_EXIT, 1, IF_FLAG_SET(FLAG_LAID_TABLE_DUE), 8}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, {TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3},
    {TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4}, {TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5},
    {TRIGGER_TALK, BLEAK_HEAP, CONDITION_ALWAYS, EVENT(Saltpaw_Find)},
    {TRIGGER_TALK, BLEAK_RAKER, FLAG_BLEAK_TOLD, MSGNO(MsgBleakRaker)},
    {TRIGGER_TALK, BLEAK_RAKER, IF_FLAG_SET(FLAG_BLEAK_TOLD), MSGNO(MsgAfterRaker)},
    {TRIGGER_TALK, BLEAK_RAKER_WOMAN, FLAG_BLEAK_TOLD, MSGNO(MsgBleakRakerWoman)},
    {TRIGGER_TALK, BLEAK_RAKER_WOMAN, IF_FLAG_SET(FLAG_BLEAK_TOLD), MSGNO(MsgAfterRakerWoman)},
    {TRIGGER_TALK, BLEAK_DOOR_CORVUS, FLAG_CALE_HOME, MSGNO(MsgAfterCorvus)},
    {TRIGGER_TALK, BLEAK_DOOR_CORVUS, IF_FLAG_SET(FLAG_CALE_HOME), MSGNO(MsgHomeAfterCorvus)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_DOOR_CORVUS, CONDITION_ALWAYS, MSGNO(MsgAfterMindCorvus)},
    {TRIGGER_RAISED, BLEAK_READ_ALOUD, CONDITION_ALWAYS, EVENT(Bleak_ReadAloud)},
    {TRIGGER_TALK, BLEAK_OLD_RAKER, CONDITION_ALWAYS, EVENT(Bleak_TalkOldRaker)},
    {TRIGGER_TALK, BLEAK_WARDEN, CONDITION_ALWAYS, MSGNO(MsgBleakWarden)},
    {TRIGGER_TALK, BLEAK_WARDEN_AFTER, FLAG_BLEAK_TOLD, MSGNO(MsgBleakWardenAfter)},
    {TRIGGER_TALK, BLEAK_WARDEN_AFTER, IF_FLAG_SET(FLAG_BLEAK_TOLD), MSGNO(MsgAfterWarden)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 50, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakLowHouse))},
    {TRIGGER_STEP, 51, CONDITION_ALWAYS, EVENT(Bleak_Gate)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 52, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakDome))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 53, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakGraves))},
    {TRIGGERS_END},
};
static const struct Trigger sBleakRoomTriggers[] = {
    {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, {TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3}, {TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4}, {TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5},
    {TRIGGER_TALK, BLEAK_CORVUS, CONDITION_ALWAYS, EVENT(Bleak_TalkCorvus)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_CORVUS, CONDITION_ALWAYS, EVENT(Bleak_ReadCorvus)},
    {TRIGGER_TALK, BLEAK_MAUD, CONDITION_ALWAYS, EVENT(Bleak_TalkMaud)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_MAUD, FLAG_BLEAK_TOLD, MSGNO(MsgBleakMindMaud)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_MAUD, IF_FLAG_SET(FLAG_CALE_HOME), MSGNO(MsgHomeAfterMindMaud)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_MAUD, IF_FLAG_SET(FLAG_BLEAK_TOLD), MSGNO(MsgAfterMindMaud)},
    {TRIGGER_TALK, BLEAK_WEN, CONDITION_ALWAYS, EVENT(Bleak_TalkWen)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_WEN, FLAG_BLEAK_TOLD, MSGNO(MsgBleakMindWen)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_WEN, IF_FLAG_SET(FLAG_CALE_HOME), MSGNO(MsgHomeAfterMindWen)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_WEN, IF_FLAG_SET(FLAG_BLEAK_TOLD), MSGNO(MsgAfterMindWen)},
    {TRIGGER_TALK, BLEAK_CALE, CONDITION_ALWAYS, MSGNO(MsgHomeAfterCale)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_CALE, CONDITION_ALWAYS, MSGNO(MsgHomeAfterMindCale)},
    {TRIGGER_RAISED, BLEAK_CALE_HOME, CONDITION_ALWAYS, EVENT(Bleak_CaleHome)},
    {TRIGGER_TALK, BLEAK_SELLER, CONDITION_ALWAYS, EVENT(Bleak_TalkSeller)},
    {TRIGGER_TALK, BLEAK_INNKEEPER, CONDITION_ALWAYS, EVENT(Bleak_TalkInnkeeper)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakDesk))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakSacks))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakTable))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 43, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakBed))},
    {TRIGGERS_END},
};
