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

static void Lock_Draw(const struct Lock *lock, s32 stage) {
  MapGrid_CopyMetatileCellsRect(LOCK_STAGES_X + lock->east * LOCK_WIDTH, stage * LOCK_DEPTH, LOCK_WIDTH, LOCK_DEPTH, lock->x, lock->z);
}
/* What can be walked on goes with the water; between the two ends nothing can. */
static void Lock_Settle(const struct Lock *lock) {
  s32 stage = GameFlag_Get(lock->flag) ? LOCK_LAST_STAGE : 0;
  Lock_Draw(lock, stage);
  MapGrid_CopyCellAttributeRect(LOCK_STAGES_X + lock->east * LOCK_WIDTH, stage * LOCK_DEPTH, LOCK_WIDTH, LOCK_DEPTH, lock->x, lock->z);
}
static s32 Lock_PartyIsAboard(const struct Lock *lock) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 x = (leader->x.fixed >> 20) - lock->x - lock->east * (LOCK_WIDTH - LOCK_BARGE_WIDTH);
  s32 z = (leader->z.fixed >> 20) - lock->z - (GameFlag_Get(lock->flag) ? LOCK_LAST_STAGE : 0);
  return x >= 0 && x < LOCK_BARGE_WIDTH && z >= 0 && z < LOCK_BARGE_DEPTH;
}
static void Lock_Turn(s32 index) {
  const struct Lock *lock = &sLocks[index];
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 down = !GameFlag_Get(lock->flag), aboard = Lock_PartyIsAboard(lock), stage;

  Event_Start();
  /* The third is fed from the two above it. */
  if (index == 2 && (GameFlag_Get(FLAG_LOCK_1_LOW) || GameFlag_Get(FLAG_LOCK_2_LOW))) {
    FieldMessage_Show(MsgLockDry, 1);
    Event_End();
    return;
  }
  Sound_PlaySong(down ? SE_WATER_DRAIN : SE_WATER_LEVEL);
  Event_WaitFrames(16);
  for (stage = 1; stage <= LOCK_LAST_STAGE; stage++) {
    Lock_Draw(lock, down ? stage : LOCK_LAST_STAGE - stage);
    if (aboard) Actor_SetPosition(ACTOR_PARTY_LEADER, leader->x.fixed, leader->z.fixed + (down ? PIXELS(16) : -PIXELS(16)));
    Event_WaitFrames(10);
  }
  if (down) GameFlag_Set(lock->flag);
  else GameFlag_Clear(lock->flag);
  Lock_Settle(lock);
  Event_WaitFrames(10);
  Event_End();
}
static void Lock_TurnFirst(void) { Lock_Turn(0); }
static void Lock_TurnSecond(void) { Lock_Turn(1); }
static void Lock_TurnThird(void) { Lock_Turn(2); }
/* The chain on whichever barge they stand on. */
static void Lock_PullChain(void) {
  s32 index;
  for (index = 0; index < LOCK_COUNT; index++)
    if (Lock_PartyIsAboard(&sLocks[index])) {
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
}

/* The view stops where the works do: the stages of the water stand beyond. */
static const struct SceneEntrance sLockEntrances[] = {
    {1, CONDITION_ALWAYS, 312, 0, 88, FACING_SOUTH, 0, 0, 0, 800, 1024, 0}, {SCENE_TABLE_END},
};
static const u32 sLockExits[] = {SCENE_EXITS(Lockworks), SCENE_EXIT(1, LowerWorld, 1), SCENE_EXITS_END};
static const struct ActorTemplate sLockActors[] = {{SCENE_TABLE_END}};
#define WHEEL(n, event) {EXAMINE_TRIGGER(EXAMINE_SILENT), n, CONDITION_ALWAYS, EVENT(event)}
static const struct Trigger sLockTriggers[] = {
    OUT(1), WHEEL(40, Lock_TurnFirst), WHEEL(41, Lock_TurnFirst), WHEEL(42, Lock_TurnSecond), WHEEL(43, Lock_TurnSecond),
    WHEEL(44, Lock_TurnThird), WHEEL(45, Lock_TurnThird), WHEEL(46, Lock_PullChain),
    {TRIGGERS_END},
};
