/// @file
/// PROTOTYPE: the world beneath Weyard (SceneId_LowerWorld), a second World
/// Map. See include/ashfall_lower_world.h.
///
/// There is no sun. Each land has its own light, and the palette drifts from
/// one to the next as the party travels: sLights holds the 224 colours of each,
/// sLightAt which one rules each 8 by 8 block of cells.

#include "event_layer.h"
#include "actor_script.h"
#include "actor.h"
#include "scene_tables.h"
#include "story_scenes.h"
#include "ability_ids.h"
#include "djinn_ids.h"
#include "character_ids.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "save_block.h"
#include "unit/overworld/overworld.h"
#include "unit/overworld/event_commands.h"
#include "sprite_ids.h"
#include "game.h"
#include "frame.h"
#include "field.h"
#include "script_operands.h"
#include "system/io_reg.h"
#include "io_reg.h"
#include "task.h"
#include "map_grid_scroll.h"
#include "ashfall_lower_world.h"
#include "pushed_stone.h"
#include "heart_campaign.h"
#include "ashfall_naval_pilot.h"
#include "world_map_render_work.h"
#include "graphics/palbuf.h"
#include "speaker.h"
#include "lower_world_light.inc"
#include "unit/shop/shop.h"
#include "item_ids.h"
#include "text/msg_ids.h"
#include "songs.h"
#include "harbour_mercy.inc"
#include "endless_stair.inc"
#include "bleakwatch.inc"
#include "weighhouse.inc"
#include "mirehaven.inc"
#include "threshold.inc"
#include "laid_table.inc"
#include "salt_vein.inc"

#ifndef ABS
#define ABS(v) ((v) < 0 ? -(v) : (v))
#endif
static u16 sColours[224];
static u8 sSettled, sLight;

/// Colours move one step of 31 toward the light here, every third frame.
/// The Obsidian Expanse's place in sLights.
#define LIGHT_OBSIDIAN 5

/// The lava's five colours (tools/ashfall_devkit/worldforge/nereth_tiles.json),
/// which breathe between their own shade and a brighter one, four seconds a turn.
static void GlowLava(void) {
  static const u8 sLava[5] = {159, 160, 165, 169, 174};
  s32 turn = gFrameCount >> 4 & 15, glow = (turn < 8 ? turn : 15 - turn), i;

  for (i = 0; i < 5; i++) {
    s32 c = sColours[sLava[i]], r = (c & 31) + (glow >> 1);
    s32 g = (c >> 5 & 31) + (glow >> 1);
    if (r > 31)
      r = 31;
    if (g > 31)
      g = 31;
    ((volatile u16 *)BG_PLTT)[sLava[i]] = r | g << 5 | (c & 0x7c00);
  }
}

static void LightTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  const u16 *want;
  s32 i, x, z, light, first;

  if (leader == NULL || (REG_DISPCNT & 7) != 2) { // a menu, or the R map
    sSettled = 0;
    return;
  }
  x = ((leader->x.fixed >> 16) - LOWER_MIN_X) >> 8;
  z = (leader->z.fixed >> 16) >> 8;
  if (x < 0 || z < 0 || x >= LIGHT_COLUMNS || z >= LIGHT_ROWS)
    return;
  light = sLightAt[z][x];
  first = sLight == 0xff; // coming in from a town it is dark already, not first a day in Weyard
  if (light != sLight) {
    sLight = light;
    sSettled = 0;
  }
  if (sSettled && light == LIGHT_OBSIDIAN && gFrameCount % 16 == 0)
    GlowLava();
  if (sSettled || (gFrameCount % 3 && !first))
    return;
  want = sLights[light];
  if (first)
    for (i = 1; i < 224; i++)
      sColours[i] = want[i];
  sSettled = 1;
  for (i = 1; i < 224; i++) {
    s32 a = sColours[i], b = want[i], r = a & 31, g = a >> 5 & 31, l = a >> 10 & 31;
    if (a != b) {
      s32 dr = (b & 31) - r, dg = (b >> 5 & 31) - g, db = (b >> 10 & 31) - l;
      sSettled = 0;
      r += (dr > 0) - (dr < 0);
      g += (dg > 0) - (dg < 0);
      l += (db > 0) - (db < 0);
      sColours[i] = r | g << 5 | l << 10;
    }
    ((volatile u16 *)BG_PLTT)[i] = sColours[i];
    /* What a closing menu puts back, or for a moment the world is Weyard's green and blue (the author, 24 December 2026). */
    gPaletteFadeWork->palette[i] = sColours[i];
  }
}

static s32 AlignToMap(struct Actor *actor) {
  struct WorldMapRenderWork *work = gMapGridWork[0];
  actor->sprite->rotation = work->rotation;
  actor->sprite->flags = 0;
  return 1;
}
static const s32 sAlignScript[] = {SC_CALL(AlignToMap), SC_END};

/// Raised past the actor's id, as on the surface (scene/world_map.c).
#define STEP_TRIGGER_AREA(actorId) (100 + (actorId))

/// Varethia's places stand where docs/varethia-continent chose for them on the
/// surface. Each has a picture of its own, by moonlight.
/// {its picture, where that is, where the party comes back to}
static const struct SceneEntrance sEntrances[] = {
    {WORLD_MAP_FROM_LALIVERO_EAST, CONDITION_ALWAYS, PASSAGE_X, 0, PASSAGE_Z + 28, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {WORLD_MAP_FROM_PORT_VEYLAN, CONDITION_ALWAYS, 7928, 0, 3936, FACING_EAST, 0, -1, -1, -1, -1, 0},
#define BACK(place, ...) BACK_AT(place, __VA_ARGS__)
#define BACK_AT(place, x, z) {LOWER_WORLD_FROM(place), CONDITION_ALWAYS, x, 0, z, FACING_SOUTH, 0, -1, -1, -1, -1, 0}
    BACK(LOWER_PASSAGE, PASSAGE_X, PASSAGE_Z + 28),
    BACK(LOWER_PORT_VEYLAN, 7928, 3936),
    BACK(LOWER_ELDERMERE, ELDERMERE_BACK),
    BACK(LOWER_CAER_VARETH, CAER_VARETH_BACK),
    BACK(LOWER_DUNRATH, DUNRATH_BACK),
    BACK(LOWER_HOLLOW_CROWN, HOLLOW_CROWN_BACK),
    BACK(LOWER_SEPULCHER, SEPULCHER_BACK),
    BACK(LOWER_HARBOUR_MERCY, HARBOUR_MERCY_X, HARBOUR_MERCY_Z + 28),
    BACK(LOWER_BLEAKWATCH, BLEAKWATCH_X, BLEAKWATCH_Z + 28),
    BACK(LOWER_MIREHAVEN, MIREHAVEN_X, MIREHAVEN_Z + 28),
    BACK(LOWER_THRESHOLD, THRESHOLD_X, THRESHOLD_Z + 28),
    BACK(LOWER_DEEP_BERTH, DEEP_BERTH_X, DEEP_BERTH_Z + 28),
    BACK(LOWER_SHOAL_MARKET, SHOAL_MARKET_X, SHOAL_MARKET_Z + 28),
    BACK(LOWER_LOCKWORKS, LOCKWORKS_X, LOCKWORKS_Z + 28),
    BACK(LOWER_LAST_QUAYS, LAST_QUAYS_X, LAST_QUAYS_Z + 28),
    BACK(LOWER_UNDERTOW, UNDERTOW_X, UNDERTOW_Z + 28),
    BACK(LOWER_INFIRMARY, INFIRMARY_X, INFIRMARY_Z + 28),
    BACK(LOWER_HIGH_ROOST, HIGH_ROOST_X, HIGH_ROOST_Z + 28),
    BACK(LOWER_REEDHAVEN, REEDHAVEN_X, REEDHAVEN_Z + 28),
    BACK(LOWER_GROTTO, GROTTO_X, GROTTO_Z + 28),
    BACK(LOWER_DUSKWATCH, DUSKWATCH_X, DUSKWATCH_Z + 28),
    BACK(LOWER_SOLACE, SOLACE_X, SOLACE_Z + 28),
    BACK(LOWER_CANYON, CANYON_X, CANYON_Z + 28),
    BACK(LOWER_CATHEDRAL, CATHEDRAL_X, CATHEDRAL_Z + 28),
    BACK(LOWER_FOUNDRY, FOUNDRY_X, FOUNDRY_Z + 28),
    BACK(LOWER_CINDERPOST, CINDERPOST_X, CINDERPOST_Z - 28),
    {LOWER_WORLD_NAMARIS_BEACH, CONDITION_ALWAYS, NAMARIS_BERTH_X, 0, NAMARIS_BERTH_Z - 32, FACING_NORTH, 0, -1, -1, -1, -1, 0}, /* out of Bram's boat */
    {LOWER_WORLD_RECOVERY_ENTRANCE, CONDITION_ALWAYS, NAVAL_MAIN_LAND_X, 0, NAVAL_MAIN_LAND_Z, FACING_EAST, 0, -1, -1, -1, -1, 0},
#undef BACK
#undef BACK_AT
    {SCENE_TABLE_END},
};
static const u32 sExits[] = {
    SCENE_EXITS(LowerWorld),
    SCENE_EXIT(LOWER_PASSAGE + 1, EndlessStair, 2),
    SCENE_EXIT(LOWER_PORT_VEYLAN + 1, NorthroadPortVeylan, 1),
    SCENE_EXIT(LOWER_ELDERMERE + 1, NorthroadEldermere, 1),
    SCENE_EXIT(LOWER_CAER_VARETH + 1, NorthroadCaerVareth, 1),
    SCENE_EXIT(LOWER_DUNRATH + 1, NorthroadDunrathCitadelF1, 1),
    SCENE_EXIT(LOWER_HOLLOW_CROWN + 1, NorthroadHollowCrownF1, 1),
    SCENE_EXIT(LOWER_SEPULCHER + 1, NorthroadSepulcherF1, 1),
    SCENE_EXIT(LOWER_HARBOUR_MERCY + 1, HarbourMercy, 1),
    SCENE_EXIT(LOWER_BLEAKWATCH + 1, Bleakwatch, 1),
    SCENE_EXIT(LOWER_MIREHAVEN + 1, Mirehaven, 1),
    SCENE_EXIT(LOWER_THRESHOLD + 1, SilentThreshold, 1),
    SCENE_EXIT(LOWER_DEEP_BERTH + 1, DeepBerth, 1),
    SCENE_EXIT(LOWER_SHOAL_MARKET + 1, ShoalMarket, 1),
    SCENE_EXIT(LOWER_LOCKWORKS + 1, Lockworks, 1),
    SCENE_EXIT(LOWER_LAST_QUAYS + 1, LastQuays, 1),
    SCENE_EXIT(LOWER_UNDERTOW + 1, UndertowCisterns, 1),
    SCENE_EXIT(LOWER_INFIRMARY + 1, SealedInfirmary, 1),
    SCENE_EXIT(LOWER_HIGH_ROOST + 1, HighRoost, 1),
    SCENE_EXIT(LOWER_REEDHAVEN + 1, Reedhaven, 1),
    SCENE_EXIT(LOWER_GROTTO + 1, CascadeGrotto, 1),
    SCENE_EXIT(LOWER_DUSKWATCH + 1, Duskwatch, 1),
    SCENE_EXIT(LOWER_SOLACE + 1, Solace, 4),
    SCENE_EXIT(LOWER_CANYON + 1, Canyon, 1),
    SCENE_EXIT(LOWER_CATHEDRAL + 1, Cathedral, 1),
    SCENE_EXIT(LOWER_FOUNDRY + 1, Foundry, 1),
    SCENE_EXIT(LOWER_CINDERPOST + 1, Cinderpost, 1),
    SCENE_EXITS_END,
};
#define PLACE(sprite, x, z, facing)                                            \
  {sprite, CONDITION_ALWAYS, (s32)sAlignScript, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
static const struct ActorTemplate sActors[] = {
    PLACE(SPRITE_NERETH_WAY_UP, PASSAGE_X, PASSAGE_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_PORT_VEYLAN, NAVAL_VEYLAN_ICON_X, NAVAL_VEYLAN_ICON_Z, FACING_EAST),
    PLACE(SPRITE_NERETH_ELDERMERE, ELDERMERE_X, ELDERMERE_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_CAER_VARETH, CAER_VARETH_X, CAER_VARETH_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_DUNRATH, DUNRATH_X, DUNRATH_Z, FACING_SOUTH),
    PLACE(SPRITE_WORLD_MAP_HOLLOW_CROWN, HOLLOW_CROWN_X, HOLLOW_CROWN_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_SEPULCHER, SEPULCHER_X, SEPULCHER_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_HARBOUR_MERCY, HARBOUR_MERCY_X, HARBOUR_MERCY_Z, FACING_EAST),
    PLACE(SPRITE_NERETH_BLEAKWATCH, BLEAKWATCH_X, BLEAKWATCH_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_MIREHAVEN, MIREHAVEN_X, MIREHAVEN_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_THRESHOLD, THRESHOLD_X, THRESHOLD_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_DEEP_BERTH, DEEP_BERTH_X, DEEP_BERTH_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_SHOAL_MARKET, SHOAL_MARKET_X, SHOAL_MARKET_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_LOCKWORKS, LOCKWORKS_X, LOCKWORKS_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_LAST_QUAYS, LAST_QUAYS_X, LAST_QUAYS_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_UNDERTOW_DRAIN, UNDERTOW_X, UNDERTOW_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_INFIRMARY, INFIRMARY_X, INFIRMARY_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_HIGH_ROOST, HIGH_ROOST_X, HIGH_ROOST_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_REEDHAVEN, REEDHAVEN_X, REEDHAVEN_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_CASCADE_GROTTO, GROTTO_X, GROTTO_Z, FACING_SOUTH),
    PLACE(SPRITE_NERETH_DUSKWATCH, DUSKWATCH_X, DUSKWATCH_Z, FACING_SOUTH),
    /* the forest is the way there the first time */
    {SPRITE_NERETH_SOLACE, IF_FLAG_SET(FLAG_SOLACE_WON), (s32)sAlignScript, PIXELS(SOLACE_X), 0, PIXELS(SOLACE_Z), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_CANYON, IF_FLAG_SET(FLAG_SOLACE_WON), (s32)sAlignScript, PIXELS(CANYON_X), 0, PIXELS(CANYON_Z), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_CATHEDRAL, IF_FLAG_SET(FLAG_SUN_WON), (s32)sAlignScript, PIXELS(CATHEDRAL_X), 0, PIXELS(CATHEDRAL_Z), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_FOUNDRY, IF_FLAG_SET(FLAG_SUN_WON), (s32)sAlignScript, PIXELS(FOUNDRY_X), 0, PIXELS(FOUNDRY_Z), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_CINDERPOST, IF_FLAG_SET(FLAG_VAELEN_CAME), (s32)sAlignScript, PIXELS(CINDERPOST_X), 0, PIXELS(CINDERPOST_Z), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
#define DOOR(place) {TRIGGER_EXIT, STEP_TRIGGER_AREA(ACTOR_FIRST_PLACED + place), CONDITION_ALWAYS, place + 1}
static const struct Trigger sTriggers[] = {
    DOOR(LOWER_PASSAGE), DOOR(LOWER_PORT_VEYLAN), DOOR(LOWER_ELDERMERE), DOOR(LOWER_CAER_VARETH),
    DOOR(LOWER_DUNRATH), DOOR(LOWER_HOLLOW_CROWN), DOOR(LOWER_SEPULCHER),
    DOOR(LOWER_HARBOUR_MERCY), DOOR(LOWER_BLEAKWATCH), DOOR(LOWER_MIREHAVEN), DOOR(LOWER_THRESHOLD), DOOR(LOWER_DEEP_BERTH), DOOR(LOWER_SHOAL_MARKET), DOOR(LOWER_LOCKWORKS), DOOR(LOWER_LAST_QUAYS), DOOR(LOWER_UNDERTOW), DOOR(LOWER_INFIRMARY), DOOR(LOWER_HIGH_ROOST), DOOR(LOWER_REEDHAVEN), DOOR(LOWER_GROTTO), DOOR(LOWER_DUSKWATCH),
    {TRIGGER_EXIT, STEP_TRIGGER_AREA(ACTOR_FIRST_PLACED + LOWER_SOLACE), IF_FLAG_SET(FLAG_SOLACE_WON), LOWER_SOLACE + 1},
    {TRIGGER_EXIT, STEP_TRIGGER_AREA(ACTOR_FIRST_PLACED + LOWER_CANYON), IF_FLAG_SET(FLAG_SOLACE_WON), LOWER_CANYON + 1},
    {TRIGGER_EXIT, STEP_TRIGGER_AREA(ACTOR_FIRST_PLACED + LOWER_CATHEDRAL), IF_FLAG_SET(FLAG_SUN_WON), LOWER_CATHEDRAL + 1},
    {TRIGGER_EXIT, STEP_TRIGGER_AREA(ACTOR_FIRST_PLACED + LOWER_FOUNDRY), IF_FLAG_SET(FLAG_SUN_WON), LOWER_FOUNDRY + 1},
    {TRIGGER_EXIT, STEP_TRIGGER_AREA(ACTOR_FIRST_PLACED + LOWER_CINDERPOST), IF_FLAG_SET(FLAG_VAELEN_CAME), LOWER_CINDERPOST + 1},
    {TRIGGERS_END},
};

/// As the surface's WorldMap_UpdateAreaContacts: pictures near the view, and
/// the step into one.
static void ContactTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 i;

  if (leader == NULL)
    return;
  GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA); // once kept the sea quiet; saves may hold it
  for (i = 0; i < LOWER_PLACE_COUNT; i++) {
    struct Actor *actor = Actor_GetById(ACTOR_FIRST_PLACED + i);
    s32 dx, dz;
    if (actor == NULL)
      continue;
    dx = ABS(actor->x.fixed - leader->x.fixed) >> 16;
    dz = ABS(actor->z.fixed - leader->z.fixed) >> 16;
    actor->spriteStorageKind = dx < 190 && dz < 330;
    if (dx + dz < 18 && !NAVAL_PILOT_ACTIVE(gSaveBlock.movementMode) &&
        GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) == 0) {
      GameFlag_Set(LOWER_WORLD_FOUND_FLAG(i));
      gFieldWork->stepTrigger = STEP_TRIGGER_AREA(ACTOR_FIRST_PLACED + i);
    }
  }
}

s32 LowerWorld_Initialize(void) {
  s32 i;
  if (HARBOUR_MERCY_IS_HERE || BLEAKWATCH_IS_HERE || BLEAK_ROOMS_ARE_HERE || MIREHAVEN_IS_HERE || MIRE_ROOMS_ARE_HERE) {
    GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
    if (BLEAKWATCH_IS_HERE) Bleak_Initialize();
    if (BLEAK_ROOMS_ARE_HERE) Bleak_RoomsInitialize();
    if (MIREHAVEN_IS_HERE && GameFlag_Get(FLAG_GRAIN_AGREED)) Actor_SetPosition(MIRE_PELL, PIXELS(-32), PIXELS(256)); /* he has gone home */
    return 0;
  }
  if (THRESHOLD_IS_HERE || THRESHOLD_STONES_ARE_HERE) {
    Thresh_Initialize();
    return 0;
  }
  if (SALT_VEIN_IS_HERE) {
    Salt_Initialize();
    return 0;
  }
  if (LAID_TABLE_IS_HERE) {
    Laid_Initialize();
    return 0;
  }
  if (WEIGHHOUSE_IS_HERE) {
    Weigh_Initialize();
    return 0;
  }
  if (ENDLESS_STAIR_IS_HERE) {
    GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
    Import_ActorSetAnimation(STAIR_CRACK, 3); /* open, as on the other side (SPRITE_VIOLET_CRACK) */
    if (Actor_GetById(STAIR_CRACK)) Actor_GetById(STAIR_CRACK)->collisionFlags &= ~ACTOR_SOLID;
    Stair_LightTask();
    Task_Add(Stair_LightTask, TASK_PASS_FRAME);
    return 0;
  }
  sSettled = 0;
  sLight = 0xff;
  for (i = 0; i < 224; i++)
    sColours[i] = ((volatile u16 *)BG_PLTT)[i];
  GameFlag_Set(FLAG_RETREAT_BLOCKED);
  GameFlag_Clear(FLAG_SHOW_AREA_NAME);
  gFieldWork->transition = SCENE_TRANSITION(TRANSITION_CENTRE_LINE, 0);
  gFieldWork->transitionFrames = 16;
  WaitFrames(1);
  FieldCamera_SetSpeedParameters(PIXELS(8), PIXELS(1));
  Task_Add(LightTask, TASK_PASS_FRAME + 16);
  Task_Add(ContactTask, TASK_PASS_FRAME);
  return 0;
}

const struct SceneEntrance *Scene_GetEntrances(void) { return HARBOUR_MERCY_IS_HERE ? sHarbourMercyEntrances : ENDLESS_STAIR_IS_HERE ? sStairEntrances : BLEAKWATCH_IS_HERE ? sBleakEntrances : BLEAK_ROOMS_ARE_HERE ? sBleakRoomEntrances : WEIGHHOUSE_IS_HERE ? sWeighEntrances : MIREHAVEN_IS_HERE ? sMireEntrances : MIRE_ROOMS_ARE_HERE ? sMireRoomEntrances : THRESHOLD_IS_HERE ? sThreshEntrances : THRESHOLD_STONES_ARE_HERE ? sThreshStonesEntrances : SALT_VEIN_IS_HERE ? sSaltEntrances : LAID_TABLE_IS_HERE ? sLaidEntrances : sEntrances; }
const u32 *Scene_GetExits(void) { return HARBOUR_MERCY_IS_HERE ? sHarbourMercyExits : ENDLESS_STAIR_IS_HERE ? sStairExits : BLEAKWATCH_IS_HERE ? sBleakExits : BLEAK_ROOMS_ARE_HERE ? sBleakRoomExits : WEIGHHOUSE_IS_HERE ? sWeighExits : MIREHAVEN_IS_HERE ? sMireExits : MIRE_ROOMS_ARE_HERE ? sMireRoomExits : THRESHOLD_IS_HERE ? sThreshExits : THRESHOLD_STONES_ARE_HERE ? sThreshStonesExits : SALT_VEIN_IS_HERE ? sSaltExits : LAID_TABLE_IS_HERE ? sLaidExits : sExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return HARBOUR_MERCY_IS_HERE ? sHarbourMercyActors : ENDLESS_STAIR_IS_HERE ? sStairActors : BLEAKWATCH_IS_HERE ? sBleakActors : BLEAK_ROOMS_ARE_HERE ? sBleakRoomActors : WEIGHHOUSE_IS_HERE ? sWeighActors : MIREHAVEN_IS_HERE ? sMireActors : MIRE_ROOMS_ARE_HERE ? sMireRoomActors : THRESHOLD_IS_HERE ? sThreshActors : THRESHOLD_STONES_ARE_HERE ? sThreshStonesActors : SALT_VEIN_IS_HERE ? sSaltActors : LAID_TABLE_IS_HERE ? sLaidActors : sActors; }
const struct Trigger *Scene_GetTriggers(void) { return HARBOUR_MERCY_IS_HERE ? sHarbourMercyTriggers : ENDLESS_STAIR_IS_HERE ? sStairTriggers : BLEAKWATCH_IS_HERE ? sBleakTriggers : BLEAK_ROOMS_ARE_HERE ? sBleakRoomTriggers : WEIGHHOUSE_IS_HERE ? sWeighTriggers : MIREHAVEN_IS_HERE ? sMireTriggers : MIRE_ROOMS_ARE_HERE ? sMireRoomTriggers : THRESHOLD_IS_HERE ? sThreshTriggers : THRESHOLD_STONES_ARE_HERE ? sThreshStonesTriggers : SALT_VEIN_IS_HERE ? sSaltTriggers : LAID_TABLE_IS_HERE ? sLaidTriggers : sTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
