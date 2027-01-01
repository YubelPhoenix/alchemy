/* Include after native actor, service, event and scene tables. */
#ifndef ALDERWATCH_SCENE_IS
#define ALDERWATCH_SCENE_IS(n) (gSaveBlock.sceneId == (s32)&SceneId_##n)
#endif
/* Defensive unknown-scene fallback. The first entrance must be a complete
 * row: Scene_ApplyEntrance reads it even when no entrance ID matches.
 * Coordinates are the registered exterior arrival, not a guarantee of a
 * walkable tile on an arbitrary incorrectly dispatched map. No exit header
 * means Scene_TakeExit leaves the destination untouched. */
static const struct SceneEntrance sAlderwatchFallbackEntrance[] = {
    { 1, CONDITION_ALWAYS, 312, 0, 632, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sAlderwatchFallbackExits[] = { SCENE_EXITS_END };
const struct SceneEntrance *Scene_GetEntrances(void) {
    if (ALDERWATCH_SCENE_IS(Alderwatch)) return sAlderwatchEntrances;
    if (ALDERWATCH_SCENE_IS(AlderwatchInn)) return sAlderwatchInnEntrances;
    if (ALDERWATCH_SCENE_IS(AlderwatchItemShop)) return sAlderwatchItemShopEntrances;
    if (ALDERWATCH_SCENE_IS(AlderwatchHall)) return sAlderwatchHallEntrances;
    if (ALDERWATCH_SCENE_IS(AlderwatchWestHome)) return sAlderwatchWestHomeEntrances;
    if (ALDERWATCH_SCENE_IS(AlderwatchWeaponShop)) return sAlderwatchWeaponShopEntrances;
    if (ALDERWATCH_SCENE_IS(AlderwatchEastHome)) return sAlderwatchEastHomeEntrances;
    if (ALDERWATCH_SCENE_IS(AlderwatchSouthHome)) return sAlderwatchSouthHomeEntrances;
    if (ALDERWATCH_SCENE_IS(AlderwatchRidgeHome)) return sAlderwatchRidgeHomeEntrances;
    return sAlderwatchFallbackEntrance;
}
const u32 *Scene_GetExits(void) {
    if (ALDERWATCH_SCENE_IS(Alderwatch)) return sAlderwatchExits;
    if (ALDERWATCH_SCENE_IS(AlderwatchInn)) return sAlderwatchInnExits;
    if (ALDERWATCH_SCENE_IS(AlderwatchItemShop)) return sAlderwatchItemShopExits;
    if (ALDERWATCH_SCENE_IS(AlderwatchHall)) return sAlderwatchHallExits;
    if (ALDERWATCH_SCENE_IS(AlderwatchWestHome)) return sAlderwatchWestHomeExits;
    if (ALDERWATCH_SCENE_IS(AlderwatchWeaponShop)) return sAlderwatchWeaponShopExits;
    if (ALDERWATCH_SCENE_IS(AlderwatchEastHome)) return sAlderwatchEastHomeExits;
    if (ALDERWATCH_SCENE_IS(AlderwatchSouthHome)) return sAlderwatchSouthHomeExits;
    if (ALDERWATCH_SCENE_IS(AlderwatchRidgeHome)) return sAlderwatchRidgeHomeExits;
    return sAlderwatchFallbackExits;
}
/* Empty fallback tables use their native, type-specific terminators. */
static const struct ActorTemplate sAlderwatchNoActors[] = {{SCENE_TABLE_END}};
static const struct Trigger sAlderwatchNoTriggers[] = {{TRIGGERS_END}};
const struct ActorTemplate *Scene_GetActorTemplates(void) {
    if (ALDERWATCH_SCENE_IS(Alderwatch)) {
        // The relief watch is reassigned to the stores on the next outdoor
        // entry. The original gate watch and patrol remain at their posts.
        s32 reported = GameFlag_Get(FLAG_WEYARD_ALDERWATCH_AJA_REPORT);
        sAlderwatchActors[4].x = reported ? PIXELS(152) : PIXELS(296);
        sAlderwatchActors[4].z = reported ? PIXELS(424) : PIXELS(552);
        sAlderwatchActors[4].facing = reported ? FACING_WEST : FACING_SOUTH;
        return sAlderwatchActors;
    }
    if (ALDERWATCH_SCENE_IS(AlderwatchInn)) return sAlderwatchInnActors;
    if (ALDERWATCH_SCENE_IS(AlderwatchItemShop)) return sAlderwatchItemShopActors;
    if (ALDERWATCH_SCENE_IS(AlderwatchHall)) return sAlderwatchHallActors;
    if (ALDERWATCH_SCENE_IS(AlderwatchWestHome)) return sAlderwatchWestHomeActors;
    if (ALDERWATCH_SCENE_IS(AlderwatchWeaponShop)) return sAlderwatchWeaponShopActors;
    if (ALDERWATCH_SCENE_IS(AlderwatchEastHome)) return sAlderwatchEastHomeActors;
    if (ALDERWATCH_SCENE_IS(AlderwatchSouthHome)) return sAlderwatchSouthHomeActors;
    if (ALDERWATCH_SCENE_IS(AlderwatchRidgeHome)) return sAlderwatchNoActors;
    return sAlderwatchNoActors;
}
const struct Trigger *Scene_GetTriggers(void) {
    if (ALDERWATCH_SCENE_IS(Alderwatch)) return sAlderwatchTriggers;
    if (ALDERWATCH_SCENE_IS(AlderwatchInn)) return sAlderwatchInnTriggers;
    if (ALDERWATCH_SCENE_IS(AlderwatchItemShop)) return sAlderwatchItemShopTriggers;
    if (ALDERWATCH_SCENE_IS(AlderwatchHall)) return sAlderwatchHallTriggers;
    if (ALDERWATCH_SCENE_IS(AlderwatchWestHome)) return sAlderwatchWestHomeTriggers;
    if (ALDERWATCH_SCENE_IS(AlderwatchWeaponShop)) return sAlderwatchWeaponShopTriggers;
    if (ALDERWATCH_SCENE_IS(AlderwatchEastHome)) return sAlderwatchEastHomeTriggers;
    if (ALDERWATCH_SCENE_IS(AlderwatchSouthHome)) return sAlderwatchSouthHomeTriggers;
    if (ALDERWATCH_SCENE_IS(AlderwatchRidgeHome)) return sAlderwatchRidgeHomeTriggers;
    return sAlderwatchNoTriggers;
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
