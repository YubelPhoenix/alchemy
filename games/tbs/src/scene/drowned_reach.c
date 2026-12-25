/// @file
/// The Drowned Reach, the fourth land of Nereth (docs/nereth-places-and-story.md,
/// "Drowned Reach, story and lines"). The Last Quays are a wooden town in a
/// ring round a cove whose streets are already under water. The map is drawn by
/// map_factory/last_quays.py. The six houses are map_factory/quays_rooms.py.
/// Nothing leads there yet.
#include "event_layer.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "game.h"
#include "field.h"
#include "ashfall_lower_world.h"

#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define OUT(n) {TRIGGER_EXIT, n, CONDITION_ALWAYS, n}
#define SCENE_IS(name) ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_##name)
/* 1 is the road north, 8 the end of the pier; the doors are 2 Cassian's, 3 the inn, 4 the shop, and three homes. */
static const struct SceneEntrance sQuayEntrances[] = {
    IN(1, 344, 40, FACING_SOUTH), IN(2, 440, 152, FACING_SOUTH), IN(3, 248, 168, FACING_SOUTH), IN(4, 536, 152, FACING_SOUTH), IN(5, 168, 184, FACING_SOUTH),
    IN(6, 184, 504, FACING_SOUTH), IN(7, 696, 520, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sQuayExits[] = {
    SCENE_EXITS(LastQuays), SCENE_EXIT(2, LastQuaysRooms, 2), SCENE_EXIT(3, LastQuaysRooms, 3), SCENE_EXIT(4, LastQuaysRooms, 4), SCENE_EXIT(5, LastQuaysRooms, 5),
    SCENE_EXIT(6, LastQuaysRooms, 6), SCENE_EXIT(7, LastQuaysRooms, 7), SCENE_EXITS_END,
};
static const struct ActorTemplate sQuayActors[] = {{SCENE_TABLE_END}};
static const struct Trigger sQuayTriggers[] = {OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), {TRIGGERS_END}};

static const struct SceneEntrance sHouseEntrances[] = {
    IN(2, 144, 216, FACING_NORTH), IN(3, 592, 168, FACING_NORTH), IN(4, 864, 120, FACING_NORTH), IN(5, 128, 488, FACING_NORTH), IN(6, 416, 536, FACING_NORTH), IN(7, 752, 536, FACING_NORTH),
    {SCENE_TABLE_END},
};
static const u32 sHouseExits[] = {
    SCENE_EXITS(LastQuaysRooms), SCENE_EXIT(2, LastQuays, 2), SCENE_EXIT(3, LastQuays, 3), SCENE_EXIT(4, LastQuays, 4), SCENE_EXIT(5, LastQuays, 5),
    SCENE_EXIT(6, LastQuays, 6), SCENE_EXIT(7, LastQuays, 7), SCENE_EXITS_END,
};
static const struct ActorTemplate sHouseActors[] = {{SCENE_TABLE_END}};
static const struct Trigger sHouseTriggers[] = {OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), {TRIGGERS_END}};

s32 DrownedReach_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  return 0;
}
#define HERE(outside, houses) (SCENE_IS(LastQuaysRooms) ? houses : outside)
const struct SceneEntrance *Scene_GetEntrances(void) { return HERE(sQuayEntrances, sHouseEntrances); }
const u32 *Scene_GetExits(void) { return HERE(sQuayExits, sHouseExits); }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return HERE(sQuayActors, sHouseActors); }
const struct Trigger *Scene_GetTriggers(void) { return HERE(sQuayTriggers, sHouseTriggers); }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
