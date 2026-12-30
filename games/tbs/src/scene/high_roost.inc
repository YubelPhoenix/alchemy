/* High-Roost (map_factory/high_roost.py, high_roost_rooms.py): straw huts on three ledges, sold by the month. The scenes are field/story_reach.inc.
   Doors 2 to 8 are the seven huts: Aja's list, a couple who gave their boat, the man who sold his, the bird keeper, an empty one, the ring, the watcher. */
enum { ROOST_AJA = 92, ROOST_BOY = ACTOR_ROOST_MAN + 1, ROOST_HUSH, ROOST_THATCH /* the friends have no number here */ };
HUNT_SCENE(OldThatch_, HUNT_OLD_THATCH, ROOST_THATCH)
static const struct SceneEntrance sRoostEntrances[] = {
    IN(1, 144, 664, FACING_NORTH), IN(2, 200, 168, FACING_SOUTH), IN(3, 280, 152, FACING_SOUTH), IN(4, 248, 328, FACING_SOUTH), IN(5, 104, 360, FACING_SOUTH), IN(6, 424, 376, FACING_SOUTH),
    IN(7, 248, 536, FACING_SOUTH), IN(8, 424, 552, FACING_SOUTH), IN(9, 368, 108, FACING_NORTH), {SCENE_TABLE_END},
};
static const struct SceneEntrance sNestEntrances[] = {
    IN(2, 88, 136, FACING_NORTH), IN(3, 280, 136, FACING_NORTH), IN(4, 472, 136, FACING_NORTH), IN(5, 88, 328, FACING_NORTH), IN(6, 280, 328, FACING_NORTH), IN(7, 472, 328, FACING_NORTH), IN(8, 88, 520, FACING_NORTH), {SCENE_TABLE_END},
};
static const u32 sRoostExits[] = {
    SCENE_EXITS(HighRoost), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_HIGH_ROOST)), SCENE_EXIT(2, HighRoostHuts, 2), SCENE_EXIT(3, HighRoostHuts, 3), SCENE_EXIT(4, HighRoostHuts, 4), SCENE_EXIT(5, HighRoostHuts, 5),
    SCENE_EXIT(6, HighRoostHuts, 6), SCENE_EXIT(7, HighRoostHuts, 7), SCENE_EXIT(8, HighRoostHuts, 8), SCENE_EXITS_END,
};
static const u32 sNestExits[] = {
    SCENE_EXITS(HighRoostHuts), SCENE_EXIT(2, HighRoost, 2), SCENE_EXIT(3, HighRoost, 3), SCENE_EXIT(4, HighRoost, 4), SCENE_EXIT(5, HighRoost, 5), SCENE_EXIT(6, HighRoost, 6), SCENE_EXIT(7, HighRoost, 7), SCENE_EXIT(8, HighRoost, 8), SCENE_EXITS_END,
};
static const struct ActorTemplate sRoostActors[] = {
    KEEPS_FACING(SPRITE_ALDERWATCH_AJA, 440, 168, FACING_WEST), PERSON(SPRITE_NERETH_ROOST_MAN, 408, 184, FACING_NORTH), PERSON(SPRITE_NERETH_ROOST_BOY, 456, 128, FACING_EAST),
    {JUPITER_DJINNI, FLAG_DJINNI(DJINNI_HUSH), MOVEMENT_TYPE_STAND, PIXELS(408), 0, PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0}, FRIENDS, HUNT_CREATURE(SPRITE_HUNT_THATCH), {SCENE_TABLE_END},
};
enum { NEST_BUYER = ACTOR_FIRST_PLACED, NEST_GIRL, NEST_BIRD_MAN, NEST_RING_WOMAN, NEST_WATCHER, NEST_MAN };
static const struct ActorTemplate sNestActors[] = {
    PERSON(SPRITE_NERETH_ROOST_BUYER, 296, 72, FACING_SOUTH), PERSON(SPRITE_NERETH_ROOST_GIRL, 440, 88, FACING_SOUTH), PERSON(SPRITE_NERETH_ROOST_BIRD_MAN, 104, 264, FACING_SOUTH),
    PERSON(SPRITE_NERETH_ROOST_RING_WOMAN, 488, 248, FACING_SOUTH), PERSON(SPRITE_NERETH_ROOST_WATCHER, 128, 456, FACING_SOUTH), PERSON(SPRITE_NERETH_ROOST_MAN, 504, 104, FACING_WEST), {SCENE_TABLE_END},
};
static void Roost_Meeting(void) { STORY_CALL(Roost_AjaAndTheMan, (void))() STORY_CALL_END; }
static void Roost_Aja(void) {
  Event_Start();
  Actor_FaceActor(ACTOR_ROOST_AJA, ACTOR_PARTY_LEADER, 4);
  if (OldThatch_Talk(ACTOR_ROOST_AJA)) {
    Event_End();
    return;
  }
  Event_End();
  STORY_CALL(Roost_TalkToAja, (void))() STORY_CALL_END; }
static void Roost_HushJoins(void) { Djinn_JoinParty(ROOST_HUSH, ELEMENT_JUPITER, DJINNI_INDEX(DJINNI_HUSH)); }
static void Roost_Woman(s32 who) {
  Say(who, MsgRoostManWoman);
  Say(who, MsgRoostManBrother);
  Say(who, MsgRoostManFalls);
  GameFlag_Set(FLAG_GROTTO_HEARD);
}
static void Roost_Man(void) {
  Event_Start();
  Actor_FaceActor(ACTOR_ROOST_MAN, ACTOR_PARTY_LEADER, 4);
  Say(ACTOR_ROOST_MAN, MsgRoostManWait);
  Roost_Woman(ACTOR_ROOST_MAN);
  Event_End();
}
static void Nest_Man(void) {
  Event_Start();
  Actor_FaceActor(NEST_MAN, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_REACH_DRAINED)) Say(NEST_MAN, MsgRoostManDry);
  Roost_Woman(NEST_MAN);
  Event_End();
}
/* He is at home once Isaac has paid, or once nobody is buying. */
#define ROOST_HOME (GameFlag_Get(FLAG_ROOST_PAID) || GameFlag_Get(FLAG_REACH_DRAINED))
static void Roost_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_ROOST_MET) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (leader->z.fixed < PIXELS(196) && leader->x.fixed > PIXELS(330)) gFieldWork->raisedTrigger = ROOST_AJA;
}
static void Roost_Initialize(void) {
  if (SCENE_IS(HighRoostHuts)) {
    if (!ROOST_HOME) Actor_SetPosition(NEST_MAN, PIXELS(-64), PIXELS(-64));
    return;
  }
  OldThatch_Arrive();
  if (ROOST_HOME) Actor_SetPosition(ACTOR_ROOST_MAN, PIXELS(-64), PIXELS(-64));
  else Task_Add(Roost_Task, TASK_PASS_FRAME - 10);
}
static const struct Trigger sRoostTriggers[] = {
    OUT(1), OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), OUT(8), {TRIGGER_RAISED, ROOST_AJA, CONDITION_ALWAYS, EVENT(Roost_Meeting)},
    TALK(ROOST_THATCH, CONDITION_ALWAYS, EVENT(OldThatch_Find)), TALK(ACTOR_ROOST_AJA, CONDITION_ALWAYS, EVENT(Roost_Aja)), MIND(ACTOR_ROOST_AJA, CONDITION_ALWAYS, MSGNO(MsgRoostAjaMind)),
    TALK(ACTOR_ROOST_MAN, CONDITION_ALWAYS, EVENT(Roost_Man)), MIND(ACTOR_ROOST_MAN, CONDITION_ALWAYS, MSGNO(MsgRoostManMind)),
    BEFORE_AFTER(ROOST_BOY, MSGNO(MsgRoostBoy), MSGNO(MsgRoostBoyDry)), TALK(ROOST_HUSH, CONDITION_ALWAYS, EVENT(Roost_HushJoins)), {TRIGGERS_END}};
static const struct Trigger sNestTriggers[] = {
    OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), OUT(8), BEFORE_AFTER(NEST_BUYER, MSGNO(MsgRoostBuyer), MSGNO(MsgRoostBuyerDry)), MIND(NEST_BUYER, FLAG_REACH_DRAINED, MSGNO(MsgRoostBuyerMind)),
    TALK(NEST_GIRL, IF_FLAG_SET(FLAG_REACH_DRAINED), MSGNO(MsgRoostGirlDry)), TALK(NEST_GIRL, IF_FLAG_SET(FLAG_ROOST_PAID), MSGNO(MsgRoostGirlStays)), TALK(NEST_GIRL, CONDITION_ALWAYS, MSGNO(MsgRoostGirl)),
    BEFORE_AFTER(NEST_BIRD_MAN, MSGNO(MsgRoostBirds), MSGNO(MsgRoostBirdsDry)), BEFORE_AFTER(NEST_RING_WOMAN, MSGNO(MsgRoostRing), MSGNO(MsgRoostRingDry)), BEFORE_AFTER(NEST_WATCHER, MSGNO(MsgRoostWatcher), MSGNO(MsgRoostWatcherDry)),
    TALK(NEST_MAN, CONDITION_ALWAYS, EVENT(Nest_Man)), {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgRoostList))}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgRoostTrunk))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, FLAG_ROOST_JAR, FIND_ITEM(ITEM_PSY_CRYSTAL)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 43, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgRoostBed))}, {TRIGGERS_END}};
