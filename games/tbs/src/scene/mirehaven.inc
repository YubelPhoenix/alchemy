/* Mirehaven, north of Bleakwatch: the village that would not send anybody, and
 * went under for it. Tilly and Hobb stayed. Third part of the story: the nine
 * are here once they are free, and so is the old raker's daughter, whose
 * twenty-four letters she never wrote. Her one real letter can be carried back.
 * It shares LowerWorld's overlay. The maps are drawn by
 * map_factory/mirehaven.py and mirehaven_rooms.py. */
#define MIREHAVEN_X 6320
#define MIREHAVEN_Z 1520
#define MIREHAVEN_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_Mirehaven)
#define MIRE_ROOMS_ARE_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_MirehavenRooms)
enum { MIRE_TILLY = ACTOR_FIRST_PLACED, MIRE_HOBB, MIRE_PELL, MIRE_GIRL, MIRE_BOY, MIRE_RAKER, MIRE_COUNTER };
enum { MIRE_NAN = ACTOR_FIRST_PLACED, MIRE_LOW_HOUSE, MIRE_MOTHER, MIRE_OLD_WOMAN, MIRE_MAN };

static void Salt_TalkTilly(void); /* salt_vein.inc */
static void Salt_Hatch(void);
static void Mire_TalkTilly(void) {
  Event_Start();
  Actor_FaceActor(MIRE_TILLY, ACTOR_PARTY_LEADER, 4);
  if (!GameFlag_Get(FLAG_WEIGH_FREED)) {
    Bleak_Say(MIRE_TILLY, MsgMireTillyNo);
    Stair_Say(ACTOR_PARTY_LEADER, MsgMireIsaacDidnt);
    Bleak_Say(MIRE_TILLY, MsgMireTillyMind);
  } else if (GameFlag_Get(FLAG_MIRE_TILLY)) {
    /* Said once the square is over, and again when she has nothing else to say. */
    if (GameFlag_Get(FLAG_BLEAK_TOLD) && (!GameFlag_Get(FLAG_SALT_ASKED) || GameFlag_Get(FLAG_SALT_TOLD))) Bleak_Say(MIRE_TILLY, MsgAfterTilly);
    Salt_TalkTilly();
  }
  else {
    Bleak_Say(MIRE_TILLY, MsgMireTillyNine);
    Stair_Say(ACTOR_PARTY_LEADER, MsgMireIsaacRight);
    Bleak_Say(MIRE_TILLY, MsgMireTillyFed);
    Stair_Say(ACTOR_GARET, MsgMireGaretAfter);
    Bleak_Say(MIRE_TILLY, MsgMireTillyBook);
    Stair_Say(ACTOR_IVAN, MsgMireIvanLeft);
    Bleak_Say(MIRE_TILLY, MsgMireTillyFeet);
    GameFlag_Set(FLAG_MIRE_TILLY);
  }
  Event_End();
}
static void Mire_TalkHobb(void) {
  Event_Start();
  Bleak_Say(MIRE_HOBB, MsgMireHobbRoofs);
  Actor_FaceActor(MIRE_HOBB, ACTOR_PARTY_LEADER, 10);
  Bleak_Say(MIRE_HOBB, MsgMireHobbKitchen);
  Actor_FaceDirection(MIRE_HOBB, FACING_NORTHEAST, 0);
  Event_End();
}
static void Mire_TalkNan(void) {
  Event_Start();
  Actor_FaceActor(MIRE_NAN, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_MIRE_NAN_TOLD)) Bleak_Say(MIRE_NAN, MsgMireNanAfter);
  else if (GameFlag_Get(FLAG_MIRE_DELIVERED)) {
    Bleak_Say(MIRE_NAN, MsgMireNanWhat);
    Stair_Say(ACTOR_PARTY_LEADER, MsgMireIsaacS);
    Event_WaitFrames(30);
    Bleak_Say(MIRE_NAN, MsgMireNanS);
    GameFlag_Set(FLAG_MIRE_NAN_TOLD);
  } else if (GameFlag_Get(FLAG_MIRE_LETTER)) Bleak_Say(MIRE_NAN, MsgMireNanWaits);
  else {
    Bleak_Say(MIRE_NAN, MsgMireNanFather);
    Stair_Say(ACTOR_MIA, MsgMireMiaWrites);
    Bleak_Say(MIRE_NAN, MsgMireNanNever);
    Stair_Say(ACTOR_PARTY_LEADER, MsgMireIsaacLetters);
    Event_WaitFrames(30);
    Bleak_Say(MIRE_NAN, MsgMireNanSay);
    Stair_Say(ACTOR_GARET, MsgMireGaretWarm);
    Bleak_Say(MIRE_NAN, MsgMireNanFreezing);
    Bleak_Say(MIRE_NAN, MsgMireNanMud);
    Stair_Say(ACTOR_PARTY_LEADER, MsgMireIsaacThreshold);
    Bleak_Say(MIRE_NAN, MsgMireNanStones);
    Stair_Say(ACTOR_PARTY_LEADER, MsgMireIsaacCarry);
    Bleak_Say(MIRE_NAN, MsgMireNanMinute);
    Actor_FaceDirection(MIRE_NAN, FACING_NORTH, 0);
    Event_WaitFrames(90);
    Actor_FaceActor(MIRE_NAN, ACTOR_PARTY_LEADER, 10);
    Bleak_Say(MIRE_NAN, GameFlag_Get(FLAG_BLEAK_TOLD) ? MsgAfterNanHere : MsgMireNanHere);
    GameFlag_Set(FLAG_MIRE_LETTER);
  }
  Event_End();
}
static void Mire_Nobody(void) {
  Event_Start();
  Bleak_TurnBack(MsgMireNobody);
  Event_End();
}
/* In Bleakwatch: her letter, and the twenty-four others. */
static void Mire_GiveLetter(void) {
  Stair_Say(ACTOR_PARTY_LEADER, MsgMireIsaacGirl);
  Bleak_Say(BLEAK_OLD_RAKER, MsgMireOldFirst);
  Event_WaitFrames(40);
  Bleak_Say(BLEAK_OLD_RAKER, MsgMireOldHers);
  Bleak_Say(-1, MsgMireLetter);
  Bleak_Say(BLEAK_OLD_RAKER, MsgMireOldWho);
  Event_WaitFrames(50);
  Stair_Say(ACTOR_PARTY_LEADER, MsgMireIsaacCorvus);
  Bleak_Say(BLEAK_OLD_RAKER, MsgMireOldNext);
  Bleak_Say(BLEAK_OLD_RAKER, MsgMireOldTell);
  GameFlag_Set(FLAG_MIRE_DELIVERED);
}

/* 1 is the road; 2 Tilly's, 3 where the nine sleep, 4 Nan's, 5 the net store. */
static const struct SceneEntrance sMireEntrances[] = {
    BLEAK_IN(1, 144, 640, FACING_NORTH), BLEAK_IN(2, 152, 282, FACING_SOUTH), BLEAK_IN(3, 248, 186, FACING_SOUTH),
    BLEAK_IN(4, 504, 410, FACING_SOUTH), BLEAK_IN(5, 632, 474, FACING_SOUTH), {SCENE_TABLE_END},
};
static const struct SceneEntrance sMireRoomEntrances[] = {
    BLEAK_IN(2, 64, 424, FACING_NORTH), BLEAK_IN(3, 400, 136, FACING_NORTH), BLEAK_IN(4, 64, 136, FACING_NORTH),
    BLEAK_IN(5, 432, 424, FACING_NORTH), BLEAK_IN(6, 104, 376, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sMireExits[] = {
    SCENE_EXITS(Mirehaven),
    SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_MIREHAVEN)),
    SCENE_EXIT(2, MirehavenRooms, 2), SCENE_EXIT(3, MirehavenRooms, 3), SCENE_EXIT(4, MirehavenRooms, 4), SCENE_EXIT(5, MirehavenRooms, 5),
    SCENE_EXITS_END,
};
static const u32 sMireRoomExits[] = {
    SCENE_EXITS(MirehavenRooms),
    SCENE_EXIT(2, Mirehaven, 2), SCENE_EXIT(3, Mirehaven, 3), SCENE_EXIT(4, Mirehaven, 4), SCENE_EXIT(5, Mirehaven, 5), SCENE_EXIT(6, SaltVein, 1),
    SCENE_EXITS_END,
};
/* Here once they are free. */
#define FREED(sprite, x, z, facing) \
  {sprite, IF_FLAG_SET(FLAG_WEIGH_FREED), MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_PARTY, 0}
static const struct ActorTemplate sMireActors[] = {
    MERCY_PERSON(SPRITE_NERETH_TILLY, 184, 300, FACING_SOUTH),
    {SPRITE_NERETH_HOBB, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(424), 0, PIXELS(406), FACING_NORTHEAST, TALK_FACING_KEEP, 0},
    FREED(SPRITE_NERETH_PELL, 328, 428, FACING_SOUTH),
    FREED(SPRITE_NERETH_WEIGHED_GIRL, 552, 424, FACING_EAST),
    FREED(SPRITE_NERETH_WEIGHED_BOY, 296, 544, FACING_EAST),
    FREED(SPRITE_NERETH_WEIGHED_RAKER, 104, 392, FACING_WEST),
    FREED(SPRITE_NERETH_WEIGHED_OLD_MAN, 664, 504, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sMireRoomActors[] = {
    FREED(SPRITE_NERETH_NAN, 88, 104, FACING_SOUTH),
    FREED(SPRITE_NERETH_LOW_HOUSE_WOMAN, 136, 376, FACING_EAST),
    FREED(SPRITE_NERETH_WEIGHED_MOTHER, 364, 92, FACING_SOUTH),
    FREED(SPRITE_NERETH_WEIGHED_OLD_WOMAN, 408, 104, FACING_WEST),
    FREED(SPRITE_NERETH_WEIGHED_MAN, 404, 378, FACING_EAST),
    {SCENE_TABLE_END},
};
static const struct Trigger sMireTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, {TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3},
    {TRIGGER_EXIT, 4, IF_FLAG_SET(FLAG_WEIGH_FREED), 4}, {TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5},
    {TRIGGER_STEP, 4, FLAG_WEIGH_FREED, EVENT(Mire_Nobody)},
    {TRIGGER_TALK, MIRE_TILLY, CONDITION_ALWAYS, EVENT(Mire_TalkTilly)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), MIRE_TILLY, CONDITION_ALWAYS, MSGNO(MsgMireMindTilly)},
    {TRIGGER_TALK, MIRE_HOBB, CONDITION_ALWAYS, EVENT(Mire_TalkHobb)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), MIRE_HOBB, CONDITION_ALWAYS, MSGNO(MsgMireMindHobb)},
    {TRIGGER_TALK, MIRE_PELL, CONDITION_ALWAYS, MSGNO(MsgMirePell)},
    {TRIGGER_TALK, MIRE_GIRL, CONDITION_ALWAYS, MSGNO(MsgMireGirl)},
    {TRIGGER_TALK, MIRE_BOY, CONDITION_ALWAYS, MSGNO(MsgMireBoy)},
    {TRIGGER_TALK, MIRE_RAKER, CONDITION_ALWAYS, MSGNO(MsgMireRaker)},
    {TRIGGER_TALK, MIRE_COUNTER, CONDITION_ALWAYS, MSGNO(MsgMireCounter)},
    {TRIGGERS_END},
};
static const struct Trigger sMireRoomTriggers[] = {
    {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, {TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3}, {TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4}, {TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5},
    {TRIGGER_EXIT | EXIT_STYLE_STAIRS_DOWN, 6, IF_FLAG_SET(FLAG_SALT_ASKED), 6}, {TRIGGER_STEP, 6, FLAG_SALT_ASKED, EVENT(Salt_Hatch)},
    {TRIGGER_TALK, MIRE_NAN, CONDITION_ALWAYS, EVENT(Mire_TalkNan)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), MIRE_NAN, CONDITION_ALWAYS, MSGNO(MsgMireMindNan)},
    {TRIGGER_TALK, MIRE_LOW_HOUSE, CONDITION_ALWAYS, MSGNO(MsgMireLowHouse)},
    {TRIGGER_TALK, MIRE_MOTHER, CONDITION_ALWAYS, MSGNO(MsgMireMother)},
    {TRIGGER_TALK, MIRE_OLD_WOMAN, CONDITION_ALWAYS, MSGNO(MsgMireOldWoman)},
    {TRIGGER_TALK, MIRE_MAN, CONDITION_ALWAYS, MSGNO(MsgMireMan)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, FLAG_WEIGH_FREED, FIND_MESSAGE(MSGNO(MsgMireBowlsTwo))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, IF_FLAG_SET(FLAG_WEIGH_FREED), FIND_MESSAGE(MSGNO(MsgMireBowls))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgMireBlankets))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgMirePaper))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 43, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgMireNets))},
    {TRIGGERS_END},
};
