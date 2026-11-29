/* Experimental standalone settlement overlay. */
#ifndef TBS_EDITION_EN
#error Settlement dialogue trial supports TBS English only
#endif
#include "ability_ids.h"
#include "types.h"
#include "save_block.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "scene.h"
#include "scene_tables.h"
#include "game.h"
#include "sprite_ids.h"
#include "flags.h"
#define FLAG_EDITOR_REGION_TRIAL_QUEST 0xa00 /* provisional trial only */
#define FLAG_EDITOR_REGION_TRIAL_REWARD 0xa01 /* provisional trial only */
#include "item_ids.h"
#include "actor.h"
#include "unit/shop/shop.h"
#include "unit/overworld/event_commands.h"
#include "text/msg_ids.h"
#include "editor_region_tables.h"
#define SETTLEMENT_IS(name) ((s16)gSaveBlock.sceneId == (s32)&SceneId_##name)
static const u32 sSettlementExits[] = {
    SCENE_EXITS(RegionTrialOutpost),
    SCENE_EXIT(1, RegionTrialHouse, 0),
    SCENE_EXIT(2, RegionTrialTrail, 0),
    SCENE_EXIT(3, WorldMap, WORLD_MAP_FROM_EDITOR_REGION),
    SCENE_EXITS(RegionTrialHouse),
    SCENE_EXIT(1, RegionTrialOutpost, 0),
    SCENE_EXITS(RegionTrialTrail),
    SCENE_EXIT(1, RegionTrialOutpost, 1),
    SCENE_EXITS_END,
};
s32 Settlement_Initialize(void) {
    GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
    return 0;
}
const u32 *Settlement_GetExits(void) { return sSettlementExits; }
static struct ActorTemplate sSettlement_RegionTrialOutpostActors[] = {
    {SPRITE_OLD_MAN_WITH_CANE, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_CLOSE, PIXELS(72), 0, PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0},
    {SPRITE_YOUNG_MAN_WITH_BROWN_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(168), 0, PIXELS(120), FACING_WEST, TALK_FACING_PARTY_AND_BACK, 0},
    {SPRITE_BALD_MAN_IN_RED, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(232), 0, PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0},
    {SPRITE_YOUNG_MAN_IN_GREEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(264), 0, PIXELS(152), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0},
    {SPRITE_WOMAN_WITH_PONYTAIL, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(232), 0, PIXELS(152), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0},
    {SCENE_TABLE_END},
};
static struct ActorTemplate sSettlement_RegionTrialHouseActors[] = {
    {SPRITE_WOMAN_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(88), 0, PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0},
    {SPRITE_MAN_WITH_DARK_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), 0, PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0},
    {SPRITE_MAN_IN_TALL_HAT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(184), 0, PIXELS(120), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0},
    {SCENE_TABLE_END},
};
static struct ActorTemplate sSettlement_RegionTrialTrailActors[] = {
    {SCENE_TABLE_END},
};
const struct ActorTemplate *Settlement_GetActorTemplates(void) {
    if (SETTLEMENT_IS(RegionTrialOutpost)) return sSettlement_RegionTrialOutpostActors;
    if (SETTLEMENT_IS(RegionTrialHouse)) return sSettlement_RegionTrialHouseActors;
    if (SETTLEMENT_IS(RegionTrialTrail)) return sSettlement_RegionTrialTrailActors;
    return sEditorRegionEmptyActors;
}
const struct SceneExitRegion *Settlement_GetExitRegions(void) { return NULL; }
const struct SceneEntrance *Settlement_GetEntrances(void) {
    if (SETTLEMENT_IS(RegionTrialOutpost)) return sEditorRegion_RegionTrialOutpostEntrances;
    if (SETTLEMENT_IS(RegionTrialHouse)) return sEditorRegion_RegionTrialHouseEntrances;
    return sEditorRegion_RegionTrialTrailEntrances;
}
const struct Trigger *Settlement_GetTriggers(void) {
    if (SETTLEMENT_IS(RegionTrialOutpost)) return sEditorRegion_RegionTrialOutpostTriggers;
    if (SETTLEMENT_IS(RegionTrialHouse)) return sEditorRegion_RegionTrialHouseTriggers;
    return sEditorRegion_RegionTrialTrailTriggers;
}
