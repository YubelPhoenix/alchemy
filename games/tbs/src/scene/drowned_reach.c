/// @file
/// The Drowned Reach, the fourth land of Nereth (docs/nereth-places-and-story.md,
/// "Drowned Reach, story and lines"). The Last Quays are a wooden town in a
/// ring round a cove whose streets are already under water. The map is drawn by
/// map_factory/last_quays.py. The six houses are map_factory/quays_rooms.py.
/// Cassian's scene is field/story_reach.inc.
/// Nothing leads there yet.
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
#include "unit/shop/shop.h"
#include "text/msg_ids.h"
#include "story_scenes.h"

#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define OUT(n) {TRIGGER_EXIT, n, CONDITION_ALWAYS, n}
#define PERSON(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_PARTY, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define TALK(who, flag, event) {TRIGGER_TALK, who, flag, event}
#define MIND(who, flag, message) {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), who, flag, message}
#define BEFORE_AFTER(who, before, after) TALK(who, FLAG_REACH_DRAINED, before), TALK(who, IF_FLAG_SET(FLAG_REACH_DRAINED), after)
enum { STOCK_LAST_QUAYS = 45 };
#define SCENE_IS(name) ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_##name)
/* 1 is the road north, 8 the end of the pier; the doors are 2 Cassian's, 3 the inn, 4 the shop, and three homes. */
static const struct SceneEntrance sQuayEntrances[] = {
    IN(1, 344, 40, FACING_SOUTH), IN(2, 440, 152, FACING_SOUTH), IN(3, 248, 168, FACING_SOUTH), IN(4, 536, 152, FACING_SOUTH), IN(5, 168, 184, FACING_SOUTH),
    IN(6, 184, 504, FACING_SOUTH), IN(7, 696, 520, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sQuayExits[] = {
    SCENE_EXITS(LastQuays), SCENE_EXIT(2, LastQuaysRooms, 2), SCENE_EXIT(3, LastQuaysRooms, 3), SCENE_EXIT(4, LastQuaysRooms, 4), SCENE_EXIT(5, LastQuaysRooms, 5),
    SCENE_EXIT(6, LastQuaysRooms, 6), SCENE_EXIT(7, LastQuaysRooms, 7), SCENE_EXITS_END,
};
enum { QUAY_MAN = ACTOR_FIRST_PLACED, QUAY_FISHER, QUAY_BOY };
static const struct ActorTemplate sQuayActors[] = {
    PERSON(SPRITE_NERETH_QUAY_MAN, 456, 184, FACING_SOUTH), PERSON(SPRITE_NERETH_QUAY_FISHER, 408, 696, FACING_WEST), PERSON(SPRITE_NERETH_QUAY_BOY, 344, 520, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct Trigger sQuayTriggers[] = {
    TALK(QUAY_MAN, CONDITION_ALWAYS, MSGNO(MsgQuayMan)), TALK(QUAY_FISHER, CONDITION_ALWAYS, MSGNO(MsgQuayFisher)),
    BEFORE_AFTER(QUAY_BOY, MSGNO(MsgQuayBoy), MSGNO(MsgQuayBoyAfter)),
    OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), {TRIGGERS_END}};

static const struct SceneEntrance sHouseEntrances[] = {
    IN(2, 144, 216, FACING_NORTH), IN(3, 592, 168, FACING_NORTH), IN(4, 864, 120, FACING_NORTH), IN(5, 128, 488, FACING_NORTH), IN(6, 416, 536, FACING_NORTH), IN(7, 752, 536, FACING_NORTH),
    {SCENE_TABLE_END},
};
static const u32 sHouseExits[] = {
    SCENE_EXITS(LastQuaysRooms), SCENE_EXIT(2, LastQuays, 2), SCENE_EXIT(3, LastQuays, 3), SCENE_EXIT(4, LastQuays, 4), SCENE_EXIT(5, LastQuays, 5),
    SCENE_EXIT(6, LastQuays, 6), SCENE_EXIT(7, LastQuays, 7), SCENE_EXITS_END,
};
enum { HOUSE_INNKEEPER = ACTOR_QUAY_CASSIAN + 1, HOUSE_SELLER, HOUSE_BROTHER, HOUSE_GRANDMOTHER, HOUSE_GIRL };
static const struct ActorTemplate sHouseActors[] = {
    KEEPS_FACING(SPRITE_NERETH_CASSIAN, 152, 104, FACING_NORTH), PERSON(SPRITE_NERETH_QUAY_INNKEEPER, 568, 152, FACING_SOUTH), PERSON(SPRITE_NERETH_QUAY_SELLER, 904, 72, FACING_SOUTH),
    PERSON(SPRITE_NERETH_QUAY_BROTHER, 72, 440, FACING_SOUTH), PERSON(SPRITE_NERETH_QUAY_GRANDMOTHER, 408, 504, FACING_EAST), PERSON(SPRITE_NERETH_QUAY_GIRL, 728, 488, FACING_SOUTH),
    KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH), /* out for Cassian */
    {SCENE_TABLE_END},
};
static void Say(s32 actor, s32 message) {
  Event_SetMessageId(message);
  Event_ShowMessageAndWait(actor, 0);
}
static void House_Cassian(void) { STORY_CALL(Reach_TalkToCassian, (void))() STORY_CALL_END; }
static void House_Inn(void) {
  Event_Start();
  Actor_FaceActor(HOUSE_INNKEEPER, ACTOR_PARTY_LEADER, 4);
  Say(HOUSE_INNKEEPER, GameFlag_Get(FLAG_REACH_DRAINED) ? MsgQuayInnAfter : MsgQuayInn);
  Inn_CheckIn(INN_MOONLIGHT_VILLAGE, HOUSE_INNKEEPER);
  Event_End();
}
static void House_Shop(void) {
  Event_Start();
  Actor_FaceActor(HOUSE_SELLER, ACTOR_PARTY_LEADER, 4);
  Say(HOUSE_SELLER, MsgQuaySeller);
  Shop_Run(STOCK_LAST_QUAYS, HOUSE_SELLER);
  Event_End();
}
static const struct Trigger sHouseTriggers[] = {
    TALK(ACTOR_QUAY_CASSIAN, CONDITION_ALWAYS, EVENT(House_Cassian)), MIND(ACTOR_QUAY_CASSIAN, FLAG_REACH_DRAINED, MSGNO(MsgQuayCassianMind)),
    TALK(HOUSE_INNKEEPER, CONDITION_ALWAYS, EVENT(House_Inn)), MIND(HOUSE_INNKEEPER, FLAG_REACH_DRAINED, MSGNO(MsgQuayInnMind)),
    TALK(HOUSE_SELLER, CONDITION_ALWAYS, EVENT(House_Shop)),
    BEFORE_AFTER(HOUSE_BROTHER, MSGNO(MsgQuayBrother), MSGNO(MsgQuayBrotherAfter)),
    TALK(HOUSE_GRANDMOTHER, CONDITION_ALWAYS, MSGNO(MsgQuayGrandmother)), TALK(HOUSE_GIRL, CONDITION_ALWAYS, MSGNO(MsgQuayGirl)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgQuayBowl))},
    OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), {TRIGGERS_END}};

s32 DrownedReach_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  return 0;
}
#define HERE(outside, houses) (SCENE_IS(LastQuaysRooms) ? houses : outside)
const struct SceneEntrance *Scene_GetEntrances(void) { return HERE(sQuayEntrances, sHouseEntrances); }
const u32 *Scene_GetExits(void) { return HERE(sQuayExits, sHouseExits); }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return HERE(sQuayActors, sHouseActors); }
const struct Trigger *Scene_GetTriggers(void) { return HERE(sQuayTriggers, sHouseTriggers); }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
