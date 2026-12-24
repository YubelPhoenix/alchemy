/// @file
/// Zealandia, the third land of Nereth: a harbour beside the hole where
/// Alderwatch stood (docs/nereth-places-and-story.md, "Zealandia: story").
/// Nothing on the world map leads here until its rooms and people are in. The
/// map is drawn by map_factory/deepberth.py.
#include "event_layer.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "save_block.h"
#include "ashfall_lower_world.h"

#define BERTH_IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}

/* 1 is the shore road. */
static const struct SceneEntrance sBerthEntrances[] = {
    BERTH_IN(1, 488, 760, FACING_NORTH), {SCENE_TABLE_END},
};
static const u32 sBerthExits[] = {
    SCENE_EXITS(DeepBerth),
    SCENE_EXIT(1, LowerWorld, 1),
    SCENE_EXITS_END,
};
static const struct ActorTemplate sBerthActors[] = {{SCENE_TABLE_END}};
static const struct Trigger sBerthTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGERS_END},
};

s32 Zealandia_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  return 0;
}
const struct SceneEntrance *Scene_GetEntrances(void) { return sBerthEntrances; }
const u32 *Scene_GetExits(void) { return sBerthExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return sBerthActors; }
const struct Trigger *Scene_GetTriggers(void) { return sBerthTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
