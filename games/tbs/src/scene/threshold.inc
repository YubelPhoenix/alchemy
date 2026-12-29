/* The Silent Threshold: the fourth part of Bleakwatch's story. A sea cave
 * whose tide answers two stones on two plates, and past it a spit of sand the
 * ebb uncovers, with stones standing round the end. Corvus has walked out
 * there with three more. The maps are drawn by map_factory/threshold.py and
 * threshold_stones.py. */
#include "graphics/palbuf.h"
#include "resource_ids.h"
#define THRESHOLD_X 5808
#define THRESHOLD_Z 3408
#define THRESHOLD_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_SilentThreshold)
#define THRESHOLD_STONES_ARE_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_ThresholdStones)
enum { THRESH_LOWER_STONE = ACTOR_FIRST_PLACED, THRESH_UPPER_STONE };
enum { THRESH_CORVUS = ACTOR_FIRST_PLACED, THRESH_FIRST_WARDEN, THRESH_SECOND_WARDEN, THRESH_MAUD, THRESH_HARROW, THRESH_RAKER, THRESH_ATROPOS, THRESH_PEOPLE_END };
enum { THRESH_PUSHED = 90, THRESH_FOLLOW, THRESH_MEET, THRESH_WON };
#define THRESH_FROM_FIGHT 9

/* The map holds the cave three times: as it stands, at low tide 32 squares to
 * the right, and at high tide in the corner no layer uses. Its two layers of
 * pictures lie 64 squares apart. */
static void Thresh_ShowTide(void) {
  s32 low = GameFlag_Get(FLAG_THRESH_EBB) && !GameFlag_Get(FLAG_THRESH_FLOOD);
  if (low) {
    MapGrid_CopyCells(32, 0, 28, 60, 0, 0);
    MapGrid_CopyCells(96, 0, 28, 60, 64, 0);
  } else {
    MapGrid_CopyCells(64, 60, 28, 60, 0, 0);
    MapGrid_CopyCells(96, 60, 28, 60, 64, 0);
    if (GameFlag_Get(FLAG_THRESH_FLOOD)) MapGrid_CopyCells(60, 40, 3, 6, 12, 40); /* driftwood, jammed across the lower channel */
  }
}
/* The sea goes out, or comes back, behind the dark. */
static void Thresh_TurnTide(s32 sound) {
  Sound_PlaySong(SE_STONE_GRIND);
  Event_WaitFrames(40);
  Sound_PlaySong(sound);
  MapGrid_SetShake(PIXELS(2), 0, Q16_ONE);
  Event_WaitFrames(50);
  PaletteFade_SetTarget(RGB(0, 0, 0), PALETTES_ALL);
  PaletteFade_StartInterpolation(24);
  Event_WaitFrames(26);
  Thresh_ShowTide();
  Event_WaitFrames(40);
  MapGrid_SetShake(0, 0, 0);
  PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolation(40);
  Event_WaitFrames(50);
}
/* A stone has come to rest: is it on its plate? */
static void Thresh_StoneMoved(void) {
  struct Actor *lower = Actor_GetById(THRESH_LOWER_STONE), *upper = Actor_GetById(THRESH_UPPER_STONE);
  if (lower && !GameFlag_Get(FLAG_THRESH_EBB) && lower->z.fixed >> 20 == 47) {
    Event_Start();
    GameFlag_Set(FLAG_THRESH_EBB);
    Thresh_TurnTide(SE_WATER_DRAIN);
    Stair_Say(ACTOR_GARET, MsgThreshGaretSea);
    Stair_Say(ACTOR_IVAN, MsgThreshIvanPlate);
    Event_End();
  } else if (upper && !GameFlag_Get(FLAG_THRESH_FLOOD) && upper->z.fixed >> 20 == 27) {
    Event_Start();
    GameFlag_Set(FLAG_THRESH_FLOOD);
    Thresh_TurnTide(SE_WATER_LEVEL);
    Stair_Say(ACTOR_MIA, MsgThreshMiaRaft);
    Event_End();
  }
}
static const s16 sThreshStoneDone[] = {FLAG_THRESH_EBB, FLAG_THRESH_FLOOD};
static void Thresh_PushStone(void) {
  s32 (*const push)(s32, s32, const s16 *) = PushedStone_Push;
  if (push(THRESH_LOWER_STONE, 2, sThreshStoneDone) >= 0) Thresh_StoneMoved();
}
static void Thresh_CaveTask(void) {
  void (*const watch)(s32, s32, const s16 *, s32) = PushedStone_Watch;
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_WEIGH_FREED) && !GameFlag_Get(FLAG_THRESH_FOLLOWED) && leader->z.fixed < PIXELS(56 * 16)) {
    gFieldWork->raisedTrigger = THRESH_FOLLOW;
    return;
  }
  watch(THRESH_LOWER_STONE, 2, sThreshStoneDone, THRESH_PUSHED);
}
/* From here until it is over, neither Corvus nor Maud is in Bleakwatch. */
static void Thresh_Follow(void) {
  Event_Start();
  GameFlag_Set(FLAG_THRESH_FOLLOWED);
  GameFlag_Set(FLAG_THRESH_AWAY);
  Stair_Say(ACTOR_IVAN, MsgThreshIvanPrints);
  Stair_Say(ACTOR_GARET, MsgThreshGaretFour);
  Stair_Say(ACTOR_PARTY_LEADER, MsgThreshIsaacCorvus);
  Event_End();
}

static void Thresh_AtroposGoes(void) {
  Event_PlaySong(SE_WARP);
  Actor_ConfigureSpriteColor(THRESH_ATROPOS, SPRITE_COLOR_BLUE_TINT);
  Event_WaitFrames(16);
  Actor_ConfigureSpriteColor(THRESH_ATROPOS, SPRITE_COLOR_WHITE);
  Event_WaitFrames(4);
  Actor_ConfigureSpriteColor(THRESH_ATROPOS, SPRITE_COLOR_HIDDEN);
  Actor_SetPosition(THRESH_ATROPOS, PIXELS(-32), PIXELS(256));
}
/* She takes no notice of the party unless they have fought: their meeting in
 * Harmel's chapel, if it comes later, is still the first. */
static void Thresh_Meet(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  s32 i;
  Event_Start();
  if (!GameFlag_Get(FLAG_THRESH_MET)) {
    FieldCamera_MoveWithinMapBounds(PIXELS(312), -1, PIXELS(324), 1);
    FieldCamera_WaitForArrival();
    Bleak_Say(THRESH_ATROPOS, MsgThreshAtroposThree);
    Bleak_Say(THRESH_CORVUS, MsgThreshCorvusSide);
    Bleak_Say(THRESH_ATROPOS, MsgThreshAtroposYear);
    Actor_FaceActor(THRESH_MAUD, THRESH_CORVUS, 6);
    Bleak_Say(THRESH_MAUD, MsgThreshMaudYear);
    Bleak_Say(THRESH_CORVUS, MsgThreshCorvusNotNow);
    Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1));
    Actor_WalkTo(ACTOR_PARTY_LEADER, 312, 376);
    Actor_WaitForMoveById(ACTOR_PARTY_LEADER);
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
    Actor_ShowEmote(THRESH_ATROPOS, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 30);
    Bleak_Say(THRESH_ATROPOS, GameFlag_Get(FLAG_DARK_ATROPOS_BEATEN) ? MsgThreshAtroposAgain : MsgThreshAtroposFollowed);
    Thresh_AtroposGoes();
    Event_WaitFrames(40);
    for (i = THRESH_CORVUS; i < THRESH_ATROPOS; i++) Actor_FaceActor(i, ACTOR_PARTY_LEADER, 0);
    Event_WaitFrames(20);
    Bleak_Say(THRESH_CORVUS, MsgThreshCorvusBook);
    Stair_Say(ACTOR_MIA, MsgThreshMiaGrain);
    Bleak_Say(THRESH_CORVUS, MsgThreshCorvusBoats);
    Stair_Say(ACTOR_PARTY_LEADER, MsgThreshIsaacLetter);
    Bleak_Say(THRESH_CORVUS, MsgThreshCorvusWeyard);
    Bleak_Say(THRESH_HARROW, MsgThreshHarrowPaid);
    Bleak_Say(THRESH_CORVUS, MsgThreshCorvusHarrow);
    Bleak_Say(THRESH_MAUD, MsgThreshMaudCale);
    Event_WaitFrames(50);
    Bleak_Say(THRESH_CORVUS, MsgThreshCorvusSacks);
    Stair_Say(ACTOR_PARTY_LEADER, MsgThreshIsaacGo);
    GameFlag_Set(FLAG_THRESH_MET);
  }
  Bleak_Say(THRESH_CORVUS, MsgThreshCorvusWardens);
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_CORVUS; /* a room's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethShoreBackdrop;
    gSaveBlock.battleMusic = MUS_NERETH_BOSS;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_THRESH_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_ThresholdStones, THRESH_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Thresh_Won(void) {
  s32 i;
  Event_Start();
  GameFlag_Clear(FLAG_THRESH_PENDING);
  GameFlag_Set(FLAG_THRESH_WON);
  FieldCamera_MoveWithinMapBounds(PIXELS(312), -1, PIXELS(330), 1);
  FieldCamera_WaitForArrival();
  for (i = THRESH_CORVUS; i < THRESH_ATROPOS; i++) Actor_FaceActor(i, i < THRESH_MAUD ? ACTOR_PARTY_LEADER : THRESH_CORVUS, 0);
  Bleak_Say(THRESH_RAKER, MsgThreshRakerWater);
  Bleak_Say(THRESH_CORVUS, MsgThreshCorvusLeave);
  Actor_SetSpeed(THRESH_MAUD, PIXELS(1), PIXELS(1));
  Actor_WalkTo(THRESH_MAUD, 296, 322);
  Actor_WaitForMoveById(THRESH_MAUD);
  Actor_FaceActor(THRESH_MAUD, THRESH_CORVUS, 0);
  Bleak_Say(THRESH_MAUD, MsgThreshMaudUp);
  Bleak_Say(THRESH_CORVUS, MsgThreshCorvusWhat);
  Bleak_Say(THRESH_MAUD, MsgThreshMaudTell);
  Event_WaitFrames(40);
  Actor_FaceActor(THRESH_MAUD, ACTOR_PARTY_LEADER, 0);
  Bleak_Say(THRESH_MAUD, MsgThreshMaudFind);
  Stair_Say(ACTOR_PARTY_LEADER, MsgThreshIsaacNotYet);
  if (GameFlag_Get(FLAG_DARK_ATROPOS_BEATEN)) Stair_Say(ACTOR_GARET, MsgThreshGaretCounting);
  else {
    Stair_Say(ACTOR_GARET, MsgThreshGaretMenardi);
    Stair_Say(ACTOR_IVAN, MsgThreshIvanMenardi);
  }
  Stair_Say(ACTOR_PARTY_LEADER, MsgThreshIsaacSand);
  GameFlag_Set(FLAG_BLEAK_GATHERED);
  Event_SetExitRequest(3);
  Event_End();
}
static void Thresh_StonesTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger || gFieldWork->busy) return;
  if (GameFlag_Get(FLAG_THRESH_PENDING)) gFieldWork->raisedTrigger = THRESH_WON;
  else if (leader->z.fixed < PIXELS(27 * 16)) gFieldWork->raisedTrigger = THRESH_MEET;
}
static void Thresh_Initialize(void) {
  s32 i;
  if (THRESHOLD_STONES_ARE_HERE) {
    GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
    if (gSaveBlock.entrance != THRESH_FROM_FIGHT || (gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99)) GameFlag_Clear(FLAG_THRESH_PENDING);
    if (GameFlag_Get(FLAG_THRESH_MET)) Actor_SetPosition(THRESH_ATROPOS, PIXELS(-32), PIXELS(256));
    if (GameFlag_Get(FLAG_THRESH_FOLLOWED) && !GameFlag_Get(FLAG_THRESH_WON)) Task_Add(Thresh_StonesTask, TASK_PASS_FRAME);
    else for (i = THRESH_CORVUS; i < THRESH_PEOPLE_END; i++) Actor_SetPosition(i, PIXELS(-32), PIXELS(256));
    return;
  }
  Thresh_ShowTide();
  if (GameFlag_Get(FLAG_THRESH_EBB)) Actor_SetPosition(THRESH_LOWER_STONE, PIXELS(8 * 16 + 8), PIXELS(47 * 16 + 8));
  if (GameFlag_Get(FLAG_THRESH_FLOOD)) Actor_SetPosition(THRESH_UPPER_STONE, PIXELS(5 * 16 + 8), PIXELS(27 * 16 + 8));
  Task_Add(Thresh_CaveTask, TASK_PASS_FRAME - 10);
}

static const struct SceneEntrance sThreshEntrances[] = {
    BLEAK_IN(1, 216, 936, FACING_NORTH), BLEAK_IN(2, 328, 88, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sThreshExits[] = {
    SCENE_EXITS(SilentThreshold),
    SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_THRESHOLD)), SCENE_EXIT(2, ThresholdStones, 1),
    SCENE_EXITS_END,
};
static const struct ActorTemplate sThreshActors[] = {
    {SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(8 * 16 + 8), 0, PIXELS(50 * 16 + 8), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(5 * 16 + 8), 0, PIXELS(19 * 16 + 8), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
static const struct Trigger sThreshTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2},
    {TRIGGER_RAISED, THRESH_PUSHED, CONDITION_ALWAYS, EVENT(Thresh_PushStone)},
    {TRIGGER_RAISED, THRESH_FOLLOW, CONDITION_ALWAYS, EVENT(Thresh_Follow)},
    {PSYNERGY_ON_ACTOR(ABILITY_MOVE), THRESH_LOWER_STONE, FLAG_THRESH_EBB, EVENT(Thresh_StoneMoved)},
    {PSYNERGY_ON_ACTOR(ABILITY_MOVE), THRESH_UPPER_STONE, FLAG_THRESH_FLOOD, EVENT(Thresh_StoneMoved)},
    {TRIGGER_TALK, THRESH_LOWER_STONE, CONDITION_ALWAYS, MSGNO(MsgThreshStone)},
    {TRIGGER_TALK, THRESH_UPPER_STONE, CONDITION_ALWAYS, MSGNO(MsgThreshStone)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, FLAG_THRESH_CRATE, FIND_ITEM(ITEM_WATER_OF_LIFE)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, IF_FLAG_SET(FLAG_THRESH_CRATE), FIND_MESSAGE(MSGNO(MsgThreshCrate))},
    {TRIGGERS_END},
};

static const struct SceneEntrance sThreshStonesEntrances[] = {
    BLEAK_IN(1, 312, 632, FACING_NORTH), BLEAK_IN(THRESH_FROM_FIGHT, 312, 376, FACING_NORTH), {SCENE_TABLE_END},
};
static const u32 sThreshStonesExits[] = {
    SCENE_EXITS(ThresholdStones),
    SCENE_EXIT(1, SilentThreshold, 2), SCENE_EXIT(3, Bleakwatch, 7),
    SCENE_EXITS_END,
};
static const struct ActorTemplate sThreshStonesActors[] = {
    MERCY_PERSON(SPRITE_NERETH_CORVUS, 312, 304, FACING_NORTH),
    MERCY_PERSON(SPRITE_NERETH_SALT_WARDEN, 256, 316, FACING_EAST),
    MERCY_PERSON(SPRITE_NERETH_SALT_WARDEN, 368, 320, FACING_WEST),
    MERCY_PERSON(SPRITE_NERETH_MAUD, 276, 336, FACING_NORTH),
    MERCY_PERSON(SPRITE_NERETH_HARROW_MOTHER, 344, 340, FACING_NORTH),
    MERCY_PERSON(SPRITE_NERETH_RAKER, 232, 344, FACING_WEST),
    MERCY_PERSON(SPRITE_MENARDI_ATROPOS, 312, 256, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct Trigger sThreshStonesTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_RAISED, THRESH_MEET, CONDITION_ALWAYS, EVENT(Thresh_Meet)},
    {TRIGGER_RAISED, THRESH_WON, CONDITION_ALWAYS, EVENT(Thresh_Won)},
    {TRIGGERS_END},
};
