/* Pass168 detached native route candidate. Do not register or link without
 * approved external portal, allocation and scene/actor/event integration. */
#include "scene_tables.h"
#include "scene_ids.h"
#ifndef SURVEY_EXTERNAL_RETURN_ENTRANCE
#error Supply allocator-verified Kalay Tunnel Entrance return entrance ID.
#endif
#if SURVEY_EXTERNAL_RETURN_ENTRANCE < 1 || SURVEY_EXTERNAL_RETURN_ENTRANCE > 255
#error Invalid external return entrance.
#endif

extern char SceneId_SurveyCavernEntrance;
extern char SceneId_SurveyCavernFlooded;
extern char SceneId_SurveyCavernExcavation;
extern char SceneId_SurveyCavernAncient;
extern char SceneId_SurveyCavernSanctuary;

enum { SURVEY_PORT_SOUTH = 1, SURVEY_PORT_NORTH = 2, SURVEY_VICTORY_ENTRANCE = 3 };

static const struct SceneEntrance sSurveyCavernEntranceEntrances[] = {
    { 1, CONDITION_ALWAYS, 760, 0, 568, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { 2, CONDITION_ALWAYS, 840, 0, 168, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sSurveyCavernEntranceExits[] = {
    SCENE_EXITS(SurveyCavernEntrance),
    SCENE_EXIT(1, KalayTunnelEntrance, SURVEY_EXTERNAL_RETURN_ENTRANCE),
    SCENE_EXIT(2, SurveyCavernFlooded, 1),
    SCENE_EXITS_END,
};
static const struct Trigger sSurveyCavernEntrancePortTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGERS_END },
};

static const struct SceneEntrance sSurveyCavernFloodedEntrances[] = {
    { 1, CONDITION_ALWAYS, 264, 0, 568, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { 2, CONDITION_ALWAYS, 360, 0, 168, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sSurveyCavernFloodedExits[] = {
    SCENE_EXITS(SurveyCavernFlooded),
    SCENE_EXIT(1, SurveyCavernEntrance, 2),
    SCENE_EXIT(2, SurveyCavernExcavation, 1),
    SCENE_EXITS_END,
};
static const struct Trigger sSurveyCavernFloodedPortTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGERS_END },
};

static const struct SceneEntrance sSurveyCavernExcavationEntrances[] = {
    { 1, CONDITION_ALWAYS, 216, 0, 536, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { 2, CONDITION_ALWAYS, 392, 0, 104, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sSurveyCavernExcavationExits[] = {
    SCENE_EXITS(SurveyCavernExcavation),
    SCENE_EXIT(1, SurveyCavernFlooded, 2),
    SCENE_EXIT(2, SurveyCavernAncient, 1),
    SCENE_EXITS_END,
};
static const struct Trigger sSurveyCavernExcavationPortTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGERS_END },
};

static const struct SceneEntrance sSurveyCavernAncientEntrances[] = {
    { 1, CONDITION_ALWAYS, 232, 0, 408, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { 2, CONDITION_ALWAYS, 328, 0, 120, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
    { 3, CONDITION_ALWAYS, 104, 0, 312, FACING_WEST, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sSurveyCavernAncientExits[] = {
    SCENE_EXITS(SurveyCavernAncient),
    SCENE_EXIT(1, SurveyCavernExcavation, 2),
    SCENE_EXIT(2, SurveyCavernSanctuary, 1),
    SCENE_EXITS_END,
};
static const struct Trigger sSurveyCavernAncientPortTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGERS_END },
};

static const struct SceneEntrance sSurveyCavernSanctuaryEntrances[] = {
    { 1, CONDITION_ALWAYS, 280, 0, 344, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { SURVEY_VICTORY_ENTRANCE, CONDITION_ALWAYS, 232, 0, 248, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sSurveyCavernSanctuaryExits[] = {
    SCENE_EXITS(SurveyCavernSanctuary),
    SCENE_EXIT(1, SurveyCavernAncient, 2),
    SCENE_EXITS_END,
};
static const struct Trigger sSurveyCavernSanctuaryPortTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGERS_END },
};

/* Defensive unknown-scene fallback. The first entrance must be a complete
 * row: Scene_ApplyEntrance reads it even when no entrance ID matches.
 * Coordinates are the registered exterior arrival, not a guarantee of a
 * walkable tile on an arbitrary incorrectly dispatched map. No exit header
 * means Scene_TakeExit leaves the destination untouched. */
static const struct SceneEntrance sSurveyCavernFallbackEntrance[] = {
    { 1, CONDITION_ALWAYS, 760, 0, 568, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sSurveyCavernFallbackExits[] = { SCENE_EXITS_END };
const struct SceneEntrance *SurveyCavern_GetEntrances(s32 scene) {
    if (scene == (s32)&SceneId_SurveyCavernEntrance) return sSurveyCavernEntranceEntrances;
    if (scene == (s32)&SceneId_SurveyCavernFlooded) return sSurveyCavernFloodedEntrances;
    if (scene == (s32)&SceneId_SurveyCavernExcavation) return sSurveyCavernExcavationEntrances;
    if (scene == (s32)&SceneId_SurveyCavernAncient) return sSurveyCavernAncientEntrances;
    if (scene == (s32)&SceneId_SurveyCavernSanctuary) return sSurveyCavernSanctuaryEntrances;
    return sSurveyCavernFallbackEntrance;
}

const u32 *SurveyCavern_GetExits(s32 scene) {
    if (scene == (s32)&SceneId_SurveyCavernEntrance) return sSurveyCavernEntranceExits;
    if (scene == (s32)&SceneId_SurveyCavernFlooded) return sSurveyCavernFloodedExits;
    if (scene == (s32)&SceneId_SurveyCavernExcavation) return sSurveyCavernExcavationExits;
    if (scene == (s32)&SceneId_SurveyCavernAncient) return sSurveyCavernAncientExits;
    if (scene == (s32)&SceneId_SurveyCavernSanctuary) return sSurveyCavernSanctuaryExits;
    return sSurveyCavernFallbackExits;
}

static const struct Trigger sSurveyCavernNoPortTriggers[] = {{TRIGGERS_END}};
const struct Trigger *SurveyCavern_GetPortTriggers(s32 scene) {
    if (scene == (s32)&SceneId_SurveyCavernEntrance) return sSurveyCavernEntrancePortTriggers;
    if (scene == (s32)&SceneId_SurveyCavernFlooded) return sSurveyCavernFloodedPortTriggers;
    if (scene == (s32)&SceneId_SurveyCavernExcavation) return sSurveyCavernExcavationPortTriggers;
    if (scene == (s32)&SceneId_SurveyCavernAncient) return sSurveyCavernAncientPortTriggers;
    if (scene == (s32)&SceneId_SurveyCavernSanctuary) return sSurveyCavernSanctuaryPortTriggers;
    return sSurveyCavernNoPortTriggers;
}
