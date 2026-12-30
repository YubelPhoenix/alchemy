/// @file
/// The Mirror-Foundry, in Namaris (docs/namaris-story.md), and the works at its
/// end. Isaac carries a lamp. Lit, it comes back off the mirrors, and nobody
/// can walk between them; put out, only the warm pipes under the floor show,
/// and nobody can walk where there are none. It is lit and put out at the
/// braziers. Both pictures of the place are kept on the map, one beside the
/// other (map_factory/foundry.py), and one of them is copied over the ground.
/// foundry_plan.py walks through every way there is.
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
#include "ability_ids.h"
#include "text/msg_ids.h"
#include "story_scenes.h"
#include "save_block.h"
#include "task.h"
#include "songs.h"
#include "script_operands.h"
#include "item_ids.h"
#include "djinn_ids.h"
#include "resource_ids.h"
#include "heart_campaign.h"

struct GrottoFall { u8 left, top, floor, floorRows, foot; u16 stays; };
#define IN_HEART ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_FoundryHeart)
#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
#define FROM_FIGHT 5
/* What can be looked at: a brazier, the glare, the dark. */
enum { LOOK_BRAZIER = 50, LOOK_GLARE, LOOK_DARK };
enum { HEART_MEET = 90, HEART_WON };
/* The place in squares; the picture with the lamp out stands right of the one with it lit. The ground shown is a third, beside them both. */
#define WIDE 39
#define HIGH 33
#define BRAZIERS 5

static void Foundry_Show(void) {
  s32 from = GameFlag_Get(FLAG_FOUNDRY_DARK) ? WIDE : 0;
  MapGrid_CopyMetatileCellsRect(from, HIGH, WIDE, HIGH, 0, 0);
  MapGrid_CopyCellAttributeRect(from, HIGH, WIDE, HIGH, 0, 0);
}
static void Foundry_TouchBrazier(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_FOUNDRY_DARK)) {
    GameFlag_Clear(FLAG_FOUNDRY_DARK);
    Sound_PlaySong(SE_FLAME_FLARE);
  } else {
    GameFlag_Set(FLAG_FOUNDRY_DARK);
    Sound_PlaySong(SE_WHOOSH);
  }
  Event_WaitFrames(6);
  Foundry_Show();
  Event_WaitFrames(14);
  Event_End();
}

static void Heart_After(void) { STORY_CALL(Foundry_TheBeds, (void))() STORY_CALL_END; }
static void Heart_Fight(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  STORY_CALL(Foundry_NotEnough, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_MAKARIA_ALECTO; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethFoundryBackdrop;
    gSaveBlock.battleMusic = MUS_NAMARIS_FOUR_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_FOUNDRY_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_FoundryHeart, FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Heart_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_FOUNDRY_WON) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_FOUNDRY_PENDING)) gFieldWork->raisedTrigger = HEART_WON;
  else if (leader->z.part.pixel < 246) gFieldWork->raisedTrigger = HEART_MEET;
}
s32 Foundry_Initialize(void) {
  s32 i;
  if (IN_HEART) GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA); /* only the two of them */
  if (!IN_HEART) {
    if (gSaveBlock.entrance == 1 && !GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) GameFlag_Clear(FLAG_FOUNDRY_DARK); /* they come in with it lit */
    for (i = 0; i < BRAZIERS; i++) Import_ActorSetAnimation(ACTOR_FIRST_PLACED + i, TORCH_ANIMATION_LIT);
    Foundry_Show();
    return 0;
  }
  if (gSaveBlock.entrance != FROM_FIGHT || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_FOUNDRY_PENDING); /* the result counts the beaten */
  if (GameFlag_Get(FLAG_FOUNDRY_PENDING)) Actor_SetPosition(ACTOR_FOUNDRY_MAKARIA, PIXELS(168), PIXELS(162));
  if (GameFlag_Get(FLAG_FOUNDRY_WON)) {
    Actor_SetPosition(ACTOR_FOUNDRY_MAKARIA, PIXELS(168), PIXELS(162));
    Actor_SetPosition(ACTOR_FOUNDRY_ALECTO, PIXELS(240), PIXELS(124));
    Actor_SetPosition(ACTOR_FOUNDRY_HEART, PIXELS(216), PIXELS(176));
    Import_ActorSetAnimation(ACTOR_FOUNDRY_HEART, 1);
  } else Task_Add(Heart_Task, TASK_PASS_FRAME - 10);
  return 0;
}

static const struct SceneEntrance sFoundryEntrances[] = {IN(1, 360, 504, FACING_NORTH), IN(2, 552, 72, FACING_SOUTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sHeartEntrances[] = {IN(1, 168, 282, FACING_NORTH), IN(FROM_FIGHT, 168, 200, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sFoundryExits[] = {SCENE_EXITS(Foundry), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_FOUNDRY)), SCENE_EXIT(2, FoundryHeart, 1), SCENE_EXITS_END};
static const u32 sHeartExits[] = {SCENE_EXITS(FoundryHeart), SCENE_EXIT(1, Foundry, 2), SCENE_EXITS_END};
static const struct ActorTemplate sFoundryActors[] = {
    KEEPS_FACING(SPRITE_TORCH, 408, 78, FACING_SOUTH),
    KEEPS_FACING(SPRITE_TORCH, 312, 174, FACING_SOUTH),
    KEEPS_FACING(SPRITE_TORCH, 120, 270, FACING_SOUTH),
    KEEPS_FACING(SPRITE_TORCH, 504, 270, FACING_SOUTH),
    KEEPS_FACING(SPRITE_TORCH, 312, 462, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sHeartActors[] = {
    KEEPS_FACING(SPRITE_MAKARIA, 168, 156, FACING_NORTH), KEEPS_FACING(SPRITE_ALECTO, 222, 124, FACING_WEST), KEEPS_FACING(SPRITE_FIRE, -64, -64, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct Trigger sFoundryTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), LOOK_BRAZIER, CONDITION_ALWAYS, EVENT(Foundry_TouchBrazier)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), LOOK_GLARE, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgFoundryGlare))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), LOOK_DARK, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgFoundryDark))},
    {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_FOUNDRY_CHEST, FIND_ITEM(ITEM_WATER_OF_LIFE)}, {TRIGGERS_END},
};
static const struct Trigger sHeartTriggers[] = {
    {TRIGGER_RAISED, HEART_MEET, CONDITION_ALWAYS, EVENT(Heart_Fight)}, {TRIGGER_RAISED, HEART_WON, CONDITION_ALWAYS, EVENT(Heart_After)}, {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGERS_END},
};
const struct SceneEntrance *Scene_GetEntrances(void) { return IN_HEART ? sHeartEntrances : sFoundryEntrances; }
const u32 *Scene_GetExits(void) { return IN_HEART ? sHeartExits : sFoundryExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return IN_HEART ? sHeartActors : sFoundryActors; }
const struct Trigger *Scene_GetTriggers(void) { return IN_HEART ? sHeartTriggers : sFoundryTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
