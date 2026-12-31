/// @file
/// Zealandia, the third land of Nereth (docs/nereth-places-and-story.md,
/// "Zealandia: story"). Deep Berth is a harbour tied up beside the hole where
/// Alderwatch stood; it lights lamps for a town that is alive in Weyard. The
/// maps are drawn by map_factory/deepberth.py and deepberth_rooms.py.
#include "event_layer.h"
#include "actor_script.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "sprite_ids.h"
#include "ability_ids.h"
#include "item_ids.h"
#include "flags.h"
#include "game.h"
#include "field.h"
#include "pushed_stone.h"
#include "djinn_ids.h"
#include "battle/battle_unit.h"
#include "unit/game/game.h"
#include "task.h"
#include "songs.h"
#include "save_block.h"
#include "speaker.h"
#include "script_operands.h"
#include "unit/shop/shop.h"
#include "text/msg_ids.h"
#include "ashfall_lower_world.h"
#include "sarah_fight.h"
#include "story_scenes.h"
#include "heart_campaign.h"
#include "io_reg.h"
#include "resource_ids.h"
#include "actor_script.h"

#define SCENE_IS(name) ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_##name)
enum { BERTH_BERIT = ACTOR_FIRST_PLACED, BERTH_GIRL, BERTH_BOATMAN, BERTH_YOUNG, BERTH_BROTHER, BERTH_COUSIN, BERTH_ELIN, BERTH_LADDER, BERTH_VEYRA, BERTH_SOLDIER, BERTH_PERSEPHONE = BERTH_SOLDIER + 3 };
enum { BERTH_GOES_DOWN = 92, BERTH_VEYRA_MEETS = 96, BERTH_VEYRA_AFTER, BERTH_PERSEPHONE_COMES };
#define BERTH_INTO_HOLE 70
enum { ROOM_INNKEEPER = ACTOR_FIRST_PLACED, ROOM_SELLER, ROOM_SMITH, ROOM_MOTHER, ROOM_KEGARE, ROOM_OLD, ROOM_WORKER };
enum { SHIP_TALIA = ACTOR_FIRST_PLACED, SHIP_PUMP_MAN };
enum { SHOAL_SELLER = ACTOR_FIRST_PLACED, SHOAL_CART_MAN, SHOAL_WOMAN, SHOAL_BOY, SHOAL_OLD_MAN, SHOAL_SARAH, SHOAL_SIGN, SHOAL_ELIN, SHOAL_TESS, SHOAL_ALECTO };
enum { HUT_TESS = ACTOR_FIRST_PLACED };
enum { SHOAL_ELIN_COMES = 91, SHOAL_TESS_HIDES = 93, SHOAL_NOTICE = 94, HUT_TABLE_LAID = 95, SHOAL_ALECTO_BUYS = 96 };
enum { STOCK_DEEP_BERTH = 42, STOCK_DEEP_BERTH_SMITH, STOCK_SHOAL_MARKET };

static void Say(s32 actor, s32 message) {
  Event_SetMessageId(message);
  Event_ShowMessageAndWait(actor, 0);
}
static void PartySay(s32 who, s32 message) {
  Event_SetMessageId(message);
  Event_ShowMessageThenWait(who | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 10);
  Portrait_CloseWindow(who);
}
/* They have been in the town the lamps are for. */
static s32 KnowAlderwatch(void) {
  return GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE) || GameFlag_Get(FLAG_ALDERWATCH_BLANKET_ACCEPTED) || GameFlag_Get(FLAG_ALDERWATCH_ROADS_ACCEPTED);
}
/* They have had to do with Kegare in Weyard. */
static s32 KnowKegare(void) {
  return GameFlag_Get(FLAG_DARK_KEGARE_FOUGHT) || GameFlag_Get(FLAG_DARK_KEGARE_MET) || GameFlag_Get(FLAG_KEGARE_MOGALL_WON) ||
         GameFlag_Get(FLAG_KEGARE_ALTIN_GATE_WON) || GameFlag_Get(FLAG_KEGARE_TWIN_SEEN) || GameFlag_Get(FLAG_WEYARD_KEGARE_ALTIN_WITNESSED) ||
         GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) || GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST);
}

enum { SHOAL_LAMP = ACTOR_FIRST_PLACED + 10 };
HUNT_SCENE(FalseLamp_, HUNT_FALSE_LAMP, SHOAL_LAMP)
static void Berth_TalkBerit(void) {
  Event_Start();
  Actor_FaceActor(BERTH_BERIT, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_BERTH_BERIT_MET) && FalseLamp_Talk(BERTH_BERIT)) {
    Event_End();
    return;
  }
  if (GameFlag_Get(FLAG_BERTH_BERIT_TOLD)) Say(BERTH_BERIT, MsgBerthBeritAfter);
  else {
    Say(BERTH_BERIT, MsgBerthBerit);
    if (!GameFlag_Get(FLAG_BERTH_BERIT_MET) || !KnowAlderwatch()) {
      PartySay(ACTOR_PARTY_LEADER, MsgBerthBeritIsaac);
      Say(BERTH_BERIT, MsgBerthBeritSister);
      Say(BERTH_BERIT, MsgBerthBeritHalf);
      GameFlag_Set(FLAG_BERTH_BERIT_MET);
    }
    if (KnowAlderwatch()) {
      Event_WaitFrames(20);
      PartySay(ACTOR_PARTY_LEADER, MsgBerthBeritIsaacGone);
      Actor_FaceDirection(BERTH_BERIT, FACING_EAST, 20);
      Say(BERTH_BERIT, MsgBerthBeritDont);
      PartySay(ACTOR_PARTY_LEADER, MsgBerthBeritIsaacTree);
      Event_WaitFrames(40);
      Actor_FaceActor(BERTH_BERIT, ACTOR_PARTY_LEADER, 10);
      Say(BERTH_BERIT, MsgBerthBeritTree);
      Event_WaitFrames(20);
      Say(BERTH_BERIT, MsgBerthBeritAlive);
      PartySay(ACTOR_PARTY_LEADER, MsgBerthBeritIsaacAll);
      GameFlag_Set(FLAG_BERTH_BERIT_TOLD);
    }
  }
  Event_End();
}
static void Ship_TalkTalia(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_TRENCH_TALIA_TELLS)) Say(SHIP_TALIA, MsgTaliaAfter);
  else if (GameFlag_Get(FLAG_TRENCH_MOTH_WON) && GameFlag_Get(FLAG_TRENCH_ORDERS)) {
    PartySay(ACTOR_PARTY_LEADER, MsgTaliaOrder);
    Actor_FaceActor(SHIP_TALIA, ACTOR_PARTY_LEADER, 20);
    Event_WaitFrames(70);
    Say(SHIP_TALIA, MsgTaliaEmptyHill);
    if (KnowAlderwatch()) PartySay(ACTOR_PARTY_LEADER, MsgTaliaIsaacAlive);
    Event_WaitFrames(40);
    Actor_FaceDirection(SHIP_TALIA, FACING_WEST, 20);
    Say(SHIP_TALIA, MsgTaliaPaid);
    PartySay(ACTOR_MIA, MsgTaliaMia);
    Event_WaitFrames(30);
    Actor_FaceActor(SHIP_TALIA, ACTOR_PARTY_LEADER, 20);
    Say(SHIP_TALIA, MsgTaliaTell);
    GameFlag_Set(FLAG_TRENCH_TALIA_TELLS);
    GameFlag_Set(FLAG_BERTH_TALIA_MET);
    if (KnowAlderwatch()) GameFlag_Set(FLAG_BERTH_TALIA_TOLD);
  } else if (GameFlag_Get(FLAG_BERTH_TALIA_TOLD)) Say(SHIP_TALIA, MsgBerthTaliaNotNow);
  else if (!GameFlag_Get(FLAG_BERTH_TALIA_MET)) {
    Say(SHIP_TALIA, MsgBerthTalia); /* she does not look up */
    PartySay(ACTOR_PARTY_LEADER, MsgBerthTaliaIsaac);
    Say(SHIP_TALIA, MsgBerthTaliaWater);
    PartySay(ACTOR_GARET, MsgBerthTaliaGaret);
    GameFlag_Set(FLAG_BERTH_TALIA_MET);
  } else if (!GameFlag_Get(FLAG_BERTH_BERIT_TOLD)) Say(SHIP_TALIA, MsgBerthTaliaBusy);
  else {
    Say(SHIP_TALIA, MsgBerthTaliaBusy);
    PartySay(ACTOR_PARTY_LEADER, MsgBerthTaliaIsaacGone);
    Event_WaitFrames(30);
    Actor_FaceActor(SHIP_TALIA, ACTOR_PARTY_LEADER, 20);
    Say(SHIP_TALIA, MsgBerthTaliaAgain);
    PartySay(ACTOR_PARTY_LEADER, MsgBerthTaliaIsaacAlive);
    Event_WaitFrames(40);
    Actor_FaceDirection(SHIP_TALIA, FACING_WEST, 20);
    Say(SHIP_TALIA, MsgBerthTaliaOff);
    PartySay(ACTOR_MIA, MsgBerthTaliaMia);
    GameFlag_Set(FLAG_BERTH_TALIA_TOLD);
  }
  Event_End();
}
static void Rooms_MeetKegare(void) {
  Say(ROOM_WORKER, MsgBerthWorker);
  Actor_FaceActor(ROOM_KEGARE, ACTOR_PARTY_LEADER, 10);
  if (KnowKegare()) {
    PartySay(ACTOR_MIA, MsgBerthMia);
    Event_WaitFrames(20);
    Say(ROOM_KEGARE, MsgBerthKegareHello);
    PartySay(ACTOR_GARET, MsgBerthGaretWhat);
    Actor_FaceActor(ROOM_KEGARE, ROOM_OLD, 10);
    Say(ROOM_KEGARE, MsgBerthKegareArm);
    PartySay(ACTOR_MIA, MsgBerthMiaRight);
    PartySay(ACTOR_PARTY_LEADER, MsgBerthIsaacWhy);
    Actor_FaceActor(ROOM_KEGARE, ACTOR_PARTY_LEADER, 10);
    Say(ROOM_KEGARE, MsgBerthKegareAsked);
    PartySay(ACTOR_MIA, MsgBerthMiaTell);
    Say(ROOM_KEGARE, MsgBerthKegareToday);
  } else {
    PartySay(ACTOR_MIA, MsgBerthMiaWho);
    Event_WaitFrames(20);
    Say(ROOM_KEGARE, MsgBerthKegareSilent);
    PartySay(ACTOR_GARET, MsgBerthGaretSame);
    PartySay(ACTOR_PARTY_LEADER, MsgBerthIsaacArm);
    Say(ROOM_WORKER, MsgBerthWorkerArm);
    PartySay(ACTOR_MIA, MsgBerthMiaRight);
  }
  Actor_FaceActor(ROOM_KEGARE, ROOM_OLD, 10);
  GameFlag_Set(FLAG_BERTH_KEGARE_MET);
}
static void Rooms_TalkKegare(void) {
  Event_Start();
  if (!GameFlag_Get(FLAG_BERTH_KEGARE_MET)) Rooms_MeetKegare();
  else Say(ROOM_KEGARE, KnowKegare() ? MsgBerthKegareToday : MsgBerthKegareSilent);
  Event_End();
}
static void Rooms_TalkWorker(void) {
  Event_Start();
  Actor_FaceActor(ROOM_WORKER, ACTOR_PARTY_LEADER, 4);
  if (!GameFlag_Get(FLAG_BERTH_KEGARE_MET)) Rooms_MeetKegare();
  else Say(ROOM_WORKER, GameFlag_Get(FLAG_LOCK_DROWNED) ? MsgBerthWorkerNine : MsgBerthWorkerAfter);
  Event_End();
}
static void Rooms_TalkInnkeeper(void) {
  Event_Start();
  Actor_FaceActor(ROOM_INNKEEPER, ACTOR_PARTY_LEADER, 4);
  Say(ROOM_INNKEEPER, MsgBerthInn);
  Inn_CheckIn(INN_MOONLIGHT_VILLAGE, ROOM_INNKEEPER);
  Event_End();
}
static void Rooms_Sell(s32 who, s32 message, s32 stock) {
  Event_Start();
  Actor_FaceActor(who, ACTOR_PARTY_LEADER, 4);
  Say(who, message);
  Shop_Run(stock, who);
  Event_End();
}
static void Rooms_TalkSeller(void) { Rooms_Sell(ROOM_SELLER, MsgBerthSeller, STOCK_DEEP_BERTH); }
static void Rooms_TalkSmith(void) { Rooms_Sell(ROOM_SMITH, MsgBerthSmith, STOCK_DEEP_BERTH_SMITH); }

/* What the hole gives back is all from outside Alderwatch's gate. */
static void Shoal_TalkSeller(void) {
  Event_Start();
  Actor_FaceActor(SHOAL_SELLER, ACTOR_PARTY_LEADER, 4);
  if (!GameFlag_Get(FLAG_SHOAL_SELLER_MET)) {
    Say(SHOAL_SELLER, MsgShoalSeller);
    PartySay(ACTOR_PARTY_LEADER, MsgShoalSellerIsaac);
    Event_WaitFrames(30);
    Say(SHOAL_SELLER, MsgShoalSellerNo);
    PartySay(ACTOR_PARTY_LEADER, KnowAlderwatch() ? MsgShoalSellerIsaacBeen : MsgShoalSellerIsaacWhole);
    GameFlag_Set(FLAG_SHOAL_SELLER_MET);
  }
  Say(SHOAL_SELLER, MsgShoalSellerShop);
  Shop_Run(STOCK_SHOAL_MARKET, SHOAL_SELLER);
  Event_End();
}
static void Shoal_TalkSarah(void) {
  Event_Start();
  Actor_FaceActor(SHOAL_SARAH, ACTOR_PARTY_LEADER, 4);
  if (!GameFlag_Get(FLAG_SHOAL_SARAH_MET)) {
    SARAH_SAYS(SHOAL_SARAH, MsgShoalSarah);
    PartySay(ACTOR_PARTY_LEADER, MsgShoalSarahIsaac);
    GameFlag_Set(FLAG_SHOAL_SARAH_MET);
  }
  SARAH_SAYS(SHOAL_SARAH, MsgShoalSarahBoat);
  Event_End();
}
/* The girl from the salt boat, up from the locks. */
static void Shoal_ElinAndSarah(void) {
  Event_Start();
  FieldCamera_MoveWithinMapBounds(PIXELS(184), -1, PIXELS(552), 1);
  FieldCamera_WaitForArrival();
  Actor_FaceActor(SHOAL_SARAH, SHOAL_ELIN, 0);
  Actor_FaceActor(SHOAL_ELIN, SHOAL_SARAH, 20);
  SARAH_SAYS(SHOAL_SARAH, MsgShoalSarahNot);
  Event_WaitFrames(30);
  Say(SHOAL_ELIN, MsgShoalElinSorry);
  SARAH_SAYS(SHOAL_SARAH, MsgShoalSarahHome);
  Say(SHOAL_ELIN, MsgShoalElinUp);
  Event_WaitFrames(40);
  SARAH_SAYS(SHOAL_SARAH, MsgShoalSarahCome);
  Actor_SetSpeed(SHOAL_SARAH, PIXELS(1), PIXELS(1) / 2);
  Actor_SetSpeed(SHOAL_ELIN, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkTo(SHOAL_SARAH, 248, 552);
  Event_WaitFrames(20);
  Actor_WalkTo(SHOAL_ELIN, 216, 552);
  Event_WaitFrames(30);
  PaletteFade_SetTarget(RGB(0, 0, 0), PALETTES_ALL);
  PaletteFade_StartInterpolation(30);
  Event_WaitFrames(34);
  GameFlag_Set(FLAG_SHOAL_ELIN_HOME);
  Actor_SetPosition(SHOAL_SARAH, PIXELS(-64), PIXELS(-64));
  Actor_SetPosition(SHOAL_ELIN, PIXELS(-64), PIXELS(-64));
  FieldCamera_MoveWithinMapBounds(Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed, -1, Actor_GetById(ACTOR_PARTY_LEADER)->z.fixed, 1);
  FieldCamera_WaitForArrival();
  PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolation(30);
  Event_WaitFrames(34);
  Event_End();
}
static void Shoal_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger || GameFlag_Get(FLAG_SHOAL_ELIN_HOME)) return;
  if (leader->x.fixed < PIXELS(330) && leader->z.fixed > PIXELS(470)) gFieldWork->raisedTrigger = SHOAL_ELIN_COMES;
}
#include "shoal_tess.inc"
/* Alecto of Namaris, buying the seller's oil for people she froze herself. She is not named (docs/namaris-story.md). */
static void Shoal_Alecto(void) {
  Event_Start();
  Actor_SetSpeed(SHOAL_ALECTO, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 452, 344);
  Actor_FaceActor(ACTOR_PARTY_LEADER, SHOAL_ALECTO, 0);
  Actor_FaceActor(SHOAL_SELLER, SHOAL_ALECTO, 20);
  Say(SHOAL_SELLER, MsgAlectoOil);
  Say(SHOAL_ALECTO, MsgAlectoSick);
  PartySay(ACTOR_GARET, MsgAlectoGaret);
  Actor_FaceActor(SHOAL_ALECTO, ACTOR_PARTY_LEADER, 40);
  Say(SHOAL_ALECTO, MsgAlectoFault);
  Event_WaitFrames(20);
  PartySay(ACTOR_PARTY_LEADER, MsgAlectoWhere);
  Say(SHOAL_ALECTO, MsgAlectoNo);
  Actor_WalkToAndWait(SHOAL_ALECTO, 488, 372);
  Actor_WalkToAndWait(SHOAL_ALECTO, 488, 396);
  PutAway(SHOAL_ALECTO);
  Event_WaitFrames(30);
  Actor_FaceActor(ACTOR_PARTY_LEADER, SHOAL_SELLER, 0);
  Actor_FaceActor(SHOAL_SELLER, ACTOR_PARTY_LEADER, 20);
  Say(SHOAL_SELLER, MsgAlectoSeller);
  GameFlag_Set(FLAG_ALECTO_MET);
  Event_End();
}
static void Shoal_AlectoTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_ALECTO_MET) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (leader->x.fixed > PIXELS(384) && leader->x.fixed < PIXELS(530) && leader->z.fixed > PIXELS(300) && leader->z.fixed < PIXELS(376)) gFieldWork->raisedTrigger = SHOAL_ALECTO_BUYS;
}

static void Shoal_TalkOldMan(void) {
  Event_Start();
  Actor_FaceActor(SHOAL_OLD_MAN, ACTOR_PARTY_LEADER, 4);
  if (GameFlag_Get(FLAG_ALDERWATCH_SIGN_HUNG)) {
    PartySay(ACTOR_PARTY_LEADER, MsgShoalOldHungIsaac);
    Say(SHOAL_OLD_MAN, MsgShoalOldHung);
  } else if (GameFlag_Get(FLAG_SHOAL_SIGN_GIVEN)) Say(SHOAL_OLD_MAN, MsgShoalOldAfter);
  else {
    Say(SHOAL_OLD_MAN, MsgShoalOld);
    if (KnowAlderwatch()) {
      PartySay(ACTOR_PARTY_LEADER, MsgShoalOldIsaac);
      Actor_FaceActor(SHOAL_OLD_MAN, SHOAL_SIGN, 20);
      Event_WaitFrames(40);
      Actor_FaceActor(SHOAL_OLD_MAN, ACTOR_PARTY_LEADER, 10);
      Say(SHOAL_OLD_MAN, MsgShoalOldCarry);
      Actor_SetPosition(SHOAL_SIGN, PIXELS(-64), PIXELS(-64));
      Event_WaitFrames(20);
      GameFlag_Set(FLAG_SHOAL_SIGN_GIVEN);
      GameFlag_Set(FLAG_SHOAL_SIGN_CARRIED);
    }
  }
  Event_End();
}

#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define PERSON(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_PARTY, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}

/* The nine are out of the Lockworks. */
#define BACK_HOME(sprite, x, z, facing) {sprite, IF_FLAG_SET(FLAG_LOCK_DROWNED), MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_PARTY, 0}

/* 1 is the shore road; 2 the inn, 3 the store, 4 the lamp girl's, 5 the
 * boatman's, 6 the smith's, 7 the lock workers', 8 Berit's, 9 the ship. */
static const struct SceneEntrance sBerthEntrances[] = {
    IN(1, 488, 760, FACING_NORTH), IN(2, 328, 200, FACING_SOUTH), IN(3, 584, 216, FACING_SOUTH), IN(4, 376, 392, FACING_SOUTH), IN(5, 488, 392, FACING_SOUTH),
    IN(6, 600, 392, FACING_SOUTH), IN(7, 392, 568, FACING_SOUTH), IN(8, 792, 184, FACING_SOUTH), IN(9, 120, 360, FACING_SOUTH), IN(10, 840, 264, FACING_NORTH), IN(11, 456, 392, FACING_WEST), {SCENE_TABLE_END},
};
static const struct SceneEntrance sRoomEntrances[] = {
    IN(2, 64, 152, FACING_NORTH), IN(3, 480, 152, FACING_NORTH), IN(4, 800, 152, FACING_NORTH), IN(5, 80, 424, FACING_NORTH),
    IN(6, 448, 424, FACING_NORTH), IN(7, 448, 792, FACING_NORTH), IN(8, 784, 440, FACING_NORTH), {SCENE_TABLE_END},
};
/* 9 is the deck, 10 the cabin from below, 11 the foot of the stairs. */
static const struct SceneEntrance sShipEntrances[] = {
    IN(9, 120, 152, FACING_NORTH), IN(10, 136, 72, FACING_WEST), IN(11, 168, 248, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sBerthExits[] = {
    SCENE_EXITS(DeepBerth), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_DEEP_BERTH)),
    SCENE_EXIT(2, DeepBerthRooms, 2), SCENE_EXIT(3, DeepBerthRooms, 3), SCENE_EXIT(4, DeepBerthRooms, 4), SCENE_EXIT(5, DeepBerthRooms, 5),
    SCENE_EXIT(6, DeepBerthRooms, 6), SCENE_EXIT(7, DeepBerthRooms, 7), SCENE_EXIT(8, DeepBerthRooms, 8), SCENE_EXIT(9, DeepBerthShip, 9), SCENE_EXIT(10, RiftScarTrench, 1), SCENE_EXITS_END,
};
static const u32 sRoomExits[] = {
    SCENE_EXITS(DeepBerthRooms), SCENE_EXIT(2, DeepBerth, 2), SCENE_EXIT(3, DeepBerth, 3), SCENE_EXIT(4, DeepBerth, 4), SCENE_EXIT(5, DeepBerth, 5),
    SCENE_EXIT(6, DeepBerth, 6), SCENE_EXIT(7, DeepBerth, 7), SCENE_EXIT(8, DeepBerth, 8), SCENE_EXITS_END,
};
static const u32 sShipExits[] = {
    SCENE_EXITS(DeepBerthShip), SCENE_EXIT(9, DeepBerth, 9), SCENE_EXIT(10, DeepBerthShip, 11), SCENE_EXIT(11, DeepBerthShip, 10), SCENE_EXITS_END,
};
static const struct ActorTemplate sBerthActors[] = {
    PERSON(SPRITE_NERETH_BERIT, 872, 232, FACING_SOUTH),
    PERSON(SPRITE_NERETH_LAMP_GIRL, 568, 408, FACING_WEST),
    PERSON(SPRITE_NERETH_BOATMAN, 552, 552, FACING_EAST),
    PERSON(SPRITE_NERETH_LOCK_WORKER_YOUNG, 264, 488, FACING_WEST),
    BACK_HOME(SPRITE_NERETH_LOCK_BROTHER, 472, 424, FACING_SOUTH), BACK_HOME(SPRITE_NERETH_LOCK_COUSIN, 696, 424, FACING_WEST), BACK_HOME(SPRITE_NERETH_ELIN, 584, 424, FACING_EAST),
    {SPRITE_TRENCH_LADDER, IF_FLAG_SET(FLAG_LOCK_DROWNED), MOVEMENT_TYPE_STAND, PIXELS(840), 0, PIXELS(272), FACING_SOUTH, TALK_FACING_KEEP, 0},
    PERSON(SPRITE_VEYRA, -64, -64, FACING_EAST),
    KEEPS_FACING(SPRITE_NERETH_GUARD, -64, -64, FACING_WEST), KEEPS_FACING(SPRITE_NERETH_GUARD, -64, -64, FACING_WEST), KEEPS_FACING(SPRITE_NERETH_GUARD, -64, -64, FACING_WEST),
    KEEPS_FACING(SPRITE_PERSEPHONE, -64, -64, FACING_WEST),
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sRoomActors[] = {
    PERSON(SPRITE_NERETH_BERTH_INNKEEPER, 40, 120, FACING_EAST),
    PERSON(SPRITE_NERETH_BERTH_SELLER, 424, 104, FACING_SOUTH),
    PERSON(SPRITE_NERETH_BERTH_SMITH, 456, 344, FACING_SOUTH),
    PERSON(SPRITE_NERETH_LAMP_MOTHER, 776, 120, FACING_EAST),
    KEEPS_FACING(SPRITE_KEGARE, 408, 728, FACING_WEST),
    PERSON(SPRITE_NERETH_LOCK_WORKER_OLD, 380, 728, FACING_EAST),
    PERSON(SPRITE_NERETH_LOCK_WORKER, 504, 728, FACING_WEST),
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sShipActors[] = {
    KEEPS_FACING(SPRITE_NERETH_TALIA, 72, 136, FACING_WEST),
    PERSON(SPRITE_NERETH_PUMP_MAN, 88, 616, FACING_SOUTH),
    {SCENE_TABLE_END},
};
#define OUT(n) {TRIGGER_EXIT, n, CONDITION_ALWAYS, n}
#define TALK(who, flag, event) {TRIGGER_TALK, who, flag, event}
#define MIND(who, flag, message) {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), who, flag, message}
#define LOOK(n, message) {EXAMINE_TRIGGER(EXAMINE_SILENT), n, CONDITION_ALWAYS, FIND_MESSAGE(message)}
static void Berth_GoDown(void);
#include "berth_veyra.inc"
#include "berth_persephone.inc"
static const struct Trigger sBerthTriggers[] = {
    OUT(1), OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), OUT(8), OUT(9),
    TALK(BERTH_BERIT, CONDITION_ALWAYS, EVENT(Berth_TalkBerit)), MIND(BERTH_BERIT, CONDITION_ALWAYS, MSGNO(MsgBerthBeritMind)),
    TALK(BERTH_GIRL, FLAG_BERTH_BERIT_TOLD, MSGNO(MsgBerthGirl)), TALK(BERTH_GIRL, IF_FLAG_SET(FLAG_BERTH_BERIT_TOLD), MSGNO(MsgBerthGirlAfter)),
    MIND(BERTH_GIRL, CONDITION_ALWAYS, MSGNO(MsgBerthGirlMind)),
    TALK(BERTH_BOATMAN, FLAG_LOCK_DROWNED, MSGNO(MsgBerthBoatman)), TALK(BERTH_BOATMAN, IF_FLAG_SET(FLAG_LOCK_DROWNED), MSGNO(MsgBerthBoatmanAfter)), MIND(BERTH_BOATMAN, CONDITION_ALWAYS, MSGNO(MsgBerthBoatmanMind)),
    TALK(BERTH_YOUNG, FLAG_LOCK_DROWNED, MSGNO(MsgBerthYoung)), MIND(BERTH_YOUNG, FLAG_LOCK_DROWNED, MSGNO(MsgBerthYoungMind)),
    TALK(BERTH_YOUNG, IF_FLAG_SET(FLAG_LOCK_DROWNED), MSGNO(MsgBerthYoungAfter)), MIND(BERTH_YOUNG, IF_FLAG_SET(FLAG_LOCK_DROWNED), MSGNO(MsgBerthYoungMindAfter)),
    TALK(BERTH_BROTHER, CONDITION_ALWAYS, MSGNO(MsgBerthBrother)), MIND(BERTH_BROTHER, CONDITION_ALWAYS, MSGNO(MsgBerthBrotherMind)),
    TALK(BERTH_COUSIN, CONDITION_ALWAYS, MSGNO(MsgBerthCousin)), MIND(BERTH_COUSIN, CONDITION_ALWAYS, MSGNO(MsgBerthCousinMind)),
    TALK(BERTH_ELIN, CONDITION_ALWAYS, MSGNO(MsgBerthElin)),
    {TRIGGER_RAISED, BERTH_PERSEPHONE_COMES, CONDITION_ALWAYS, EVENT(Berth_PersephoneComes)}, {TRIGGER_RAISED, BERTH_VEYRA_MEETS, CONDITION_ALWAYS, EVENT(Berth_VeyraMeets)}, {TRIGGER_RAISED, BERTH_VEYRA_AFTER, CONDITION_ALWAYS, EVENT(Berth_VeyraAfter)}, TALK(BERTH_VEYRA, CONDITION_ALWAYS, EVENT(Berth_TalkVeyra)),
    {TRIGGER_RAISED, BERTH_GOES_DOWN, CONDITION_ALWAYS, EVENT(Berth_GoDown)}, {TRIGGER_EXIT, BERTH_INTO_HOLE, CONDITION_ALWAYS, 10},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, FLAG_BERTH_CRATE, FIND_ITEM(ITEM_WATER_OF_LIFE)},
    {TRIGGERS_END},
};
static const struct Trigger sRoomTriggers[] = {
    OUT(2), OUT(3), OUT(4), OUT(5), OUT(6), OUT(7), OUT(8),
    TALK(ROOM_INNKEEPER, CONDITION_ALWAYS, EVENT(Rooms_TalkInnkeeper)), TALK(ROOM_SELLER, CONDITION_ALWAYS, EVENT(Rooms_TalkSeller)),
    TALK(ROOM_SMITH, CONDITION_ALWAYS, EVENT(Rooms_TalkSmith)),
    TALK(ROOM_MOTHER, FLAG_BERTH_BERIT_TOLD, MSGNO(MsgBerthMother)), TALK(ROOM_MOTHER, IF_FLAG_SET(FLAG_BERTH_BERIT_TOLD), MSGNO(MsgBerthMotherAfter)),
    MIND(ROOM_MOTHER, FLAG_BERTH_BERIT_TOLD, MSGNO(MsgBerthMotherMind)),
    TALK(ROOM_KEGARE, CONDITION_ALWAYS, EVENT(Rooms_TalkKegare)), TALK(ROOM_WORKER, CONDITION_ALWAYS, EVENT(Rooms_TalkWorker)),
    TALK(ROOM_OLD, CONDITION_ALWAYS, MSGNO(MsgBerthWorkerOld)), MIND(ROOM_OLD, CONDITION_ALWAYS, MSGNO(MsgBerthWorkerOldMind)),
    LOOK(40, MSGNO(MsgBerthBlanket)), LOOK(41, MSGNO(MsgBerthOil)), LOOK(42, MSGNO(MsgBerthHooks)), LOOK(43, MSGNO(MsgBerthTwoLamps)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 48, FLAG_BERTH_POT, FIND_ITEM(ITEM_PSY_CRYSTAL)},
    {TRIGGERS_END},
};
static const struct Trigger sShipTriggers[] = {
    OUT(9), {TRIGGER_EXIT | EXIT_STYLE_STAIRS_DOWN, 10, CONDITION_ALWAYS, 10}, {TRIGGER_EXIT | EXIT_STYLE_STAIRS_UP, 11, CONDITION_ALWAYS, 11},
    TALK(SHIP_TALIA, CONDITION_ALWAYS, EVENT(Ship_TalkTalia)),
    MIND(SHIP_TALIA, FLAG_BERTH_TALIA_TOLD, MSGNO(MsgBerthTaliaMind)), MIND(SHIP_TALIA, IF_FLAG_SET(FLAG_BERTH_TALIA_TOLD), MSGNO(MsgBerthTaliaMindAfter)),
    TALK(SHIP_PUMP_MAN, CONDITION_ALWAYS, MSGNO(MsgBerthPump)), MIND(SHIP_PUMP_MAN, CONDITION_ALWAYS, MSGNO(MsgBerthPumpMind)),
    LOOK(45, MSGNO(MsgLookPipe)), LOOK(46, MSGNO(MsgBerthList)), LOOK(47, MSGNO(MsgBerthBook)),
    {TRIGGERS_END},
};

/* The Shoal-Market. 1 is the road; 2 the double hut, 3 the hut by the north pool, 4 the west hut, 5 the hut by the plank. */
static const struct SceneEntrance sShoalEntrances[] = {
    IN(1, 440, 40, FACING_SOUTH), IN(2, 120, 184, FACING_SOUTH), IN(3, 712, 152, FACING_SOUTH), IN(4, 232, 520, FACING_SOUTH), IN(5, 616, 504, FACING_SOUTH), IN(6, 200, 566, FACING_SOUTH), {SCENE_TABLE_END},
};
static const u32 sShoalExits[] = {
    SCENE_EXITS(ShoalMarket), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_SHOAL_MARKET)), SCENE_EXIT(2, ShoalMarketRooms, 2), SCENE_EXIT(3, ShoalMarketRooms, 3),
    SCENE_EXIT(4, ShoalMarketRooms, 4), SCENE_EXIT(5, ShoalMarketRooms, 5), SCENE_EXITS_END,
};
static const struct SceneEntrance sHutEntrances[] = {
    IN(2, 88, 168, FACING_NORTH), IN(3, 376, 136, FACING_NORTH), IN(4, 88, 424, FACING_NORTH), IN(5, 392, 424, FACING_NORTH), {SCENE_TABLE_END},
};
static const u32 sHutExits[] = {
    SCENE_EXITS(ShoalMarketRooms), SCENE_EXIT(2, ShoalMarket, 2), SCENE_EXIT(3, ShoalMarket, 3), SCENE_EXIT(4, ShoalMarket, 4), SCENE_EXIT(5, ShoalMarket, 5), SCENE_EXITS_END,
};
static const struct ActorTemplate sShoalActors[] = {
    PERSON(SPRITE_NERETH_SHOAL_SELLER, 488, 312, FACING_SOUTH),
    PERSON(SPRITE_NERETH_SHOAL_CART_MAN, 536, 552, FACING_WEST),
    PERSON(SPRITE_NERETH_SHOAL_WOMAN, 648, 504, FACING_EAST),
    PERSON(SPRITE_NERETH_SHOAL_BOY, 392, 600, FACING_SOUTH),
    PERSON(SPRITE_NERETH_SHOAL_OLD_MAN, 328, 504, FACING_EAST),
    PERSON(SPRITE_SARAH, 200, 552, FACING_WEST),
    {SPRITE_ALDERWATCH_SIGN, FLAG_SHOAL_SIGN_GIVEN, MOVEMENT_TYPE_STAND, PIXELS(392), 0, PIXELS(488), FACING_SOUTH, TALK_FACING_KEEP, 0},
    BACK_HOME(SPRITE_NERETH_ELIN, 168, 552, FACING_EAST),
    PERSON(SPRITE_NERETH_TESS, -64, -64, FACING_WEST),
    PERSON(SPRITE_ALECTO, 488, 336, FACING_NORTH),
    HUNT_CREATURE(SPRITE_HUNT_LAMP),
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sHutActors[] = {
    PERSON(SPRITE_NERETH_TESS, 376, 376, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct Trigger sShoalTriggers[] = {
    OUT(1), OUT(2), OUT(3), OUT(4), OUT(5),
    TALK(SHOAL_LAMP, CONDITION_ALWAYS, EVENT(FalseLamp_Find)),
    TALK(SHOAL_SELLER, CONDITION_ALWAYS, EVENT(Shoal_TalkSeller)), MIND(SHOAL_SELLER, CONDITION_ALWAYS, MSGNO(MsgShoalSellerMind)),
    TALK(SHOAL_CART_MAN, FLAG_SHOAL_TAKEN_SEEN, MSGNO(MsgShoalCart)), MIND(SHOAL_CART_MAN, FLAG_SHOAL_TAKEN_SEEN, MSGNO(MsgShoalCartMind)),
    TALK(SHOAL_CART_MAN, IF_FLAG_SET(FLAG_SHOAL_TAKEN_SEEN), MSGNO(MsgTakenCartLamps)), MIND(SHOAL_CART_MAN, IF_FLAG_SET(FLAG_SHOAL_TAKEN_SEEN), MSGNO(MsgTakenCartMind)),
    TALK(SHOAL_WOMAN, FLAG_SHOAL_TESS_MET, MSGNO(MsgShoalWoman)), TALK(SHOAL_WOMAN, IF_FLAG_SET(FLAG_SHOAL_TESS_MET), MSGNO(MsgTessWomanLamps)), MIND(SHOAL_WOMAN, CONDITION_ALWAYS, MSGNO(MsgShoalWomanMind)),
    TALK(SHOAL_BOY, FLAG_SHOAL_TESS_MET, MSGNO(MsgShoalBoy)), TALK(SHOAL_BOY, IF_FLAG_SET(FLAG_SHOAL_TESS_MET), MSGNO(MsgTessPimDoll)), MIND(SHOAL_BOY, CONDITION_ALWAYS, MSGNO(MsgShoalBoyMind)),
    {TRIGGER_RAISED, SHOAL_TESS_HIDES, CONDITION_ALWAYS, EVENT(Shoal_TessHides)}, {TRIGGER_RAISED, SHOAL_NOTICE, CONDITION_ALWAYS, EVENT(Shoal_Notice)}, {TRIGGER_RAISED, SHOAL_ALECTO_BUYS, CONDITION_ALWAYS, EVENT(Shoal_Alecto)},
    TALK(SHOAL_OLD_MAN, CONDITION_ALWAYS, EVENT(Shoal_TalkOldMan)),
    MIND(SHOAL_OLD_MAN, FLAG_SHOAL_SIGN_GIVEN, MSGNO(MsgShoalOldMind)), MIND(SHOAL_OLD_MAN, IF_FLAG_SET(FLAG_SHOAL_SIGN_GIVEN), MSGNO(MsgShoalOldMindAfter)),
    TALK(SHOAL_SARAH, CONDITION_ALWAYS, EVENT(Shoal_TalkSarah)), {TRIGGER_RAISED, SHOAL_ELIN_COMES, CONDITION_ALWAYS, EVENT(Shoal_ElinAndSarah)}, TALK(SHOAL_SIGN, CONDITION_ALWAYS, MSGNO(MsgShoalSign)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, FLAG_SHOAL_CRATE, FIND_ITEM(ITEM_MINT)},
    LOOK(41, MSGNO(MsgShoalCartLook)), LOOK(43, MSGNO(MsgShoalStall)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, FLAG_SHOAL_SIGN_GIVEN, FIND_MESSAGE(MSGNO(MsgShoalSign))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, IF_FLAG_SET(FLAG_SHOAL_SIGN_GIVEN), FIND_MESSAGE(MSGNO(MsgShoalSignGone))},
    {TRIGGERS_END},
};
static const struct Trigger sHutTriggers[] = {
    OUT(2), OUT(3), OUT(4), OUT(5), LOOK(44, MSGNO(MsgShoalJar)), LOOK(45, MSGNO(MsgShoalBeds)),
    TALK(HUT_TESS, CONDITION_ALWAYS, EVENT(Hut_TalkTess)), {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), HUT_TESS, CONDITION_ALWAYS, EVENT(Hut_ReadTess)},
    {TRIGGER_RAISED, HUT_TABLE_LAID, CONDITION_ALWAYS, EVENT(Hut_TableLaid)},
    {TRIGGERS_END},
};

#include "lockworks.inc"
#include "trench.inc"

/* Deep Berth, at the edge of the hole. Once the drill is drowned there is a ladder. */
#define BERTH_LADDER_X 52
#define BERTH_LADDER_Z 17
static void Berth_LadderTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (leader->x.fixed >> 20 == BERTH_LADDER_X && leader->z.fixed >> 20 == BERTH_LADDER_Z && ((leader->facing + 0x2000) & 0xc000) == FACING_SOUTH)
    gFieldWork->raisedTrigger = BERTH_GOES_DOWN;
}
static void Berth_GoDown(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 z = SQUARE(BERTH_LADDER_Z), i;
  Event_Start();
  if (GameFlag_Get(FLAG_BERTH_BERIT_TOLD) && !GameFlag_Get(FLAG_TRENCH_LETTER)) {
    Actor_FaceActor(BERTH_BERIT, ACTOR_PARTY_LEADER, 10);
    Actor_FaceActor(ACTOR_PARTY_LEADER, BERTH_BERIT, 10);
    Say(BERTH_BERIT, MsgTrenchBerit);
    PartySay(ACTOR_PARTY_LEADER, MsgTrenchBeritIsaac);
    Event_WaitFrames(20);
    Say(BERTH_BERIT, MsgTrenchBeritRiver);
    GameFlag_Set(FLAG_TRENCH_LETTER);
    Event_WaitFrames(20);
  }
  leader->sprite->flags = 0;
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_LEADER_CLIMB);
  for (i = 0; i < 28; i++) {
    z += TRENCH_CLIMB_SPEED;
    Actor_SetPosition(gSaveBlock.leaderActorId, SQUARE(BERTH_LADDER_X), z);
    leader->facing = FACING_NORTH;
    Event_WaitFrames(1);
  }
  Event_End();
  gFieldWork->stepTrigger = BERTH_INTO_HOLE;
}

s32 Zealandia_Initialize(void) {
  s32 sarah;
  if (!SCENE_IS(Lockworks)) GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (SCENE_IS(Lockworks)) Lockworks_Initialize();
  if (SCENE_IS(RiftScarTrench)) Trench_Initialize();
  /* Sarah comes down for the girl Cale told her of, and only then. Without her Elin stays with the lamp girl's mother. */
  sarah = GameFlag_Get(FLAG_CALE_FOUND) && GameFlag_Get(FLAG_TOWER_SARAH_MET);
  if (SCENE_IS(ShoalMarket)) {
    FalseLamp_Arrive();
    if (!sarah || GameFlag_Get(FLAG_SHOAL_ELIN_HOME)) {
      Actor_SetPosition(SHOAL_SARAH, PIXELS(-64), PIXELS(-64));
      if (Actor_GetById(SHOAL_ELIN) != NULL) Actor_SetPosition(SHOAL_ELIN, PIXELS(-64), PIXELS(-64));
    } else if (GameFlag_Get(FLAG_LOCK_DROWNED)) Task_Add(Shoal_Task, TASK_PASS_FRAME - 10);
    if (GameFlag_Get(FLAG_ALECTO_MET)) Actor_SetPosition(SHOAL_ALECTO, PIXELS(-64), PIXELS(-64));
    else Task_Add(Shoal_AlectoTask, TASK_PASS_FRAME - 12);
    Shoal_TessInitialize(sarah && !GameFlag_Get(FLAG_SHOAL_ELIN_HOME));
  }
  if (SCENE_IS(ShoalMarketRooms)) Hut_TessInitialize();
  if (SCENE_IS(DeepBerth) && GameFlag_Get(FLAG_LOCK_DROWNED)) {
    struct Actor *ladder = Actor_GetById(BERTH_LADDER);
    ladder->motionFlags = 0;
    ladder->collisionFlags &= ~ACTOR_SOLID;
    ladder->sprite->flags = 0;
    ladder->y.fixed = -PIXELS(68); /* it lies behind whoever stands at the edge, and hangs down from there */
    Task_Add(Berth_LadderTask, TASK_PASS_FRAME - 10);
  }
  if (SCENE_IS(DeepBerth)) Berth_VeyraInitialize();
  if (SCENE_IS(DeepBerth) && Berth_PersephoneWaits()) Task_Add(Berth_PersephoneTask, TASK_PASS_FRAME - 12);
  if (SCENE_IS(DeepBerth) && sarah && Actor_GetById(BERTH_ELIN) != NULL) Actor_SetPosition(BERTH_ELIN, PIXELS(-64), PIXELS(-64));
  return 0;
}
#define HERE(outside, rooms, ship, shoal, huts, locks, trench) (SCENE_IS(RiftScarTrench) ? trench : SCENE_IS(Lockworks) ? locks : SCENE_IS(ShoalMarket) ? shoal : SCENE_IS(ShoalMarketRooms) ? huts : SCENE_IS(DeepBerthShip) ? ship : SCENE_IS(DeepBerthRooms) ? rooms : outside)
const struct SceneEntrance *Scene_GetEntrances(void) { return HERE(sBerthEntrances, sRoomEntrances, sShipEntrances, sShoalEntrances, sHutEntrances, sLockEntrances, sTrenchEntrances); }
const u32 *Scene_GetExits(void) { return HERE(sBerthExits, sRoomExits, sShipExits, sShoalExits, sHutExits, sLockExits, sTrenchExits); }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return HERE(sBerthActors, sRoomActors, sShipActors, sShoalActors, sHutActors, sLockActors, sTrenchActors); }
const struct Trigger *Scene_GetTriggers(void) { return HERE(sBerthTriggers, sRoomTriggers, sShipTriggers, sShoalTriggers, sHutTriggers, sLockTriggers, sTrenchTriggers); }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
