/// @file
/// Solace-Terrace, in Namaris (docs/namaris-story.md): where Makaria sent the
/// people of the outer streets, and what Nemesis left of it; and the one hut
/// that stands open. Drawn by map_factory/solace.py and solace_hut.py; the
/// scenes are field/story_solace.inc.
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

#define IN_HUT ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_SolaceHut)
#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
#define SOLACE_FROM_FIGHT 5
enum { SOLACE_NOBODY = 90, SOLACE_BLANKETS, SOLACE_NEMESIS, SOLACE_WON, SOLACE_ROOF };

static void Solace_Calls(void) { STORY_CALL(Solace_NobodyHere, (void))() STORY_CALL_END; }
static void Solace_Hut(void) { STORY_CALL(Solace_Blankets, (void))() STORY_CALL_END; }
static void Solace_After(void) { STORY_CALL(Solace_Won, (void))() STORY_CALL_END; }
static void Solace_Roof(void) { STORY_CALL(Solace_TheRoof, (void))() STORY_CALL_END; }
/* She comes once the party has been gone from here, and has met her at Deep Berth. */
static s32 Solace_SheIsThere(void) {
  return GameFlag_Get(FLAG_SOLACE_WON) && GameFlag_Get(FLAG_PERSEPHONE_MET) && !GameFlag_Get(FLAG_PERSEPHONE_ROOF) && gSaveBlock.entrance != SOLACE_FROM_FIGHT;
}
static void Solace_Fight(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  STORY_CALL(Solace_HerQuestion, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_NEMESIS; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethGroundBackdrop;
    gSaveBlock.battleMusic = MUS_ACHLYS_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_SOLACE_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_Solace, SOLACE_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Solace_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 z;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  z = leader->z.part.pixel;
  if (IN_HUT) { if (!GameFlag_Get(FLAG_SOLACE_BLANKETS)) gFieldWork->raisedTrigger = SOLACE_BLANKETS; }
  else if (GameFlag_Get(FLAG_SOLACE_PENDING)) gFieldWork->raisedTrigger = SOLACE_WON;
  else if (!GameFlag_Get(FLAG_SOLACE_READ)) { if (z < 348) gFieldWork->raisedTrigger = SOLACE_NOBODY; }
  else if (!GameFlag_Get(FLAG_SOLACE_WON)) { if (z < 212) gFieldWork->raisedTrigger = SOLACE_NEMESIS; }
  else if (Solace_SheIsThere() && z > 340 && z < 430) gFieldWork->raisedTrigger = SOLACE_ROOF;
}
s32 Solace_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (IN_HUT) {
    if (!GameFlag_Get(FLAG_SOLACE_BLANKETS)) Task_Add(Solace_Task, TASK_PASS_FRAME - 10);
    return 0;
  }
  if (gSaveBlock.entrance != SOLACE_FROM_FIGHT || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_SOLACE_PENDING); /* the result counts the beaten */
  if (GameFlag_Get(FLAG_SOLACE_PENDING)) Actor_SetPosition(ACTOR_SOLACE_NEMESIS, PIXELS(320), PIXELS(156));
  if (!GameFlag_Get(FLAG_SOLACE_WON) || Solace_SheIsThere()) Task_Add(Solace_Task, TASK_PASS_FRAME - 10);
  return 0;
}

static const struct SceneEntrance sSolaceEntrances[] = {
    IN(1, 320, 552, FACING_NORTH), IN(2, 456, 396, FACING_SOUTH), IN(4, 320, 32, FACING_SOUTH), IN(SOLACE_FROM_FIGHT, 320, 200, FACING_NORTH), {SCENE_TABLE_END},
};
static const struct SceneEntrance sSolaceHutEntrances[] = {IN(2, 240, 212, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sSolaceExits[] = {
    SCENE_EXITS(Solace), SCENE_EXIT(1, VioletForest, 2), SCENE_EXIT(2, SolaceHut, 2), SCENE_EXIT(4, LowerWorld, LOWER_WORLD_FROM(LOWER_SOLACE)), SCENE_EXITS_END,
};
static const u32 sHutExits[] = {SCENE_EXITS(SolaceHut), SCENE_EXIT(2, Solace, 2), SCENE_EXITS_END};
static const struct ActorTemplate sSolaceActors[] = {KEEPS_FACING(SPRITE_NEMESIS, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_PERSEPHONE, -64, -64, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END}};
static const struct ActorTemplate sHutActors[] = {FRIENDS, {SCENE_TABLE_END}};
static const struct Trigger sSolaceTriggers[] = {
    {TRIGGER_RAISED, SOLACE_NOBODY, CONDITION_ALWAYS, EVENT(Solace_Calls)}, {TRIGGER_RAISED, SOLACE_NEMESIS, CONDITION_ALWAYS, EVENT(Solace_Fight)}, {TRIGGER_RAISED, SOLACE_WON, CONDITION_ALWAYS, EVENT(Solace_After)}, {TRIGGER_RAISED, SOLACE_ROOF, CONDITION_ALWAYS, EVENT(Solace_Roof)},
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, {TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, MSGNO(MsgSolaceShut)}, {TRIGGERS_END},
};
static const struct Trigger sHutTriggers[] = {
    {TRIGGER_RAISED, SOLACE_BLANKETS, CONDITION_ALWAYS, EVENT(Solace_Hut)}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, CONDITION_ALWAYS, MSGNO(MsgSolaceBed)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 43, CONDITION_ALWAYS, MSGNO(MsgSolaceSoup)}, {TRIGGERS_END},
};
const struct SceneEntrance *Scene_GetEntrances(void) { return IN_HUT ? sSolaceHutEntrances : sSolaceEntrances; }
const u32 *Scene_GetExits(void) { return IN_HUT ? sHutExits : sSolaceExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return IN_HUT ? sHutActors : sSolaceActors; }
const struct Trigger *Scene_GetTriggers(void) { return IN_HUT ? sHutTriggers : sSolaceTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
