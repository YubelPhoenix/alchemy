/// @file
/// The Drowned Reach, the fourth land of Nereth (docs/nereth-places-and-story.md,
/// "Drowned Reach, story and lines"). The Last Quays are a wooden town in a
/// ring round a cove whose streets are already under water. The map is drawn by
/// map_factory/last_quays.py. Nobody is in it yet and nothing leads there.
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
/* 1 is the road north, 8 the end of the pier; 2 to 7 are doors. */
static const struct SceneEntrance sQuayEntrances[] = {
    IN(1, 344, 40, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sQuayExits[] = {SCENE_EXITS(LastQuays), SCENE_EXITS_END};
static const struct ActorTemplate sQuayActors[] = {{SCENE_TABLE_END}};
static const struct Trigger sQuayTriggers[] = {{TRIGGERS_END}};

s32 DrownedReach_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  return 0;
}
const struct SceneEntrance *Scene_GetEntrances(void) { return sQuayEntrances; }
const u32 *Scene_GetExits(void) { return sQuayExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return sQuayActors; }
const struct Trigger *Scene_GetTriggers(void) { return sQuayTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
