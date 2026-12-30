/// @file
/// Ropewalk Canyon, in Namaris (docs/namaris-story.md). Keres has cut the
/// bridges and left one. The party can take its rope down and hang it over any
/// gap with posts, but only from the end where it is knotted; a stone pushed
/// over lies there for good. Drawn by map_factory/canyon.py; canyon_plan.py
/// tries every order and proves that nobody can be shut in.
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
#include "canyon_plan.inc"

#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
#define CANYON_FROM_FIGHT 3
#define ROPE_POST 60  /* on the map: the post where each gap's bridge is knotted */
#define STONE_FOOT 70 /* and the foot of each stone */
enum { CANYON_MEET = 90, CANYON_WON };

/* The same ground with every bridge up and every stone down lies past the map's far corner; what is wanted of it is copied over. */
static void Canyon_Copy(s32 fromX, s32 fromZ, s32 wide, s32 high, s32 x, s32 z) {
  MapGrid_CopyMetatileCellsRect(CANYON_W + fromX, CANYON_H + fromZ, wide, high, x, z);
  MapGrid_CopyCellAttributeRect(CANYON_W + fromX, CANYON_H + fromZ, wide, high, x, z);
}
static void Rope_Show(s32 rope, s32 up) {
  const u8 *at = sRopeAt[rope];
  if (up) Canyon_Copy(at[0], at[1], 4, CANYON_ROWS, at[0], at[1]);
  else Canyon_Copy(at[2], at[3], 4, CANYON_ROWS, at[0], at[1]);
}
static void Stone_Show(s32 stone) {
  const u8 *at = sStoneAt[stone];
  Canyon_Copy(at[0], at[1] - 2, 1, 3, at[0], at[1] - 2);
  if (at[5] > at[4]) Canyon_Copy(at[2], at[3] - 1, at[4], at[5] + 2, at[2], at[3] - 1);
  else Canyon_Copy(at[2] - 1, at[3], at[4] + 2, at[5] + 1, at[2] - 1, at[3]);
}
/* Which gap it hangs over; -1 while they carry it. */
static s32 Rope_Where(void) {
  s32 i;
  if (!GameFlag_Get(FLAG_CANYON_ROPE_MOVED)) return ROPE_SOUTH_EAST;
  for (i = 0; i < ROPE_COUNT; i++)
    if (GameFlag_Get(FLAG_CANYON_ROPE + i)) return i;
  return -1;
}
static void Canyon_Post(s32 rope) {
  s32 where = Rope_Where();
  Event_Start();
  if (where == rope) {
    GameFlag_Set(FLAG_CANYON_ROPE_MOVED);
    GameFlag_Clear(FLAG_CANYON_ROPE + rope);
    Sound_PlaySong(SE_WHOOSH);
    Rope_Show(rope, 0);
    Event_WaitFrames(20);
    Event_SetMessageId(MsgCanyonRopeDown);
    Event_ShowMessageAndWait(-1, 0);
  } else if (where < 0) {
    GameFlag_Set(FLAG_CANYON_ROPE + rope);
    Sound_PlaySong(SE_WHOOSH);
    Event_WaitFrames(12);
    Rope_Show(rope, 1);
    Sound_PlaySong(SE_MENU_CONFIRM);
    Event_WaitFrames(20);
  } else {
    Event_SetMessageId(MsgCanyonNoRope);
    Event_ShowMessageAndWait(-1, 0);
  }
  Event_End();
}
static void Canyon_Stone(s32 stone) {
  s32 i;
  Event_Start();
  Sound_PlaySong(SE_WATER_LEVEL);
  for (i = 0; i < 24; i++) {
    MapGrid_SetShake(PIXELS(i & 2 ? 1 : 0), 0, Q16_ONE);
    Event_WaitFrames(1);
  }
  Stone_Show(stone);
  Sound_PlaySong(SE_CRACK);
  for (i = 0; i < 20; i++) {
    MapGrid_SetShake(PIXELS(i & 2 ? 2 : 0), PIXELS(i & 1), Q16_ONE);
    Event_WaitFrames(1);
  }
  MapGrid_SetShake(0, 0, 0);
  GameFlag_Set(FLAG_CANYON_STONE + stone);
  Event_WaitFrames(15);
  Event_End();
}
static void Canyon_Post0(void) { Canyon_Post(0); }
static void Canyon_Post1(void) { Canyon_Post(1); }
static void Canyon_Post2(void) { Canyon_Post(2); }
static void Canyon_Post3(void) { Canyon_Post(3); }
static void Canyon_Post4(void) { Canyon_Post(4); }
static void Canyon_Stone0(void) { Canyon_Stone(0); }
static void Canyon_Stone1(void) { Canyon_Stone(1); }
static void Canyon_Stone2(void) { Canyon_Stone(2); }
static void Canyon_Stone3(void) { Canyon_Stone(3); }
static void Canyon_Stone4(void) { Canyon_Stone(4); }
static void Canyon_WickJoins(void) { Djinn_JoinParty(ACTOR_CANYON_WICK, ELEMENT_MARS, DJINNI_INDEX(DJINNI_WICK)); }
static void Canyon_After(void) { STORY_CALL(Canyon_Counted, (void))() STORY_CALL_END; }
static void Canyon_Fight(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  STORY_CALL(Canyon_BridgeClosed, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_KERES_MELINOE; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethGroundBackdrop;
    gSaveBlock.battleMusic = MUS_NAMARIS_FOUR_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_CANYON_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_Canyon, CANYON_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Canyon_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 z;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  z = leader->z.part.pixel;
  if (z < 272) GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA); /* nothing else comes where they stand */
  else GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (GameFlag_Get(FLAG_CANYON_PENDING)) gFieldWork->raisedTrigger = CANYON_WON;
  else if (!GameFlag_Get(FLAG_CANYON_WON) && z < 140) gFieldWork->raisedTrigger = CANYON_MEET;
}
s32 Canyon_Initialize(void) {
  s32 i, where = Rope_Where();
  GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (where >= 0) Rope_Show(where, 1);
  for (i = 0; i < STONE_COUNT; i++)
    if (GameFlag_Get(FLAG_CANYON_STONE + i)) Stone_Show(i);
  if (gSaveBlock.entrance != CANYON_FROM_FIGHT || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_CANYON_PENDING); /* the result counts the beaten */
  if (GameFlag_Get(FLAG_CANYON_WON)) {
    Actor_SetPosition(ACTOR_CANYON_KERES, PIXELS(432), PIXELS(92));
    Actor_SetPosition(ACTOR_CANYON_MELINOE, PIXELS(456), PIXELS(84));
  }
  Task_Add(Canyon_Task, TASK_PASS_FRAME - 10);
  return 0;
}

static const struct SceneEntrance sCanyonEntrances[] = {IN(1, 376, 840, FACING_NORTH), IN(2, 376, 32, FACING_SOUTH), IN(CANYON_FROM_FIGHT, 384, 116, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sCanyonExits[] = {SCENE_EXITS(Canyon), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_CANYON)), SCENE_EXIT(2, LowerWorld, LOWER_WORLD_FROM(LOWER_CANYON)), SCENE_EXITS_END};
static const struct ActorTemplate sCanyonActors[] = {
    KEEPS_FACING(SPRITE_KERES, 370, 72, FACING_SOUTH), KEEPS_FACING(SPRITE_MELINOE, 406, 72, FACING_SOUTH),
    {MARS_DJINNI, FLAG_DJINNI(DJINNI_WICK), MOVEMENT_TYPE_STAND, PIXELS(616), 0, PIXELS(296), FACING_SOUTH, TALK_FACING_PARTY, 0},
    FRIENDS, {SCENE_TABLE_END},
};
#define LOOK(n, event) {EXAMINE_TRIGGER(EXAMINE_SILENT), n, CONDITION_ALWAYS, EVENT(event)}
static const struct Trigger sCanyonTriggers[] = {
    {TRIGGER_RAISED, CANYON_MEET, CONDITION_ALWAYS, EVENT(Canyon_Fight)}, {TRIGGER_RAISED, CANYON_WON, CONDITION_ALWAYS, EVENT(Canyon_After)},
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2},
    LOOK(ROPE_POST, Canyon_Post0), LOOK(ROPE_POST + 1, Canyon_Post1), LOOK(ROPE_POST + 2, Canyon_Post2), LOOK(ROPE_POST + 3, Canyon_Post3), LOOK(ROPE_POST + 4, Canyon_Post4),
    LOOK(STONE_FOOT, Canyon_Stone0), LOOK(STONE_FOOT + 1, Canyon_Stone1), LOOK(STONE_FOOT + 2, Canyon_Stone2), LOOK(STONE_FOOT + 3, Canyon_Stone3), LOOK(STONE_FOOT + 4, Canyon_Stone4),
    {TRIGGER_TALK, ACTOR_CANYON_WICK, CONDITION_ALWAYS, EVENT(Canyon_WickJoins)},
    {TRIGGER_TALK, ACTOR_CANYON_KERES, CONDITION_ALWAYS, MSGNO(MsgCanyonCounted)}, {TRIGGER_TALK, ACTOR_CANYON_MELINOE, CONDITION_ALWAYS, MSGNO(MsgCanyonMakaria)},
    {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_CANYON_CHEST, FIND_ITEM(ITEM_PSY_CRYSTAL)}, {EXAMINE_TRIGGER(EXAMINE_CHEST), 101, FLAG_CANYON_CHEST + 1, FIND_ITEM(ITEM_POTION)}, {EXAMINE_TRIGGER(EXAMINE_CHEST), 102, FLAG_CANYON_CHEST + 2, FIND_ITEM(ITEM_WATER_OF_LIFE)},
    {TRIGGERS_END},
};
const struct SceneEntrance *Scene_GetEntrances(void) { return sCanyonEntrances; }
const u32 *Scene_GetExits(void) { return sCanyonExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return sCanyonActors; }
const struct Trigger *Scene_GetTriggers(void) { return sCanyonTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
