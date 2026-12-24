/* The Weighhouse, behind Bleakwatch's gate: the second part of its story. Two
 * guards turn where they stand, always the same way round. Either the party
 * counts and moves while they look elsewhere, or it keeps to the dark floor
 * under Cloak. In the back room lies the ledger; with it the third guard, who
 * is on its next page, lets them in to the nine. The map is drawn by
 * map_factory/weighhouse.py. */
#include "macros.h"
#define WEIGHHOUSE_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_Weighhouse)
enum { WEIGH_GUARD, WEIGH_FLOOR_GUARD, WEIGH_WATCHERS };
enum { WEIGH_FIRST_GUARD = ACTOR_FIRST_PLACED, WEIGH_SECOND_GUARD, WEIGH_HARROW, WEIGH_PELL, WEIGH_LOW_HOUSE, WEIGH_MOTHER = WEIGH_PELL + 6 };
enum { WEIGH_OUT = 1, WEIGH_CAUGHT, WEIGH_EMPTIED, WEIGH_SPOTTED = 90 };
#define WEIGH_ASIDE_X 120
#define WEIGH_ASIDE_Z 408

/* How each looks round: {where, for how many frames}. */
static const u16 sWeighTurns[WEIGH_WATCHERS][4][2] = {
    {{FACING_WEST, 100}, {FACING_NORTH, 240}, {FACING_EAST, 90}, {FACING_NORTH, 60}},
    {{FACING_SOUTH, 100}, {FACING_WEST, 110}, {FACING_NORTH, 90}, {FACING_EAST, 90}},
};
static u16 sWeighClock[WEIGH_WATCHERS];
static u8 sWeighTurn[WEIGH_WATCHERS], sWeighSeenBy;

/* Not quite five squares ahead of a guard, and half a square past his shoulders. */
static s32 Weigh_Sees(struct Actor *guard, struct Actor *leader) {
  s32 x = (leader->x.fixed - guard->x.fixed) >> 16, z = (leader->z.fixed - guard->z.fixed) >> 16, ahead, aside;
  switch (guard->facing & 0xc000) {
  case FACING_EAST: ahead = x; aside = z; break;
  case FACING_SOUTH: ahead = z; aside = x; break;
  case FACING_WEST: ahead = -x; aside = z; break;
  default: ahead = -z; aside = x; break;
  }
  return ahead > 0 && ahead < 76 && ABS(aside) < 20;
}
static void Weigh_WatchTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 i;
  if (leader == NULL || GameFlag_Get(FLAG_WEIGH_OPEN) || GameFlag_Get(FLAG_MENU_OPEN) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || gFieldWork->raisedTrigger) return;
  for (i = 0; i < WEIGH_WATCHERS; i++) {
    struct Actor *guard = Actor_GetById(WEIGH_FIRST_GUARD + i);
    if (guard == NULL) continue;
    if (++sWeighClock[i] >= sWeighTurns[i][sWeighTurn[i]][1]) {
      sWeighClock[i] = 0;
      sWeighTurn[i] = (sWeighTurn[i] + 1) & 3;
    }
    guard->facing = sWeighTurns[i][sWeighTurn[i]][0];
    if (gSaveBlock.cloaked == 0 && Weigh_Sees(guard, leader)) {
      sWeighSeenBy = i;
      gFieldWork->raisedTrigger = WEIGH_SPOTTED;
      return;
    }
  }
}
static void Weigh_Caught(void) {
  s32 guard = WEIGH_FIRST_GUARD + sWeighSeenBy;
  Event_Start();
  Actor_FaceActor(guard, ACTOR_PARTY_LEADER, 0);
  Actor_ShowEmote(guard, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 30);
  Bleak_Say(guard, sWeighSeenBy == WEIGH_GUARD ? MsgWeighCaughtFirst : MsgWeighCaughtSecond);
  Event_SetExitRequest(WEIGH_CAUGHT);
  Event_End();
}
static void Weigh_TalkGuard(s32 which, s32 after) {
  if (!GameFlag_Get(FLAG_WEIGH_OPEN)) {
    sWeighSeenBy = which;
    Weigh_Caught();
    return;
  }
  Event_Start();
  Actor_FaceActor(WEIGH_FIRST_GUARD + which, ACTOR_PARTY_LEADER, 4);
  Bleak_Say(WEIGH_FIRST_GUARD + which, after);
  Event_End();
}
static void Weigh_TalkFirst(void) { Weigh_TalkGuard(WEIGH_GUARD, MsgWeighFirstAfter); }
static void Weigh_TalkSecond(void) { Weigh_TalkGuard(WEIGH_FLOOR_GUARD, MsgWeighSecondAfter); }

static void Weigh_Enter(void) {
  Event_Start();
  GameFlag_Set(FLAG_WEIGH_ENTERED);
  Stair_Say(ACTOR_IVAN, MsgWeighIvanCount);
  Stair_Say(ACTOR_GARET, MsgWeighGaretSeen);
  Stair_Say(ACTOR_PARTY_LEADER, MsgWeighIsaacDark);
  Event_End();
}
static void Weigh_LookScale(void) {
  Event_Start();
  Bleak_Say(-1, MsgWeighScale);
  Stair_Say(ACTOR_MIA, MsgWeighScaleMia);
  Event_End();
}
static void Weigh_ReadLedger(void) {
  Event_Start();
  Bleak_Say(-1, MsgWeighLedger);
  if (!GameFlag_Get(FLAG_WEIGH_LEDGER)) {
    Stair_Say(ACTOR_MIA, MsgWeighMiaCale);
    Bleak_Say(-1, MsgWeighLetter);
    Stair_Say(ACTOR_GARET, MsgWeighGaretNeeded);
    Stair_Say(ACTOR_MIA, MsgWeighMiaYear);
    Stair_Say(ACTOR_PARTY_LEADER, MsgWeighIsaacKept);
    Stair_Say(ACTOR_IVAN, MsgWeighIvanHarrow);
    Stair_Say(ACTOR_PARTY_LEADER, MsgWeighIsaacBook);
    GameFlag_Set(FLAG_WEIGH_LEDGER);
  }
  Event_End();
}
static void Weigh_TalkHarrow(void) {
  Event_Start();
  Actor_FaceActor(WEIGH_HARROW, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_BLEAK_TOLD)) Bleak_Say(WEIGH_HARROW, MsgAfterHarrow);
  else if (GameFlag_Get(FLAG_WEIGH_OPEN)) Bleak_Say(WEIGH_HARROW, GameFlag_Get(FLAG_WEIGH_FREED) ? MsgWeighHarrowEmpty : MsgWeighHarrowGo);
  else if (!GameFlag_Get(FLAG_WEIGH_LEDGER)) {
    Bleak_Say(WEIGH_HARROW, MsgWeighHarrow);
    Stair_Say(ACTOR_IVAN, MsgWeighIvanBack);
  } else {
    Bleak_Say(WEIGH_HARROW, MsgWeighHarrowBook);
    Stair_Say(ACTOR_PARTY_LEADER, MsgWeighIsaacName);
    Bleak_Say(WEIGH_HARROW, MsgWeighHarrowName);
    Stair_Say(ACTOR_PARTY_LEADER, MsgWeighIsaacPage);
    Event_WaitFrames(40);
    Bleak_Say(WEIGH_HARROW, MsgWeighHarrowPaid);
    GameFlag_Set(FLAG_WEIGH_OPEN);
    Actor_FaceDirection(WEIGH_FIRST_GUARD, FACING_SOUTH, 0);
    Actor_FaceDirection(WEIGH_SECOND_GUARD, FACING_SOUTH, 0);
    Actor_SetSpeed(WEIGH_HARROW, PIXELS(1), PIXELS(1));
    Actor_WalkTo(WEIGH_HARROW, 136, WEIGH_ASIDE_Z);
    Actor_WaitForMoveById(WEIGH_HARROW);
    Actor_WalkTo(WEIGH_HARROW, WEIGH_ASIDE_X, WEIGH_ASIDE_Z);
    Actor_WaitForMoveById(WEIGH_HARROW);
    Actor_FaceDirection(WEIGH_HARROW, FACING_EAST, 0);
    Event_WaitFrames(20);
    Bleak_Say(WEIGH_HARROW, MsgWeighHarrowGo);
  }
  Event_End();
}
/* The nine. The smith from Port Veylan has given up being polite. */
static void Weigh_FreeNine(void) {
  Event_Start();
  Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1));
  Actor_WalkTo(ACTOR_PARTY_LEADER, 136, 350);
  Actor_WaitForMoveById(ACTOR_PARTY_LEADER);
  Actor_FaceActor(WEIGH_PELL, ACTOR_PARTY_LEADER, 10);
  Bleak_Say(WEIGH_PELL, MsgWeighPellTide);
  Stair_Say(ACTOR_PARTY_LEADER, MsgWeighIsaacOpen);
  Bleak_Say(WEIGH_PELL, MsgWeighPellBill);
  Stair_Say(ACTOR_MIA, MsgWeighMiaBill);
  Bleak_Say(WEIGH_PELL, MsgWeighPellRope);
  Actor_FaceActor(WEIGH_LOW_HOUSE, ACTOR_PARTY_LEADER, 10);
  Bleak_Say(WEIGH_LOW_HOUSE, MsgWeighLowHouse);
  Actor_FaceActor(WEIGH_MOTHER, ACTOR_PARTY_LEADER, 10);
  Bleak_Say(WEIGH_MOTHER, MsgWeighMother);
  Bleak_Say(WEIGH_PELL, MsgWeighPellMirehaven);
  Stair_Say(ACTOR_PARTY_LEADER, MsgWeighIsaacCale);
  Bleak_Say(WEIGH_MOTHER, MsgWeighMotherCale);
  Stair_Say(ACTOR_PARTY_LEADER, MsgWeighIsaacGo);
  Bleak_Say(WEIGH_PELL, MsgWeighPellGoes);
  GameFlag_Set(FLAG_WEIGH_FREED);
  Event_SetExitRequest(WEIGH_EMPTIED);
  Event_End();
}
static void Weigh_Initialize(void) {
  s32 i;
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  for (i = 0; i < WEIGH_WATCHERS; i++) sWeighClock[i] = sWeighTurn[i] = 0;
  if (GameFlag_Get(FLAG_WEIGH_OPEN)) Actor_SetPosition(WEIGH_HARROW, PIXELS(WEIGH_ASIDE_X), PIXELS(WEIGH_ASIDE_Z));
  else Task_Add(Weigh_WatchTask, TASK_PASS_FRAME);
}

static const struct SceneEntrance sWeighEntrances[] = {
    BLEAK_IN(1, 304, 616, FACING_NORTH), BLEAK_IN(3, 136, 344, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sWeighExits[] = {
    SCENE_EXITS(Weighhouse),
    SCENE_EXIT(WEIGH_OUT, Bleakwatch, 6), SCENE_EXIT(WEIGH_CAUGHT, Weighhouse, 1), SCENE_EXIT(WEIGH_EMPTIED, Weighhouse, 3),
    SCENE_EXITS_END,
};
#define WEIGHED(sprite, x, z, facing) \
  {sprite, FLAG_WEIGH_FREED, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_PARTY, 0}
static const struct ActorTemplate sWeighActors[] = {
    {SPRITE_NERETH_SALT_WARDEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(424), 0, PIXELS(536), FACING_WEST, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_SALT_WARDEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(408), 0, PIXELS(328), FACING_SOUTH, TALK_FACING_KEEP, 0},
    MERCY_PERSON(SPRITE_NERETH_SALT_WARDEN, 136, 440, FACING_SOUTH),
    WEIGHED(SPRITE_NERETH_PELL, 136, 316, FACING_EAST),
    WEIGHED(SPRITE_NERETH_LOW_HOUSE_WOMAN, 88, 312, FACING_SOUTH),
    WEIGHED(SPRITE_NERETH_WEIGHED_MAN, 184, 316, FACING_WEST),
    WEIGHED(SPRITE_NERETH_WEIGHED_OLD_WOMAN, 168, 284, FACING_SOUTH),
    WEIGHED(SPRITE_NERETH_WEIGHED_BOY, 72, 344, FACING_EAST),
    WEIGHED(SPRITE_NERETH_WEIGHED_RAKER, 120, 282, FACING_NORTH),
    WEIGHED(SPRITE_NERETH_WEIGHED_MOTHER, 104, 344, FACING_WEST),
    WEIGHED(SPRITE_NERETH_WEIGHED_OLD_MAN, 196, 352, FACING_NORTH),
    WEIGHED(SPRITE_NERETH_WEIGHED_GIRL, 144, 280, FACING_EAST),
    {SCENE_TABLE_END},
};
static const struct Trigger sWeighTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, WEIGH_OUT},
    {TRIGGER_STEP, 60, FLAG_WEIGH_ENTERED, EVENT(Weigh_Enter)},
    {TRIGGER_STEP, 61, FLAG_WEIGH_FREED, EVENT(Weigh_FreeNine)},
    {TRIGGER_RAISED, WEIGH_SPOTTED, CONDITION_ALWAYS, EVENT(Weigh_Caught)},
    {TRIGGER_TALK, WEIGH_FIRST_GUARD, CONDITION_ALWAYS, EVENT(Weigh_TalkFirst)},
    {TRIGGER_TALK, WEIGH_SECOND_GUARD, CONDITION_ALWAYS, EVENT(Weigh_TalkSecond)},
    {TRIGGER_TALK, WEIGH_HARROW, CONDITION_ALWAYS, EVENT(Weigh_TalkHarrow)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), WEIGH_HARROW, FLAG_WEIGH_OPEN, MSGNO(MsgWeighMindHarrow)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, EVENT(Weigh_ReadLedger)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, EVENT(Weigh_LookScale)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgWeighBoots))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 43, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgWeighBarrow))},
    {TRIGGERS_END},
};
