/* The Sunken Lockworks (docs/nereth-places-and-story.md; map_factory/lockworks.py). A lock is a lift: its water stands high, level with the floor above, or low,
 * level with the floor below, and its barge with it. The six stages of the water stand beside the map, for a landing on the west side and on the east. */
#define LOCK_WIDTH 7
#define LOCK_DEPTH 9
#define LOCK_STAGES_X 50
#define LOCK_LAST_STAGE 5
#define LOCK_BARGE_WIDTH 3
#define LOCK_BARGE_DEPTH 4
struct Lock { s16 x, z, east, flag; };
static const struct Lock sLocks[] = {{26, 9, 0, FLAG_LOCK_1_LOW}, {10, 23, 1, FLAG_LOCK_2_LOW}, {35, 37, 0, FLAG_LOCK_3_LOW}};
#define LOCK_COUNT 3

enum { LOCK_BARGE = ACTOR_FIRST_PLACED, LOCK_CRATE };
enum { LOCK_CRATE_PUSHED = 90 };
#define LOCK_CRATE_X 22
#define LOCK_CRATE_Z 25
#define LOCK_PLATE_X 20
#define LOCK_PLATE_Z 30
#define LOCK_BARS_X 27
#define LOCK_BARS_Z 29
#define SQUARE(n) PIXELS((n) * 16 + 8)

/* Beside the map: a lock full and empty with its barge, for a landing west and east; under them the six stages of the water alone; under those the floor where
 * the bars stood. */
static void Lock_DrawWater(const struct Lock *lock, s32 stage) {
  MapGrid_CopyMetatileCellsRect(LOCK_STAGES_X + (stage & 1) * LOCK_WIDTH, (2 + (stage >> 1)) * LOCK_DEPTH, LOCK_WIDTH, LOCK_DEPTH, lock->x, lock->z);
}
/* What is solid stands in the grid four times over: the crate reads another part of it than the party does. */
static void Lock_CopyWalls(s32 x, s32 z, s32 width, s32 height, s32 toX, s32 toZ) {
  s32 part;
  for (part = 0; part < 4; part++) MapGrid_CopyCellAttributeRect(x, z, width, height, toX + (part & 1) * 64, toZ + (part >> 1) * 64);
}
/* What can be walked on goes with the water; on the way nothing can. */
static void Lock_Settle(const struct Lock *lock) {
  s32 x = LOCK_STAGES_X + lock->east * LOCK_WIDTH, z = GameFlag_Get(lock->flag) ? LOCK_DEPTH : 0;
  MapGrid_CopyMetatileCellsRect(x, z, LOCK_WIDTH, LOCK_DEPTH, lock->x, lock->z);
  Lock_CopyWalls(x, z, LOCK_WIDTH, LOCK_DEPTH, lock->x, lock->z);
}
static void Lock_SinkBars(void) {
  MapGrid_CopyMetatileCellsRect(LOCK_STAGES_X, 5 * LOCK_DEPTH, 1, 4, LOCK_BARS_X, LOCK_BARS_Z);
  Lock_CopyWalls(LOCK_STAGES_X, 5 * LOCK_DEPTH, 1, 4, LOCK_BARS_X, LOCK_BARS_Z);
}
static s32 Lock_IsAboard(const struct Lock *lock, s32 actorId) {
  struct Actor *actor = Actor_GetById(actorId);
  s32 x = (actor->x.fixed >> 20) - lock->x - lock->east * (LOCK_WIDTH - LOCK_BARGE_WIDTH);
  s32 z = (actor->z.fixed >> 20) - lock->z - (GameFlag_Get(lock->flag) ? LOCK_LAST_STAGE : 0);
  return x >= 0 && x < LOCK_BARGE_WIDTH && z >= 0 && z < LOCK_BARGE_DEPTH;
}
/* The barge under way is a figure of its own, behind whoever stands on it. */
static void Lock_PutBarge(const struct Lock *lock, s32 pixels) {
  struct Actor *barge = Actor_GetById(LOCK_BARGE);
  Actor_SetPosition(LOCK_BARGE, PIXELS((lock->x + lock->east * (LOCK_WIDTH - LOCK_BARGE_WIDTH)) * 16 + 24), PIXELS(lock->z * 16 + pixels));
  /* It sorts by its far end, so it lies under everybody, and is drawn from there toward us. */
  barge->y.fixed = -PIXELS(LOCK_BARGE_DEPTH * 16);
}
static void Lock_Turn(s32 index) {
  const struct Lock *lock = &sLocks[index];
  s32 down = !GameFlag_Get(lock->flag), party = Lock_IsAboard(lock, ACTOR_PARTY_LEADER), crate = Lock_IsAboard(lock, LOCK_CRATE);
  s32 gone, stage = down ? 0 : LOCK_LAST_STAGE, length = LOCK_LAST_STAGE * 16;
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER), *box = Actor_GetById(LOCK_CRATE);

  Event_Start();
  /* The third is fed from the two above it. */
  if (index == 2 && (GameFlag_Get(FLAG_LOCK_1_LOW) || GameFlag_Get(FLAG_LOCK_2_LOW))) {
    FieldMessage_Show(MsgLockDry, 1);
    Event_End();
    return;
  }
  Sound_PlaySong(down ? SE_WATER_DRAIN : SE_WATER_LEVEL);
  Lock_PutBarge(lock, down ? 0 : length);
  Event_WaitFrames(2);
  Lock_DrawWater(lock, stage);
  Event_WaitFrames(14);
  for (gone = 1; gone <= length; gone++) {
    s32 step = down ? PIXELS(1) : -PIXELS(1), reached = (down ? gone : length - gone) + 8;
    Lock_PutBarge(lock, down ? gone : length - gone);
    if (party) Actor_SetPosition(ACTOR_PARTY_LEADER, leader->x.fixed, leader->z.fixed + step);
    if (crate) Actor_SetPosition(LOCK_CRATE, box->x.fixed, box->z.fixed + step);
    if (reached >> 4 != stage) {
      stage = reached >> 4;
      Lock_DrawWater(lock, stage);
    }
    Event_WaitFrames(1);
  }
  if (down) GameFlag_Set(lock->flag);
  else GameFlag_Clear(lock->flag);
  Lock_Settle(lock);
  Event_WaitFrames(2);
  Actor_SetPosition(LOCK_BARGE, PIXELS(-64), PIXELS(-64));
  Event_WaitFrames(8);
  Event_End();
}
/* The crate has come to rest somewhere: on the plate? */
static void Lock_CrateMoved(void) {
  struct Actor *box = Actor_GetById(LOCK_CRATE);
  if (GameFlag_Get(FLAG_LOCK_BARS_DOWN) || box->x.fixed >> 20 != LOCK_PLATE_X || box->z.fixed >> 20 != LOCK_PLATE_Z) return;
  Event_Start();
  GameFlag_Set(FLAG_LOCK_BARS_DOWN);
  Sound_PlaySong(SE_STONE_GRIND);
  FieldCamera_MoveWithinMapBounds(SQUARE(LOCK_BARS_X), -1, SQUARE(LOCK_BARS_Z + 1), 1);
  Event_WaitFrames(40);
  MapGrid_SetShake(PIXELS(1), 0, Q16_ONE);
  Event_WaitFrames(24);
  Lock_SinkBars();
  Event_WaitFrames(30);
  MapGrid_SetShake(0, 0, 0);
  FieldCamera_MoveWithinMapBounds(Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed, -1, Actor_GetById(ACTOR_PARTY_LEADER)->z.fixed, 1);
  Event_WaitFrames(30);
  Event_End();
}
static const s16 sLockCrateDone[] = {FLAG_LOCK_BARS_DOWN};
static void Lock_PushCrate(void) {
  s32 (*const push)(s32, s32, const s16 *) = PushedStone_Push;
  if (push(LOCK_CRATE, 1, sLockCrateDone) >= 0) Lock_CrateMoved();
}
static void Lock_Task(void) {
  void (*const watch)(s32, s32, const s16 *, s32) = PushedStone_Watch;
  if (Actor_GetById(gSaveBlock.leaderActorId) == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  watch(LOCK_CRATE, 1, sLockCrateDone, LOCK_CRATE_PUSHED);
}
static void Lock_TurnFirst(void) { Lock_Turn(0); }
static void Lock_TurnSecond(void) { Lock_Turn(1); }
static void Lock_TurnThird(void) { Lock_Turn(2); }
/* The chain on whichever barge they stand on. */
static void Lock_PullChain(void) {
  s32 index;
  for (index = 0; index < LOCK_COUNT; index++)
    if (Lock_IsAboard(&sLocks[index], ACTOR_PARTY_LEADER)) {
      Lock_Turn(index);
      return;
    }
}
static void Lockworks_Initialize(void) {
  s32 index;
  /* From outside the works stand full, so whoever leaves can always begin again. */
  if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION) && gSaveBlock.entrance == 1)
    for (index = 0; index < LOCK_COUNT; index++) GameFlag_Clear(sLocks[index].flag);
  for (index = 0; index < LOCK_COUNT; index++) Lock_Settle(&sLocks[index]);
  Actor_GetById(LOCK_BARGE)->frozen = 1;
  Actor_GetById(LOCK_BARGE)->sprite->flags = 0; /* no shadow */
  if (GameFlag_Get(FLAG_LOCK_BARS_DOWN)) {
    Lock_SinkBars();
    Actor_SetPosition(LOCK_CRATE, SQUARE(LOCK_PLATE_X), SQUARE(LOCK_PLATE_Z));
  }
  Task_Add(Lock_Task, TASK_PASS_FRAME - 10);
}

/* The view stops where the works do: the stages of the water stand beyond. */
static const struct SceneEntrance sLockEntrances[] = {
    {1, CONDITION_ALWAYS, 312, 0, 88, FACING_SOUTH, 0, 0, 0, 800, 1024, 0}, {SCENE_TABLE_END},
};
static const u32 sLockExits[] = {SCENE_EXITS(Lockworks), SCENE_EXIT(1, LowerWorld, 1), SCENE_EXITS_END};
static const struct ActorTemplate sLockActors[] = {
    {SPRITE_LOCK_BARGE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_LOCK_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, SQUARE(LOCK_CRATE_X), 0, SQUARE(LOCK_CRATE_Z), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
#define WHEEL(n, event) {EXAMINE_TRIGGER(EXAMINE_SILENT), n, CONDITION_ALWAYS, EVENT(event)}
static const struct Trigger sLockTriggers[] = {
    OUT(1), WHEEL(40, Lock_TurnFirst), WHEEL(41, Lock_TurnFirst), WHEEL(42, Lock_TurnSecond), WHEEL(43, Lock_TurnSecond),
    WHEEL(44, Lock_TurnThird), WHEEL(45, Lock_TurnThird), WHEEL(46, Lock_PullChain),
    {PSYNERGY_ON_ACTOR(ABILITY_MOVE), LOCK_CRATE, FLAG_LOCK_BARS_DOWN, EVENT(Lock_CrateMoved)},
    {TRIGGER_RAISED, LOCK_CRATE_PUSHED, CONDITION_ALWAYS, EVENT(Lock_PushCrate)},
    {TRIGGERS_END},
};
