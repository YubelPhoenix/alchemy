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
/* One row a scene: its id and its four tables, named after it. All but the two tombs are free of random encounters
 * (Northroad_Initialize). scene_gen.py appends rows; a single table costs a third of the four if-chains it replaced. */
struct NorthroadScene {
    s32 scene;
    const struct SceneEntrance *entrances;
    const u32 *exits;
    const struct ActorTemplate *actors;
    const struct Trigger *triggers;
};
#define NORTHROAD_SCENE(n) { (s32)&SceneId_##n, s##n##Entrances, s##n##Exits, s##n##Actors, s##n##Triggers }
static const struct NorthroadScene sNorthroadScenes[] = {
    NORTHROAD_SCENE(NorthroadWaystation),
    NORTHROAD_SCENE(NorthroadRefuge),
    NORTHROAD_SCENE(NorthroadStorehouse),
    NORTHROAD_SCENE(NorthroadHome),
    NORTHROAD_SCENE(NorthroadPortVeylan),
    NORTHROAD_SCENE(NorthroadVeylanStorehouse),
    NORTHROAD_SCENE(NorthroadVeylanLodging),
    NORTHROAD_SCENE(NorthroadVeylanNetmaker),
    NORTHROAD_SCENE(NorthroadVeylanQuayHome),
    NORTHROAD_SCENE(NorthroadVeylanPilotHome),
    NORTHROAD_SCENE(NorthroadEldermere),
    NORTHROAD_SCENE(NorthroadEldermereIn01),
    NORTHROAD_SCENE(NorthroadEldermereIn02),
    NORTHROAD_SCENE(NorthroadEldermereIn03),
    NORTHROAD_SCENE(NorthroadEldermereIn04),
    NORTHROAD_SCENE(NorthroadEldermereIn05),
    NORTHROAD_SCENE(NorthroadEldermereIn06),
    NORTHROAD_SCENE(NorthroadCaerVareth),
    NORTHROAD_SCENE(NorthroadCaerVarethIn01),
    NORTHROAD_SCENE(NorthroadCaerVarethIn02),
    NORTHROAD_SCENE(NorthroadCaerVarethIn03),
    NORTHROAD_SCENE(NorthroadCaerVarethIn04),
    NORTHROAD_SCENE(NorthroadCaerVarethIn05),
    NORTHROAD_SCENE(NorthroadCaerVarethIn06),
    NORTHROAD_SCENE(NorthroadCaerVarethIn07),
    NORTHROAD_SCENE(NorthroadCaerVarethIn08),
    NORTHROAD_SCENE(NorthroadCaerVarethIn09),
    NORTHROAD_SCENE(NorthroadCaerVarethIn10),
    NORTHROAD_SCENE(NorthroadCaerVarethForge),
    NORTHROAD_SCENE(NorthroadDunrathCitadelF1),
    NORTHROAD_SCENE(NorthroadDunrathCitadelF2),
    NORTHROAD_SCENE(NorthroadDunrathCitadelF3),
    NORTHROAD_SCENE(NorthroadHollowCrownF1),
    NORTHROAD_SCENE(NorthroadHollowCrownF2),
    NORTHROAD_SCENE(NorthroadSepulcherF1),
    NORTHROAD_SCENE(NorthroadSepulcherF2),
    /* scene_gen rows end */
};
static const struct NorthroadScene *Northroad_FindScene(void) {
    const struct NorthroadScene *row = sNorthroadScenes;
    s32 i, scene = gSaveBlock.sceneId;
    for (i = 0; i < (s32)(sizeof(sNorthroadScenes) / sizeof(sNorthroadScenes[0])); i++, row++)
        if (row->scene == scene) return row;
    return NULL;
}
const struct SceneEntrance *Scene_GetEntrances(void) {
    const struct NorthroadScene *row = Northroad_FindScene();
    return row ? row->entrances : sNorthroadFallbackEntrance;
}
const u32 *Scene_GetExits(void) {
    const struct NorthroadScene *row = Northroad_FindScene();
    return row ? row->exits : sNorthroadFallbackExits;
}
const struct ActorTemplate *Scene_GetActorTemplates(void) {
    const struct NorthroadScene *row = Northroad_FindScene();
    return row ? row->actors : sNorthroadNoActors;
}
const struct Trigger *Scene_GetTriggers(void) {
    const struct NorthroadScene *row = Northroad_FindScene();
    return row ? row->triggers : sNorthroadNoTriggers;
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
