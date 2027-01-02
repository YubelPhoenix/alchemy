/// @file
/// Suhalla Gate and Gateway Cave, the pass Babi's soldiers guard on the way
/// from the Suhalla Desert to Babi Lighthouse. Three scenes share this overlay,
/// in the order the pass is crossed:
///
/// - SuhallaGateCheckpoint (SceneId_SuhallaGateCheckpoint, area name Suhalla
///   Gate): the gate itself, entered from the World Map from the south and from
///   the east, each into its own part of the map, with the house beside it
///   (Gate to Suhalla, rock_rooms.c). Two soldiers keep the passage north.
/// - SuhallaGateDew (SceneId_SuhallaGateDew, area name Suhalla Gate): beyond
/// the
///   passage, in a west part and an east part, with Dew, a Mercury Djinni, and
///   a chest.
/// - Gateway Cave (SceneId_GatewayCave, area name Gateway Cave): two caves out
///   onto the World Map, with a Psynergy Stone.
///
/// One exit table serves the three scenes; the other getters choose by
/// gSaveBlock.sceneId, and SuhallaGateCheckpoint's actor templates also
/// by FLAG_BABI_SPOKE_AFTER_COLOSSO. Its trigger table answers any scene not
/// otherwise named.
///
/// Before Babi's audience after Colosso the guards turn the party away for want
/// of travel papers, and metatile behavior 10 before the passage brings them
/// together in front of it (SuhallaGate_GuardsBlockPassage). After it they lie
/// wounded, a third soldier lies east of the gate, and Iodem, who travels with
/// the party, has an actor out of sight: metatile behavior 10 then plays
/// SuhallaGate_IodemQuestionsGuards once (FLAG_SUHALLA_GATE_ATTACK_SEEN), after
/// which a defeat returns the party to the house beside the gate. The third
/// soldier, talked to or read, warns of the attack on Venus Lighthouse and
/// vanishes for good (SuhallaGate_SoldierVanishes,
/// FLAG_SUHALLA_GATE_SOLDIER_VANISHED).
///
/// Scene_Initialize remembers which side of the gate the party came in by
/// (FLAG_SUHALLA_GATE_ENTERED_FROM_SOUTH, FLAG_SUHALLA_GATE_ENTERED_FROM_EAST),
/// so that Retreat from the house leads back out that way, and leaving for the
/// World Map forgets it. From TBS_PATCH_3 on, the editions lay the wounded
/// soldiers out without collision and patch the gate's cells around them, and
/// Retreat always leads back to SuhallaGateCheckpoint. Gateway Cave's Psynergy
/// Stone is kept in an area flag (FLAG_GATEWAY_CAVE_PSYNERGY_STONE), so
/// it is back whenever the party returns from another area.

#include "save_block.h"
#include "version.h"
#include "keystate.h"
#include "io_reg.h"
#include "unit/scene/suhalla_gate.h"
#include "unit/overworld/overworld.h"
#include "unit/overworld/event_commands.h"
#include "battle.h"
#include "debug.h"
#include "field.h"
#include "game.h"
#include "graphics.h"
#include "menu.h"
#include "minigame.h"
#include "sound.h"
#include "system.h"
#include "suhalla_gate.h"
#include "scene_tables.h"
#include "djinn_ids.h"
#include "types.h"
#include "event_layer.h"
#include "eventforge_walk.h"
#include "ash_warp.h"
#include "scene_ids.h"
#include "text/msg_ids.h"
#include "ability_ids.h"
#include "actor_script.h"
#include "flags.h"
#include "songs.h"
#include "item_ids.h"
#include "fixed_math.h"
#include "story_scenes.h"

/// Gateway Cave's Psynergy Stone has been found; an area flag, so the
/// stone is back once the party returns from another area.
/// ★ Named from the game: "a Psynergy Stone" (MsgGotPsynergyStone)
#define FLAG_GATEWAY_CAVE_PSYNERGY_STONE FLAG_AREA_TEMP_50

#if TBS_PATCH_3
#define SUHALLA_GATE_RETREAT_MAP(currentMap)                                   \
  ((s32)&SceneId_SuhallaGateCheckpoint)
#else
#define SUHALLA_GATE_RETREAT_MAP(currentMap) (currentMap)
#endif

/// The actors of the gate itself (SuhallaGateCheckpoint), numbered in
/// the order of gSuhallaGateCheckpointActorTemplates and, after Babi's
/// audience, of gSuhallaGateCheckpointActorTemplatesAfterAudience.
enum SuhallaGateCheckpointActorId {
  /// The two of Babi's soldiers who keep the passage north, standing before
  /// Babi's audience and lying wounded after it.
  /// ★ Named from the game: "Only those with travel papers may pass through."
  /// (MsgSuhallaTravelPapersRequired)
  ACTOR_WEST_GUARD = ACTOR_FIRST_PLACED,
  /// Asks whether the party wants to go to Babi Lighthouse.
  /// ★ Named from the game: "Only those with travel papers may pass through."
  /// (MsgSuhallaTravelPapersRequired)
  ACTOR_EAST_GUARD,
  /// After Babi's audience, the soldier east of the gate who tells of the
  /// attack on Venus Lighthouse and vanishes.
  /// ★ Named from what the player sees: a wounded soldier lying east of the
  /// gate, who flickers and vanishes (its render)
  ACTOR_VANISHING_SOLDIER,
  /// After Babi's audience, out of sight until SuhallaGate_IodemQuestionsGuards
  /// brings him out of the party.
  /// ★ Named from the game: "Iodem..." (MsgSuhallaIodem)
  ACTOR_IODEM,
  /// Ash Jenna, a compulsory challenge on the new report route, until she is
  /// beaten (FLAG_DARK_ASH_GATE_FOUGHT).
  ACTOR_ASH_JENNA,
  ACTOR_GATE_BURGUNDY
};

/// The actors of the second scene (SuhallaGateDew), numbered in the order
/// of gSuhallaGateDewActorTemplates.
enum SuhallaGateDewActorId {
  /// Five sprouts (SPRITE_SPROUT, the sprout Growth grows in Suhalla), each
  /// drawn in the frame Scene_Initialize gives it.
  /// ★ Named from what the player sees: small green sprouts on the grassy
  /// ledges (its render)
  ACTOR_FIRST_SPROUT = ACTOR_FIRST_PLACED,
  /// A Mercury Djinni.
  /// ★ Named from the game: "Dew" (MsgDjinnName)
  ACTOR_DEW = ACTOR_FIRST_SPROUT + 5
};

/// SPRITE_SPROUT's animations as the sprouts here stand: half grown or fully
/// grown (spr_238's frames 3 and 6).
enum { SPROUT_ANIMATION_HALF_GROWN = 3, SPROUT_ANIMATION_GROWN = 4 };

/// Ash Jenna's next message, shown with her own mugshot.
static void SuhallaGate_AshJennaSays(void) {
  GameFlag_Set(FLAG_DARK_ASH_JENNA_SPEAKING);
  Event_ShowMessageThenWait(
      ACTOR_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0, 20);
  GameFlag_Clear(FLAG_DARK_ASH_JENNA_SPEAKING);
}

/// Ash Jenna at the gate: an ordinary boss fight. A defeat comes back here and
/// she waits to be fought again.
static void SuhallaGate_IodemQuestionsGuards(void);

// The three actors face Ash on the same 128-pixel-high passage. Garet's
// former (176,440) position was down the slope, across a height jump.
static void SuhallaGate_ParkCompanions(void) {
  if (Actor_GetById(ACTOR_MIA)) Actor_SetPosition(ACTOR_MIA, 0, 0);
  if (Actor_GetById(ACTOR_GARET)) Actor_SetPosition(ACTOR_GARET, 0, 0);
}

static s32 SuhallaGate_StageParty(void) {
  static const struct EventforgeWalk lead[] = {
    {ACTOR_PARTY_LEADER, 1, 0, 0, 152, 424},
  };
  static const struct EventforgeWalk leadSouth[] = {
    {ACTOR_PARTY_LEADER, 1, 1, 0, 120, 438},
    {ACTOR_PARTY_LEADER, 1, 0, 0, 152, 424},
  };
  struct EventforgeWalk leadNorth[] = {
    {ACTOR_PARTY_LEADER, 1, 1, 0, 0, 424},
    {ACTOR_PARTY_LEADER, 1, 0, 0, 152, 424},
  };
  static const struct EventforgeWalk splitMia[] = {
    {ACTOR_MIA, 1, 0, 0, 132, 424},
  };
  static const struct EventforgeWalk splitGaret[] = {
    {ACTOR_GARET, 1, 1, 0, 152, 400},
    {ACTOR_GARET, 1, 0, 0, 176, 408},
  };
  static s32 (*const walk)(const struct EventforgeWalk *, s32) = Eventforge_WalkRoutes;
  const struct Actor *leader;
  s32 x, z, arrived;
  leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (!leader) return 0;
  x = leader->x.part.pixel;
  z = leader->z.part.pixel;
  // Step trigger 10 spans both sides of the slope. On a retry, reach the
  // passage along its same-height ledge rather than cutting across the lip.
  if (x == 152 && z == 424) {
    arrived = 1;
  } else if (x >= 112 && x < 160 && z >= 432 && z < 448 &&
             (x != 120 || z != 438)) {
    arrived = walk(leadSouth, sizeof(leadSouth) / sizeof(leadSouth[0]));
  } else if (x >= 112 && x < 160 && z >= 416 && z < 432 && z != 424) {
    leadNorth[0].x = x;
    arrived = walk(leadNorth, sizeof(leadNorth) / sizeof(leadNorth[0]));
  } else {
    arrived = walk(lead, sizeof(lead) / sizeof(lead[0]));
  }
  if (!arrived) return 0;
  leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (!leader || leader->x.part.pixel != 152 || leader->z.part.pixel != 424) return 0;
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTHEAST, 0);
  // Emerge one at a time; the only intentional overlap is the party split.
  if (Actor_GetById(ACTOR_MIA)) {
    Actor_SetPosition(ACTOR_MIA, PIXELS(152), PIXELS(424));
    if (!walk(splitMia, sizeof(splitMia) / sizeof(splitMia[0]))) return 0;
    Actor_FaceDirection(ACTOR_MIA, FACING_NORTHEAST, 0);
  }
  if (Actor_GetById(ACTOR_GARET)) {
    Actor_SetPosition(ACTOR_GARET, PIXELS(152), PIXELS(424));
    if (!walk(splitGaret, sizeof(splitGaret) / sizeof(splitGaret[0]))) return 0;
    Actor_FaceDirection(ACTOR_GARET, FACING_NORTHEAST, 0);
  }
  return 1;
}

static void SuhallaGate_RejoinCompanions(void) {
  static const struct EventforgeWalk joinMia[] = {
    {ACTOR_MIA, 1, 0, 0, 152, 424},
  };
  static const struct EventforgeWalk joinGaret[] = {
    {ACTOR_GARET, 1, 1, 0, 152, 400},
    {ACTOR_GARET, 1, 0, 0, 152, 424},
  };
  if (Actor_GetById(ACTOR_MIA)) {
    EVENTFORGE_WALK(joinMia);
    Actor_SetPosition(ACTOR_MIA, 0, 0);
  }
  if (Actor_GetById(ACTOR_GARET)) {
    EVENTFORGE_WALK(joinGaret);
    Actor_SetPosition(ACTOR_GARET, 0, 0);
  }
}

static void SuhallaGate_TalkToAshJenna(void) {
  s16 oldSpecial, oldMusic;
  if (GameFlag_Get(FLAG_DARK_ASH_GATE_PENDING) ||
      GameFlag_Get(FLAG_DARK_ASH_GATE_FOUGHT) ||
      gFieldWork->encounter != 0 || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
      GameFlag_Get(FLAG_LINK_BATTLE)) return;
  // The boss comes only after Iodem has questioned the wounded guards.
  // Talking to her first plays that scene instead of doing nothing; she can be
  // talked to again once it has set its completion flag.
  if (GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) == 0) {
    SuhallaGate_IodemQuestionsGuards();
    return;
  }
  Event_Start();
  if (GameFlag_Get(FLAG_ASH_GATE_REQUIRED) && !SuhallaGate_StageParty()) {
    // A refused route cannot consume the encounter or strand a split party.
    SuhallaGate_ParkCompanions();
    FieldCamera_MoveTo(-1, -1, -1, 0);
    Event_End();
    return;
  }
  // Eventforge: keep both actors above the bottom dialogue band.
  FieldCamera_MoveWithinMapBounds(PIXELS(176), -1, PIXELS(428), 1);
  FieldCamera_WaitForArrival();
  if (GameFlag_Get(FLAG_ASH_GATE_REQUIRED)) {
    Event_SetMessageId(MsgAshGateMedicine);
    SuhallaGate_AshJennaSays();
    Event_SetMessageId(MsgAshGateMiaBefore);
    Event_ShowMessageThenWait(ACTOR_MIA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 2);
    Event_SetMessageId(GameFlag_Get(FLAG_ASH_JENNA_BILIBIN_WON) &&
        GameFlag_Get(FLAG_WEYARD_ASH_DOCKS_DECOY) ? MsgAshGateIsaacRecall : MsgAshGateIsaacBefore);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 2);
    Event_SetMessageId(MsgDarkAshGateChallenge);
    SuhallaGate_AshJennaSays();
  } else {
    Event_SetMessageId(MsgDarkAshGateGreet);
    SuhallaGate_AshJennaSays();
    Event_ShowMessageThenWait(
        ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 2);
    SuhallaGate_AshJennaSays();
  }
  if (GameFlag_Get(FLAG_DARK_FINALE_DONE)) {
    Event_SetMessageId(MsgWeyardAshGateRecall);
    Event_ShowMessageThenWait(
        ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 2);
    Event_SetMessageId(MsgWeyardAshGateDelay);
    SuhallaGate_AshJennaSays();
    if (GameFlag_Get(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED)) {
      Event_SetMessageId(MsgWeyardAshGateSurveyIsaac);
      Event_ShowMessageThenWait(
        ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 2);
      Event_SetMessageId(MsgWeyardAshGateSurveyReply);
      SuhallaGate_AshJennaSays();
    }
  }
  // Isaac knows the hireling gave evidence only after the palace report.
  // Neither accepting the request nor winning the ambush is sufficient.
  if (GameFlag_Get(FLAG_WEYARD_ASH_TESTIMONY_REPORTED)) {
    Event_SetMessageId(MsgWeyardAshGateTestimonyIsaac);
    Event_ShowMessageThenWait(
        ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 20);
    Event_SetMessageId(MsgWeyardAshGateTestimonyReply);
    SuhallaGate_AshJennaSays();
  }
  oldSpecial = gSaveBlock.special;
  oldMusic = gSaveBlock.battleMusic;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 5);
  // Only the confirmed Suhalla Ash Jenna formation can own this aftermath.
  if (gFieldWork->encounter == 387) {
    // Only this encounter may supply the next victory count.
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_DARK_ASH_GATE_PENDING);
    gFieldWork->transition =
        SCENE_TRANSITION(TRANSITION_WINDOW, WINDOW_TRANSITION_BARS);
    Event_SetAfterBattleDestination((s32)&SceneId_SuhallaGateCheckpoint, 0);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gFieldWork->encounter = 0;
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
    if (GameFlag_Get(FLAG_ASH_GATE_REQUIRED)) SuhallaGate_RejoinCompanions();
    FieldCamera_MoveTo(-1, -1, -1, 0);
  }
  Event_End();
}

/// Back from Ash Jenna's battle at the gate: after a win she says her last
/// words and goes; after a defeat she waits.
static void SuhallaGate_AshJennaAftermath(void) {
  GameFlag_Clear(FLAG_DARK_ASH_GATE_PENDING);
  if (gSaveBlock.entrance != 0 ||
      GameFlag_Get(FLAG_KEEP_PARTY_POSITION) || gSaveBlock.sequenceResult != 1)
    return;
  Event_Start();
  // The party comes back where it stood to face her, not at the gate's
  // south entrance.
  Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(152), PIXELS(424));
  if (GameFlag_Get(FLAG_ASH_GATE_REQUIRED)) {
    Actor_SetPosition(ACTOR_GARET, PIXELS(176), PIXELS(408));
    Actor_SetPosition(ACTOR_MIA, PIXELS(132), PIXELS(424));
  }
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_ASH_JENNA, 0);
  if (Actor_GetById(ACTOR_GARET)) Actor_FaceActor(ACTOR_GARET, ACTOR_ASH_JENNA, 0);
  Actor_FaceDirection(ACTOR_IVAN, FACING_NORTH, 0);
  if (Actor_GetById(ACTOR_MIA)) Actor_FaceActor(ACTOR_MIA, ACTOR_ASH_JENNA, 0);
  MapGrid_CenterOnFollowedPoint();
  WaitFrames(1);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  // Release the fixed camera now: while it is held, the bottom rows of the
  // map stay scrambled from the battle until it lets go.
  FieldCamera_MoveTo(-1, -1, -1, 0);
  FieldCamera_MoveWithinMapBounds(PIXELS(168), -1, PIXELS(448), 1);
  FieldCamera_WaitForArrival();
  Event_SetMessageId(MsgDarkAshGateBeaten);
  SuhallaGate_AshJennaSays();
  if (GameFlag_Get(FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED)) {
    Event_SetMessageId(MsgWeyardAshGatePublicWarning);
    Event_ShowMessageThenWait(
        ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 20);
    Event_SetMessageId(MsgWeyardAshGatePublicReply);
    SuhallaGate_AshJennaSays();
  }
  AshWarp_Out(ACTOR_ASH_JENNA);
  Actor_SetPosition(ACTOR_ASH_JENNA, PIXELS(0), PIXELS(0));
  GameFlag_Set(FLAG_DARK_ASH_GATE_FOUGHT);
  if (GameFlag_Get(FLAG_ASH_GATE_REQUIRED)) {
    GameFlag_Clear(FLAG_ASH_GATE_REQUIRED);
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_WEST, 0);
    Actor_FaceDirection(ACTOR_MIA, FACING_EAST, 0);
    Event_SetMessageId(MsgAshGateIsaacAfter);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Actor_FaceActor(ACTOR_GARET, ACTOR_MIA, 0);
    Event_SetMessageId(MsgAshGateMiaAfter);
    Event_ShowMessageAndWait(ACTOR_MIA, 0);
    Event_SetMessageId(MsgAshGateIsaacHelp);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Actor_FaceActor(ACTOR_GARET, ACTOR_MIA, 0);
    Event_SetMessageId(MsgAshGateMiaHelp);
    Event_ShowMessageAndWait(ACTOR_MIA, 0);
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTHEAST, 0);
    Actor_SetAnimationAndWait(ACTOR_PARTY_LEADER, ANIM_NOD);
    SuhallaGate_RejoinCompanions();
  }
  // Release the fixed camera before player control returns.
  FieldCamera_MoveTo(-1, -1, -1, 0);
  Event_End();
}

/// Suhalla Gate's second scene (SceneId_SuhallaGateDew): talking to Dew, a
/// Mercury Djinni, starts its battle.
static void SuhallaGate_FightDew(void) {
  Field_RequestDjinnBattle(ACTOR_DEW, DJINNI_DEW);
}

const struct SceneEntrance *Scene_GetEntrances(void) {
  s16 sceneId = gSaveBlock.sceneId;

  if (sceneId == (s32)&SceneId_SuhallaGateDew) {
    return gSuhallaGateDewEntrances;
  }
  if (sceneId == (s32)&SceneId_GatewayCave) {
    return gGatewayCaveEntrances;
  }
  return gSuhallaGateEntrancesOther;
}

const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }

const u32 *Scene_GetExits(void) { return gSuhallaGateExits; }

/// Suhalla Gate's guards, standing or, after Babi's audience, lying wounded
/// beside the vanishing soldier and Iodem; Dew and the second scene's sprouts.
const struct ActorTemplate *Scene_GetActorTemplates(void) {
  s16 sceneId = gSaveBlock.sceneId;

  if (sceneId == (s32)&SceneId_SuhallaGateDew) {
    STORY_CALL(Stones_ArrangeFive, (struct ActorTemplate *))
        (&gSuhallaGateDewActorTemplates[ACTOR_GATE_STONES - ACTOR_FIRST_PLACED]) STORY_CALL_END;
    return gSuhallaGateDewActorTemplates;
  }
  if (sceneId == (s32)&SceneId_SuhallaGateCheckpoint) {
    if (GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) != 0) {
      return gSuhallaGateCheckpointActorTemplatesAfterAudience;
    }
    return gSuhallaGateCheckpointActorTemplates;
  }
  return gSuhallaGateActorTemplatesOther;
}

/// The events of Suhalla Gate's second scene (SceneId_SuhallaGateDew), of
/// Gateway Cave (SceneId_GatewayCave), or of the gate itself
/// (SceneId_SuhallaGateCheckpoint) for any other scene.
const struct Trigger *Scene_GetTriggers(void) {
  s16 sceneId = gSaveBlock.sceneId;

  if (sceneId == (s32)&SceneId_SuhallaGateDew) {
    return gSuhallaGateDewTriggers;
  }
  if (sceneId == (s32)&SceneId_GatewayCave) {
    return gGatewayCaveTriggers;
  }
  return gSuhallaGateTriggersOther;
}

/// Sets up whichever of the pass's scenes is entered. Once Iodem has
/// questioned the guards, a defeat returns the party to the house beside the
/// gate. In Suhalla Gate (SceneId_SuhallaGateCheckpoint) the vanished soldier
/// stays hidden, the side the party came in by is remembered for Retreat, and
/// arriving from the south before Babi's audience changes cells by the passage;
/// the Spanish, French and Italian editions also change cells around the
/// wounded guards. In the second scene (SceneId_SuhallaGateDew) the five
/// sprouts take their frames and one cell changes; its stretch of actor 15 does
/// nothing, as the comment at it says.
s32 Scene_Initialize(void) {
  s32 sceneId;

  if (GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN)) {
    gSaveBlock.restartScene = (s32)&SceneId_RockRooms;
    gSaveBlock.restartEntrance = ROCK_ROOMS_FROM_SUHALLA_GATE_CHECKPOINT;
  }
  sceneId = gSaveBlock.sceneId;
  if (sceneId == (s32)&SceneId_SuhallaGateCheckpoint) {
    if (GameFlag_Get(FLAG_SUHALLA_GATE_SOLDIER_VANISHED))
      Import_ActorSetPosition(ACTOR_VANISHING_SOLDIER, 0, 0);
#if TBS_PATCH_3
    else if (GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO))
      MapGrid_CopyCellAttributes(0, 0, 2, 1, 29, 18);
    if (GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO)) {
      MapGrid_CopyCellAttributes(0, 0, 2, 1, 8, 25);
      MapGrid_CopyCellAttributes(0, 0, 2, 1, 9, 26);
    }
#endif
    // Out of the house, Retreat leads back to the side the party came in by,
    // and the area's name is not shown again.
    if (gSaveBlock.entrance == SUHALLA_GATE_CHECKPOINT_FROM_ROCK_ROOMS) {
      if (GameFlag_Get(FLAG_SUHALLA_GATE_ENTERED_FROM_SOUTH)) {
        gSaveBlock.retreatScene = SUHALLA_GATE_RETREAT_MAP(sceneId);
        gSaveBlock.retreatEntrance =
            SUHALLA_GATE_CHECKPOINT_FROM_WORLD_MAP_SOUTH;
      }
      if (GameFlag_Get(FLAG_SUHALLA_GATE_ENTERED_FROM_EAST)) {
        gSaveBlock.retreatScene = SUHALLA_GATE_RETREAT_MAP(sceneId);
        gSaveBlock.retreatEntrance =
            SUHALLA_GATE_CHECKPOINT_FROM_WORLD_MAP_EAST;
      }
      GameFlag_Clear(FLAG_SHOW_AREA_NAME);
    }
    if (gSaveBlock.entrance == SUHALLA_GATE_CHECKPOINT_FROM_WORLD_MAP_SOUTH) {
      GameFlag_Set(FLAG_SUHALLA_GATE_ENTERED_FROM_SOUTH);
      if (!GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO))
        MapGrid_CopyCellAttributes(6, 0, 2, 1, 8, 27);
    }
    if (gSaveBlock.entrance == SUHALLA_GATE_CHECKPOINT_FROM_WORLD_MAP_EAST)
      GameFlag_Set(FLAG_SUHALLA_GATE_ENTERED_FROM_EAST);
    // Ash Jenna stays out of sight until Iodem's investigation is over, so she
    // never stands in the cutscene's way.
    if (GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) != 0 &&
        GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) == 0) {
      Actor_ConfigureSpriteColor(ACTOR_ASH_JENNA, SPRITE_COLOR_HIDDEN);
      Actor_SetPosition(ACTOR_ASH_JENNA, PIXELS(0), PIXELS(0));
    }
    // Back from Ash Jenna's battle.
    if (GameFlag_Get(FLAG_DARK_ASH_GATE_PENDING) != 0)
      SuhallaGate_AshJennaAftermath();
  } else if (sceneId == (s32)&SceneId_SuhallaGateDew) {
    Import_ActorSetAnimation(ACTOR_FIRST_SPROUT, SPROUT_ANIMATION_GROWN);
    Import_ActorSetAnimation(ACTOR_FIRST_SPROUT + 1, SPROUT_ANIMATION_GROWN);
    Import_ActorSetAnimation(ACTOR_FIRST_SPROUT + 2,
                             SPROUT_ANIMATION_HALF_GROWN);
    Import_ActorSetAnimation(ACTOR_FIRST_SPROUT + 3, SPROUT_ANIMATION_GROWN);
    Import_ActorSetAnimation(ACTOR_FIRST_SPROUT + 4,
                             SPROUT_ANIMATION_HALF_GROWN);
    MapGrid_CopyCellAttributes(108, 38, 1, 1, 102, 56);
    STORY_CALL(Stones_Settle, (s32, s32, s32, s32))(ACTOR_GATE_STONES, 5, 72, 306) STORY_CALL_END;
    if (gSaveBlock.entrance == SUHALLA_GATE_DEW_FROM_SUHALLA_GATE_CHECKPOINT_WEST)
      STORY_CALL(Stones_Five, (void))() STORY_CALL_END;
  }
  return 0;
}

/// In Suhalla Gate (SceneId_SuhallaGateCheckpoint), walking north into the door
/// of the house beside it: the door opens in two frames and the leader steps
/// into Gate to Suhalla.
static void SuhallaGate_EnterHouse(void) {
  s32 exitTrigger;
  s32 cellSize;

  exitTrigger = gFieldWork->stepTrigger;
  Actor_Get(ACTOR_PARTY_LEADER)->motionFlags = 0;
  cellSize = 2;
  Event_PlaySong(SE_DOOR_OPEN);
  MapGrid_CopyCellsTo(66, 36, 71, 8, cellSize, cellSize);
  WaitFrames(4);
  MapGrid_CopyCellsTo(68, 36, 71, 8, cellSize, cellSize);
  WaitFrames(4);
  Actor_CenterAndWalk(ACTOR_PARTY_LEADER, 3, -16);
  Import_EventSetExitRequest(exitTrigger);
}

/// The party leaves the checkpoint for the World Map. In SuhallaGateCheckpoint
/// it leaves by the south way out (SUHALLA_GATE_CHECKPOINT_TO_WORLD_MAP_SOUTH)
/// or the east one (SUHALLA_GATE_CHECKPOINT_TO_WORLD_MAP_EAST), forgetting the
/// side it came in by.
/* Only the fresh checkpoint report arms this objective. Preserve the
 * southern retreat route and all existing save progression. */
static s32 SuhallaGate_WarningPending(void) {
  return GameFlag_Get(FLAG_ASH_GATE_REQUIRED) ||
      (GameFlag_Get(FLAG_WEYARD_GATE_WARNING_PENDING) &&
       !GameFlag_Get(FLAG_SUHALLA_GATE_SOLDIER_VANISHED));
}
static s32 SuhallaGate_WarningRequired(s32 exitTrigger) {
  return exitTrigger == SUHALLA_GATE_CHECKPOINT_TO_WORLD_MAP_EAST &&
      SuhallaGate_WarningPending();
}
/* Gateway Cave is the other eastbound route. Intercept only newly armed
 * saves; ordinary exits retain the native trigger and exit animation. */
static void GatewayCave_WarningGate(void) {
  if (!SuhallaGate_WarningPending()) {
    Sound_PlaySong(SE_MAP_EXIT);
    Import_EventSetExitRequest(GATEWAY_CAVE_TO_WORLD_MAP);
    return;
  }
  Event_Start();
  Event_SetMessageId(GameFlag_Get(FLAG_ASH_GATE_REQUIRED) ?
      MsgAshGateReturn : MsgWeyardGateWarningExit);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 664, 616);
  Event_End();
}
static void SuhallaGate_LeaveForWorldMap(void) {
  s16 exitTrigger = gFieldWork->stepTrigger;
  if (SuhallaGate_WarningRequired(exitTrigger)) {
    Event_Start();
    Event_SetMessageId(GameFlag_Get(FLAG_ASH_GATE_REQUIRED) ?
      MsgAshGateReturn : MsgWeyardGateWarningExit);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    // Use the native east entrance landing instead of a new terrain cell.
    Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 664, 424);
    Event_End();
    return;
  }
  Sound_PlaySong(SE_MAP_EXIT);
  GameFlag_Clear(FLAG_SUHALLA_GATE_ENTERED_FROM_SOUTH);
  GameFlag_Clear(FLAG_SUHALLA_GATE_ENTERED_FROM_EAST);
  Import_EventSetExitRequest(exitTrigger);
}

/// In Suhalla Gate (SceneId_SuhallaGateCheckpoint) before Babi's audience, each
/// time the party nears the passage north (metatile behavior 10): the two
/// guards step together in front of it, and the map cells around them change.
static void SuhallaGate_GuardsBlockPassage(void) {
  Event_Start();
  Actor_SetSpeed(ACTOR_WEST_GUARD, PIXELS(1), PIXELS(1) / 2);
  Actor_SetSpeed(ACTOR_EAST_GUARD, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkTo(ACTOR_WEST_GUARD, 136, 384);
  Actor_WalkToAndWait(ACTOR_EAST_GUARD, 152, 384);
  Actor_FaceDirection(ACTOR_WEST_GUARD, FACING_SOUTH, 0);
  Actor_FaceDirection(ACTOR_EAST_GUARD, FACING_SOUTH, 0);
  Import_ActorSetAnimation(ACTOR_WEST_GUARD, ANIM_STAND);
  MapGrid_CopyCellAttributes(6, 27, 1, 1, 7, 27);
#if TBS_PATCH_3
  MapGrid_CopyCellAttributes(11, 26, 1, 1, 7, 26);
  MapGrid_CopyCellAttributes(11, 26, 1, 1, 8, 26);
#else
  MapGrid_CopyCellAttributes(9, 26, 2, 1, 7, 26);
#endif
  Event_End();
}

// A completed Lamakan detour is independent firsthand evidence. A strap
// by itself, or a merely accepted search, is not a report of deception.
static void SuhallaGate_OfferAshWarning(s32 firstBriefing) {
  s32 tolbi = GameFlag_Get(FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD);
  s32 cave = GameFlag_Get(FLAG_DARK_FINALE_DONE) &&
      GameFlag_Get(FLAG_WEYARD_ASH_CAVE_DETOUR) &&
      GameFlag_Get(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED) &&
      GameFlag_Get(FLAG_LAMAKAN_UPPER_TRACE_RECORDED);
  if (!tolbi && !cave) return;
  if (GameFlag_Get(FLAG_WEYARD_ASH_WARNING_DELIVERED)) {
    if (firstBriefing) return;
    Event_SetMessageId(MsgWeyardAshWarningReturned);
  } else if (GameFlag_Get(FLAG_WEYARD_ASH_WARNING_ACCEPTED)) {
    if (firstBriefing) return;
    Event_SetMessageId(MsgWeyardAshWarningReminder);
  } else {
    Event_SetMessageId(tolbi ? MsgWeyardAshWarningIsaac :
        MsgWeyardAshWarningCaveReport);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgWeyardAshWarningRequest);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
    Event_SetMessageId(MsgWeyardAshWarningChoice);
    FieldMessage_ShowAtActor(ACTOR_WEST_GUARD, 0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
      GameFlag_Set(FLAG_WEYARD_ASH_WARNING_ACCEPTED);
      Event_SetMessageId(MsgWeyardAshWarningAccepted);
    } else {
      Event_SetMessageId(MsgWeyardAshWarningDeclined);
    }
  }
  Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
}

/// In Suhalla Gate (SceneId_SuhallaGateCheckpoint) after Babi's audience, on
/// reaching the passage (metatile behavior 10), once: Iodem steps out of the
/// party and demands to know what happened. "What is the meaning of this!?" The
/// wounded guards tell of a strange group without papers whose strange powers
/// beat them; Iodem asks whether it was Felix, the party's foe, and the guards
/// send the party on after the attackers, toward Babi Lighthouse. Iodem rejoins
/// the party. Sets FLAG_SUHALLA_GATE_ATTACK_SEEN.
static void SuhallaGate_IodemQuestionsGuards(void) {
  struct Actor *leader;
#if !TBS_PATCH_3
  s32 destinationColumn;
#endif

  Event_Start();
  Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(8) / 5, PIXELS(4) / 5);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 120, 438);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
  leader = Actor_Get(ACTOR_PARTY_LEADER);
  if (leader != 0) {
    Actor_SetPosition(ACTOR_IODEM, leader->x.fixed, leader->z.fixed);
  }
  WaitFrames(1);
  Actor_SetSpeed(ACTOR_IODEM, PIXELS(8) / 5, PIXELS(4) / 5);
  Actor_WalkToAndWait(ACTOR_IODEM, 108, 431);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTH + FACING_STEP, 10);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 20);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTH + FACING_STEP, 20);
  Actor_FaceDirection(ACTOR_IODEM, FACING_EAST, 40);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTH + FACING_STEP, 40);
  Actor_FaceDirection(ACTOR_IODEM, FACING_EAST, 20);
  Actor_StartRepeatedMotion(ACTOR_IODEM, 2);
  Event_SetMessageId(MsgSuhallaMeaning);
  FieldEvent_ShowMessageThenWait(ACTOR_IODEM, 0, 40);
  // The guards describe the attack before Iodem asks who was responsible.
  Actor_ShowEmote(ACTOR_WEST_GUARD, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_RunRepeatedMotion(ACTOR_WEST_GUARD, 2);
  FieldEvent_ShowMessageThenWait(ACTOR_WEST_GUARD, 0, 10);
  Actor_WalkToAndWait(ACTOR_IODEM, 132, 420);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTH + FACING_STEP, 0);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTHEAST, 0);
  Actor_WalkToAndWait(ACTOR_IODEM, 138, 416);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTHWEST + FACING_STEP, 10);
  Actor_StartRepeatedMotion(ACTOR_IODEM, 2);
  FieldEvent_ShowMessageThenWait(ACTOR_IODEM, 0, 40);
  Actor_RunRepeatedMotion(ACTOR_WEST_GUARD, 2);
  FieldEvent_ShowMessageThenWait(ACTOR_WEST_GUARD, 0, 40);
  Actor_ShowEmote(ACTOR_EAST_GUARD, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 20);
  Actor_RunRepeatedMotion(ACTOR_EAST_GUARD, 2);
  FieldEvent_ShowMessageThenWait(ACTOR_EAST_GUARD, 0, 20);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
  Actor_WalkToAndWait(ACTOR_IODEM, 144, 420);
  Event_WaitFrames(20);
  Actor_RunRepeatedMotion(ACTOR_EAST_GUARD, 2);
  FieldEvent_ShowMessageThenWait(ACTOR_EAST_GUARD, 0, 20);
  Actor_SetAttachedEffect(ACTOR_EAST_GUARD,
                          ATTACHED_EFFECT_IN_FRONT | ATTACHED_EFFECT_ONCE);
  Actor_StartRepeatedMotion(ACTOR_EAST_GUARD, 3);
  FieldEvent_ShowMessageThenWait(ACTOR_EAST_GUARD, 0, 20);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH + FACING_STEP, 20);
  // Iodem: "It must have been Felix!", and the party answers yes or no. Once he
  // has heard the wounded soldiers in Suhalla he adds that they must find
  // Sheba, then track down the monsters that did this.
  Event_AskYesNo(ACTOR_IODEM, 0);
  if (GameFlag_Get(FLAG_IODEM_MET_WOUNDED_SOLDIERS) != 0) {
    Actor_FaceDirection(ACTOR_IODEM, FACING_NORTH + FACING_STEP, 40);
    Actor_SetAttachedEffect(ACTOR_IODEM,
                            ATTACHED_EFFECT_IN_FRONT | ATTACHED_EFFECT_ONCE);
    Event_WaitFrames(40);
    FieldEvent_ShowMessageThenWait(ACTOR_IODEM, 0, 10);
  } else {
    gFieldWork->message += 1;
  }
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH + FACING_STEP, 10);
  FieldEvent_ShowMessageThenWait(ACTOR_IODEM, 0, 40);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 40);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTHWEST + FACING_STEP, 10);
  FieldEvent_ShowMessageThenWait(ACTOR_IODEM, 0, 10);
  Actor_WalkToAndWait(ACTOR_IODEM, 138, 416);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTHWEST + FACING_STEP, 20);
  Actor_StartRepeatedMotion(ACTOR_WEST_GUARD, 2);
  FieldEvent_ShowMessageThenWait(ACTOR_WEST_GUARD, 0, 10);
  Actor_SetAttachedEffect(ACTOR_IODEM,
                          ATTACHED_EFFECT_IN_FRONT | ATTACHED_EFFECT_ONCE);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 1);
  Event_WaitFrames(20);
  FieldEvent_ShowMessageThenWait(ACTOR_IODEM, 0, 20);
  Actor_RunRepeatedMotion(ACTOR_EAST_GUARD, 2);
  Event_WaitFrames(20);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTHEAST, 10);
  Actor_RunRepeatedMotion(ACTOR_EAST_GUARD, 1);
  Event_WaitFrames(20);
  FieldEvent_ShowMessageThenWait(ACTOR_EAST_GUARD, 0, 10);
  Actor_RunRepeatedMotion(ACTOR_WEST_GUARD, 2);
  FieldEvent_ShowMessageThenWait(ACTOR_WEST_GUARD, 0, 20);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 1);
  Event_WaitFrames(20);
  FieldEvent_ShowMessageThenWait(ACTOR_IODEM, 0, 20);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH + FACING_STEP, 10);
  FieldEvent_ShowMessageThenWait(ACTOR_IODEM, 0, 10);
  // Acknowledge the compromised route records without blaming Aja for
  // the existing attack or changing the guard's mandatory exit mechanics.
  if (GameFlag_Get(FLAG_WEYARD_CAMPAIGN_AJA_ORDERS)) {
    Event_SetMessageId(MsgWeyardCampaignAjaGateAsk);
    Event_ShowMessageAndWait(ACTOR_IODEM, 0);
    Event_SetMessageId(MsgWeyardCampaignAjaGateReply);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
    Event_SetMessageId(MsgWeyardCampaignAjaGateResolve);
    Event_ShowMessageAndWait(ACTOR_IODEM, 0);
    Event_SetMessageId(MsgWeyardAjaGateReserveConfirmed);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
  }
  if (GameFlag_Get(FLAG_WEYARD_CAMPAIGN_SEARCH_DECIDED)) {
    Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_CAMPAIGN_SEARCH_CHECK) ?
        MsgWeyardGateSearchCheck : MsgWeyardGateSearchUrgent);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    if (GameFlag_Get(FLAG_WEYARD_DOCK_RUMOR_SOURCE) &&
        GameFlag_Get(FLAG_WEYARD_DOCK_RUMOR_WITNESS)) {
      Event_SetMessageId(MsgWeyardGateRumorChecked);
      Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    }
    Event_SetMessageId(MsgWeyardGateSearchReply);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
  }
  // The desert warning is voluntary and does not identify the attackers.
  if (GameFlag_Get(FLAG_WEYARD_HEART_DESERT_CONTACT) &&
      GameFlag_Get(FLAG_WEYARD_HEART_DESERT_WARN)) {
    Event_SetMessageId(MsgWeyardHeartRoadGateReport);
    Event_ShowMessageAndWait(ACTOR_IODEM, 0);
    Event_SetMessageId(MsgWeyardHeartRoadGateReply);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
  }
  if (GameFlag_Get(FLAG_WEYARD_GONDOWAN_DISPATCH_SENT)) {
    Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GONDOWAN_WARN_NORTH) ?
        MsgWeyardGondowanBriefNorth : MsgWeyardGondowanBriefSouth);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
  }
  Import_ActorSetAnimation(ACTOR_IODEM, ANIM_WALK);
  leader = Actor_Get(ACTOR_PARTY_LEADER);
  if (leader != 0) {
    Actor_SetDestination(ACTOR_IODEM, leader->x.part.pixel,
                         leader->z.part.pixel);
  }
  Actor_WaitForMoveById(ACTOR_IODEM);
  Actor_SetPosition(ACTOR_IODEM, 0, 0);
#if TBS_PATCH_3
  MapGrid_CopyCellAttributes(6, 27, 1, 1, 7, 27);
  MapGrid_CopyCellAttributes(11, 26, 1, 1, 7, 26);
  MapGrid_CopyCellAttributes(11, 26, 1, 1, 8, 26);
#else
  destinationColumn = 7;
  MapGrid_CopyCellAttributes(6, 27, 1, 1, destinationColumn, 27);
  MapGrid_CopyCellAttributes(9, 26, 2, 1, destinationColumn, 26);
#endif
  if (!GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) &&
      !GameFlag_Get(FLAG_SUHALLA_GATE_SOLDIER_VANISHED)) {
    GameFlag_Set(FLAG_WEYARD_GATE_WARNING_PENDING);
    Event_SetMessageId(MsgWeyardGateWarningPlan);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  }
  GameFlag_Set(FLAG_SUHALLA_GATE_ATTACK_SEEN);
  SuhallaGate_OfferAshWarning(1);
  // Arm only a fresh report. Old completed reports retain their original route.
  if (!GameFlag_Get(FLAG_DARK_ASH_GATE_FOUGHT)) {
    GameFlag_Set(FLAG_ASH_GATE_REQUIRED);
    Actor_SetPosition(ACTOR_ASH_JENNA, PIXELS(184), PIXELS(388));
    Actor_ConfigureSpriteColor(ACTOR_ASH_JENNA, SPRITE_COLOR_NORMAL);
  }
  Event_End();
  if (GameFlag_Get(FLAG_ASH_GATE_REQUIRED)) SuhallaGate_TalkToAshJenna();
}

/// In Suhalla Gate (SceneId_SuhallaGateCheckpoint), talking to the east guard.
/// Until Iodem has questioned the guards he asks whether the party is bound for
/// Babi Lighthouse, `Do you want to go to Babi Lighthouse?`: yes, and the party
/// must show travel papers it does not have; no, and he calls them strange.
/// Afterwards, wounded, he vows to settle the score.
// The destroyed stores are a separate problem from the warning and Herb gift.
// A refusal never consumes the offer. A bundle is tracked outside inventory.
/* The dispatch decision changes available aid, never the main exit. */
static void SuhallaGate_DispatchRelief(void) {
  if (!GameFlag_Get(FLAG_WEYARD_GONDOWAN_DISPATCH_SENT)) return;
  if (GameFlag_Get(FLAG_WEYARD_GONDOWAN_WARN_NORTH)) {
    if (GameFlag_Get(FLAG_WEYARD_GONDOWAN_NORTH_PARCEL)) return;
    if (PartyInventory_Add(ITEM_HERB) == -1) {
      Event_SetMessageId(MsgWeyardGondowanParcelFull);
    } else {
      GameFlag_Set(FLAG_WEYARD_GONDOWAN_NORTH_PARCEL);
      Event_SetMessageId(MsgWeyardGondowanParcelHerb);
    }
  } else {
    // A prior request does not mean the cloth has been obtained. A late
    // dispatch can still fulfill it, but never replace a collected bundle.
    if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_COLLECTED) ||
        GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED)) return;
    GameFlag_Set(FLAG_WEYARD_GATE_COURIER_DRESSINGS);
    GameFlag_Set(FLAG_WEYARD_GATE_DRESSINGS_REQUEST);
    GameFlag_Set(FLAG_WEYARD_GATE_DRESSINGS_COLLECTED);
    Event_SetMessageId(MsgWeyardGondowanCourierCloth);
  }
  Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
}

static void SuhallaGate_RequestDressings(void) {
  if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED)) {
    Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GATE_COURIER_DRESSINGS) ?
        MsgWeyardGondowanCourierWestThanks : MsgWeyardGateDressingsWestThanks);
  } else if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_COLLECTED)) {
    Event_SetMessageId(MsgWeyardGateDressingsWestReturn);
  } else if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_REQUEST)) {
    Event_SetMessageId(MsgWeyardGateDressingsWestReminder);
  } else {
    Event_SetMessageId(MsgWeyardGateDressingsRequest);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
    Event_SetMessageId(MsgWeyardGateDressingsChoice);
    FieldMessage_ShowAtActor(ACTOR_WEST_GUARD, 0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
      GameFlag_Set(FLAG_WEYARD_GATE_DRESSINGS_REQUEST);
      Event_SetMessageId(MsgWeyardGateDressingsAccepted);
    } else {
      Event_SetMessageId(MsgWeyardGateDressingsDeclined);
    }
  }
  Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
}

static void SuhallaGate_DeliverDressings(void) {
  if (!GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_REQUEST) ||
      !GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_COLLECTED) ||
      GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED)) return;
  Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GATE_COURIER_DRESSINGS) ?
      MsgWeyardGondowanCourierHandOver : MsgWeyardGateDressingsHandOver);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GATE_COURIER_DRESSINGS) ?
      MsgWeyardGondowanCourierThanks : MsgWeyardGateDressingsEastThanks);
  Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
  GameFlag_Set(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED);
}

// The independent reserve is not the supplies destroyed by Ash Jenna.
// A full bag leaves the reserve available. A deliberate donation or claim
// closes the choice permanently, independently of the dressing quest.
static void SuhallaGate_AjaReserveRelief(void) {
  if (!GameFlag_Get(FLAG_WEYARD_CAMPAIGN_AJA_ORDERS) ||
      GameFlag_Get(FLAG_WEYARD_AJA_RELIEF_CLAIMED)) return;
  if (GameFlag_Get(FLAG_WEYARD_AJA_RELIEF_DONATED)) {
    Event_SetMessageId(MsgWeyardAjaReserveDonatedRepeat);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
    return;
  }
  Event_SetMessageId(MsgWeyardAjaReserveGuard);
  Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
  Event_SetMessageId(MsgWeyardAjaReserveTakeChoice);
  FieldMessage_ShowAtActor(ACTOR_WEST_GUARD, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
    GameFlag_Set(FLAG_WEYARD_AJA_RELIEF_DONATED);
    Event_SetMessageId(MsgWeyardAjaReserveDonated);
  } else if (PartyInventory_Add(ITEM_VIAL) == -1) {
    Event_SetMessageId(MsgWeyardAjaReserveFull);
  } else {
    GameFlag_Set(FLAG_WEYARD_AJA_RELIEF_CLAIMED);
    Event_SetMessageId(MsgWeyardAjaReserveVial);
  }
  Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
}

/* Optional visitor: observe the existing wounded-guard healing branch.
 * No mandatory briefing, item, battle, or quest state is changed here. */
static void SuhallaGate_TalkToBurgundy(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) &&
      Actor_GetById(ACTOR_EAST_GUARD)) {
    Actor_FaceActor(ACTOR_GATE_BURGUNDY, ACTOR_EAST_GUARD, 0);
    Event_WaitFrames(12);
    Actor_FaceActor(ACTOR_GATE_BURGUNDY, ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GATE_PLY_AID) ?
        MsgMoonlightGateHealed : MsgMoonlightGateHealingHint);
    Event_ShowMessageAndWait(ACTOR_GATE_BURGUNDY | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  } else {
    Event_SetMessageId(MsgMoonlightGateVisitor);
    Event_ShowMessageAndWait(ACTOR_GATE_BURGUNDY | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  }
  Event_End();
}

static void SuhallaGate_TalkToWestGuardAfterAttack(void) {
  Event_Start();
  Event_SetMessageId(MsgSuhallaSendHelpFromTower);
  Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
  // The roadside warning has meaning only after Iodem's checkpoint briefing.
  if (GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) &&
      GameFlag_Get(FLAG_WEYARD_HEART_DESERT_CONTACT) &&
      GameFlag_Get(FLAG_WEYARD_HEART_DESERT_WARN)) {
    Event_SetMessageId(MsgWeyardHeartRoadWatchFollowup);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
  }
  if (GameFlag_Get(FLAG_WEYARD_GONDOWAN_DISPATCH_SENT)) {
    Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GONDOWAN_WARN_NORTH) ?
        MsgWeyardGondowanGateNorth : MsgWeyardGondowanGateSouth);
    Event_ShowMessageAndWait(ACTOR_WEST_GUARD, 0);
  }
  SuhallaGate_OfferAshWarning(0);
  SuhallaGate_AjaReserveRelief();
  SuhallaGate_DispatchRelief();
  SuhallaGate_RequestDressings();
  Event_End();
}

/* Field Ply eases the wounded guard's pain. It does not repair the
 * destroyed medicine supply, consume Herbs, or complete the dressing quest. */
static void SuhallaGate_PlyAid(void) {
  if (!GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) ||
      !GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) ||
      !Actor_GetById(ACTOR_EAST_GUARD) ||
      !Actor_GetById(ACTOR_PARTY_LEADER)) return;
  Event_Start();
  if (GameFlag_Get(FLAG_WEYARD_GATE_PLY_AID)) {
    Event_SetMessageId(MsgWeyardGatePlyRepeat);
    Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
  } else {
    Event_SetMessageId(MsgWeyardGatePlyRelief);
    Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    Event_SetMessageId(MsgWeyardGatePlyIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgWeyardGatePlyThanks);
    Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    GameFlag_Set(FLAG_WEYARD_GATE_PLY_AID);
  }
  Event_End();
}

static void SuhallaGate_TalkToEastGuard(void) {
  Event_Start();

  if (GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) != 0) {
    Event_SetMessageId(MsgSuhallaPityColossoVictor);
    Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    SuhallaGate_DeliverDressings();
    if (GameFlag_Get(FLAG_WEYARD_GATE_PLY_AID)) {
      Event_SetMessageId(MsgWeyardGatePlyRepeat);
      Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    } else if (GameFlag_Get(FLAG_MIA_JOINED_PARTY)) {
      Event_SetMessageId(MsgWeyardGatePlyHint);
      Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    }
    if (GameFlag_Get(FLAG_WEYARD_GATE_HERB_GIVEN)) {
      Event_SetMessageId(MsgWeyardGateHerbRepeat);
      Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    } else {
      if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED)) {
        Event_SetMessageId(MsgWeyardGateDressingsStillNeedHerbs);
      } else {
        Event_SetMessageId(MsgWeyardAshGateMedicineAfter);
      }
      Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
      if (PartyInventory_FindMember(ITEM_HERB) != -1) {
        Event_SetMessageId(MsgWeyardGateHerbAsk);
        FieldMessage_ShowAtActor(ACTOR_EAST_GUARD, 0);
        if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0 &&
            PartyInventory_FindMember(ITEM_HERB) != -1) {
          PartyInventory_Remove(ITEM_HERB);
          GameFlag_Set(FLAG_WEYARD_GATE_HERB_GIVEN);
          Event_SetMessageId(MsgWeyardGateHerbThanks);
        } else {
          Event_SetMessageId(MsgWeyardGateHerbDecline);
        }
      } else {
        Event_SetMessageId(MsgWeyardGateHerbAbsent);
      }
      Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    }
  } else {
    Event_SetMessageId(MsgSuhallaWantGoBabi);
    {
      s32 mode = 0;
      s32 no = ACTOR_EAST_GUARD;

      FieldMessage_ShowAtActor(no, mode);
    }

    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
      Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
      Actor_SetAnimationAndWait(ACTOR_EAST_GUARD, ANIM_SHAKE_HEAD);
      Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    } else {
      gFieldWork->message += 2;
      Event_ShowMessageAndWait(ACTOR_EAST_GUARD, 0);
    }
  }

  Event_End();
}

/// The soldier east of the gate gasps out a warning and vanishes. In Suhalla
/// Gate (SceneId_SuhallaGateCheckpoint) after Babi's audience, this plays on
/// talking to him or reading his mind, until he has vanished: he gasps that
/// Venus Lighthouse was attacked by strange wanderers, then flickers, slowly
/// and then fast, and vanishes. Sets FLAG_SUHALLA_GATE_SOLDIER_VANISHED.
static void SuhallaGate_SoldierVanishes(void) {
  unsigned int beat;

  Event_Start();
  if (GameFlag_Get(FLAG_ASH_GATE_REQUIRED)) {
    Event_SetMessageId(MsgAshGateReturn);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Event_End();
    return;
  }

  Event_SetMessageId(MsgFieldVenusLighthouseWasAttackedBy);
  FieldEvent_ShowMessageThenWait(ACTOR_VANISHING_SOLDIER, 0, 10);

  beat = 0;
  // Six slow blinks are followed by twelve fast ones.
  do {
    Actor_SetSpriteColorById(ACTOR_VANISHING_SOLDIER, SPRITE_COLOR_NORMAL);
    Actor_SetSpriteFlags(Actor_Get(ACTOR_VANISHING_SOLDIER), 1);
    WaitFrames(4);

    Actor_SetSpriteColorById(ACTOR_VANISHING_SOLDIER, SPRITE_COLOR_HIDDEN);
    Actor_SetSpriteFlags(Actor_Get(ACTOR_VANISHING_SOLDIER), 0);
    beat++;
    WaitFrames(4);
  } while (beat <= 5);

  beat = 0;
  do {
    Actor_SetSpriteColorById(ACTOR_VANISHING_SOLDIER, SPRITE_COLOR_NORMAL);
    Actor_SetSpriteFlags(Actor_Get(ACTOR_VANISHING_SOLDIER), 1);
    WaitFrames(2);

    Actor_SetSpriteColorById(ACTOR_VANISHING_SOLDIER, SPRITE_COLOR_HIDDEN);
    Actor_SetSpriteFlags(Actor_Get(ACTOR_VANISHING_SOLDIER), 0);
    beat++;
    WaitFrames(2);
  } while (beat <= 11);

  Actor_SetPosition(ACTOR_VANISHING_SOLDIER, 0, 0);

  GameFlag_Set(FLAG_SUHALLA_GATE_SOLDIER_VANISHED);
  if (GameFlag_Get(FLAG_WEYARD_GATE_WARNING_PENDING)) {
    GameFlag_Clear(FLAG_WEYARD_GATE_WARNING_PENDING);
    GameFlag_Set(FLAG_WEYARD_GATE_WARNING_RECORDED);
    Event_SetMessageId(MsgWeyardGateWarningRecorded);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  }

#if TBS_PATCH_3
  MapGrid_CopyCellAttributes(29, 19, 2, 1, 29, 18);
#endif
  Event_End();
}

// How the wounded soldiers lie: animation argument 5, the west guard
// mirrored. In the Spanish, French and Italian editions each script first
// turns collision off and runs on into the one after it.
#if TBS_PATCH_3
s32 gSuhallaGateWoundedNoCollision[] = {
    SC_SET(SW_COLLISION, 0),
};
#endif

s32 gSuhallaGateWounded[] = {
    SC_ANIMATION(5),
    SC_END,
};

#if TBS_PATCH_3
s32 gSuhallaGateWoundedFlippedNoCollision[] = {
    SC_SET(SW_COLLISION, 0),
};
#endif

s32 gSuhallaGateWoundedFlipped[] = {
    SC_SET(SW_SCALE_X, -Q16_ONE),
    SC_ANIMATION(5),
    SC_END,
};

struct SceneEntrance gSuhallaGateEntrancesOther[] = {
    {0, CONDITION_ALWAYS, 152, 0, 504, FACING_SOUTH, 0, 32, 32, 272, 544, 0},
    {SUHALLA_GATE_CHECKPOINT_FROM_WORLD_MAP_SOUTH, CONDITION_ALWAYS, 152, 0,
     520, FACING_NORTH, 0, 32, 32, 272, 544, 0},
    {SUHALLA_GATE_CHECKPOINT_FROM_SUHALLA_GATE_DEW_WEST, CONDITION_ALWAYS, 248,
     0, 280, FACING_WEST, 0, 32, 32, 272, 544, 0},
    {SUHALLA_GATE_CHECKPOINT_FROM_ROCK_ROOMS, CONDITION_ALWAYS, 136, 0, 304,
     FACING_SOUTH, 0, 32, 32, 272, 544, 0},
    {SUHALLA_GATE_CHECKPOINT_FROM_SUHALLA_GATE_DEW_EAST, CONDITION_ALWAYS, 360,
     0, 296, FACING_EAST, 0, 336, 32, 736, 496, 0},
    {SUHALLA_GATE_CHECKPOINT_FROM_WORLD_MAP_EAST, CONDITION_ALWAYS, 664, 0, 424,
     FACING_WEST, 0, 336, 32, 736, 496, 0},
    {SCENE_TABLE_END},
};

struct SceneEntrance gSuhallaGateDewEntrances[] = {
    {SUHALLA_GATE_DEW_FROM_SUHALLA_GATE_CHECKPOINT_WEST, CONDITION_ALWAYS, 40,
     0, 304, FACING_EAST, 0, 16, 32, 416, 480, 0},
    {SUHALLA_GATE_DEW_WEST_FROM_EAST, CONDITION_ALWAYS, 392, 0, 368,
     FACING_WEST, 0, 16, 32, 416, 480, 0},
    {SUHALLA_GATE_DEW_EAST_FROM_WEST, CONDITION_ALWAYS, 40, 0, 912, FACING_EAST,
     0, 16, 608, 720, 1008, 0},
    {SUHALLA_GATE_DEW_FROM_SUHALLA_GATE_CHECKPOINT_EAST, CONDITION_ALWAYS, 680,
     0, 904, FACING_WEST, 0, 16, 608, 720, 1008, 0},
    {SUHALLA_GATE_DEW_FROM_GATEWAY_CAVE, CONDITION_ALWAYS, 616, 0, 920,
     FACING_SOUTH, 0, 16, 608, 720, 1008, 0},
    {SCENE_TABLE_END},
};

struct SceneEntrance gGatewayCaveEntrances[] = {
    {GATEWAY_CAVE_FROM_SUHALLA_GATE_DEW, CONDITION_ALWAYS, 72, 0, 264,
     FACING_NORTH, 0, 24, 24, 280, 256, 0},
    {GATEWAY_CAVE_NORTH_FROM_SOUTH, CONDITION_ALWAYS, 184, 0, 168, FACING_SOUTH,
     0, 24, 24, 280, 256, 0},
    {GATEWAY_CAVE_SOUTH_FROM_NORTH, CONDITION_ALWAYS, 280, 0, 344, FACING_SOUTH,
     0, 208, 288, 704, 640, 0},
    {GATEWAY_CAVE_FROM_WORLD_MAP, CONDITION_ALWAYS, 664, 0, 616, FACING_NORTH,
     0, 208, 288, 704, 640, 0},
    {SCENE_TABLE_END},
};

u32 gSuhallaGateExits[] = {
    SCENE_EXITS(SuhallaGateCheckpoint),
    SCENE_EXIT(SUHALLA_GATE_CHECKPOINT_TO_WORLD_MAP_SOUTH, WorldMap,
               WORLD_MAP_FROM_SUHALLA_GATE_CHECKPOINT_SOUTH),
    SCENE_EXIT(SUHALLA_GATE_CHECKPOINT_TO_SUHALLA_GATE_DEW_WEST, SuhallaGateDew,
               SUHALLA_GATE_DEW_FROM_SUHALLA_GATE_CHECKPOINT_WEST),
    SCENE_EXIT(SUHALLA_GATE_CHECKPOINT_TO_ROCK_ROOMS, RockRooms,
               ROCK_ROOMS_FROM_SUHALLA_GATE_CHECKPOINT),
    SCENE_EXIT(SUHALLA_GATE_CHECKPOINT_TO_SUHALLA_GATE_DEW_EAST, SuhallaGateDew,
               SUHALLA_GATE_DEW_FROM_SUHALLA_GATE_CHECKPOINT_EAST),
    SCENE_EXIT(SUHALLA_GATE_CHECKPOINT_TO_WORLD_MAP_EAST, WorldMap,
               WORLD_MAP_FROM_SUHALLA_GATE_CHECKPOINT_EAST),
    SCENE_EXITS(SuhallaGateDew),
    SCENE_EXIT(SUHALLA_GATE_DEW_TO_SUHALLA_GATE_CHECKPOINT_WEST,
               SuhallaGateCheckpoint,
               SUHALLA_GATE_CHECKPOINT_FROM_SUHALLA_GATE_DEW_WEST),
    SCENE_EXIT(SUHALLA_GATE_DEW_WEST_TO_EAST, SuhallaGateDew,
               SUHALLA_GATE_DEW_EAST_FROM_WEST),
    SCENE_EXIT(SUHALLA_GATE_DEW_EAST_TO_WEST, SuhallaGateDew,
               SUHALLA_GATE_DEW_WEST_FROM_EAST),
    SCENE_EXIT(SUHALLA_GATE_DEW_TO_SUHALLA_GATE_CHECKPOINT_EAST,
               SuhallaGateCheckpoint,
               SUHALLA_GATE_CHECKPOINT_FROM_SUHALLA_GATE_DEW_EAST),
    SCENE_EXIT(SUHALLA_GATE_DEW_TO_GATEWAY_CAVE, GatewayCave,
               GATEWAY_CAVE_FROM_SUHALLA_GATE_DEW),
    SCENE_EXITS(GatewayCave),
    SCENE_EXIT(GATEWAY_CAVE_TO_SUHALLA_GATE_DEW, SuhallaGateDew,
               SUHALLA_GATE_DEW_FROM_GATEWAY_CAVE),
    SCENE_EXIT(GATEWAY_CAVE_NORTH_TO_SOUTH, GatewayCave,
               GATEWAY_CAVE_SOUTH_FROM_NORTH),
    SCENE_EXIT(GATEWAY_CAVE_SOUTH_TO_NORTH, GatewayCave,
               GATEWAY_CAVE_NORTH_FROM_SOUTH),
    SCENE_EXIT(GATEWAY_CAVE_TO_WORLD_MAP, WorldMap,
               WORLD_MAP_FROM_GATEWAY_CAVE),
    SCENE_EXITS_END,
};

struct ActorTemplate gSuhallaGateActorTemplatesOther[] = {
    {SCENE_TABLE_END},
};

// clang-format off
struct ActorTemplate gSuhallaGateDewActorTemplates[] = {
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_RESET_ACTION,
        PIXELS(264), 0, PIXELS(400), FACING_SOUTH + FACING_STEP, TALK_FACING_KEEP, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_RESET_ACTION,
        PIXELS(280), 0, PIXELS(368), FACING_SOUTH + FACING_STEP, TALK_FACING_KEEP, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_RESET_ACTION,
        PIXELS(472), 0, PIXELS(912), FACING_SOUTH + FACING_STEP, TALK_FACING_KEEP, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_RESET_ACTION,
        PIXELS(536), 0, PIXELS(912), FACING_SOUTH + FACING_STEP, TALK_FACING_KEEP, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_RESET_ACTION,
        PIXELS(552), 0, PIXELS(880), FACING_SOUTH + FACING_STEP, TALK_FACING_KEEP, 0 },
    { MERCURY_DJINNI, FLAG_DJINNI(DJINNI_DEW), MOVEMENT_TYPE_STAND,
        PIXELS(264), 0, PIXELS(888), FACING_SOUTHEAST, TALK_FACING_PARTY, 0 },
    // Jenna's stones (Stones_Five): ACTOR_GATE_STONES, and the companions.
    { SPRITE_JENNAS_STONE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(48), 0, PIXELS(256), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_JENNAS_STONE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(58), 0, PIXELS(256), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_JENNAS_STONE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(68), 0, PIXELS(256), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_JENNAS_STONE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(78), 0, PIXELS(256), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_JENNAS_STONE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(88), 0, PIXELS(256), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { ACTOR_GARET, FLAG_FIVE_STONES, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { ACTOR_IVAN, FLAG_FIVE_STONES, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { ACTOR_MIA, FLAG_FIVE_STONES, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END },
};

struct ActorTemplate gSuhallaGateCheckpointActorTemplates[] = {
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(120), 0, PIXELS(384), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(168), 0, PIXELS(384), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SCENE_TABLE_END },
};

struct ActorTemplate gSuhallaGateCheckpointActorTemplatesAfterAudience[] = {
#if !TBS_PATCH_3
    { SPRITE_SOLDIER, CONDITION_ALWAYS, (s32)gSuhallaGateWoundedFlipped,
        PIXELS(136), 0, PIXELS(408), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, (s32)gSuhallaGateWounded,
        PIXELS(168), 0, PIXELS(424), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, (s32)gSuhallaGateWounded,
        PIXELS(472), 0, PIXELS(304), FACING_SOUTH, TALK_FACING_PARTY, 0 },
#else
    { SPRITE_SOLDIER, CONDITION_ALWAYS, (s32)gSuhallaGateWoundedFlippedNoCollision,
        PIXELS(140), 0, PIXELS(408), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, (s32)gSuhallaGateWoundedNoCollision,
        PIXELS(164), 0, PIXELS(424), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, (s32)gSuhallaGateWoundedNoCollision,
        PIXELS(476), 0, PIXELS(300), FACING_SOUTH, TALK_FACING_PARTY, 0 },
#endif
    { SPRITE_IODEM, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        0, 0, 0, FACING_EAST, TALK_FACING_KEEP, 0 },
    // Fresh report starts the confrontation; legacy saves may still initiate talk.
    { SPRITE_ASH_JENNA, FLAG_DARK_ASH_GATE_FOUGHT, MOVEMENT_TYPE_STAND,
        PIXELS(184), 0, PIXELS(388), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_BURGUNDY, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), MOVEMENT_TYPE_STAND,
        PIXELS(104), 0, PIXELS(392), FACING_EAST, TALK_FACING_PARTY, 0 },
    { ACTOR_MIA, IF_FLAG_SET(FLAG_IN_PARTY(MIA)), MOVEMENT_TYPE_STAND,
        0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { ACTOR_GARET, IF_FLAG_SET(FLAG_IN_PARTY(GARET)), MOVEMENT_TYPE_STAND,
        0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END },
};

struct Trigger gSuhallaGateTriggersOther[] = {
    { TRIGGER_TALK, ACTOR_GATE_BURGUNDY, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), EVENT(SuhallaGate_TalkToBurgundy) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_GATE_BURGUNDY, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), MSGNO(MsgMoonlightGateVisitorMind) },
    { TRIGGER_TALK, ACTOR_ASH_JENNA, FLAG_DARK_ASH_GATE_FOUGHT, EVENT(SuhallaGate_TalkToAshJenna) },
    { TRIGGER_STEP, 1, CONDITION_ALWAYS, EVENT(SuhallaGate_LeaveForWorldMap) },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, SUHALLA_GATE_CHECKPOINT_TO_SUHALLA_GATE_DEW_WEST },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, SUHALLA_GATE_CHECKPOINT_TO_SUHALLA_GATE_DEW_EAST },
    { TRIGGER_STEP, 5, CONDITION_ALWAYS, EVENT(SuhallaGate_LeaveForWorldMap) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 3, CONDITION_ALWAYS, EVENT(SuhallaGate_EnterHouse) },
    { TRIGGER_STEP, 10, FLAG_BABI_SPOKE_AFTER_COLOSSO, EVENT(SuhallaGate_GuardsBlockPassage) },
    { TRIGGER_STEP, 10, FLAG_SUHALLA_GATE_ATTACK_SEEN, EVENT(SuhallaGate_IodemQuestionsGuards) },
    { TRIGGER_STEP, 10, IF_FLAG_SET(FLAG_ASH_GATE_REQUIRED), EVENT(SuhallaGate_TalkToAshJenna) },
    { TRIGGER_TALK, ACTOR_WEST_GUARD, FLAG_SUHALLA_GATE_ATTACK_SEEN, MSGNO(MsgSuhallaTravelPapersRequired) },
    { TRIGGER_TALK, ACTOR_WEST_GUARD, CONDITION_ALWAYS, EVENT(SuhallaGate_TalkToWestGuardAfterAttack) },
    { TRIGGER_TALK, ACTOR_EAST_GUARD, CONDITION_ALWAYS, EVENT(SuhallaGate_TalkToEastGuard) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEST_GUARD, FLAG_SUHALLA_GATE_ATTACK_SEEN, MSGNO(MsgSuhallaObeyBabiOrders) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEST_GUARD, IF_FLAG_SET(FLAG_WEYARD_ASH_WARNING_DELIVERED), MSGNO(MsgWeyardGateWarningWestThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEST_GUARD, CONDITION_ALWAYS, MSGNO(MsgSuhallaAshamedBeforeIodem) },
    { PSYNERGY_ON_ACTOR(ABILITY_PLY), ACTOR_EAST_GUARD, IF_FLAG_SET(FLAG_SUHALLA_GATE_ATTACK_SEEN), EVENT(SuhallaGate_PlyAid) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_EAST_GUARD, FLAG_SUHALLA_GATE_ATTACK_SEEN, MSGNO(MsgSuhallaSeeColossoNextYear) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_EAST_GUARD, IF_FLAG_SET(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED), MSGNO(MsgWeyardGateDressingsEastThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_EAST_GUARD, IF_FLAG_SET(FLAG_WEYARD_GATE_HERB_GIVEN), MSGNO(MsgWeyardGateHerbThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_EAST_GUARD, IF_FLAG_SET(FLAG_WEYARD_GATE_PLY_AID), MSGNO(MsgWeyardGatePlyThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_EAST_GUARD, CONDITION_ALWAYS, MSGNO(MsgWeyardGateUnassistedThought) },
    { TRIGGER_TALK, ACTOR_VANISHING_SOLDIER, FLAG_SUHALLA_GATE_SOLDIER_VANISHED, EVENT(SuhallaGate_SoldierVanishes) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), TRIGGER_SUBJECT_OWN_EFFECT | ACTOR_VANISHING_SOLDIER, FLAG_SUHALLA_GATE_SOLDIER_VANISHED, EVENT(SuhallaGate_SoldierVanishes) },
    { TRIGGERS_END },
};
// clang-format on

struct Trigger gSuhallaGateDewTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS,
     SUHALLA_GATE_DEW_TO_SUHALLA_GATE_CHECKPOINT_WEST},
    {TRIGGER_EXIT, 2, CONDITION_ALWAYS, SUHALLA_GATE_DEW_WEST_TO_EAST},
    {TRIGGER_EXIT, 3, CONDITION_ALWAYS, SUHALLA_GATE_DEW_EAST_TO_WEST},
    {TRIGGER_EXIT, 4, CONDITION_ALWAYS,
     SUHALLA_GATE_DEW_TO_SUHALLA_GATE_CHECKPOINT_EAST},
    {TRIGGER_EXIT, 5, CONDITION_ALWAYS, SUHALLA_GATE_DEW_TO_GATEWAY_CAVE},
    {TRIGGER_TALK, ACTOR_DEW, CONDITION_ALWAYS, EVENT(SuhallaGate_FightDew)},
    {EXAMINE_TRIGGER(EXAMINE_CHEST) | TRIGGER_FLAG_FACING | FACING_NORTH, 100,
     FLAG_SUHALLA_GATE_MINT, FIND_ITEM(ITEM_MINT)},
    {EXAMINE_TRIGGER(EXAMINE_CHEST) | TRIGGER_FLAG_FACING | FACING_EAST, 100,
     FLAG_SUHALLA_GATE_MINT, FIND_ITEM(ITEM_MINT)},
    {EXAMINE_TRIGGER(EXAMINE_CHEST) | TRIGGER_FLAG_FACING | FACING_WEST, 100,
     FLAG_SUHALLA_GATE_MINT, FIND_ITEM(ITEM_MINT)},
    {TRIGGERS_END},
};

struct Trigger gGatewayCaveTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, GATEWAY_CAVE_TO_SUHALLA_GATE_DEW},
    {TRIGGER_EXIT | EXIT_STYLE_STAIRS_DOWN, 2, CONDITION_ALWAYS,
     GATEWAY_CAVE_NORTH_TO_SOUTH},
    {TRIGGER_EXIT | EXIT_STYLE_STAIRS_UP, 3, CONDITION_ALWAYS,
     GATEWAY_CAVE_SOUTH_TO_NORTH},
    {TRIGGER_STEP, 4, IF_FLAG_SET(FLAG_ASH_GATE_REQUIRED),
     EVENT(GatewayCave_WarningGate)},
    {TRIGGER_STEP, 4, IF_FLAG_SET(FLAG_WEYARD_GATE_WARNING_PENDING),
     EVENT(GatewayCave_WarningGate)},
    {TRIGGER_EXIT, 4, CONDITION_ALWAYS, GATEWAY_CAVE_TO_WORLD_MAP},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 100, FLAG_GATEWAY_CAVE_PSYNERGY_STONE,
     FIND_PSYNERGY_STONE},
    {TRIGGERS_END},
};
