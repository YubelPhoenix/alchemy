/* Northroad: generated EXPLICIT dispatch (overlay_gen.py). No default scene: an unlisted
   scene receives empty actor/trigger tables and NULL entrances/exits, never another scene's tables. */
#define NORTHROAD_SCENE_IS(n) (gSaveBlock.sceneId == (s32)&SceneId_##n)
/* The engine dereferences the actor and trigger tables unconditionally (Actor_ResetForLeader -> Event_SpawnActorTemplates),
   so an unlisted scene must see a TERMINATOR table, never NULL (the Survey Cavern black screen). */
static const struct ActorTemplate sNorthroadNoActors[] = { { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 } };
static const struct Trigger sNorthroadNoTriggers[] = { { TRIGGERS_END } };
const struct SceneEntrance *Scene_GetEntrances(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseEntrances;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeEntrances;
    return NULL;
}
const u32 *Scene_GetExits(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationExits;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeExits;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseExits;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeExits;
    return NULL;
}
const struct ActorTemplate *Scene_GetActorTemplates(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationActors;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeActors;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseActors;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeActors;
    return sNorthroadNoActors;
}
const struct Trigger *Scene_GetTriggers(void) {
    if (NORTHROAD_SCENE_IS(NorthroadWaystation)) return sNorthroadWaystationTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadStorehouse)) return sNorthroadStorehouseTriggers;
    if (NORTHROAD_SCENE_IS(NorthroadHome)) return sNorthroadHomeTriggers;
    return sNorthroadNoTriggers;
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
