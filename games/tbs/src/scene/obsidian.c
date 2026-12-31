/// @file
/// The Obsidian Expanse (docs/obsidian-story.md): Cinderpost, the mining camp
/// on a shelf of black rock over the lava. Drawn by map_factory/cinderpost.py;
/// the scenes are field/story_obsidian.inc.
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
#include "task.h"
#include "songs.h"
#include "script_operands.h"
#include "resource_ids.h"
#include "heart_campaign.h"
#include "item_ids.h"

#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define STANDS(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, 0, 0}
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
enum { CINDER_EAT = 90, CINDER_KAELEN };

static void Cinder_Cook(void) { STORY_CALL(Cinder_EatFirst, (void))() STORY_CALL_END; }
static void Cinder_Bowl(void) { STORY_CALL(Cinder_TalkToCook, (void))() STORY_CALL_END; }
static void Cinder_Mine(void) { STORY_CALL(Cinder_GetOut, (void))() STORY_CALL_END; }

static void Cinder_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 z;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  z = leader->z.part.pixel;
  if (!GameFlag_Get(FLAG_CINDER_COOK)) { if (z < 452) gFieldWork->raisedTrigger = CINDER_EAT; }
  else if (!GameFlag_Get(FLAG_CINDER_MINE) && z < 232) gFieldWork->raisedTrigger = CINDER_KAELEN;
}
s32 Obsidian_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (GameFlag_Get(FLAG_CINDER_MINE)) { /* they have gone down */
    Actor_SetPosition(ACTOR_CINDER_KAELEN, PIXELS(-64), PIXELS(-64));
    Actor_SetPosition(ACTOR_CINDER_EBBA, PIXELS(-64), PIXELS(-64));
  }
  if (!GameFlag_Get(FLAG_CINDER_MINE)) Task_Add(Cinder_Task, TASK_PASS_FRAME - 10);
  return 0;
}

static const struct SceneEntrance sCinderEntrances[] = {IN(1, 344, 600, FACING_NORTH), IN(3, 352, 176, FACING_SOUTH), {SCENE_TABLE_END}};
static const u32 sCinderExits[] = {SCENE_EXITS(Cinderpost), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_CINDERPOST)), SCENE_EXITS_END};
static const struct ActorTemplate sCinderActors[] = {
    STANDS(SPRITE_CINDER_WOMAN, 264, 398, FACING_EAST), KEEPS_FACING(SPRITE_FIRE, 290, 402, FACING_SOUTH),
    KEEPS_FACING(SPRITE_KAELEN, 364, 186, FACING_WEST), KEEPS_FACING(SPRITE_EBBA, 330, 190, FACING_EAST),
    STANDS(SPRITE_NERETH_CINDER_MINER, 474, 344, FACING_WEST), STANDS(SPRITE_NERETH_CINDER_WOMAN_MINER, 248, 438, FACING_NORTHEAST),
    STANDS(SPRITE_NERETH_CINDER_LAD, 236, 316, FACING_SOUTH), STANDS(SPRITE_NERETH_CINDER_OLD_MINER, 132, 524, FACING_SOUTH),
    FRIENDS, {SCENE_TABLE_END},
};
static const struct Trigger sCinderTriggers[] = {
    {TRIGGER_RAISED, CINDER_EAT, CONDITION_ALWAYS, EVENT(Cinder_Cook)}, {TRIGGER_RAISED, CINDER_KAELEN, CONDITION_ALWAYS, EVENT(Cinder_Mine)},
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_TALK, ACTOR_CINDER_COOK, CONDITION_ALWAYS, EVENT(Cinder_Bowl)},
    {TRIGGER_TALK, ACTOR_CINDER_MINER, CONDITION_ALWAYS, MSGNO(MsgCinderMinerDug)},
    {TRIGGER_TALK, ACTOR_CINDER_WOMAN_MINER, CONDITION_ALWAYS, MSGNO(MsgCinderMinerKaelen)},
    {TRIGGER_TALK, ACTOR_CINDER_LAD, CONDITION_ALWAYS, MSGNO(MsgCinderMinerLad)},
    {TRIGGER_TALK, ACTOR_CINDER_OLD_MINER, CONDITION_ALWAYS, MSGNO(MsgCinderMinerOld)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, MSGNO(MsgCinderAsleep)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, CONDITION_ALWAYS, MSGNO(MsgCinderPots)},
    {TRIGGERS_END},
};
const struct SceneEntrance *Scene_GetEntrances(void) { return sCinderEntrances; }
const u32 *Scene_GetExits(void) { return sCinderExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return sCinderActors; }
const struct Trigger *Scene_GetTriggers(void) { return sCinderTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
