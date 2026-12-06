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
    if (NORTHROAD_SCENE_IS(NorthroadTfHarbor)) return sNorthroadTfHarborEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn01)) return sNorthroadTfHarborIn01Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn02)) return sNorthroadTfHarborIn02Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn03)) return sNorthroadTfHarborIn03Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn04)) return sNorthroadTfHarborIn04Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn05)) return sNorthroadTfHarborIn05Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn06)) return sNorthroadTfHarborIn06Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn07)) return sNorthroadTfHarborIn07Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn08)) return sNorthroadTfHarborIn08Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadDfGaolF1)) return sNorthroadDfGaolF1Entrances;
    if (NORTHROAD_SCENE_IS(NorthroadDfGaolF2)) return sNorthroadDfGaolF2Entrances;
    return sNorthroadFallbackEntrance;
}
const u32 *Scene_GetExits(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationExits;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeExits;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseExits;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeExits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarbor)) return sNorthroadTfHarborExits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn01)) return sNorthroadTfHarborIn01Exits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn02)) return sNorthroadTfHarborIn02Exits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn03)) return sNorthroadTfHarborIn03Exits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn04)) return sNorthroadTfHarborIn04Exits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn05)) return sNorthroadTfHarborIn05Exits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn06)) return sNorthroadTfHarborIn06Exits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn07)) return sNorthroadTfHarborIn07Exits;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn08)) return sNorthroadTfHarborIn08Exits;
    if (NORTHROAD_SCENE_IS(NorthroadDfGaolF1)) return sNorthroadDfGaolF1Exits;
    if (NORTHROAD_SCENE_IS(NorthroadDfGaolF2)) return sNorthroadDfGaolF2Exits;
    return sNorthroadFallbackExits;
}
const struct ActorTemplate *Scene_GetActorTemplates(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationActors;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeActors;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseActors;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeActors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarbor)) return sNorthroadTfHarborActors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn01)) return sNorthroadTfHarborIn01Actors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn02)) return sNorthroadTfHarborIn02Actors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn03)) return sNorthroadTfHarborIn03Actors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn04)) return sNorthroadTfHarborIn04Actors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn05)) return sNorthroadTfHarborIn05Actors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn06)) return sNorthroadTfHarborIn06Actors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn07)) return sNorthroadTfHarborIn07Actors;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn08)) return sNorthroadTfHarborIn08Actors;
    if (NORTHROAD_SCENE_IS(NorthroadDfGaolF1)) return sNorthroadDfGaolF1Actors;
    if (NORTHROAD_SCENE_IS(NorthroadDfGaolF2)) return sNorthroadDfGaolF2Actors;
    return sNorthroadNoActors;
}
const struct Trigger *Scene_GetTriggers(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarbor)) return sNorthroadTfHarborTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn01)) return sNorthroadTfHarborIn01Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn02)) return sNorthroadTfHarborIn02Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn03)) return sNorthroadTfHarborIn03Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn04)) return sNorthroadTfHarborIn04Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn05)) return sNorthroadTfHarborIn05Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn06)) return sNorthroadTfHarborIn06Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn07)) return sNorthroadTfHarborIn07Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadTfHarborIn08)) return sNorthroadTfHarborIn08Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadDfGaolF1)) return sNorthroadDfGaolF1Triggers;
    if (NORTHROAD_SCENE_IS(NorthroadDfGaolF2)) return sNorthroadDfGaolF2Triggers;
    return sNorthroadNoTriggers;
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
