/// @file
/// Namaris (docs/namaris-story.md): Duskwatch, which kept its middle warm by
/// shutting its outer streets, and two of its houses. The city is drawn by
/// map_factory/duskwatch.py and duskwatch_rooms.py; the scenes are
/// field/story_namaris.inc.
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

#define SCENE_IS(name) ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_##name)
#define IN_ROOMS SCENE_IS(DuskwatchRooms)
#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define OUT(n) {TRIGGER_EXIT, n, CONDITION_ALWAYS, n}
#define TALK(who, flag, event) {TRIGGER_TALK, who, flag, event}
#define PERSON(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_PARTY, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
#define DUSK_FROM_FIGHT 5
#define DUSK_FROM_MAELIS 6
enum { DUSK_GATE = 90, DUSK_TURNED_AWAY, DUSK_GAUGE, DUSK_WON, DUSK_WARM_ROOM, DUSK_VAELEN, DUSK_MAELIS_WON };

/* The guard lets nobody in before the boat has come over and Melinoe has been met on her hill. */
static s32 Dusk_IsOpen(void) { return GameFlag_Get(FLAG_HAVEN_STEWARD_GONE) && GameFlag_Get(FLAG_MELINOE_MET); }
static void Dusk_Gate(void) { STORY_CALL(Dusk_TheGate, (void))() STORY_CALL_END; }
static void Dusk_TurnedAway(void) { STORY_CALL(Dusk_NotTonight, (void))() STORY_CALL_END; }
static void Dusk_WarmRoom(void) { STORY_CALL(Dusk_TheCoat, (void))() STORY_CALL_END; }
static void Dusk_Man(void) { STORY_CALL(Dusk_TalkToMan, (void))() STORY_CALL_END; }
static void Dusk_Woman(void) { STORY_CALL(Dusk_TalkToWoman, (void))() STORY_CALL_END; }
static void Dusk_Pim(void) { STORY_CALL(Dusk_TalkToPim, (void))() STORY_CALL_END; }
static void Dusk_Guard(void) { STORY_CALL(Dusk_TalkToGuard, (void))() STORY_CALL_END; }
static void Dusk_Names(void) { STORY_CALL(Dusk_TheNames, (void))() STORY_CALL_END; }
static void Dusk_Alecto(void) { STORY_CALL(Dusk_TalkToAlecto, (void))() STORY_CALL_END; }
static void Dusk_PimInside(void) { STORY_CALL(Dusk_TalkToPimInside, (void))() STORY_CALL_END; }
static void Dusk_Won(void) { STORY_CALL(Dusk_FourDays, (void))() STORY_CALL_END; }
static void Dusk_Home(void) { STORY_CALL(Dusk_TheyGoHome, (void))() STORY_CALL_END; }
static s32 Dusk_VaelenIsDue(void) { return GameFlag_Get(FLAG_FIRE_NAMES) && GameFlag_Get(FLAG_FIRE_ALECTO) && !GameFlag_Get(FLAG_MAELIS_WON); }
static void Dusk_Vaelen(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  Event_Start();
  STORY_CALL(Dusk_VaelenComes, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_MAELIS_VEYRA;
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethGroundBackdrop;
    gSaveBlock.battleMusic = MUS_NERETH_MAELIS_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_MAELIS_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_Duskwatch, DUSK_FROM_MAELIS);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Dusk_Gauge(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  Event_Start();
  STORY_CALL(Dusk_AtTheGauge, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_MELINOE; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethGroundBackdrop;
    gSaveBlock.battleMusic = MUS_NAMARIS_FOUR_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_DUSK_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_Duskwatch, DUSK_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Dusk_Innkeeper(void) {
  Event_Start();
  Actor_FaceActor(ACTOR_DUSK_INNKEEPER, ACTOR_PARTY_LEADER, 4);
  Event_SetMessageId(MsgDuskInn);
  Event_ShowMessageAndWait(ACTOR_DUSK_INNKEEPER | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Inn_CheckIn(INN_MOONLIGHT_VILLAGE, ACTOR_DUSK_INNKEEPER);
  Event_End();
}
static void Dusk_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 x, z;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  x = leader->x.part.pixel, z = leader->z.part.pixel;
  if (GameFlag_Get(FLAG_MAELIS_PENDING)) gFieldWork->raisedTrigger = DUSK_MAELIS_WON;
  else if (Dusk_VaelenIsDue()) { if (x > 208 && x < 500 && z > 290 && z < 392) gFieldWork->raisedTrigger = DUSK_VAELEN; }
  else if (GameFlag_Get(FLAG_DUSK_PENDING)) gFieldWork->raisedTrigger = DUSK_WON;
  else if (!GameFlag_Get(FLAG_DUSK_GATE)) {
    if (z < 424) gFieldWork->raisedTrigger = Dusk_IsOpen() ? DUSK_GATE : DUSK_TURNED_AWAY;
  } else if (!GameFlag_Get(FLAG_DUSK_WON) && GameFlag_Get(FLAG_DUSK_COAT) && x > 340 && x < 480 && z > 280 && z < 352) gFieldWork->raisedTrigger = DUSK_GAUGE;
}
static void Dusk_RoomTask(void) {
  if (GameFlag_Get(FLAG_DUSK_COAT) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  gFieldWork->raisedTrigger = DUSK_WARM_ROOM;
}
/* The side streets, dug out: their pictures lie under the map (map_factory/duskwatch.py), both layers. */
static void Dusk_OpenStreets(void) {
  static const u8 streets[2][2] = {{9, 8}, {27, 9}}; /* from, wide */
  s32 i, x, w;
  for (i = 0; i < 2; i++) {
    x = streets[i][0], w = streets[i][1];
    MapGrid_CopyMetatileCellsRect(x, 42, w, 8, x, 20);
    MapGrid_CopyCellAttributeRect(x, 42, w, 8, x, 20);
    MapGrid_CopyMetatileCellsRect(44 + x, 42, w, 8, 44 + x, 20);
  }
}
s32 Namaris_Initialize(void) {
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (IN_ROOMS) {
    if (GameFlag_Get(FLAG_DUSK_PIM)) Actor_SetPosition(ACTOR_WARM_PIM, PIXELS(152), PIXELS(120));
    if (GameFlag_Get(FLAG_FIRE_BACK)) Import_ActorSetAnimation(ACTOR_WARM_COATS, GameFlag_Get(FLAG_FIRE_COAT) ? COATS_ONE : COATS_DRY);
    if (gSaveBlock.entrance == 2) Task_Add(Dusk_RoomTask, TASK_PASS_FRAME - 10);
    return 0;
  }
  if (gSaveBlock.entrance != DUSK_FROM_FIGHT || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_DUSK_PENDING); /* the result counts the beaten */
  if (gSaveBlock.entrance != DUSK_FROM_MAELIS || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_MAELIS_PENDING);
  if (GameFlag_Get(FLAG_FIRE_BACK)) { /* everybody has come back to be looked at */
    Dusk_OpenStreets();
    Actor_SetPosition(ACTOR_DUSK_GUARD, PIXELS(272), PIXELS(350));
    Actor_SetPosition(ACTOR_DUSK_MAN, PIXELS(240), PIXELS(350));
    Actor_SetPosition(ACTOR_DUSK_MAKARIA, PIXELS(352), PIXELS(312));
    Actor_SetPosition(ACTOR_DUSK_ALECTO, PIXELS(432), PIXELS(346));
    Actor_SetPosition(ACTOR_DUSK_HEART, PIXELS(452), PIXELS(348));
    Import_ActorSetAnimation(ACTOR_DUSK_HEART, 1);
  } else if (GameFlag_Get(FLAG_DUSK_WON)) Actor_SetPosition(ACTOR_DUSK_MELINOE, PIXELS(-64), PIXELS(-64)); /* she has gone, and her book with her */
  if (GameFlag_Get(FLAG_DUSK_PIM)) Actor_SetPosition(ACTOR_DUSK_PIM, PIXELS(-64), PIXELS(-64));
  if (GameFlag_Get(FLAG_MAELIS_PENDING)) {
    Actor_SetPosition(ACTOR_DUSK_GUARD, PIXELS(216), PIXELS(350)); /* where they backed off to */
    Actor_SetPosition(ACTOR_DUSK_MAN, PIXELS(200), PIXELS(336));
    Actor_SetPosition(ACTOR_DUSK_MAELIS, PIXELS(308), PIXELS(344));
    Actor_SetPosition(ACTOR_DUSK_VEYRA, PIXELS(288), PIXELS(350));
  }
  if (!GameFlag_Get(FLAG_DUSK_WON) || !GameFlag_Get(FLAG_MAELIS_WON)) Task_Add(Dusk_Task, TASK_PASS_FRAME - 10);
  return 0;
}

static const struct SceneEntrance sTownEntrances[] = {
    IN(1, 352, 632, FACING_NORTH), IN(2, 136, 334, FACING_SOUTH), IN(3, 568, 318, FACING_SOUTH), IN(4, 352, 32, FACING_SOUTH), IN(DUSK_FROM_FIGHT, 392, 344, FACING_NORTH), IN(DUSK_FROM_MAELIS, 356, 350, FACING_WEST), {SCENE_TABLE_END},
};
static const struct SceneEntrance sRoomEntrances[] = {IN(2, 112, 152, FACING_NORTH), IN(3, 400, 152, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sTownExits[] = {
    SCENE_EXITS(Duskwatch), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_DUSKWATCH)), SCENE_EXIT(2, DuskwatchRooms, 2), SCENE_EXIT(3, DuskwatchRooms, 3),
    SCENE_EXIT(4, VioletForest, 1), SCENE_EXITS_END,
};
static const u32 sRoomExits[] = {SCENE_EXITS(DuskwatchRooms), SCENE_EXIT(2, Duskwatch, 2), SCENE_EXIT(3, Duskwatch, 3), SCENE_EXITS_END};
static const struct ActorTemplate sTownActors[] = {
    PERSON(SPRITE_NERETH_DUSK_GUARD, 328, 352, FACING_SOUTH), PERSON(SPRITE_NERETH_DUSK_MAN, 456, 312, FACING_WEST), KEEPS_FACING(SPRITE_NERETH_SHOAL_BOY, 280, 312, FACING_SOUTH),
    KEEPS_FACING(SPRITE_MELINOE, 408, 306, FACING_NORTH), KEEPS_FACING(SPRITE_NERETH_DUSK_WOMAN, -64, -64, FACING_WEST),
    KEEPS_FACING(SPRITE_MAKARIA, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_ALECTO, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_FIRE, -64, -64, FACING_SOUTH),
    KEEPS_FACING(SPRITE_VAELEN, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_KAELEN, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_MAELIS, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_VEYRA, -64, -64, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sRoomActors[] = {
    PERSON(SPRITE_NERETH_DUSK_WOMAN, 88, 116, FACING_SOUTH), KEEPS_FACING(SPRITE_NERETH_COATS, 128, 96, FACING_SOUTH), PERSON(SPRITE_NERETH_SHOAL_BOY, -64, -64, FACING_SOUTH),
    PERSON(SPRITE_NERETH_DUSK_INNKEEPER, 376, 112, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct Trigger sTownTriggers[] = {
    {TRIGGER_RAISED, DUSK_GATE, CONDITION_ALWAYS, EVENT(Dusk_Gate)}, {TRIGGER_RAISED, DUSK_TURNED_AWAY, CONDITION_ALWAYS, EVENT(Dusk_TurnedAway)},
    {TRIGGER_RAISED, DUSK_GAUGE, CONDITION_ALWAYS, EVENT(Dusk_Gauge)}, {TRIGGER_RAISED, DUSK_WON, CONDITION_ALWAYS, EVENT(Dusk_Won)},
    {TRIGGER_RAISED, DUSK_VAELEN, CONDITION_ALWAYS, EVENT(Dusk_Vaelen)}, {TRIGGER_RAISED, DUSK_MAELIS_WON, CONDITION_ALWAYS, EVENT(Dusk_Home)},
    OUT(1), OUT(2), OUT(3), OUT(4),
    TALK(ACTOR_DUSK_GUARD, CONDITION_ALWAYS, EVENT(Dusk_Guard)), TALK(ACTOR_DUSK_MAKARIA, CONDITION_ALWAYS, EVENT(Dusk_Names)), TALK(ACTOR_DUSK_ALECTO, CONDITION_ALWAYS, EVENT(Dusk_Alecto)),
    TALK(ACTOR_DUSK_MAN, CONDITION_ALWAYS, EVENT(Dusk_Man)), TALK(ACTOR_DUSK_PIM, CONDITION_ALWAYS, EVENT(Dusk_Pim)), TALK(ACTOR_DUSK_MELINOE, FLAG_FIRE_BACK, MSGNO(MsgDuskMelWarmer)), TALK(ACTOR_DUSK_MELINOE, IF_FLAG_SET(FLAG_FIRE_BACK), MSGNO(MsgFireSixtyTwo)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 40, CONDITION_ALWAYS, MSGNO(MsgDuskGauge)}, {TRIGGERS_END},
};
static const struct Trigger sRoomTriggers[] = {
    {TRIGGER_RAISED, DUSK_WARM_ROOM, CONDITION_ALWAYS, EVENT(Dusk_WarmRoom)}, OUT(2), OUT(3),
    TALK(ACTOR_WARM_WOMAN, FLAG_DUSK_WON, MSGNO(MsgDuskWomanIdle)), TALK(ACTOR_WARM_WOMAN, IF_FLAG_SET(FLAG_DUSK_WON), EVENT(Dusk_Woman)),
    TALK(ACTOR_WARM_PIM, CONDITION_ALWAYS, EVENT(Dusk_PimInside)), TALK(ACTOR_DUSK_INNKEEPER, CONDITION_ALWAYS, EVENT(Dusk_Innkeeper)), {TRIGGERS_END},
};
const struct SceneEntrance *Scene_GetEntrances(void) { return IN_ROOMS ? sRoomEntrances : sTownEntrances; }
const u32 *Scene_GetExits(void) { return IN_ROOMS ? sRoomExits : sTownExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return IN_ROOMS ? sRoomActors : sTownActors; }
const struct Trigger *Scene_GetTriggers(void) { return IN_ROOMS ? sRoomTriggers : sTownTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
