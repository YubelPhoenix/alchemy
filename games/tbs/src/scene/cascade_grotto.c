/// @file
/// The Cascade Grotto (docs/nereth-places-and-story.md, docs/namaris-story.md):
/// ledges in a cave with water falling across them, and the rope bridge at the
/// end. Whirlwind blows a fall aside, and it comes back. The great fall in the
/// far cave is made of the two above it, and is gone only while both of them
/// are. map_factory/grotto_plan.py has the plan and walks it with a clock.
/// The scenes are field/story_reach.inc.
#include "event_layer.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "game.h"
#include "field.h"
#include "ashfall_lower_world.h"
#include "sprite_ids.h"
#include "ability_ids.h"
#include "text/msg_ids.h"
#include "story_scenes.h"
#include "save_block.h"
#include "task.h"
#include "songs.h"
#include "script_operands.h"
#include "item_ids.h"
#include "djinn_ids.h"
#include "resource_ids.h"
#include "heart_campaign.h"

struct GrottoFall { u8 left, top, floor, floorRows, foot; u16 stays; };
#include "grotto_plan.inc"
#define SCENE_IS(name) ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_##name)
#define ON_BRIDGE SCENE_IS(RopeBridge)
#define CENTRE(n) PIXELS((n) * 16 + 8)
#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define OUT(n) {TRIGGER_EXIT, n, CONDITION_ALWAYS, n}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
enum { GROTTO_HOAR = ACTOR_FIRST_PLACED };
enum { GROTTO_SWEPT = 90, GROTTO_HER, BRIDGE_KERES, BRIDGE_WON };
/* 1 is the way in. 2 to 4 are the feet of the passages, 5 to 7 the same passages' mouths, behind their falls, and 8 the mouth behind the great one. */
enum { GROTTO_BACK_FIRST = 5, GROTTO_BACK_LEDGE, GROTTO_BACK_EAST, GROTTO_BACK_HEAVY };
#define BRIDGE_FROM_FIGHT 2
#define FALL_WIDE 3
/* The falls' own layer lies right of the ground's. A copy of it stands under it, and its squares carry what stops you; the ground at PLAIN is bare. */
#define LAYER 64
#define COPY 64
#define BLANK_X (LAYER + 28)
#define PLAIN_X 30
#define PLAIN_Z 57
#define COMES_DOWN 5 /* frames a row */
#define HEARD_FIRST 90

static s16 sLeft[FALL_COUNT]; /* frames until it comes back */
static s8 sShown[FALL_COUNT]; /* how many of its rows are drawn */
static s8 sNarrow;            /* which side of the great fall is missing: 1 the west one's, 2 the east one's */
static s8 sCaught;
static u8 sTicks;

static void Fall_Row(s32 fall, s32 z, s32 shown) {
  s32 x = sGrottoFalls[fall].left;
  if (shown) MapGrid_CopyMetatileCellsRect(LAYER + x, COPY + z, FALL_WIDE, 1, LAYER + x, z);
  else MapGrid_CopyMetatileCellsRect(BLANK_X, 0, FALL_WIDE, 1, LAYER + x, z);
}
static void Fall_Solid(s32 fall, s32 solid) {
  const struct GrottoFall *it = &sGrottoFalls[fall];
  s32 i, z;
  for (z = it->floor; z < it->floor + it->floorRows; z++)
    for (i = 0; i < FALL_WIDE; i++) {
      if (solid) MapGrid_CopyCellAttributeRect(LAYER + it->left + i, COPY + z, 1, 1, it->left + i, z);
      else MapGrid_CopyCellAttributeRect(PLAIN_X, PLAIN_Z, 1, 1, it->left + i, z);
    }
}
static s32 Fall_Rows(s32 fall) { return sGrottoFalls[fall].foot - sGrottoFalls[fall].top + 1; }
static s32 Fall_IsAway(s32 fall) {
  if (sLeft[fall] > 0) return 1;
  return fall == FALL_HEAVY && sLeft[FALL_WEST] > 0 && sLeft[FALL_EAST] > 0;
}
/* All at once, as a room is entered. */
static void Fall_Open(s32 fall, s32 frames) {
  s32 z;
  sLeft[fall] = frames;
  for (z = 1; z < Fall_Rows(fall); z++) Fall_Row(fall, sGrottoFalls[fall].top + z, 0);
  sShown[fall] = 1;
  Fall_Solid(fall, 0);
}
/* The great fall thins on the side that has lost its water. */
static void Fall_Thin(void) {
  s32 side = sLeft[FALL_WEST] > 0 ? 1 : sLeft[FALL_EAST] > 0 ? 2 : 0, z;
  const struct GrottoFall *it = &sGrottoFalls[FALL_HEAVY];
  if (Fall_IsAway(FALL_HEAVY) || sShown[FALL_HEAVY] < Fall_Rows(FALL_HEAVY) || side == sNarrow) return;
  sNarrow = side;
  for (z = it->top; z <= it->foot; z++) Fall_Row(FALL_HEAVY, z, 1);
  if (side) MapGrid_CopyMetatileCellsRect(BLANK_X, 0, 1, it->foot - it->top + 1, LAYER + it->left + (side == 1 ? 0 : 2), it->top);
}
/* Is the leader under it? */
static s32 Fall_IsOver(s32 fall) {
  const struct GrottoFall *it = &sGrottoFalls[fall];
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 x = leader->x.fixed >> 20, z = leader->z.fixed >> 20;
  return x >= it->left && x < it->left + FALL_WIDE && z >= it->floor && z < it->floor + it->floorRows;
}
/* A row up or a row down, whichever it is doing. The wind takes it up much faster than it falls. */
static void Fall_Move(s32 fall) {
  s32 rows = Fall_Rows(fall), top = sGrottoFalls[fall].top;
  if (Fall_IsAway(fall)) {
    if (sShown[fall] > 1) {
      Fall_Row(fall, top + --sShown[fall], 0);
      if (sShown[fall] == 1) Fall_Solid(fall, 0);
    }
    return;
  }
  if (sShown[fall] >= rows) return;
  if (sShown[fall] == 1) {
    Sound_PlaySong(SE_WATER_DRAIN);
    if (fall == FALL_HEAVY) sNarrow = 0;
  }
  if (gFieldWork->raisedTrigger == 0 && top + sShown[fall] == sGrottoFalls[fall].floor) {
    if (Fall_IsOver(fall)) {
      sCaught = fall;
      gFieldWork->raisedTrigger = GROTTO_SWEPT; /* the ground stands up only once nobody is on it */
    } else Fall_Solid(fall, 1);
  }
  Fall_Row(fall, top + sShown[fall]++, 1);
}
/* It sets them down beside it, on the side they are nearest to; or in front, where there is no beside. */
static void Grotto_Swept(void) {
  const struct GrottoFall *it = &sGrottoFalls[sCaught];
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 x = leader->x.fixed, z = leader->z.fixed, toX = x, toZ = z, i;
  Event_Start();
  Sound_PlaySong(SE_SPLASH);
  MapGrid_SetShake(PIXELS(1), 0, Q16_ONE);
  Actor_ConfigureSpriteColor(gSaveBlock.leaderActorId, SPRITE_COLOR_WHITE);
  if (it->floorRows == 1) toZ = CENTRE(it->floor + 1) + PIXELS(2);
  else toX = x < CENTRE(it->left + 1) ? CENTRE(it->left - 1) : CENTRE(it->left + FALL_WIDE);
  for (i = 1; i <= 12; i++) {
    Actor_SetPosition(gSaveBlock.leaderActorId, x + (toX - x) / 12 * i, z + (toZ - z) / 12 * i);
    if (i == 4) Actor_ConfigureSpriteColor(gSaveBlock.leaderActorId, SPRITE_COLOR_NORMAL);
    Event_WaitFrames(1);
  }
  Actor_SetPosition(gSaveBlock.leaderActorId, toX, toZ);
  MapGrid_SetShake(0, 0, 0);
  Fall_Solid(sCaught, 1);
  while (sShown[sCaught] < Fall_Rows(sCaught)) {
    Fall_Row(sCaught, it->top + sShown[sCaught]++, 1);
    Event_WaitFrames(2);
  }
  Event_WaitFrames(20);
  Event_End();
}
static void Grotto_Blow(s32 fall) {
  sLeft[fall] = sGrottoFalls[fall].stays;
  Sound_PlaySong(SE_WHOOSH);
}
static void Grotto_BlowFirst(void) { Grotto_Blow(FALL_FIRST); }
static void Grotto_BlowLedge(void) { Grotto_Blow(FALL_LEDGE); }
static void Grotto_BlowWest(void) { Grotto_Blow(FALL_WEST); }
static void Grotto_BlowEast(void) { Grotto_Blow(FALL_EAST); }
/* It parts a little, and that is all. */
static void Grotto_BlowHeavy(void) {
  const struct GrottoFall *it = &sGrottoFalls[FALL_HEAVY];
  Event_Start();
  Sound_PlaySong(SE_WHOOSH);
  MapGrid_CopyMetatileCellsRect(BLANK_X, 0, 1, 3, LAYER + it->left + 1, it->foot - 2);
  Event_WaitFrames(24);
  sNarrow = -1; /* drawn again, as wide as it is */
  Sound_PlaySong(SE_SPLASH_SMALL);
  Fall_Thin();
  Event_WaitFrames(20);
  if (!GameFlag_Get(FLAG_GROTTO_HEAVY)) {
    GameFlag_Set(FLAG_GROTTO_HEAVY);
    STORY_CALL(Grotto_IvanTooHeavy, (void))() STORY_CALL_END;
  }
  Event_End();
}
static void Grotto_See(void) { STORY_CALL(Grotto_AcrossTheWater, (void))() STORY_CALL_END; }
static void Grotto_HoarJoins(void) { Djinn_JoinParty(GROTTO_HOAR, ELEMENT_MERCURY, DJINNI_INDEX(DJINNI_HOAR)); }
static void Grotto_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 i, away = 0, falls;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (!GameFlag_Get(FLAG_GROTTO_SEEN) && leader->z.fixed < PIXELS(908) && leader->z.fixed > PIXELS(760)) {
    gFieldWork->raisedTrigger = GROTTO_HER;
    return;
  }
  falls = ++sTicks % COMES_DOWN == 0;
  for (i = 0; i < FALL_COUNT; i++) {
    if (sLeft[i] > 0 && --sLeft[i] == HEARD_FIRST) Sound_PlaySong(SE_WATER_LEVEL); /* it can be heard before it comes */
    if (sLeft[i] > 0) away = 1;
    if (Fall_IsAway(i) || falls) Fall_Move(i);
  }
  Fall_Thin();
  if (away) GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA); /* nothing comes at them while the water is on its way back */
  else GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA);
}
static void Grotto_Initialize(void) {
  s32 i;
  for (i = 0; i < FALL_COUNT; i++) {
    sLeft[i] = 0;
    sShown[i] = Fall_Rows(i);
  }
  sNarrow = 0;
  sTicks = 0;
  switch (gSaveBlock.entrance) { /* out of a mouth, with the wind behind them */
  case GROTTO_BACK_FIRST: Fall_Open(FALL_FIRST, 60); break;
  case GROTTO_BACK_LEDGE: Fall_Open(FALL_LEDGE, sGrottoFalls[FALL_LEDGE].stays); break;
  case GROTTO_BACK_EAST: Fall_Open(FALL_EAST, sGrottoFalls[FALL_EAST].stays); break;
  case GROTTO_BACK_HEAVY: Fall_Open(FALL_HEAVY, 60); break;
  }
  GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA);
  Task_Add(Grotto_Task, TASK_PASS_FRAME - 10);
}

/* ---- The rope bridge. Keres takes people over it, and tonight she means to cut it before the last of them is across. */
static void Bridge_Fight(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  Event_Start();
  STORY_CALL(Grotto_AtTheBridge, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_KERES;
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethSeaCaveBackdrop;
    gSaveBlock.battleMusic = MUS_NAMARIS_FOUR_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_GROTTO_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_RopeBridge, BRIDGE_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Bridge_Won(void) { STORY_CALL(Grotto_LeaveItUp, (void))() STORY_CALL_END; }
static void Bridge_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_GROTTO_DONE) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_GROTTO_PENDING)) gFieldWork->raisedTrigger = BRIDGE_WON;
  else if (leader->z.fixed < PIXELS(496)) gFieldWork->raisedTrigger = BRIDGE_KERES;
}
static void Bridge_Initialize(void) {
  s32 i;
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (gSaveBlock.entrance != BRIDGE_FROM_FIGHT || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_GROTTO_PENDING); /* the result counts the beaten */
  if (GameFlag_Get(FLAG_GROTTO_DONE))
    for (i = ACTOR_BRIDGE_KERES; i <= ACTOR_BRIDGE_MAN; i++) Actor_SetPosition(i, PIXELS(-64), PIXELS(-64));
  else Task_Add(Bridge_Task, TASK_PASS_FRAME - 10);
}
s32 CascadeGrotto_Initialize(void) {
  if (ON_BRIDGE) Bridge_Initialize();
  else Grotto_Initialize();
  return 0;
}

static const struct SceneEntrance sGrottoEntrances[] = {
    IN(1, 512, 984, FACING_NORTH), IN(2, 88, 456, FACING_NORTH), IN(3, 856, 568, FACING_NORTH), IN(4, 184, 184, FACING_NORTH),
    IN(5, 280, 794, FACING_SOUTH), IN(6, 232, 364, FACING_SOUTH), IN(7, 824, 204, FACING_SOUTH), IN(8, 744, 458, FACING_SOUTH), {SCENE_TABLE_END},
};
static const struct SceneEntrance sBridgeEntrances[] = {IN(1, 272, 648, FACING_NORTH), IN(BRIDGE_FROM_FIGHT, 272, 212, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sGrottoExits[] = {
    SCENE_EXITS(CascadeGrotto), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_GROTTO)), SCENE_EXIT(10, CascadeGrotto, 2), SCENE_EXIT(11, CascadeGrotto, 3), SCENE_EXIT(12, CascadeGrotto, 4),
    SCENE_EXIT(13, RopeBridge, 1), SCENE_EXIT(14, CascadeGrotto, 5), SCENE_EXIT(15, CascadeGrotto, 6), SCENE_EXIT(16, CascadeGrotto, 7), SCENE_EXITS_END,
};
static const u32 sBridgeExits[] = {SCENE_EXITS(RopeBridge), SCENE_EXIT(1, CascadeGrotto, 8), SCENE_EXIT(2, LowerWorld, LOWER_WORLD_FROM(LOWER_GROTTO)), SCENE_EXITS_END};
static const struct ActorTemplate sGrottoActors[] = {
    {MERCURY_DJINNI, FLAG_DJINNI(DJINNI_HOAR), MOVEMENT_TYPE_STAND, PIXELS(184), 0, PIXELS(120), FACING_SOUTH, TALK_FACING_PARTY, 0},
    KEEPS_FACING(SPRITE_MYSTERY_SEEN, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_HEART, -64, -64, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sBridgeActors[] = {
    KEEPS_FACING(SPRITE_KERES, 272, 192, FACING_SOUTH), KEEPS_FACING(SPRITE_NERETH_BRIDGE_MOTHER, 232, 184, FACING_EAST), KEEPS_FACING(SPRITE_NERETH_BRIDGE_GIRL, 212, 176, FACING_EAST),
    KEEPS_FACING(SPRITE_NERETH_BRIDGE_MAN, -64, -64, FACING_NORTH), FRIENDS, {SCENE_TABLE_END},
};
#define BLOWS(n, event) {PSYNERGY_TRIGGER(PSYNERGY_PHASE_AFTER_CAST) | ABILITY_WHIRLWIND << 8, 50 + n, CONDITION_ALWAYS, EVENT(event)}
static const struct Trigger sGrottoTriggers[] = {
    OUT(1), OUT(10), OUT(11), OUT(12), OUT(13), OUT(14), OUT(15), OUT(16),
    BLOWS(FALL_FIRST, Grotto_BlowFirst), BLOWS(FALL_LEDGE, Grotto_BlowLedge), BLOWS(FALL_WEST, Grotto_BlowWest), BLOWS(FALL_EAST, Grotto_BlowEast), BLOWS(FALL_HEAVY, Grotto_BlowHeavy),
    {TRIGGER_RAISED, GROTTO_SWEPT, CONDITION_ALWAYS, EVENT(Grotto_Swept)}, {TRIGGER_RAISED, GROTTO_HER, CONDITION_ALWAYS, EVENT(Grotto_See)},
    {TRIGGER_TALK, GROTTO_HOAR, CONDITION_ALWAYS, EVENT(Grotto_HoarJoins)},
    {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_GROTTO_BLADE, FIND_ITEM(ITEM_KUSANAGI)}, {EXAMINE_TRIGGER(EXAMINE_CHEST), 101, FLAG_GROTTO_CRYSTAL, FIND_ITEM(ITEM_PSY_CRYSTAL)}, {TRIGGERS_END},
};
static const struct Trigger sBridgeTriggers[] = {
    OUT(1), OUT(2), {TRIGGER_RAISED, BRIDGE_KERES, CONDITION_ALWAYS, EVENT(Bridge_Fight)}, {TRIGGER_RAISED, BRIDGE_WON, CONDITION_ALWAYS, EVENT(Bridge_Won)}, {TRIGGERS_END},
};
const struct SceneEntrance *Scene_GetEntrances(void) { return ON_BRIDGE ? sBridgeEntrances : sGrottoEntrances; }
const u32 *Scene_GetExits(void) { return ON_BRIDGE ? sBridgeExits : sGrottoExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return ON_BRIDGE ? sBridgeActors : sGrottoActors; }
const struct Trigger *Scene_GetTriggers(void) { return ON_BRIDGE ? sBridgeTriggers : sGrottoTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
