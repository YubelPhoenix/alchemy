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
enum { BLEAK_RAKER = ACTOR_FIRST_PLACED, BLEAK_RAKER_WOMAN, BLEAK_OLD_RAKER, BLEAK_WARDEN, BLEAK_WARDEN_AFTER };
enum { BLEAK_CORVUS = ACTOR_FIRST_PLACED, BLEAK_MAUD, BLEAK_WEN, BLEAK_SELLER, BLEAK_INNKEEPER };

static void Mire_GiveLetter(void); /* mirehaven.inc */
static void Bleak_Say(s32 actor, s32 message) {
  Event_SetMessageId(message);
  Event_ShowMessageAndWait(actor, 0);
}
static void Bleak_TalkWen(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_WEN, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_WEIGH_FREED)) {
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
static void Bleak_TalkMaud(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_MAUD, ACTOR_PARTY_LEADER, 4);
  Bleak_Say(BLEAK_MAUD, GameFlag_Get(FLAG_WEIGH_FREED) ? MsgWeighMaudAfter : GameFlag_Get(FLAG_BLEAK_KNOWN) ? MsgBleakMaudKnew : MsgBleakMaud);
  Event_End();
}
/* His daughter's letter, beside what Wen has shown them. */
static void Bleak_TalkOldRaker(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_OLD_RAKER, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_MIRE_DELIVERED)) Bleak_Say(BLEAK_OLD_RAKER, MsgMireOldAfter);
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
  Bleak_Say(BLEAK_SELLER, MsgBleakSeller);
  Shop_Run(38, BLEAK_SELLER); /* voyage supplies, as in Port Veylan */
  Event_End();
}
static void Bleak_TalkInnkeeper(void) {
  Event_Start();
  Actor_FaceActor(BLEAK_INNKEEPER, ACTOR_PARTY_LEADER, 4);
  Bleak_Say(BLEAK_INNKEEPER, MsgBleakInnkeeper);
  Inn_CheckIn(INN_MOONLIGHT_VILLAGE, BLEAK_INNKEEPER);
  Event_End();
}

/* 1 is the road; 2 the hall, 3 Maud's house, 4 the store and 5 the inn, on both maps. */
#define BLEAK_IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
static const struct SceneEntrance sBleakEntrances[] = {
    BLEAK_IN(1, 200, 632, FACING_NORTH), BLEAK_IN(2, 424, 250, FACING_SOUTH), BLEAK_IN(3, 120, 282, FACING_SOUTH),
    BLEAK_IN(4, 536, 346, FACING_SOUTH), BLEAK_IN(5, 120, 378, FACING_SOUTH), BLEAK_IN(6, 288, 120, FACING_SOUTH), {SCENE_TABLE_END},
};
static const struct SceneEntrance sBleakRoomEntrances[] = {
    BLEAK_IN(2, 128, 206, FACING_NORTH), BLEAK_IN(3, 336, 146, FACING_NORTH), BLEAK_IN(4, 144, 456, FACING_NORTH),
    BLEAK_IN(5, 416, 456, FACING_NORTH), {SCENE_TABLE_END},
};
static const u32 sBleakExits[] = {
    SCENE_EXITS(Bleakwatch),
    SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_BLEAKWATCH)),
    SCENE_EXIT(2, BleakwatchRooms, 2), SCENE_EXIT(3, BleakwatchRooms, 3), SCENE_EXIT(4, BleakwatchRooms, 4), SCENE_EXIT(5, BleakwatchRooms, 5),
    SCENE_EXIT(6, Weighhouse, 1),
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
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sBleakRoomActors[] = {
    MERCY_PERSON(SPRITE_NERETH_CORVUS, 128, 88, FACING_SOUTH),
    MERCY_PERSON(SPRITE_NERETH_MAUD, 392, 74, FACING_SOUTH),
    MERCY_PERSON(SPRITE_NERETH_WEN, 424, 104, FACING_WEST),
    MERCY_PERSON(SPRITE_NERETH_SALT_SELLER, 144, 376, FACING_SOUTH),
    MERCY_PERSON(SPRITE_NERETH_INNKEEPER, 424, 392, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct Trigger sBleakTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, {TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3},
    {TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4}, {TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5},
    {TRIGGER_TALK, BLEAK_RAKER, CONDITION_ALWAYS, MSGNO(MsgBleakRaker)},
    {TRIGGER_TALK, BLEAK_RAKER_WOMAN, CONDITION_ALWAYS, MSGNO(MsgBleakRakerWoman)},
    {TRIGGER_TALK, BLEAK_OLD_RAKER, CONDITION_ALWAYS, EVENT(Bleak_TalkOldRaker)},
    {TRIGGER_TALK, BLEAK_WARDEN, CONDITION_ALWAYS, MSGNO(MsgBleakWarden)},
    {TRIGGER_TALK, BLEAK_WARDEN_AFTER, CONDITION_ALWAYS, MSGNO(MsgBleakWardenAfter)},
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
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_MAUD, CONDITION_ALWAYS, MSGNO(MsgBleakMindMaud)},
    {TRIGGER_TALK, BLEAK_WEN, CONDITION_ALWAYS, EVENT(Bleak_TalkWen)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), BLEAK_WEN, CONDITION_ALWAYS, MSGNO(MsgBleakMindWen)},
    {TRIGGER_TALK, BLEAK_SELLER, CONDITION_ALWAYS, EVENT(Bleak_TalkSeller)},
    {TRIGGER_TALK, BLEAK_INNKEEPER, CONDITION_ALWAYS, EVENT(Bleak_TalkInnkeeper)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakDesk))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakSacks))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakTable))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 43, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgBleakBed))},
    {TRIGGERS_END},
};
