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
    if (NORTHROAD_SCENE_IS(NorthroadVeylanNetmaker)) return sNorthroadVeylanNetmakerEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanQuayHome)) return sNorthroadVeylanQuayHomeEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanPilotHome)) return sNorthroadVeylanPilotHomeEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightVillage)) return sNorthroadMoonlightVillageEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightKeeperHome)) return sNorthroadMoonlightKeeperHomeEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightInn)) return sNorthroadMoonlightInnEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightWesternHome)) return sNorthroadMoonlightWesternHomeEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightEasternHome)) return sNorthroadMoonlightEasternHomeEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightMeetingHouse)) return sNorthroadMoonlightMeetingHouseEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraAccess)) return sNorthroadNytheraAccessEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraReflection)) return sNorthroadNytheraReflectionEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraSpillway)) return sNorthroadNytheraSpillwayEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraReceiver)) return sNorthroadNytheraReceiverEntrances;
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
    if (NORTHROAD_SCENE_IS(NorthroadVeylanNetmaker)) return sNorthroadVeylanNetmakerExits;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanQuayHome)) return sNorthroadVeylanQuayHomeExits;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanPilotHome)) return sNorthroadVeylanPilotHomeExits;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightVillage)) return sNorthroadMoonlightVillageExits;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightKeeperHome)) return sNorthroadMoonlightKeeperHomeExits;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightInn)) return sNorthroadMoonlightInnExits;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightWesternHome)) return sNorthroadMoonlightWesternHomeExits;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightEasternHome)) return sNorthroadMoonlightEasternHomeExits;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightMeetingHouse)) return sNorthroadMoonlightMeetingHouseExits;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraAccess)) return sNorthroadNytheraAccessExits;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraReflection)) return sNorthroadNytheraReflectionExits;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraSpillway)) return sNorthroadNytheraSpillwayExits;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraReceiver)) return sNorthroadNytheraReceiverExits;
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
    if (NORTHROAD_SCENE_IS(NorthroadVeylanNetmaker)) return sNorthroadVeylanNetmakerActors;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanQuayHome)) return sNorthroadVeylanQuayHomeActors;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanPilotHome)) return sNorthroadVeylanPilotHomeActors;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightVillage)) return sNorthroadMoonlightVillageActors;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightKeeperHome)) return sNorthroadMoonlightKeeperHomeActors;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightInn)) return sNorthroadMoonlightInnActors;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightWesternHome)) return sNorthroadMoonlightWesternHomeActors;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightEasternHome)) return sNorthroadMoonlightEasternHomeActors;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightMeetingHouse)) return sNorthroadMoonlightMeetingHouseActors;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraAccess)) return sNorthroadNytheraAccessActors;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraReflection)) return sNorthroadNytheraReflectionActors;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraSpillway)) return sNorthroadNytheraSpillwayActors;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraReceiver)) return sNorthroadNytheraReceiverActors;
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
    if (NORTHROAD_SCENE_IS(NorthroadVeylanNetmaker)) return sNorthroadVeylanNetmakerTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanQuayHome)) return sNorthroadVeylanQuayHomeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadVeylanPilotHome)) return sNorthroadVeylanPilotHomeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightVillage)) return sNorthroadMoonlightVillageTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightKeeperHome)) return sNorthroadMoonlightKeeperHomeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightInn)) return sNorthroadMoonlightInnTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightWesternHome)) return sNorthroadMoonlightWesternHomeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightEasternHome)) return sNorthroadMoonlightEasternHomeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadMoonlightMeetingHouse)) return sNorthroadMoonlightMeetingHouseTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraAccess)) return sNorthroadNytheraAccessTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraReflection)) return sNorthroadNytheraReflectionTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraSpillway)) return sNorthroadNytheraSpillwayTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadNytheraReceiver)) return sNorthroadNytheraReceiverTriggers;
    return sNorthroadNoTriggers;
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
