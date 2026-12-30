/// @file
/// The violet forest of Namaris (docs/namaris-story.md). Lethe gives the party a
/// count of twenty and then walks her round between the trees; whoever she sees
/// goes back to the clearing they came from. The forest is drawn by
/// map_factory/violet_forest.py; violet_plan.py lays it out, proves that it can
/// always be crossed at a walk, and writes violet_plan.inc.
#include "event_layer.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "game.h"
#include "field.h"
#include "ashfall_lower_world.h"
#include "sprite_ids.h"
#include "text/msg_ids.h"
#include "story_scenes.h"
#include "save_block.h"
#include "shop.h"
#include "task.h"
#include "songs.h"
#include "script_operands.h"
#include "resource_ids.h"
#include "heart_campaign.h"

#include "item_ids.h"
#include "violet_plan.inc"

#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define ROUND_STOPS (sizeof(sVioletRounds[0]) / sizeof(sVioletRounds[0][0]))
enum { VIOLET_FROM_DUSKWATCH = 1, VIOLET_FROM_NORTH, VIOLET_BACK_TO_FIRST, VIOLET_BACK_TO_SECOND, VIOLET_FROM_FIGHT };
enum { VIOLET_ITS_ME = 90, VIOLET_FOUND, VIOLET_FIGHT, VIOLET_WON };
static s8 sPart, sStop, sFought; /* which stretch she walks, the stop she is on her way to, and whether they are just out of a fight with something else */

static void Violet_Start(void) { STORY_CALL(Violet_ItsMe, (void))() STORY_CALL_END; }
static void Violet_After(void) { STORY_CALL(Violet_Won, (void))() STORY_CALL_END; }
static void Violet_Caught(void) {
  STORY_CALL(Violet_Found, (void))() STORY_CALL_END;
  Event_SetExitRequest(sPart ? VIOLET_BACK_TO_SECOND : VIOLET_BACK_TO_FIRST);
  Event_End();
}
static void Violet_Fight(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  STORY_CALL(Violet_NotRunning, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_LETHE; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethGroundBackdrop;
    gSaveBlock.battleMusic = MUS_LETHE_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_VIOLET_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_VioletForest, VIOLET_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}

/* What she can see from where she is, looking along (dx, dz): seven tenths to either side of it, and nothing past a trunk or a fern. */
static s32 Violet_Sees(s32 hx, s32 hz, s32 dx, s32 dz, s32 x, s32 z) {
  s32 X = x - hx, Z = z - hz, far = X * X + Z * Z, ahead = X * dx + Z * dz, side = X * dz - Z * dx, i;
  if (far > VIOLET_SEES * VIOLET_SEES) return 0;
  if (side < 0) side = -side;
  if (far > VIOLET_NEAR * VIOLET_NEAR && (ahead <= 0 || side * 10 > ahead * 7)) return 0;
  for (i = 1; i <= 10; i++) {
    s32 cx = (hx + X * i / 10) >> 4, cz = (hz + Z * i / 10) >> 4;
    if (sVioletStops[cz][cx >> 3] >> (cx & 7) & 1) return 0;
  }
  return 1;
}
static void Violet_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId), *lethe = Actor_GetById(ACTOR_VIOLET_LETHE);
  const s16 *stop, *last;
  s32 x, z, hx, hz, dx, dz, part;
  if (leader == NULL || lethe == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_VIOLET_WON)) return;
  if (GameFlag_Get(FLAG_VIOLET_PENDING)) { gFieldWork->raisedTrigger = VIOLET_WON; return; }
  if (!GameFlag_Get(FLAG_VIOLET_COUNTING)) { gFieldWork->raisedTrigger = VIOLET_ITS_ME; return; }
  x = leader->x.part.pixel, z = leader->z.part.pixel;
  if (z < 176) { gFieldWork->raisedTrigger = VIOLET_FIGHT; return; }
  part = z < 592;
  if (part != sPart) { /* she is always ahead of them */
    s32 from = 0;
    if (sFought) { /* a fight does not put her on top of them: she is at the far end of her round */
      s32 i, best = -1;
      for (i = 0; i < (s32)ROUND_STOPS; i++) {
        s32 far;
        dx = sVioletRounds[part][i][0] - x, dz = sVioletRounds[part][i][1] - z, far = dx * dx + dz * dz;
        if (far > best) best = far, from = i;
      }
      sFought = 0;
    }
    sPart = part, sStop = from + 1 < (s32)ROUND_STOPS ? from + 1 : 0;
    Actor_SetPosition(ACTOR_VIOLET_LETHE, PIXELS(sVioletRounds[part][from][0]), PIXELS(sVioletRounds[part][from][1]));
    Actor_SetSpeed(ACTOR_VIOLET_LETHE, 0x10000, 0x8000);
    Actor_ResetAndSetPositionInMode2(ACTOR_VIOLET_LETHE, sVioletRounds[part][sStop][0], sVioletRounds[part][sStop][1]);
    return;
  }
  hx = lethe->x.part.pixel, hz = lethe->z.part.pixel;
  stop = sVioletRounds[part][sStop], last = sVioletRounds[part][sStop ? sStop - 1 : ROUND_STOPS - 1];
  dx = stop[0] - last[0], dz = stop[1] - last[1];
  if (Violet_Sees(hx, hz, dx, dz, x, z)) { gFieldWork->raisedTrigger = VIOLET_FOUND; return; }
  dx = stop[0] - hx, dz = stop[1] - hz;
  if (dx * dx + dz * dz < 16) {
    sStop = sStop + 1 < (s32)ROUND_STOPS ? sStop + 1 : 0;
    Actor_ResetAndSetPositionInMode2(ACTOR_VIOLET_LETHE, sVioletRounds[part][sStop][0], sVioletRounds[part][sStop][1]);
  }
}
s32 VioletForest_Initialize(void) {
  sPart = -1, sFought = GameFlag_Get(FLAG_KEEP_PARTY_POSITION) != 0;
  if (gSaveBlock.entrance != VIOLET_FROM_FIGHT || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_VIOLET_PENDING); /* the result counts the beaten */
  if (GameFlag_Get(FLAG_VIOLET_PENDING)) Actor_SetPosition(ACTOR_VIOLET_LETHE, PIXELS(512), PIXELS(192));
  if (!GameFlag_Get(FLAG_VIOLET_WON)) Task_Add(Violet_Task, TASK_PASS_FRAME - 10);
  return 0;
}

static const struct SceneEntrance sForestEntrances[] = {
    IN(VIOLET_FROM_DUSKWATCH, 544, 932, FACING_NORTH), IN(VIOLET_FROM_NORTH, 512, 32, FACING_SOUTH), IN(VIOLET_BACK_TO_FIRST, 544, 904, FACING_NORTH),
    IN(VIOLET_BACK_TO_SECOND, 224, 568, FACING_NORTH), IN(VIOLET_FROM_FIGHT, 512, 152, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sForestExits[] = {
    SCENE_EXITS(VioletForest), SCENE_EXIT(1, Duskwatch, 4), SCENE_EXIT(2, Solace, 1),
    SCENE_EXIT(VIOLET_BACK_TO_FIRST, VioletForest, VIOLET_BACK_TO_FIRST), SCENE_EXIT(VIOLET_BACK_TO_SECOND, VioletForest, VIOLET_BACK_TO_SECOND), SCENE_EXITS_END,
};
static const struct ActorTemplate sForestActors[] = {
    KEEPS_FACING(SPRITE_LETHE, -64, -64, FACING_SOUTH), KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH), {SCENE_TABLE_END},
};
static const struct Trigger sForestTriggers[] = {
    {TRIGGER_RAISED, VIOLET_ITS_ME, CONDITION_ALWAYS, EVENT(Violet_Start)}, {TRIGGER_RAISED, VIOLET_FOUND, CONDITION_ALWAYS, EVENT(Violet_Caught)},
    {TRIGGER_RAISED, VIOLET_FIGHT, CONDITION_ALWAYS, EVENT(Violet_Fight)}, {TRIGGER_RAISED, VIOLET_WON, CONDITION_ALWAYS, EVENT(Violet_After)},
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2},
    {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_VIOLET_CHEST_NEAR, FIND_ITEM(ITEM_POTION)}, {EXAMINE_TRIGGER(EXAMINE_CHEST), 101, FLAG_VIOLET_CHEST_FAR, FIND_ITEM(ITEM_WATER_OF_LIFE)},
    {TRIGGERS_END},
};
const struct SceneEntrance *Scene_GetEntrances(void) { return sForestEntrances; }
const u32 *Scene_GetExits(void) { return sForestExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return sForestActors; }
const struct Trigger *Scene_GetTriggers(void) { return sForestTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
