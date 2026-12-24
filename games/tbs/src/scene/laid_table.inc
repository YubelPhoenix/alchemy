/* Vaelen's hall, once, as the party leaves Bleakwatch (docs/nereth-places-and-story.md,
 * "Vaelen and Maelis, first seen"). The player sees them; the party does not.
 * Nobody is named and nothing says where it is. A long table laid for twenty,
 * a card at each place; Vaelen writes the cards. The map is drawn by
 * map_factory/laid_table.py, the two by sprites/story_people/nereth_women.py. */
#define LAID_TABLE_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_LaidTable)
enum { LAID_VAELEN = ACTOR_FIRST_PLACED, LAID_MAELIS, LAID_SCENE = 92 };
enum { LAID_WRITES = 5, LAID_LOOKS_DOWN = 6 }; /* their own movements: over a card, and at a plate */

static void Laid_Task(void) {
  if (!gFieldWork->busy && !gFieldWork->raisedTrigger && !GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS))
    gFieldWork->raisedTrigger = LAID_SCENE;
}
/* The party is not there: the leader only holds the camera over the table. */
static void Laid_Initialize(void) {
  Actor_SetSpriteColorById(ACTOR_PARTY_LEADER, SPRITE_COLOR_HIDDEN);
  Actor_SetSpriteFlags(Actor_Get(ACTOR_PARTY_LEADER), 0);
  Import_ActorSetAnimation(LAID_VAELEN, LAID_WRITES);
  Task_Add(Laid_Task, TASK_PASS_FRAME);
}
static void Laid_Walk(s32 x, s32 z) {
  Actor_WalkTo(LAID_MAELIS, x, z);
  Actor_WaitForMoveById(LAID_MAELIS);
}
static void Laid_Talk(void) {
  Event_Start();
  Event_WaitFrames(70);
  Actor_SetSpeed(LAID_MAELIS, PIXELS(1), PIXELS(1) / 2);
  Laid_Walk(152, 70);
  Laid_Walk(216, 70); /* to one side, where neither one's words hide the other */
  Actor_FaceDirection(LAID_MAELIS, FACING_WEST, 30);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenEaten); /* she knows who it is, and goes on writing */
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisStopped);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenYear);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisLetter);
  Event_WaitFrames(30);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenCorvus);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisSorry);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenWho);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisFour);
  Import_ActorSetAnimation(LAID_VAELEN, ANIM_STAND); /* the pen stops */
  Event_WaitFrames(60);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenSunburn);
  Actor_FaceDirection(LAID_VAELEN, FACING_EAST, 20);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisWeyard);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenTalk);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisSea);
  Actor_FaceDirection(LAID_VAELEN, FACING_SOUTH, 20);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenYears);
  Event_WaitFrames(20);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisTake);
  Import_ActorSetAnimation(LAID_VAELEN, LAID_WRITES);
  Event_WaitFrames(20);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenRoom);
  /* She looks along the cards, and back at her. */
  Actor_FaceDirection(LAID_MAELIS, FACING_SOUTH, 50);
  Actor_FaceDirection(LAID_MAELIS, FACING_WEST, 40);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisStill);
  Import_ActorSetAnimation(LAID_VAELEN, ANIM_STAND);
  Actor_FaceDirection(LAID_VAELEN, FACING_EAST, 20);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenPromised);
  Laid_Walk(152, 70);
  Laid_Walk(152, 88);
  Actor_FaceDirection(LAID_MAELIS, FACING_SOUTH, 10);
  Import_ActorSetAnimation(LAID_MAELIS, LAID_LOOKS_DOWN); /* at the plate */
  Event_WaitFrames(40);
  Actor_FaceDirection(LAID_VAELEN, FACING_SOUTH, 10);
  Import_ActorSetAnimation(LAID_VAELEN, LAID_WRITES);
  Event_WaitFrames(110);
  GameFlag_Clear(FLAG_LAID_TABLE_DUE);
  Event_SetExitRequest(1);
  Event_End();
}

static const struct SceneEntrance sLaidEntrances[] = {BLEAK_IN(1, 144, 100, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sLaidExits[] = {
    SCENE_EXITS(LaidTable),
    SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_BLEAKWATCH)),
    SCENE_EXITS_END,
};
static const struct ActorTemplate sLaidActors[] = {
    MERCY_PERSON(SPRITE_VAELEN, 136, 88, FACING_SOUTH),
    MERCY_PERSON(SPRITE_MAELIS, 152, 10, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct Trigger sLaidTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_RAISED, LAID_SCENE, CONDITION_ALWAYS, EVENT(Laid_Talk)},
    {TRIGGERS_END},
};
