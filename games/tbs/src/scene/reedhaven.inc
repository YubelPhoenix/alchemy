/* Reedhaven (map_factory/reedhaven.py, reedhaven_room.py): a camp on the western beach, and a boat made of the houses its people left. Door 2 is the one hut.
   The scenes are field/story_reach.inc. The box of nails Bram wants stands in the Lower Quays' storehouse (Lower_Nails). */
#define HAVEN_FROM_FIGHT 3
#define HAVEN_BEATEN 3 /* sequenceResult counts the fallen: the steward and two soldiers */
enum { HAVEN_STEWARD = 90, HAVEN_STEWARD_AFTER };
static const struct SceneEntrance sHavenEntrances[] = {IN(1, 296, 536, FACING_NORTH), IN(2, 216, 328, FACING_SOUTH), IN(HAVEN_FROM_FIGHT, 344, 352, FACING_NORTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sHavenHutEntrances[] = {IN(2, 88, 136, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sHavenExits[] = {SCENE_EXITS(Reedhaven), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_REEDHAVEN)), SCENE_EXIT(2, ReedhavenHut, 2), SCENE_EXIT(5, LowerWorld, LOWER_WORLD_NAMARIS_BEACH), SCENE_EXITS_END};
static const u32 sHavenHutExits[] = {SCENE_EXITS(ReedhavenHut), SCENE_EXIT(2, Reedhaven, 2), SCENE_EXITS_END};
enum { HAVEN_MAN = ACTOR_HAVEN_CHILD + 1, HAVEN_COOK, HAVEN_HELPER, HAVEN_OLD_WOMAN = ACTOR_FIRST_PLACED };
static const struct ActorTemplate sHavenActors[] = {
    PERSON(SPRITE_NERETH_BRAM, 344, 280, FACING_EAST), PERSON(SPRITE_NERETH_HAVEN_CHILD, 280, 176, FACING_NORTH), PERSON(SPRITE_NERETH_HAVEN_MAN, 356, 196, FACING_EAST),
    PERSON(SPRITE_NERETH_HAVEN_COOK, 380, 392, FACING_WEST), PERSON(SPRITE_NERETH_HAVEN_HELPER, 472, 216, FACING_WEST),
    KEEPS_FACING(SPRITE_MAELIS, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_NERETH_GUARD, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_NERETH_GUARD, -64, -64, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sHavenHutActors[] = {PERSON(SPRITE_NERETH_HAVEN_OLD_WOMAN, 72, 88, FACING_SOUTH), {SCENE_TABLE_END}};
static void Haven_Bram(void) { STORY_CALL(Haven_TalkToBram, (void))() STORY_CALL_END; }
static void Haven_Child(void) { STORY_CALL(Haven_TalkToChild, (void))() STORY_CALL_END; }
static void Haven_Letter(void) { STORY_CALL(Haven_ReadLetter, (void))() STORY_CALL_END; }
/* The boat is ready and Keres has been met: the king's steward has come to burn it. It takes a night, so never on the visit that brought the nails. */
static void Haven_Steward(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  Event_Start();
  Sound_PlaySong(MUS_NERETH_MAELIS);
  STORY_CALL(Haven_StewardAtTheBoat, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_MAELIS_SOLDIERS; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethShoreBackdrop;
    gSaveBlock.battleMusic = MUS_NERETH_MAELIS_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_HAVEN_STEWARD_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_Reedhaven, HAVEN_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Haven_StewardAfter(void) { STORY_CALL(Haven_StewardGoes, (void))() STORY_CALL_END; }
static void Haven_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_HAVEN_STEWARD_GONE) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_HAVEN_STEWARD_PENDING)) gFieldWork->raisedTrigger = HAVEN_STEWARD_AFTER;
  else if (leader->z.fixed < PIXELS(424)) gFieldWork->raisedTrigger = HAVEN_STEWARD;
}
static void Haven_Initialize(void) {
  if (gSaveBlock.entrance != HAVEN_FROM_FIGHT || gSaveBlock.sequenceResult != HAVEN_BEATEN) GameFlag_Clear(FLAG_HAVEN_STEWARD_PENDING);
  if (!GameFlag_Get(FLAG_HAVEN_DONE) || !GameFlag_Get(FLAG_GROTTO_DONE) || GameFlag_Get(FLAG_HAVEN_STEWARD_GONE)) return;
  if (gSaveBlock.entrance == 2) return; /* out of the hut: they would be behind her */
  Actor_SetPosition(ACTOR_HAVEN_BRAM, PIXELS(300), PIXELS(244)); /* he has been told to stand aside */
  Actor_SetPosition(ACTOR_HAVEN_STEWARD, PIXELS(364), PIXELS(304));
  Actor_SetPosition(ACTOR_HAVEN_SOLDIER, PIXELS(340), PIXELS(292));
  Actor_SetPosition(ACTOR_HAVEN_SOLDIER + 1, PIXELS(392), PIXELS(304));
  Task_Add(Haven_Task, TASK_PASS_FRAME - 10);
}
static const struct Trigger sHavenTriggers[] = {
    {TRIGGER_RAISED, HAVEN_STEWARD, CONDITION_ALWAYS, EVENT(Haven_Steward)}, {TRIGGER_RAISED, HAVEN_STEWARD_AFTER, CONDITION_ALWAYS, EVENT(Haven_StewardAfter)},
    OUT(1), OUT(2), TALK(ACTOR_HAVEN_BRAM, CONDITION_ALWAYS, EVENT(Haven_Bram)), TALK(ACTOR_HAVEN_CHILD, CONDITION_ALWAYS, EVENT(Haven_Child)),
    BEFORE_AFTER(HAVEN_MAN, MSGNO(MsgHavenMan), MSGNO(MsgHavenManAfter)), BEFORE_AFTER(HAVEN_COOK, MSGNO(MsgHavenCook), MSGNO(MsgHavenCookAfter)),
    TALK(HAVEN_HELPER, FLAG_HAVEN_DONE, MSGNO(MsgHavenHelper)), TALK(HAVEN_HELPER, CONDITION_ALWAYS, MSGNO(MsgHavenHelperAfter)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, EVENT(Haven_Letter)}, {TRIGGERS_END}};
static const struct Trigger sHavenHutTriggers[] = {OUT(2), BEFORE_AFTER(HAVEN_OLD_WOMAN, MSGNO(MsgHavenOldWoman), MSGNO(MsgHavenOldWomanAfter)), {TRIGGERS_END}};
