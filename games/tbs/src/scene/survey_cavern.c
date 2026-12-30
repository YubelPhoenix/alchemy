/* Isolated Survey Cavern scene overlay. Reciprocal exterior trial. */
#include "types.h"
#include "event_layer.h"
#include "flags.h"
#include "save_block.h"
#include "game.h"
#include "unit/field/field.h"
#include "unit/overworld/overworld.h"
#include "unit/overworld/event_commands.h"
#include "unit/window/window.h"
#include "ability_ids.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "songs.h"
#include "heart_campaign.h"
#define SURVEY_EXTERNAL_RETURN_ENTRANCE 3 /* KALAY_TUNNEL_ENTRANCE_FROM_SURVEY_CAVERN */
#define SURVEY_WINCH_RELEASED_FLAG FLAG_SURVEY_WINCH_RELEASED
#define SURVEY_WINCH_OPEN_FLAG FLAG_SURVEY_WINCH_OPEN
#include "survey_port_tables.inc"
#include "survey_excavation_scene.inc"
#include "survey_sanctuary_scene.inc"
/* A survey team's staging area is off the south-to-north passage. The
 * notice reflects earned local progress; it introduces no new quest gate. */
enum { SURVEY_ENTRY_NOTICE = ACTOR_FIRST_PLACED, SURVEY_ENTRY_CART, SURVEY_ENTRY_CRATES };
static void SurveyEntrance_ReadNotice(void) {
  Event_Start();
  /* The written notice stays fixed. Only Isaac's assessment changes. */
  FieldMessage_Show(MsgSurveyEntryNotice, 1);
  if (GameFlag_Get(FLAG_SURVEY_GUARDIAN_REPORTED)) {
    Event_SetMessageId(MsgSurveyEntryCrew);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  } else if (GameFlag_Get(FLAG_SURVEY_GOLEM_BEATEN)) {
    Event_SetMessageId(MsgSurveyEntryReport);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  } else if (GameFlag_Get(FLAG_SURVEY_WINCH_OPEN)) {
    Event_SetMessageId(MsgSurveyEntryOpen);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  }
  Event_End();
}
static const struct ActorTemplate sSurveyEntranceActors[] = {
  { SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(728), 0, PIXELS(408), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SPRITE_MINE_CART, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(696), 0, PIXELS(328), FACING_EAST, TALK_FACING_KEEP, 0 },
  { SPRITE_CRATES, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(904), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SPRITE_CRATES, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(920), 0, PIXELS(248), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SPRITE_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(712), 0, PIXELS(360), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SPRITE_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(888), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SCENE_TABLE_END },
};
static const struct Trigger sSurveyEntranceTriggers[] = {
  { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
  { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
  { TRIGGER_TALK, SURVEY_ENTRY_NOTICE, CONDITION_ALWAYS, EVENT(SurveyEntrance_ReadNotice) },
  { TRIGGERS_END },
};
/* Flooded chamber: a lost emergency supply crate lies off the main route.
 * Reveal exposes its buried latch only when cast beside the crate. Neither
 * discovery nor collection is needed to reach the excavation or sanctuary. */
enum { SURVEY_FLOOD_SIGN = ACTOR_FIRST_PLACED, SURVEY_FLOOD_CRATE, SURVEY_POOL_SIGN, SURVEY_POOL_WINCH, SURVEY_SHELF_WINCH };
#include "survey_pool.inc"
static void SurveyFlooded_RevealLatch(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (!leader || GameFlag_Get(FLAG_SURVEY_FLOOD_CACHE_TAKEN)) return;
  if (leader->x.part.pixel >= 392 && leader->x.part.pixel <= 480 &&
      leader->z.part.pixel >= 232 && leader->z.part.pixel <= 304)
    GameFlag_Set(FLAG_SURVEY_FLOOD_LATCH_REVEALED);
}
static void SurveyFlooded_SearchCrate(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_SURVEY_FLOOD_CACHE_TAKEN))
    FieldMessage_Show(MsgSurveyFloodCacheEmpty, 1);
  else if (!GameFlag_Get(FLAG_SURVEY_FLOOD_LATCH_REVEALED))
    FieldMessage_Show(MsgSurveyFloodCacheHint, 1);
  else if (PartyInventory_Add(ITEM_VIAL) == -1)
    FieldMessage_Show(MsgSurveyFloodCacheFull, 1);
  else {
    GameFlag_Set(FLAG_SURVEY_FLOOD_CACHE_TAKEN);
    FieldMessage_Show(MsgSurveyFloodCacheReward, 1);
  }
  Event_End();
}
static const struct ActorTemplate sSurveyFloodedActors[] = {
  { SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(424), 0, PIXELS(248), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SPRITE_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(456), 0, PIXELS(248), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(312), 0, PIXELS(472), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SPRITE_MINE_WINCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(264), 0, PIXELS(456), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SPRITE_MINE_WINCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
    PIXELS(72), 0, PIXELS(264), FACING_SOUTH, TALK_FACING_KEEP, 0 },
  { SCENE_TABLE_END },
};
static const struct Trigger sSurveyFloodedTriggers[] = {
  { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
  { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
  { TRIGGER_TALK, SURVEY_FLOOD_SIGN, CONDITION_ALWAYS, MSGNO(MsgSurveyFloodCacheSign) },
  { TRIGGER_TALK, SURVEY_FLOOD_CRATE, CONDITION_ALWAYS, EVENT(SurveyFlooded_SearchCrate) },
  { TRIGGER_TALK, SURVEY_POOL_SIGN, CONDITION_ALWAYS, MSGNO(MsgSurveyPoolSign) },
  { TRIGGER_TALK, SURVEY_POOL_WINCH, CONDITION_ALWAYS, EVENT(SurveyPool_Turn) },
  { TRIGGER_TALK, SURVEY_SHELF_WINCH, CONDITION_ALWAYS, EVENT(SurveyPool_Turn) },
  { EXAMINE_TRIGGER(EXAMINE_SILENT), 51, CONDITION_ALWAYS, EVENT(SurveyPool_LookUp) },
  { PSYNERGY_ANYWHERE(ABILITY_REVEAL, PSYNERGY_PHASE_ACTS), 0, CONDITION_ALWAYS, EVENT(SurveyFlooded_RevealLatch) },
  { TRIGGERS_END },
};
/* A survey team's warning in the western alcove. Optional: never gates the
 * sanctuary, alters its victory state, or requires Heart's separate search. */
/* Battle_Run returns defeated enemy count, not a generic victory boolean.
 * Require all three and the exact return entrance, never a partial retreat. */
static void SurveyAncient_AlcoveReturn(void) {
  if (GameFlag_Get(FLAG_SURVEY_ALCOVE_PENDING) && !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
      gSaveBlock.entrance == 3 && gSaveBlock.sequenceResult == 3)
    GameFlag_Set(FLAG_SURVEY_ALCOVE_CLEARED);
  GameFlag_Clear(FLAG_SURVEY_ALCOVE_PENDING);
}
static void SurveyAncient_Alcove(void) {
  s16 oldSpecial, oldMusic;
  if (GameFlag_Get(FLAG_SURVEY_ALCOVE_CLEARED)) {
    /* Offer the lasting equipment before the consumable, but preserve both
     * independent flags and all legacy claims. A full bag loses neither. */
    if (!GameFlag_Get(FLAG_SURVEY_ALCOVE_BOOTS)) {
      if (PartyInventory_Add(ITEM_SILT_BOOTS) == -1) FieldMessage_Show(MsgWeyardSurveyBootsFull,1);
      else { GameFlag_Set(FLAG_SURVEY_ALCOVE_BOOTS); FieldMessage_Show(MsgWeyardSurveyBootsReward,1); }
    } else if (!GameFlag_Get(FLAG_SURVEY_ALCOVE_REWARD)) {
      if (PartyInventory_Add(ITEM_PSY_CRYSTAL) == -1) FieldMessage_Show(MsgWeyardSurveyAlcoveFull,1);
      else { GameFlag_Set(FLAG_SURVEY_ALCOVE_REWARD); FieldMessage_Show(MsgWeyardSurveyAlcoveReward,1); }
    } else FieldMessage_Show(MsgWeyardSurveyAlcoveQuiet,1);
    return;
  }
  if (gFieldWork->encounter || gFieldWork->mode != ACTOR_SYSTEM_MAP || GameFlag_Get(FLAG_LINK_BATTLE)) return;
  Event_SetMessageId(MsgWeyardSurveyAlcoveChoice);
  Event_OpenMessage(ACTOR_PARTY_LEADER,0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0) != 0) return;
  oldSpecial=gSaveBlock.special; oldMusic=gSaveBlock.battleMusic;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SURVEY_ALCOVE,0);
  if (gFieldWork->encounter == FORMATION_SURVEY_ALCOVE) {
    gSaveBlock.special=(u16)(s32)&ResourceId_SurveyCavernBackdrop;
    /* Do not leave an unrelated previous victory count armed. */
    gSaveBlock.sequenceResult=0;
    GameFlag_Set(FLAG_SURVEY_ALCOVE_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_SurveyCavernAncient,3);
    Event_SetDefeatDestination(-1,-1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else { gFieldWork->encounter=0;gSaveBlock.special=oldSpecial;gSaveBlock.battleMusic=oldMusic; }
}
static void SurveyAncient_ReadWarning(void) {
  Event_Start();
  if (!GameFlag_Get(FLAG_SURVEY_ANCIENT_WARNING_READ)) {
    FieldMessage_Show(MsgSurveyAncientWarning, 1);
  }
  // Reading the warning before fighting must not suppress the aftermath.
  if (GameFlag_Get(FLAG_SURVEY_GOLEM_BEATEN) &&
      !GameFlag_Get(FLAG_SURVEY_GUARDIAN_REFLECTION_SEEN)) {
    Event_SetMessageId(GameFlag_Get(FLAG_SURVEY_GOLEM_CHEST) ?
        MsgWeyardSurveyAfterReward : MsgWeyardSurveyAfterVictory);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    GameFlag_Set(FLAG_SURVEY_GUARDIAN_REFLECTION_SEEN);
  }
  GameFlag_Set(FLAG_SURVEY_ANCIENT_WARNING_READ);
  /* Optional alcove remains accessible after the sanctuary is cleared.
   * Otherwise defeating the Golem first permanently loses this encounter. */
  SurveyAncient_Alcove();
  Event_End();
}
/* Optional east alcove: the survey team's counterweight operates its own
 * supply crate, never the main dungeon route. Pattern follows Dunforge's
 * native Move after-cast event; no live gate tile redraw is needed. */
enum { SURVEY_ANCIENT_WARNING = ACTOR_FIRST_PLACED, SURVEY_ANCIENT_PILLAR,
       SURVEY_ANCIENT_PLATE_PILLAR, SURVEY_ANCIENT_SIGN, SURVEY_ANCIENT_CHEST };
static void SurveyAncient_CounterweightMoved(void) {
  struct Actor *pillar = Actor_GetById(SURVEY_ANCIENT_PILLAR);
  if (pillar && !GameFlag_Get(FLAG_SURVEY_COUNTERWEIGHT_SET) &&
      pillar->x.fixed >> 20 == 23 && pillar->z.fixed >> 20 == 12) {
    GameFlag_Set(FLAG_SURVEY_COUNTERWEIGHT_SET);
    Sound_PlaySong(SE_STONE_RUMBLE);
  }
}
static void SurveyAncient_CounterweightChest(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_SURVEY_COUNTERWEIGHT_CLAIMED))
    FieldMessage_Show(MsgSurveyAncientCounterweightEmpty, 1);
  else if (!GameFlag_Get(FLAG_SURVEY_COUNTERWEIGHT_SET))
    FieldMessage_Show(MsgSurveyAncientCounterweightLocked, 1);
  else if (PartyInventory_Add(ITEM_ELIXIR) == -1)
    FieldMessage_Show(MsgSurveyAncientCounterweightFull, 1);
  else {
    GameFlag_Set(FLAG_SURVEY_COUNTERWEIGHT_CLAIMED);
    FieldMessage_Show(MsgSurveyAncientCounterweightTaken, 1);
  }
  Event_End();
}
static const struct ActorTemplate sSurveyAncientActors[] = {
    { SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(72), 0, PIXELS(312), FACING_EAST, TALK_FACING_KEEP, 0 },
    { SPRITE_STONE_PILLAR, FLAG_SURVEY_COUNTERWEIGHT_SET, MOVEMENT_TYPE_STAND,
      PIXELS(344), 0, PIXELS(200), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_STONE_PILLAR, IF_FLAG_SET(FLAG_SURVEY_COUNTERWEIGHT_SET), MOVEMENT_TYPE_STAND,
      PIXELS(376), 0, PIXELS(200), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(376), 0, PIXELS(264), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(376), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END },
};
static const struct Trigger sSurveyAncientTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_TALK, SURVEY_ANCIENT_WARNING, CONDITION_ALWAYS, EVENT(SurveyAncient_ReadWarning) },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), SURVEY_ANCIENT_PILLAR, FLAG_SURVEY_COUNTERWEIGHT_SET, EVENT(SurveyAncient_CounterweightMoved) },
    { TRIGGER_TALK, SURVEY_ANCIENT_SIGN, IF_FLAG_SET(FLAG_SURVEY_COUNTERWEIGHT_SET), MSGNO(MsgSurveyAncientCounterweightReady) },
    { TRIGGER_TALK, SURVEY_ANCIENT_SIGN, CONDITION_ALWAYS, MSGNO(MsgSurveyAncientCounterweightHint) },
    { TRIGGER_TALK, SURVEY_ANCIENT_CHEST, CONDITION_ALWAYS, EVENT(SurveyAncient_CounterweightChest) },
    { TRIGGERS_END },
};
const struct SceneEntrance *Scene_GetEntrances(void) { return SurveyCavern_GetEntrances(gSaveBlock.sceneId); }
const u32 *Scene_GetExits(void) { return SurveyCavern_GetExits(gSaveBlock.sceneId); }
/* Actor_ResetForLeader always passes this table to Event_SpawnActorTemplates.
 * Empty scenes must provide a terminator, never NULL. */
static const struct ActorTemplate sSurveyNoActors[] = {{SCENE_TABLE_END}};
const struct ActorTemplate *Scene_GetActorTemplates(void) {
  const struct ActorTemplate *actors;
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernEntrance) return sSurveyEntranceActors;
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernSanctuary) return SurveySanctuary_GetActors();
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernAncient) return sSurveyAncientActors;
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernFlooded) return sSurveyFloodedActors;
  actors = SurveyExcavation_GetActors(gSaveBlock.sceneId);
  return actors ? actors : sSurveyNoActors;
}
const struct Trigger *Scene_GetTriggers(void) {
  const struct Trigger *t = SurveyExcavation_GetTriggers(gSaveBlock.sceneId);
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernEntrance) return sSurveyEntranceTriggers;
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernSanctuary) return SurveySanctuary_GetTriggers();
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernAncient) return sSurveyAncientTriggers;
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernFlooded) return sSurveyFloodedTriggers;
  return t ? t : SurveyCavern_GetPortTriggers(gSaveBlock.sceneId);
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
s32 SurveyCavern_Initialize(void) {
  gSaveBlock.retreatScene = (s32)&SceneId_KalayTunnelEntrance;
  gSaveBlock.retreatEntrance = KALAY_TUNNEL_ENTRANCE_FROM_WORLD_MAP_NORTH;
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernEntrance || gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernFlooded) SurveyPool_Arrive();
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernExcavation) SurveyExcavation_Init();
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernAncient) SurveyAncient_AlcoveReturn();
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernSanctuary) SurveyGolem_Initialize(&sSurveyGolem);
  return 0;
}
