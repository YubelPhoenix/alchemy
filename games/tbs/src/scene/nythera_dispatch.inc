/* Nythera: generated EXPLICIT dispatch (overlay_gen.py). No default scene: an unlisted
   scene receives empty actor/trigger tables and defensive entrance/exit fallbacks. */
#define NYTHERA_SCENE_IS(n) (gSaveBlock.sceneId == (s32)&SceneId_##n)
/* The engine dereferences the actor and trigger tables unconditionally (Actor_ResetForLeader -> Event_SpawnActorTemplates),
   so an unlisted scene must see a TERMINATOR table, never NULL (the Survey Cavern black screen). */
static const struct ActorTemplate sNytheraNoActors[] = { { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 } };
static const struct Trigger sNytheraNoTriggers[] = { { TRIGGERS_END } };
/* Defensive unknown-scene fallback. The first entrance must be a complete
 * row: Scene_ApplyEntrance reads it even when no entrance ID matches.
 * Coordinates are the registered exterior arrival, not a guarantee of a
 * walkable tile on an arbitrary incorrectly dispatched map. No exit header
 * means Scene_TakeExit leaves the destination untouched. */
static const struct SceneEntrance sNytheraFallbackEntrance[] = {
    { 1, CONDITION_ALWAYS, 176, 0, 840, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
    { SCENE_TABLE_END },
};
static const u32 sNytheraFallbackExits[] = { SCENE_EXITS_END };
/* One row a scene: its id and its four tables, named after it. All of these scenes are free of random encounters
 * (Nythera_Initialize). scene_gen.py appends rows; a single table costs a third of the four if-chains it replaced. */
struct NytheraScene {
    s32 scene;
    const struct SceneEntrance *entrances;
    const u32 *exits;
    const struct ActorTemplate *actors;
    const struct Trigger *triggers;
};
#define NYTHERA_SCENE(n) { (s32)&SceneId_##n, s##n##Entrances, s##n##Exits, s##n##Actors, s##n##Triggers }
static const struct NytheraScene sNytheraScenes[] = {
    NYTHERA_SCENE(NorthroadMoonlightVillage),
    NYTHERA_SCENE(NorthroadMoonlightKeeperHome),
    NYTHERA_SCENE(NorthroadMoonlightInn),
    NYTHERA_SCENE(NorthroadMoonlightWesternHome),
    NYTHERA_SCENE(NorthroadMoonlightEasternHome),
    NYTHERA_SCENE(NorthroadMoonlightMeetingHouse),
    NYTHERA_SCENE(NorthroadNytheraAccess),
    NYTHERA_SCENE(NorthroadNytheraReflection),
    NYTHERA_SCENE(NorthroadNytheraSpillway),
    NYTHERA_SCENE(NorthroadNytheraReceiver),
    /* scene_gen rows end */
};
static const struct NytheraScene *Nythera_FindScene(void) {
    const struct NytheraScene *row = sNytheraScenes;
    s32 i, scene = gSaveBlock.sceneId;
    for (i = 0; i < (s32)(sizeof(sNytheraScenes) / sizeof(sNytheraScenes[0])); i++, row++)
        if (row->scene == scene) return row;
    return NULL;
}
const struct SceneEntrance *Scene_GetEntrances(void) {
    const struct NytheraScene *row = Nythera_FindScene();
    return row ? row->entrances : sNytheraFallbackEntrance;
}
const u32 *Scene_GetExits(void) {
    const struct NytheraScene *row = Nythera_FindScene();
    return row ? row->exits : sNytheraFallbackExits;
}
const struct ActorTemplate *Scene_GetActorTemplates(void) {
    const struct NytheraScene *row = Nythera_FindScene();
    return row ? row->actors : sNytheraNoActors;
}
const struct Trigger *Scene_GetTriggers(void) {
    const struct NytheraScene *row = Nythera_FindScene();
    return row ? row->triggers : sNytheraNoTriggers;
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
