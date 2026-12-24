/* The Rift-Scar Trench (docs/nereth-places-and-story.md; map_factory/trench.py): the hole beside Deep Berth, where Alderwatch stood. Ledges down one sheer wall,
 * a ladder between each two. The map is flat, so a ladder is climbed here from one end to the other. */
struct TrenchLadder { s16 x, top, foot; };
static const struct TrenchLadder sTrenchLadders[] = {{34, 9, 17}, {12, 19, 28}, {36, 29, 41}, {12, 44, 53}, {5, 24, 28}};
#define TRENCH_LADDER_TOP 10
#define TRENCH_LADDER_FOOT 20
#define TRENCH_CLIMB_SPEED (PIXELS(3) / 2)

static void Trench_Climb(s32 index, s32 down) {
  const struct TrenchLadder *ladder = &sTrenchLadders[index];
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 z = SQUARE(down ? ladder->top : ladder->foot), end = SQUARE(down ? ladder->foot : ladder->top);
  u8 shadow = leader->sprite->flags;
  Event_Start();
  leader->sprite->flags = 0; /* no shadow on the wall */
  Actor_SetPosition(gSaveBlock.leaderActorId, SQUARE(ladder->x), z);
  leader->facing = FACING_NORTH;
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_LEADER_CLIMB);
  while (z != end) {
    if (down) z = z + TRENCH_CLIMB_SPEED > end ? end : z + TRENCH_CLIMB_SPEED;
    else z = z - TRENCH_CLIMB_SPEED < end ? end : z - TRENCH_CLIMB_SPEED;
    Actor_SetPosition(gSaveBlock.leaderActorId, leader->x.fixed, z);
    leader->facing = FACING_NORTH;
    Event_WaitFrames(1);
  }
  leader->sprite->flags = shadow;
  leader->facing = down ? FACING_SOUTH : FACING_NORTH; /* with his back to the ladder, or it would take him again */
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_STAND);
  Event_WaitFrames(4);
  Event_End();
}
#define CLIMBS(n) \
  static void Trench_Down##n(void) { Trench_Climb(n, 1); } \
  static void Trench_Up##n(void) { Trench_Climb(n, 0); }
CLIMBS(0) CLIMBS(1) CLIMBS(2) CLIMBS(3) CLIMBS(4)

/* The view stops at the wall's end: the lamps' light stands beyond. */
static const struct SceneEntrance sTrenchEntrances[] = {
    {1, CONDITION_ALWAYS, SQUARE(30) >> 16, 0, SQUARE(7) >> 16, FACING_WEST, 0, 0, 0, 704, 1024, 0}, {SCENE_TABLE_END},
};
static const u32 sTrenchExits[] = {SCENE_EXITS(RiftScarTrench), SCENE_EXIT(1, DeepBerth, 1), SCENE_EXITS_END};
static const struct ActorTemplate sTrenchActors[] = {{SCENE_TABLE_END}};
#define LADDER(n) \
  {STEP_TRIGGER_FACING(FACING_SOUTH), TRENCH_LADDER_TOP + n, CONDITION_ALWAYS, EVENT(Trench_Down##n)}, \
  {STEP_TRIGGER_FACING(FACING_NORTH), TRENCH_LADDER_FOOT + n, CONDITION_ALWAYS, EVENT(Trench_Up##n)}
static const struct Trigger sTrenchTriggers[] = {LADDER(0), LADDER(1), LADDER(2), LADDER(3), LADDER(4), {TRIGGERS_END}};
