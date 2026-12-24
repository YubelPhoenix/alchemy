/* Vaelen's hall, once, as the party leaves Bleakwatch (docs/nereth-places-and-story.md,
 * "Vaelen and Maelis, first seen"). The player sees them; the party does not.
 * Nobody is named and nothing says where it is. A long table laid for six and no more,
 * a card at each place; Vaelen writes the cards. The map is drawn by
 * map_factory/laid_table.py, the two by sprites/story_people/nereth_women.py. */
#define LAID_TABLE_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_LaidTable)
enum { LAID_VAELEN = ACTOR_FIRST_PLACED, LAID_MAELIS, LAID_SCENE = 92 };
enum { LAID_WRITES = 5, LAID_LOOKS_DOWN = 6 }; /* their own movements: over a card, and at a plate */
/* Seated: drawn over the chair, which is on the floor's layer, and behind the table, which hides the rest of them. */
enum { LAID_HER_SEAT = 144, LAID_NEXT_SEAT = 192, LAID_SEATS_Z = 115, LAID_BEHIND_TABLE = 3 };

static void Laid_Sit(s32 actor, s32 x) {
  Actor_SetPosition(actor, PIXELS(x), PIXELS(LAID_SEATS_Z));
  Actor_SetSpriteFlags(Actor_Get(actor), 0);
  Actor_SetSpritePriority(actor, LAID_BEHIND_TABLE);
}
static void Laid_Task(void) {
  if (!gFieldWork->busy && !gFieldWork->raisedTrigger && !GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS))
    gFieldWork->raisedTrigger = LAID_SCENE;
}
/* The party is not there: the leader only holds the camera over the table. */
static void Laid_Initialize(void) {
  Actor_SetSpriteColorById(ACTOR_PARTY_LEADER, SPRITE_COLOR_HIDDEN);
  Actor_SetSpriteFlags(Actor_Get(ACTOR_PARTY_LEADER), 0);
  /* Unseen, but it still counts where sprites overlap: in front, it would lift theirs over the table. */
  Actor_SetSpritePriority(ACTOR_PARTY_LEADER, LAID_BEHIND_TABLE);
  Laid_Sit(LAID_VAELEN, LAID_HER_SEAT);
  Import_ActorSetAnimation(LAID_VAELEN, LAID_WRITES);
  Task_Add(Laid_Task, TASK_PASS_FRAME);
}
static void Laid_Walk(s32 x, s32 z) {
  Actor_WalkTo(LAID_MAELIS, x, z);
  Actor_WaitForMoveById(LAID_MAELIS);
}
static void Laid_Talk(void) {
  s32 z;
  Event_Start();
  Event_WaitFrames(70);
  Actor_SetSpeed(LAID_MAELIS, PIXELS(1), PIXELS(1) / 2);
  Laid_Walk(152, 74);
  Laid_Walk(217, 74); /* to one side, where neither one's words hide the other */
  Actor_FaceDirection(LAID_MAELIS, FACING_WEST, 30);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenEaten);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisStopped);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenYear);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisLetter);
  Import_ActorSetAnimation(LAID_VAELEN, ANIM_STAND); /* the only thing yet that makes her stop */
  Actor_FaceDirection(LAID_VAELEN, FACING_EAST, 20);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenName);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisNobody);
  Actor_FaceDirection(LAID_VAELEN, FACING_SOUTH, 20);
  Import_ActorSetAnimation(LAID_VAELEN, LAID_WRITES);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenWho);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisFour);
  Import_ActorSetAnimation(LAID_VAELEN, ANIM_STAND); /* the pen stops */
  Event_WaitFrames(60);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenSunburn);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisWeyard);
  Actor_FaceDirection(LAID_VAELEN, FACING_EAST, 20);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenWay);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisBring);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenCome);
  Actor_FaceDirection(LAID_VAELEN, FACING_SOUTH, 20);
  Import_ActorSetAnimation(LAID_VAELEN, LAID_WRITES);
  Event_WaitFrames(30);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisSea);
  Event_WaitFrames(10); /* she doesn't look up */
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenDrown);
  Event_WaitFrames(50);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisTake);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenLied);
  Event_WaitFrames(20);
  /* She looks along the cards, and back at her. */
  Actor_FaceDirection(LAID_MAELIS, FACING_SOUTH, 50);
  Actor_FaceDirection(LAID_MAELIS, FACING_WEST, 40);
  Bleak_Say(LAID_MAELIS, MsgLaidMaelisStill);
  Import_ActorSetAnimation(LAID_VAELEN, ANIM_STAND);
  Actor_FaceDirection(LAID_VAELEN, FACING_EAST, 20);
  Bleak_Say(LAID_VAELEN, MsgLaidVaelenObey);
  /* Down past the end chair, in between it and the table, and into it. */
  Laid_Walk(217, 105);
  Laid_Walk(LAID_NEXT_SEAT, 105);
  Actor_FaceDirection(LAID_MAELIS, FACING_SOUTH, 14);
  Actor_SetSpriteFlags(Actor_Get(LAID_MAELIS), 0);
  Actor_SetSpritePriority(LAID_MAELIS, LAID_BEHIND_TABLE);
  for (z = 106; z <= LAID_SEATS_Z; z++) {
    Actor_SetPosition(LAID_MAELIS, PIXELS(LAID_NEXT_SEAT), PIXELS(z));
    Event_WaitFrames(2);
  }
  Event_WaitFrames(50);
  Import_ActorSetAnimation(LAID_MAELIS, LAID_LOOKS_DOWN); /* at the plate */
  Event_WaitFrames(30);
  Actor_FaceDirection(LAID_VAELEN, FACING_SOUTH, 10);
  Import_ActorSetAnimation(LAID_VAELEN, LAID_WRITES);
  Event_WaitFrames(130);
  GameFlag_Clear(FLAG_LAID_TABLE_DUE);
  Event_SetExitRequest(1);
  Event_End();
}

static const struct SceneEntrance sLaidEntrances[] = {BLEAK_IN(1, 144, 116, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sLaidExits[] = {
    SCENE_EXITS(LaidTable),
    SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_BLEAKWATCH)),
    SCENE_EXITS_END,
};
static const struct ActorTemplate sLaidActors[] = {
    MERCY_PERSON(SPRITE_VAELEN, 144, 115, FACING_SOUTH),
    MERCY_PERSON(SPRITE_MAELIS, 152, 10, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct Trigger sLaidTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_RAISED, LAID_SCENE, CONDITION_ALWAYS, EVENT(Laid_Talk)},
    {TRIGGERS_END},
};
