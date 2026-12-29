/* Reedhaven (map_factory/reedhaven.py, reedhaven_room.py): a camp on the western beach, and a boat made of the houses its people left. Door 2 is the one hut.
   The scenes are field/story_reach.inc. The box of nails Bram wants stands in the Lower Quays' storehouse (Lower_Nails). */
static const struct SceneEntrance sHavenEntrances[] = {IN(1, 296, 536, FACING_NORTH), IN(2, 216, 328, FACING_SOUTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sHavenHutEntrances[] = {IN(2, 88, 136, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sHavenExits[] = {SCENE_EXITS(Reedhaven), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_REEDHAVEN)), SCENE_EXIT(2, ReedhavenHut, 2), SCENE_EXITS_END};
static const u32 sHavenHutExits[] = {SCENE_EXITS(ReedhavenHut), SCENE_EXIT(2, Reedhaven, 2), SCENE_EXITS_END};
enum { HAVEN_MAN = ACTOR_HAVEN_CHILD + 1, HAVEN_COOK, HAVEN_HELPER, HAVEN_OLD_WOMAN = ACTOR_FIRST_PLACED };
static const struct ActorTemplate sHavenActors[] = {
    PERSON(SPRITE_NERETH_BRAM, 344, 280, FACING_EAST), PERSON(SPRITE_NERETH_HAVEN_CHILD, 280, 176, FACING_NORTH), PERSON(SPRITE_NERETH_HAVEN_MAN, 356, 196, FACING_EAST),
    PERSON(SPRITE_NERETH_HAVEN_COOK, 380, 392, FACING_WEST), PERSON(SPRITE_NERETH_HAVEN_HELPER, 472, 216, FACING_WEST), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sHavenHutActors[] = {PERSON(SPRITE_NERETH_HAVEN_OLD_WOMAN, 72, 88, FACING_SOUTH), {SCENE_TABLE_END}};
static void Haven_Bram(void) { STORY_CALL(Haven_TalkToBram, (void))() STORY_CALL_END; }
static void Haven_Child(void) { STORY_CALL(Haven_TalkToChild, (void))() STORY_CALL_END; }
static void Haven_Letter(void) { STORY_CALL(Haven_ReadLetter, (void))() STORY_CALL_END; }
static const struct Trigger sHavenTriggers[] = {
    OUT(1), OUT(2), TALK(ACTOR_HAVEN_BRAM, CONDITION_ALWAYS, EVENT(Haven_Bram)), TALK(ACTOR_HAVEN_CHILD, CONDITION_ALWAYS, EVENT(Haven_Child)),
    BEFORE_AFTER(HAVEN_MAN, MSGNO(MsgHavenMan), MSGNO(MsgHavenManAfter)), BEFORE_AFTER(HAVEN_COOK, MSGNO(MsgHavenCook), MSGNO(MsgHavenCookAfter)),
    TALK(HAVEN_HELPER, FLAG_HAVEN_DONE, MSGNO(MsgHavenHelper)), TALK(HAVEN_HELPER, CONDITION_ALWAYS, MSGNO(MsgHavenHelperAfter)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, EVENT(Haven_Letter)}, {TRIGGERS_END}};
static const struct Trigger sHavenHutTriggers[] = {OUT(2), BEFORE_AFTER(HAVEN_OLD_WOMAN, MSGNO(MsgHavenOldWoman), MSGNO(MsgHavenOldWomanAfter)), {TRIGGERS_END}};
