/* Northroad: generated EXPLICIT dispatch (overlay_gen.py). No default scene: an unlisted
   scene receives empty actor/trigger tables and defensive entrance/exit fallbacks. */
#define NORTHROAD_SCENE_IS(n) (gSaveBlock.sceneId == (s32)&SceneId_##n)
/* The engine dereferences the actor and trigger tables unconditionally (Actor_ResetForLeader -> Event_SpawnActorTemplates),
   so an unlisted scene must see a TERMINATOR table, never NULL (the Survey Cavern black screen). */
static const struct ActorTemplate sNorthroadNoActors[] = { { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 } };
static const struct Trigger sNorthroadNoTriggers[] = { { TRIGGERS_END } };
/* Defensive unknown-scene fallback. The first entrance must be a complete
 * row: Scene_ApplyEntrance reads it even when no entrance ID matches.
 * Coordinates are the registered exterior arrival, not a guarantee of a
 * walkable tile on an arbitrary incorrectly dispatched map. No exit header
 * means Scene_TakeExit leaves the destination untouched. */
static const struct SceneEntrance sNorthroadFallbackEntrance[] = {
    { 1, CONDITION_ALWAYS, 216, 0, 392, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sNorthroadFallbackExits[] = { SCENE_EXITS_END };
const struct SceneEntrance *Scene_GetEntrances(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadPortVeylan)) return sNorthroadPortVeylanEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanStorehouse)) return sNorthroadVeylanStorehouseEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanLodging)) return sNorthroadVeylanLodgingEntrances;
    return sNorthroadFallbackEntrance;
}
const u32 *Scene_GetExits(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationExits;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeExits;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseExits;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeExits;
    if (NORTHROAD_SCENE_IS(NorthroadPortVeylan)) return sNorthroadPortVeylanExits;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanStorehouse)) return sNorthroadVeylanStorehouseExits;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanLodging)) return sNorthroadVeylanLodgingExits;
    return sNorthroadFallbackExits;
}
const struct ActorTemplate *Scene_GetActorTemplates(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationActors;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeActors;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseActors;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeActors;
    if (NORTHROAD_SCENE_IS(NorthroadPortVeylan)) return sNorthroadPortVeylanActors;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanStorehouse)) return sNorthroadVeylanStorehouseActors;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanLodging)) return sNorthroadVeylanLodgingActors;
    return sNorthroadNoActors;
}
const struct Trigger *Scene_GetTriggers(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadPortVeylan)) return sNorthroadPortVeylanTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanStorehouse)) return sNorthroadVeylanStorehouseTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanLodging)) return sNorthroadVeylanLodgingTriggers;
    return sNorthroadNoTriggers;
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
