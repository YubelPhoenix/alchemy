/* The Sealed Infirmary (map_factory/infirmary.py): two wards of stone on the shore, barred from outside. The scenes are field/story_reach.inc. */
enum { INFIRM_DOOR = 91, INFIRM_BED = 42 };
static const struct SceneEntrance sInfirmEntrances[] = {IN(1, 232, 200, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sInfirmExits[] = {SCENE_EXITS(SealedInfirmary), SCENE_EXIT(2, LowerWorld, LOWER_WORLD_FROM(LOWER_INFIRMARY)), SCENE_EXITS_END};
#define IN_BED(sprite, flag, x, z) {sprite, flag, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), FACING_SOUTH, TALK_FACING_KEEP, 0}
static const struct ActorTemplate sInfirmActors[] = {
    KEEPS_FACING(SPRITE_KEGARE, 56, 136, FACING_WEST), IN_BED(SPRITE_SICK_OLD_WOMAN, CONDITION_ALWAYS, 32, 72), IN_BED(SPRITE_SICK_OLD_MAN, CONDITION_ALWAYS, 32, 120),
    IN_BED(SPRITE_SICK_WOMAN, FLAG_REACH_DRAINED, 80, 120), IN_BED(SPRITE_SICK_MAN, CONDITION_ALWAYS, 256, 72), IN_BED(SPRITE_SICK_CHILD, FLAG_REACH_DRAINED, 256, 120),
    KEEPS_FACING(SPRITE_WRAITH_UNHOODED, 520, 400, FACING_NORTH), KEEPS_FACING(SPRITE_VENGEFUL_WRAITH, 520, 400, FACING_NORTH), FRIENDS, {SCENE_TABLE_END}};
static void Infirm_Door(void) { STORY_CALL(Infirm_DoorOpened, (void))() STORY_CALL_END; }
static void Infirm_Kegare(void) { STORY_CALL(Infirm_TalkToKegare, (void))() STORY_CALL_END; }
static void Infirm_Wraith(void) { STORY_CALL(Infirm_TalkToWraith, (void))() STORY_CALL_END; }
static void Infirm_OldMan(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_INFIRM_RING)) Say(ACTOR_INFIRM_OLD_MAN, MsgInfirmOldManLater);
  else {
    Say(ACTOR_INFIRM_OLD_MAN, MsgInfirmOldMan);
    if (PartyInventory_GiveItem(ITEM_HEALING_RING, 0) == -1) Say(ACTOR_INFIRM_OLD_MAN, MsgVeyraFull);
    else GameFlag_Set(FLAG_INFIRM_RING);
  }
  Event_End();
}
static void Infirm_Task(void) {
  if (GameFlag_Get(FLAG_INFIRM_OPENED) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  gFieldWork->raisedTrigger = INFIRM_DOOR;
}
static void Infirm_Initialize(void) {
  s32 i;
  for (i = ACTOR_INFIRM_OLD_WOMAN; i <= ACTOR_INFIRM_CHILD; i++)
    if (Actor_GetById(i) != NULL) Actor_GetById(i)->sprite->flags = 0; /* no shadow on a pillow */
  STORY_CALL(Infirm_Enter, (void))() STORY_CALL_END;
  Task_Add(Infirm_Task, TASK_PASS_FRAME - 10);
}
static const struct Trigger sInfirmTriggers[] = {
    OUT(2), {TRIGGER_RAISED, INFIRM_DOOR, CONDITION_ALWAYS, EVENT(Infirm_Door)},
    TALK(ACTOR_INFIRM_KEGARE, CONDITION_ALWAYS, EVENT(Infirm_Kegare)), MIND(ACTOR_INFIRM_KEGARE, CONDITION_ALWAYS, MSGNO(MsgInfirmKegareMind)),
    BEFORE_AFTER(ACTOR_INFIRM_OLD_WOMAN, MSGNO(MsgInfirmWoman), MSGNO(MsgInfirmWomanAfter)),
    TALK(ACTOR_INFIRM_OLD_MAN, CONDITION_ALWAYS, EVENT(Infirm_OldMan)), TALK(ACTOR_INFIRM_WOMAN, CONDITION_ALWAYS, MSGNO(MsgInfirmYoungWoman)),
    BEFORE_AFTER(ACTOR_INFIRM_MAN, MSGNO(MsgInfirmMan), MSGNO(MsgInfirmManAfter)), TALK(ACTOR_INFIRM_CHILD, CONDITION_ALWAYS, MSGNO(MsgInfirmChild)),
    TALK(ACTOR_INFIRM_WRAITH, CONDITION_ALWAYS, EVENT(Infirm_Wraith)), TALK(ACTOR_INFIRM_HOODED, CONDITION_ALWAYS, EVENT(Infirm_Wraith)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgInfirmBasin))}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgInfirmStove))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), INFIRM_BED, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgInfirmBed))}, {TRIGGERS_END}};
