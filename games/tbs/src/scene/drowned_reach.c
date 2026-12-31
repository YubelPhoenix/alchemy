/// @file
/// The Drowned Reach, the fourth land of Nereth (docs/nereth-places-and-story.md,
/// "Drowned Reach, story and lines"). The Last Quays are a wooden town in a
/// ring round a cove whose streets are already under water. The map is drawn by
/// map_factory/last_quays.py. The six houses are map_factory/quays_rooms.py.
/// Cassian's scene is field/story_reach.inc.
/// The Undertow Cisterns are undertow.inc. Both stand on Nereth's map.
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
#include "actor_script.h"
#include "save_block.h"
#include "task.h"
#include "songs.h"
#include "script_operands.h"
#include "io_reg.h"
#include "item_ids.h"
#include "djinn_ids.h"
#include "resource_ids.h"
#include "heart_campaign.h"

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
    IN(6, 184, 504, FACING_SOUTH), IN(7, 696, 520, FACING_SOUTH), IN(8, 400, 712, FACING_NORTH), {SCENE_TABLE_END},
};
#define QUAY_EXITS(below) { \
    SCENE_EXITS(LastQuays), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_LAST_QUAYS)), SCENE_EXIT(2, LastQuaysRooms, 2), SCENE_EXIT(3, LastQuaysRooms, 3), SCENE_EXIT(4, LastQuaysRooms, 4), SCENE_EXIT(5, LastQuaysRooms, 5), \
    SCENE_EXIT(6, LastQuaysRooms, 6), SCENE_EXIT(7, LastQuaysRooms, 7), SCENE_EXIT(8, below, 1), SCENE_EXITS_END}
static const u32 sQuayExits[] = QUAY_EXITS(LowerQuays);
static const u32 sQuayExitsDry[] = QUAY_EXITS(LowerQuaysDry);
enum { QUAY_MAN = ACTOR_FIRST_PLACED, QUAY_FISHER, QUAY_BOY };
static const struct ActorTemplate sQuayActors[] = {
    PERSON(SPRITE_NERETH_QUAY_MAN, 456, 184, FACING_SOUTH), PERSON(SPRITE_NERETH_QUAY_FISHER, 408, 696, FACING_WEST), PERSON(SPRITE_NERETH_QUAY_BOY, 344, 520, FACING_SOUTH),
    KEEPS_FACING(SPRITE_MELINOE, 396, 180, FACING_SOUTH), KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH),
    {SCENE_TABLE_END},
};
enum { QUAY_MELINOE = 90 };
static void Quay_Melinoe(void) { STORY_CALL(Reach_Melinoe, (void))() STORY_CALL_END; }
/* She calls out as they come down the road into the town. */
static void Quay_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_MELINOE_MET) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (leader->z.fixed > PIXELS(136) && leader->z.fixed < PIXELS(192) && leader->x.fixed > PIXELS(300) && leader->x.fixed < PIXELS(430)) gFieldWork->raisedTrigger = QUAY_MELINOE;
}
static const struct Trigger sQuayTriggers[] = {
    {TRIGGER_RAISED, QUAY_MELINOE, CONDITION_ALWAYS, EVENT(Quay_Melinoe)}, TALK(ACTOR_QUAY_MELINOE, CONDITION_ALWAYS, MSGNO(MsgMelinoeTalk)), MIND(ACTOR_QUAY_MELINOE, CONDITION_ALWAYS, MSGNO(MsgMelinoeMind)),
    BEFORE_AFTER(QUAY_MAN, MSGNO(MsgQuayMan), MSGNO(MsgMelinoeLeft)), TALK(QUAY_FISHER, CONDITION_ALWAYS, MSGNO(MsgQuayFisher)),
    BEFORE_AFTER(QUAY_BOY, MSGNO(MsgQuayBoy), MSGNO(MsgQuayBoyAfter)),
    OUT(1), OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), OUT(8), {TRIGGERS_END}};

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
    TALK(HOUSE_GRANDMOTHER, CONDITION_ALWAYS, MSGNO(MsgQuayGrandmother)), MIND(HOUSE_GRANDMOTHER, FLAG_INFIRM_KEGARE, MSGNO(MsgInfirmQuayGranMind)), TALK(HOUSE_GIRL, CONDITION_ALWAYS, MSGNO(MsgQuayGirl)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgQuayBowl))},
    OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), {TRIGGERS_END}};

/* The Lower Quays (map_factory/lower_quays.py, lower_rooms.py): one town, drawn under water and dry. 1 is the boardwalk up; 2 Tamsin's, 3 Mrs. Hale's, 4 an
   empty house, all by their upstairs doors while the water stands; 5 the shop and 6 the storehouse open once it is gone. */
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
static const struct SceneEntrance sLowerEntrances[] = {
    IN(1, 320, 40, FACING_SOUTH), IN(2, 408, 136, FACING_SOUTH), IN(3, 216, 264, FACING_SOUTH), IN(4, 472, 392, FACING_SOUTH), {SCENE_TABLE_END},
};
static const struct SceneEntrance sLowerEntrancesDry[] = {
    IN(1, 320, 40, FACING_SOUTH), IN(2, 408, 168, FACING_SOUTH), IN(3, 216, 296, FACING_SOUTH), IN(4, 472, 424, FACING_SOUTH), IN(5, 440, 280, FACING_SOUTH), IN(6, 488, 568, FACING_SOUTH), IN(7, 356, 216, FACING_NORTH),
    {SCENE_TABLE_END},
};
static const u32 sLowerExits[] = {
    SCENE_EXITS(LowerQuays), SCENE_EXIT(1, LastQuays, 8), SCENE_EXIT(2, LowerRooms, 2), SCENE_EXIT(3, LowerRooms, 3), SCENE_EXIT(4, LowerRooms, 4), SCENE_EXITS_END,
};
static const u32 sLowerExitsDry[] = {
    SCENE_EXITS(LowerQuaysDry), SCENE_EXIT(1, LastQuays, 8), SCENE_EXIT(2, LowerRooms, 2), SCENE_EXIT(3, LowerRooms, 3), SCENE_EXIT(4, LowerRooms, 4), SCENE_EXIT(5, LowerRooms, 5),
    SCENE_EXIT(6, LowerRooms, 6), SCENE_EXITS_END,
};
static const struct ActorTemplate sLowerActors[] = {PERSON(SPRITE_NERETH_TAMSIN, 392, 136, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END}};
/* Tamsin and Cassian, and then, when they have talked, the two of them on their way to Mrs. Hale's. */
static const struct ActorTemplate sLowerActorsDry[] = {PERSON(SPRITE_NERETH_TAMSIN, 408, 168, FACING_SOUTH), PERSON(SPRITE_NERETH_CASSIAN, 376, 168, FACING_EAST), FRIENDS, {SCENE_TABLE_END}};
enum { DRY_TOWN = 90 };
static void Dry_Town(void) { STORY_CALL(Reach_TownDries, (void))() STORY_CALL_END; }
static void Dry_Boy(void) { STORY_CALL(Reach_TalkToDryBoy, (void))() STORY_CALL_END; }
static void Dry_Task(void) {
  if (GameFlag_Get(FLAG_REACH_TOWN_DRY_SEEN) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  gFieldWork->raisedTrigger = DRY_TOWN;
}
static void Lower_Tamsin(void) { STORY_CALL(Reach_TalkToTamsin, (void))() STORY_CALL_END; }
static void Lower_Boy(void) { STORY_CALL(Reach_TalkToBoy, (void))() STORY_CALL_END; }
static const struct Trigger sLowerTriggers[] = {TALK(ACTOR_LOWER_TAMSIN, CONDITION_ALWAYS, EVENT(Lower_Tamsin)), OUT(1), OUT(2), OUT(3), OUT(4), {TRIGGERS_END}};
static const struct Trigger sLowerTriggersDry[] = {{TRIGGER_RAISED, DRY_TOWN, CONDITION_ALWAYS, EVENT(Dry_Town)}, TALK(ACTOR_LOWER_TAMSIN, CONDITION_ALWAYS, MSGNO(MsgDryTamsinBed)),
    TALK(ACTOR_DRY_CASSIAN, CONDITION_ALWAYS, MSGNO(MsgDryCassianDrains)), OUT(1), OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), {TRIGGERS_END}};

static const struct SceneEntrance sLowerRoomEntrances[] = {
    IN(2, 88, 168, FACING_NORTH), IN(3, 456, 120, FACING_NORTH), IN(4, 808, 168, FACING_NORTH), IN(5, 152, 488, FACING_NORTH), IN(6, 520, 568, FACING_NORTH), IN(7, 816, 160, FACING_NORTH), {SCENE_TABLE_END},
};
#define LOWER_ROOM_EXITS(outside) { \
    SCENE_EXITS(LowerRooms), SCENE_EXIT(2, outside, 2), SCENE_EXIT(3, outside, 3), SCENE_EXIT(4, outside, 4), SCENE_EXIT(5, outside, 5), SCENE_EXIT(6, outside, 6), SCENE_EXITS_END}
static const u32 sLowerRoomExits[] = LOWER_ROOM_EXITS(LowerQuays);
static const u32 sLowerRoomExitsDry[] = LOWER_ROOM_EXITS(LowerQuaysDry);
enum { LOWER_MRS_HALE = ACTOR_LOWER_BOY + 1 };
static const struct ActorTemplate sLowerRoomActors[] = {
    {SPRITE_NERETH_LOWER_BOY, FLAG_REACH_BOY_LEFT, MOVEMENT_TYPE_STAND, PIXELS(440), 0, PIXELS(72), FACING_EAST, TALK_FACING_PARTY, 0},
    PERSON(SPRITE_NERETH_MRS_HALE, 504, 72, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct Trigger sLowerRoomTriggers[] = {
    TALK(ACTOR_LOWER_BOY, CONDITION_ALWAYS, EVENT(Lower_Boy)), TALK(LOWER_MRS_HALE, FLAG_REACH_DRAINED, MSGNO(MsgMrsHale)), OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), {TRIGGERS_END}};

#include "undertow.inc"
#include "infirmary.inc"
#include "high_roost.inc"
#include "reedhaven.inc"

/* The same houses with the water gone: Mrs. Hale has been carried up the hill, the boy has come back, and somebody keeps the shop. */
enum { DRY_SELLER = ACTOR_LOWER_BOY + 1, STOCK_LOWER_QUAYS = 46, DRY_BAKER = DRY_SELLER + 1 };
HUNT_SCENE(Baker_, HUNT_BAKER, DRY_BAKER)
static const struct ActorTemplate sDryRoomActors[] = {
    PERSON(SPRITE_NERETH_LOWER_BOY, 456, 72, FACING_SOUTH), PERSON(SPRITE_NERETH_QUAY_SELLER, 56, 440, FACING_SOUTH), FRIENDS, HUNT_CREATURE(SPRITE_HUNT_BAKER), {SCENE_TABLE_END},
};
static void Dry_Shop(void) {
  Event_Start();
  Actor_FaceActor(DRY_SELLER, ACTOR_PARTY_LEADER, 4);
  if (Baker_Talk(DRY_SELLER)) {
    Event_End();
    return;
  }
  Say(DRY_SELLER, MsgDrySeller);
  Shop_Run(STOCK_LOWER_QUAYS, DRY_SELLER); /* a quarter off: shop/buy.c */
  Event_End();
}
/* The nails Bram of Reedhaven has asked for. */
static void Lower_Nails(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_HAVEN_MET)) {
    Sound_PlaySong(MUS_FANFARE_SMALL);
    GameFlag_Set(FLAG_HAVEN_NAILS);
    Say(-1, MsgHavenNailTake);
  } else Say(-1, MsgHavenNailBox);
  Event_End();
}
static const struct Trigger sDryRoomTriggers[] = {
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 44, FLAG_HAVEN_NAILS, EVENT(Lower_Nails)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 44, IF_FLAG_SET(FLAG_HAVEN_NAILS), MSGNO(MsgLookNailBox)},
    TALK(DRY_BAKER, CONDITION_ALWAYS, EVENT(Baker_Find)), TALK(ACTOR_LOWER_BOY, CONDITION_ALWAYS, EVENT(Dry_Boy)), TALK(DRY_SELLER, CONDITION_ALWAYS, EVENT(Dry_Shop)), OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), {TRIGGERS_END}};

s32 DrownedReach_Initialize(void) {
  if (SCENE_IS(UndertowCisterns)) {
    Under_Initialize();
    return 0;
  }
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (SCENE_IS(SealedInfirmary)) Infirm_Initialize();
  if (SCENE_IS(HighRoost) || SCENE_IS(HighRoostHuts)) Roost_Initialize();
  if (SCENE_IS(Reedhaven)) Haven_Initialize();
  if (SCENE_IS(LastQuays)) {
    if (GameFlag_Get(FLAG_REACH_DRAINED)) Actor_SetPosition(ACTOR_QUAY_MELINOE, PIXELS(-64), PIXELS(-64));
    else Task_Add(Quay_Task, TASK_PASS_FRAME - 10);
  }
  if (SCENE_IS(LowerRooms) && GameFlag_Get(FLAG_REACH_DRAINED)) Baker_Arrive();
  if (SCENE_IS(LowerQuaysDry)) {
    if (!GameFlag_Get(FLAG_REACH_TOWN_DRY_SEEN)) Actor_SetPosition(ACTOR_DRY_CASSIAN, PIXELS(336), PIXELS(56)); /* he is still on his way down */
    Task_Add(Dry_Task, TASK_PASS_FRAME - 10);
  }
  return 0;
}
#define UNDER_HERE SCENE_IS(UndertowCisterns)
/* which of the five places this is, and whether the drains have been opened */
#define HERE(quays, quaysDry, houses, lower, lowerDry, rooms, roomsDry) \
  (SCENE_IS(LastQuaysRooms) ? houses : SCENE_IS(LowerQuays) ? lower : SCENE_IS(LowerQuaysDry) ? lowerDry : \
   SCENE_IS(LowerRooms) ? (GameFlag_Get(FLAG_REACH_DRAINED) ? roomsDry : rooms) : GameFlag_Get(FLAG_REACH_DRAINED) ? quaysDry : quays)
const struct SceneEntrance *Scene_GetEntrances(void) { return UNDER_HERE ? sUnderEntrances : SCENE_IS(SealedInfirmary) ? sInfirmEntrances : SCENE_IS(HighRoost) ? sRoostEntrances : SCENE_IS(HighRoostHuts) ? sNestEntrances : SCENE_IS(Reedhaven) ? sHavenEntrances : SCENE_IS(ReedhavenHut) ? sHavenHutEntrances : HERE(sQuayEntrances, sQuayEntrances, sHouseEntrances, sLowerEntrances, sLowerEntrancesDry, sLowerRoomEntrances, sLowerRoomEntrances); }
const u32 *Scene_GetExits(void) { return UNDER_HERE ? sUnderExits : SCENE_IS(SealedInfirmary) ? sInfirmExits : SCENE_IS(HighRoost) ? sRoostExits : SCENE_IS(HighRoostHuts) ? sNestExits : SCENE_IS(Reedhaven) ? sHavenExits : SCENE_IS(ReedhavenHut) ? sHavenHutExits : HERE(sQuayExits, sQuayExitsDry, sHouseExits, sLowerExits, sLowerExitsDry, sLowerRoomExits, sLowerRoomExitsDry); }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return UNDER_HERE ? sUnderActors : SCENE_IS(SealedInfirmary) ? sInfirmActors : SCENE_IS(HighRoost) ? sRoostActors : SCENE_IS(HighRoostHuts) ? sNestActors : SCENE_IS(Reedhaven) ? sHavenActors : SCENE_IS(ReedhavenHut) ? sHavenHutActors : HERE(sQuayActors, sQuayActors, sHouseActors, sLowerActors, sLowerActorsDry, sLowerRoomActors, sDryRoomActors); }
const struct Trigger *Scene_GetTriggers(void) { return UNDER_HERE ? sUnderTriggers : SCENE_IS(SealedInfirmary) ? sInfirmTriggers : SCENE_IS(HighRoost) ? sRoostTriggers : SCENE_IS(HighRoostHuts) ? sNestTriggers : SCENE_IS(Reedhaven) ? sHavenTriggers : SCENE_IS(ReedhavenHut) ? sHavenHutTriggers : HERE(sQuayTriggers, sQuayTriggers, sHouseTriggers, sLowerTriggers, sLowerTriggersDry, sLowerRoomTriggers, sDryRoomTriggers); }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
