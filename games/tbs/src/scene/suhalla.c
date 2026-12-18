/// @file
/// Suhalla (SceneId_Suhalla, area name Suhalla), the desert village of Gondowan
/// at the edge of the Suhalla Desert, on the way from Gondowan Passage to
/// Lalivero.
///
/// Its people come in two sets, each an actor template table and a
/// trigger table, chosen by FLAG_BABI_SPOKE_AFTER_COLOSSO: before Babi's
/// audience after Colosso the village talks of the sandstorms that close the
/// desert, of its distrust of Angara and of Sheba, the hostage; after it, of
/// the soldiers the storms caught on the way to Babi Lighthouse, who lie in one
/// of its houses (timber_rooms_a.c). The same people stand in the same rows of
/// both actor template tables, so one enum names them; the woman the sandstorms
/// brought stands off the map until the audience.
///
/// Five doors, whose metatile behaviors are their exits' numbers
/// (SUHALLA_TO_INN to SUHALLA_TO_HOUSE_EAST), open as the leader walks north
/// into them (Suhalla_EnterDoor, Suhalla_EnterWideDoor) and lead into
/// the village's buildings. Three ways lead out onto the World Map, and the
/// desert's sandstorms drop a caught party at WORLD_MAP_FROM_SUHALLA. A chest
/// and two jars hold a Hard Nut, a Lucky Medal and coins, and Growth grows a
/// sprout and changes its cell. Its scene flag:
///
/// - FLAG_SUHALLA_SPROUT_GROWN: Growth has grown the sprout; a return that
///   keeps the party's position, as after a battle, draws it grown again.

#include "save_block.h"
#include "unit/scene/suhalla.h"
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
#include "types.h"
#include "event_layer.h"
#include "text/msg_ids.h"
#include "ability_ids.h"
#include "scene_tables.h"
#include "item_ids.h"
#include "songs.h"
#include "flags.h"

/// Growth has grown the sprout; a return that keeps the party's position draws
/// it grown again.
/// ★ Named from what the player sees: a small green sprout in the sand by the
/// inn (its render)
#define FLAG_SUHALLA_SPROUT_GROWN FLAG_SCENE_TEMP_01

/// The sprout's animation once Growth has grown it.
enum { SPROUT_ANIMATION_GROWN = 4 };

/// Suhalla's people and its sprout, numbering the rows of both actor
/// template tables from ACTOR_FIRST_PLACED: gSuhallaActorTemplatesLater
/// places the same people, by sprite, in the same rows. Each note gives what
/// they say before Babi's audience, then after it.
enum SuhallaActorId {
  /// A man with brown hair (SPRITE_YOUNG_MAN_WITH_BROWN_HAIR), who warns the
  /// party
  /// off the desert; later "Welcome to Suhalla. I bet the sandstorms were
  /// terrible..."
  /// ★ Named from the game: "This is Suhalla."
  /// (MsgSuhallaThisIsSuhallaDontTryCrossing)
  ACTOR_MAN_THIS_IS_SUHALLA = ACTOR_FIRST_PLACED,
  /// A woman with fair hair (SPRITE_WOMAN_WITH_FAIR_HAIR), who asks whether
  /// the party is trying to get to Lalivero (Suhalla_AskIfGoingToLalivero);
  /// later "The desert is enveloped in sandstorms! It's frightening!"
  /// ★ Named from the game: "Are you trying to get to Lalivero?"
  /// (MsgSuhallaTryingGetLalivero)
  ACTOR_WOMAN_ASKING_ABOUT_LALIVERO,
  /// A bearded man in a white turban (SPRITE_MAN_IN_WHITE_TURBAN), who
  /// distrusts Angara for taking Sheba as a hostage; later "Soldiers from
  /// Tolbi were caught in the sandstorms, and nearly all perished!"
  /// ★ Named from the game: "We Gondowans will never trust anyone from
  /// Angara!" (MsgSuhallaWeGondowansWillNeverTrustAnyone)
  ACTOR_MAN_NEVER_TRUSTING_ANGARA,
  /// A woman in a green dress (SPRITE_WOMAN_IN_GREEN_DRESS), placed off the
  /// map until Babi's audience, then one of those the sandstorms have brought
  /// here.
  /// ★ Named from the game: "We were brought here by the sandstorms."
  /// (MsgSuhallaWeWereBroughtHereByThe)
  ACTOR_WOMAN_BROUGHT_BY_SANDSTORMS,
  /// A bent old man with a cane (SPRITE_OLD_MAN_WITH_CANE), who speaks of the
  /// desert spirits; later "This sandstorm is the fault of the Angarans!"
  /// ★ Named from the game: "desert spirits only create sandstorms"
  /// (MsgSuhallaItHasBeenSaidForAges)
  ACTOR_OLD_MAN_ON_DESERT_SPIRITS,
  /// An old woman with white hair (SPRITE_OLD_WOMAN), who doubts there is a
  /// way to southern Gondowan, then asks whether a sandstorm brought the party
  /// (Suhalla_AskIfBroughtBySandstorm).
  /// ★ Named from the game: "You can't get to southern Gondowan from here"
  /// (MsgSuhallaYouCantGetToSouthernGondowan)
  ACTOR_OLD_WOMAN_ON_SOUTHERN_GONDOWAN,
  /// A small boy with fair hair (SPRITE_BOY_WITH_FAIR_HAIR), who would like to
  /// see Tolbi's festivals; later "Why are the sandstorms attacking humans?"
  /// ★ Named from the game: "The workers say there're huge festivals in
  /// Tolbi." (MsgSuhallaTheWorkersSayTherereHugeFestivals)
  ACTOR_BOY_ON_TOLBI_FESTIVALS,
  /// A little girl with orange pigtails (SPRITE_GIRL_WITH_PIGTAILS), who
  /// worries about the storms; later "Those soldiers kept mumbling about
  /// monsters..."
  /// ★ Named from the game: "The sandstorms suddenly increased..."
  /// (MsgSuhallaTheSandstormsSuddenlyIncreasedIHope)
  ACTOR_GIRL_SANDSTORMS_INCREASED,
  /// At 72, 144; Growth grows it (Suhalla_GrowSprout).
  /// ★ Named from what the player sees: a small green sprout in the sand by the
  /// inn (its render)
  ACTOR_SPROUT,
  ACTOR_WEYARD_AJA,
  ACTOR_WEYARD_CAPTAIN,
  ACTOR_WEYARD_KEGARE,
  ACTOR_WEYARD_HEART
};

// Heart arrives to investigate the desert, after her established meeting with Isaac.
// Her optional encounter is separate from the captain and never gates departure.
static s32 Suhalla_AjaHeartEligible(void) {
  return GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) &&
      GameFlag_Get(FLAG_COLOSSO_OVER) &&
      GameFlag_Get(FLAG_WEYARD_PAIR_EARLY) &&
      !GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) &&
      !GameFlag_Get(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN) &&
      !GameFlag_Get(FLAG_DARK_HEART_MET) &&
      !GameFlag_Get(FLAG_DARK_HEART_FOUGHT) &&
      !GameFlag_Get(FLAG_DARK_HEART_BEATEN) &&
      !GameFlag_Get(FLAG_DARK_RIFT_BEATEN) &&
      !GameFlag_Get(FLAG_AJA_HEART_SUHALLA_MET);
}

static void Suhalla_PlaceHeart(void) {
  if (Suhalla_AjaHeartEligible() &&
      GameFlag_Get(FLAG_WEYARD_AJA_COMMAND_WITNESSED) &&
      Actor_GetById(ACTOR_WEYARD_HEART)) {
    Actor_SetPosition(ACTOR_WEYARD_HEART, PIXELS(144), PIXELS(184));
    Actor_ConfigureSpriteColor(ACTOR_WEYARD_HEART, SPRITE_COLOR_BLACK);
  }
}

// The supply bargain becomes a direct seizure of local command.
// Witnessing the conversation is optional; the main quest is not gated on it.
static void Suhalla_WitnessAjaCommand(void) {
  Event_Start();
  Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_WEYARD_CAPTAIN, 0);
  Actor_FaceActor(ACTOR_WEYARD_CAPTAIN, ACTOR_WEYARD_AJA, 0);
  Event_SetMessageId(MsgWeyardSuhallaCaptain01);
  Event_ShowMessageAndWait(ACTOR_WEYARD_CAPTAIN, 0);
  Event_SetMessageId(MsgWeyardSuhallaAja01);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA, 0);
  Event_SetMessageId(MsgWeyardSuhallaCaptain02);
  Event_ShowMessageAndWait(ACTOR_WEYARD_CAPTAIN, 0);
  Event_SetMessageId(MsgWeyardSuhallaAja02);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA, 0);
  Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_PARTY_LEADER, 0);
  Event_SetMessageId(MsgWeyardSuhallaIsaac);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  if (GameFlag_Get(FLAG_WEYARD_AJA_ACCOUNT_RETURNED)) {
    Event_SetMessageId(MsgWeyardAjaSuhallaAccountIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(MsgWeyardAjaSuhallaAccountReply);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA,0);
  }
  if (GameFlag_Get(FLAG_AJA_KALAY_DUEL_WON)) {
    Event_SetMessageId(MsgAjaKalayRoadRecall);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA, 0);
    Event_SetMessageId(MsgAjaKalayRoadIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  }
  Event_SetMessageId(MsgWeyardSuhallaAja03);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA, 0);
  Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_WEYARD_CAPTAIN, 0);
  Event_SetMessageId(MsgWeyardSuhallaCaptain03);
  Event_ShowMessageAndWait(ACTOR_WEYARD_CAPTAIN, 0);
  Event_SetMessageId(MsgWeyardSuhallaAja04);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA, 0);
  // The courtyard confrontation is optional knowledge, not a prerequisite.
  if (GameFlag_Get(FLAG_WEYARD_AJA_COMMANDER_MET)) {
    Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgAjaCommanderSuhallaAsk);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgAjaCommanderSuhallaReply);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA, 0);
  }
  GameFlag_Set(FLAG_WEYARD_AJA_COMMAND_WITNESSED);
  Suhalla_PlaceHeart();
  Event_End();
}

// Carry the local refusal back to the families of the wounded. It does
// not revoke orders at any other post or alter the mandatory campaign.
static void Suhalla_RelayAjaOrder(void) {
  Event_Start();
  Event_SetMessageId(MsgWeyardExecutionSuhallaAfter);
  Event_ShowMessageAndWait(ACTOR_MAN_NEVER_TRUSTING_ANGARA, 0);
  Event_SetMessageId(MsgWeyardAjaSuhallaRelayIsaac);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  Event_SetMessageId(MsgWeyardAjaSuhallaRelayReply);
  Event_ShowMessageAndWait(ACTOR_MAN_NEVER_TRUSTING_ANGARA, 0);
  GameFlag_Set(FLAG_WEYARD_AJA_SUHALLA_RELAY);
  Event_End();
}

// The village's existing care for wounded soldiers provides a plausible
// source of dressings. This does not require an Aja event or a donation.
static void Suhalla_GiveGateDressings(void) {
  Event_Start();
  Event_SetMessageId(MsgSuhallaWeWereBroughtHereByThe);
  Event_ShowMessageAndWait(ACTOR_WOMAN_BROUGHT_BY_SANDSTORMS, 0);
  if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_REQUEST)) {
    if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED)) {
      Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GATE_COURIER_DRESSINGS) ?
          MsgWeyardGondowanVillageAfter : MsgWeyardGateDressingsVillageAfter);
    } else if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_COLLECTED)) {
      Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GATE_COURIER_DRESSINGS) ?
          MsgWeyardGondowanVillageReminder : MsgWeyardGateDressingsVillageReminder);
    } else {
      Event_SetMessageId(MsgWeyardGateDressingsVillageAsk);
      Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
      Event_SetMessageId(MsgWeyardGateDressingsVillageAnswer);
      Event_ShowMessageAndWait(ACTOR_WOMAN_BROUGHT_BY_SANDSTORMS, 0);
      Event_SetMessageId(MsgWeyardGateDressingsVillageBundle);
      GameFlag_Set(FLAG_WEYARD_GATE_DRESSINGS_COLLECTED);
    }
    Event_ShowMessageAndWait(ACTOR_WOMAN_BROUGHT_BY_SANDSTORMS, 0);
  }
  Event_End();
}

const struct SceneEntrance *Scene_GetEntrances(void) {
  return gSuhallaEntrances;
}

const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }

const u32 *Scene_GetExits(void) { return gSuhallaExits; }

static s32 Suhalla_KegareRoadAvailable(void) {
  return GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) &&
      GameFlag_Get(FLAG_COLOSSO_OVER) &&
      GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) &&
      GameFlag_Get(FLAG_IN_PARTY(MIA)) &&
      !GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) &&
      !GameFlag_Get(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_MET) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_BEATEN) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_PENDING) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_WON) &&
      !GameFlag_Get(FLAG_KEGARE_SUHALLA_MET);
}

/// Suhalla's people, who stand elsewhere after Babi's audience.
const struct ActorTemplate *Scene_GetActorTemplates(void) {
  if (GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) != 0) {
    gSuhallaActorTemplatesLater[ACTOR_WEYARD_KEGARE - ACTOR_FIRST_PLACED].condition =
        Suhalla_KegareRoadAvailable() ? CONDITION_ALWAYS :
        (GameFlag_Get(FLAG_KEGARE_SUHALLA_MET) ? FLAG_KEGARE_SUHALLA_MET : IF_FLAG_SET(FLAG_KEGARE_SUHALLA_MET));
    gSuhallaActorTemplatesLater[ACTOR_WEYARD_HEART - ACTOR_FIRST_PLACED].condition =
        Suhalla_AjaHeartEligible() ? CONDITION_ALWAYS :
        (GameFlag_Get(FLAG_AJA_HEART_SUHALLA_MET) ? FLAG_AJA_HEART_SUHALLA_MET : IF_FLAG_SET(FLAG_AJA_HEART_SUHALLA_MET));
    return gSuhallaActorTemplatesLater;
  }
  return gSuhallaActorTemplates;
}

static void Suhalla_KegareRoadExchange(void) {
  if (!GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) ||
      !GameFlag_Get(FLAG_COLOSSO_OVER) ||
      !GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) ||
      !GameFlag_Get(FLAG_IN_PARTY(MIA)) ||
      GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) ||
      GameFlag_Get(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN) ||
      GameFlag_Get(FLAG_DARK_KEGARE_MET) ||
      GameFlag_Get(FLAG_DARK_KEGARE_BEATEN) ||
      GameFlag_Get(FLAG_DARK_KEGARE_PENDING) ||
      GameFlag_Get(FLAG_DARK_KEGARE_WON) ||
      GameFlag_Get(FLAG_KEGARE_SUHALLA_MET) ||
      !Actor_GetById(ACTOR_WEYARD_KEGARE)) return;
  Event_Start();
  if (Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed < PIXELS(216)) {
    FieldCamera_MoveWithinMapBounds(PIXELS(216), -1, PIXELS(196), 1);
    FieldCamera_WaitForArrival();
    Actor_FaceDirection(ACTOR_WEYARD_KEGARE, FACING_EAST, 8);
    Actor_SetSpeed(ACTOR_WEYARD_KEGARE, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 232, 184);
    Event_WaitFrames(6);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_PARTY_LEADER, 8);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgKegareSuhallaHelp);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgKegareSuhallaIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgKegareSuhallaPraise);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgKegareSuhallaIsaacName);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgKegareSuhallaFear);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceDirection(ACTOR_WEYARD_KEGARE, FACING_EAST, 12);
    Actor_SetSpeed(ACTOR_WEYARD_KEGARE, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 240, 184);
    Event_WaitFrames(10);
    FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  } else {
    FieldCamera_MoveWithinMapBounds(PIXELS(216), -1, PIXELS(196), 1);
    FieldCamera_WaitForArrival();
    Actor_FaceDirection(ACTOR_WEYARD_KEGARE, FACING_WEST, 8);
    Actor_SetSpeed(ACTOR_WEYARD_KEGARE, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 200, 184);
    Event_WaitFrames(6);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_PARTY_LEADER, 8);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgKegareSuhallaHelp);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgKegareSuhallaIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgKegareSuhallaPraise);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgKegareSuhallaIsaacName);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgKegareSuhallaFear);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceDirection(ACTOR_WEYARD_KEGARE, FACING_WEST, 12);
    Actor_SetSpeed(ACTOR_WEYARD_KEGARE, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 72, 184);
    Event_WaitFrames(10);
  }
  GameFlag_Set(FLAG_KEGARE_SUHALLA_MET);
  Actor_ReleaseById(ACTOR_WEYARD_KEGARE);
  gSuhallaActorTemplatesLater[ACTOR_WEYARD_KEGARE - ACTOR_FIRST_PLACED].condition = FLAG_KEGARE_SUHALLA_MET;
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  Event_End();
}

// Eventforge continuation after Aja returns to her captain. Kegare goes back
// to the same road anchor; the separate road conversation remains available.
static void Suhalla_HeartKegareExchange(void) {
  if (!Suhalla_KegareRoadAvailable() || !Actor_GetById(ACTOR_WEYARD_KEGARE) ||
      !Actor_GetById(ACTOR_WEYARD_HEART) || GameFlag_Get(FLAG_HEART_KEGARE_SUHALLA_MET)) return;
  if (Actor_GetById(ACTOR_PARTY_LEADER)->z.fixed < PIXELS(176)) {
    FieldCamera_MoveWithinMapBounds(PIXELS(176), -1, PIXELS(208), 1);
    FieldCamera_WaitForArrival();
    Actor_SetSpeed(ACTOR_WEYARD_KEGARE, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 208, 184);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaQuestion);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaIdentify);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaChoice);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaAnswer);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaHeart);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaKegare);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaEnd);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceDirection(ACTOR_WEYARD_KEGARE, FACING_EAST, 8);
    Actor_SetSpeed(ACTOR_WEYARD_KEGARE, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 216, 184);
    Actor_FaceDirection(ACTOR_WEYARD_KEGARE, FACING_SOUTH, 0);
  } else {
    FieldCamera_MoveWithinMapBounds(PIXELS(176), -1, PIXELS(216), 1);
    FieldCamera_WaitForArrival();
    Actor_SetSpeed(ACTOR_WEYARD_KEGARE, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 208, 184);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaQuestion);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaIdentify);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaChoice);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaAnswer);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaHeart);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_WEYARD_KEGARE, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaKegare);
    Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_KEGARE, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgHeartKegareSuhallaEnd);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceDirection(ACTOR_WEYARD_KEGARE, FACING_EAST, 8);
    Actor_SetSpeed(ACTOR_WEYARD_KEGARE, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 216, 184);
    Actor_FaceDirection(ACTOR_WEYARD_KEGARE, FACING_SOUTH, 0);
  }
  GameFlag_Set(FLAG_HEART_KEGARE_SUHALLA_MET);
}

// Eventforge generated approach-specific choreography. Heart's silhouette and
// portrait speaking flag follow the existing concealed-character convention.
static void Suhalla_AjaHeartExchange(void) {
  if (!GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) ||
      !GameFlag_Get(FLAG_COLOSSO_OVER) ||
      !GameFlag_Get(FLAG_WEYARD_PAIR_EARLY) ||
      !GameFlag_Get(FLAG_WEYARD_AJA_COMMAND_WITNESSED) ||
      GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) ||
      GameFlag_Get(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN) ||
      GameFlag_Get(FLAG_DARK_HEART_MET) ||
      GameFlag_Get(FLAG_DARK_HEART_FOUGHT) ||
      GameFlag_Get(FLAG_DARK_HEART_BEATEN) ||
      GameFlag_Get(FLAG_DARK_RIFT_BEATEN) ||
      GameFlag_Get(FLAG_AJA_HEART_SUHALLA_MET) ||
      !Actor_GetById(ACTOR_WEYARD_HEART) || !Actor_GetById(ACTOR_WEYARD_AJA)) return;
  Event_Start();
  if (Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed > PIXELS(152)) {
    FieldCamera_MoveWithinMapBounds(PIXELS(144), -1, PIXELS(216), 1);
    FieldCamera_WaitForArrival();
    Actor_SetSpeed(ACTOR_WEYARD_HEART, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_HEART, 128, 184);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 144, 232);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 112, 196);
    Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgAjaHeartOffer);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_AJA, 8);
    Event_SetMessageId(MsgAjaHeartRefusal);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgAjaHeartIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgAjaHeartReply);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_AJA, 8);
    Event_SetMessageId(MsgAjaHeartResolve);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 144, 232);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 152, 248);
  } else if (Actor_GetById(ACTOR_PARTY_LEADER)->x.fixed < PIXELS(136)) {
    FieldCamera_MoveWithinMapBounds(PIXELS(144), -1, PIXELS(216), 1);
    FieldCamera_WaitForArrival();
    Actor_SetSpeed(ACTOR_WEYARD_HEART, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_HEART, 176, 184);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 144, 232);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 112, 196);
    Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgAjaHeartOffer);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_AJA, 8);
    Event_SetMessageId(MsgAjaHeartRefusal);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgAjaHeartIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgAjaHeartReply);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_AJA, 8);
    Event_SetMessageId(MsgAjaHeartResolve);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 144, 232);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 152, 248);
  } else {
    FieldCamera_MoveWithinMapBounds(PIXELS(144), -1, PIXELS(216), 1);
    FieldCamera_WaitForArrival();
    Actor_SetSpeed(ACTOR_WEYARD_HEART, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_HEART, 176, 184);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 144, 232);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 112, 196);
    Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgAjaHeartOffer);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_AJA, 8);
    Event_SetMessageId(MsgAjaHeartRefusal);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_HEART, 8);
    Event_SetMessageId(MsgAjaHeartIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_PARTY_LEADER, 8);
    Event_SetMessageId(MsgAjaHeartReply);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    Actor_FaceActor(ACTOR_WEYARD_HEART, ACTOR_WEYARD_AJA, 8);
    Event_SetMessageId(MsgAjaHeartResolve);
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
    Event_ShowMessageAndWait(ACTOR_WEYARD_HEART | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
    Portrait_CloseWindow(0);
    Portrait_CloseWindow(1);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 144, 232);
    Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 152, 248);
  }
  Suhalla_HeartKegareExchange();
  Actor_ConfigureSpriteColor(ACTOR_WEYARD_HEART, SPRITE_COLOR_BLACK | SPRITE_COLOR_BLINK);
  Sound_PlaySong(SE_WARP);
  Event_WaitFrames(32);
  Actor_ReleaseById(ACTOR_WEYARD_HEART);
  GameFlag_Set(FLAG_AJA_HEART_SUHALLA_MET);
  Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_WEYARD_CAPTAIN, 0);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  Event_End();
}

/// A woman asks whether the party is trying to get to Lalivero. She's
/// ACTOR_WOMAN_ASKING_ABOUT_LALIVERO, in Suhalla before Babi's audience. "Are
/// you trying to get to Lalivero?" Yes, and the sandstorms make it impossible;
/// no, and the woman doubts it, for Angarans who come to Suhalla are always
/// going to Lalivero.
static void Suhalla_AskIfGoingToLalivero(s32 actorId) {
  s32 firstMessage = MsgSuhallaTryingGetLalivero;
  Event_SetMessageId(firstMessage);
  FieldMessage_ShowAtActor(actorId, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
    Event_WaitFrames(10);
    Event_SetMessageId(firstMessage + 1);
  } else {
    Event_SetMessageId(firstMessage + 2);
  }
  Event_ShowMessageAndWait(actorId, 0);
}

/// An old woman asks whether the sandstorm brought the party to Suhalla. She's
/// ACTOR_OLD_WOMAN_ON_SOUTHERN_GONDOWAN, there after Babi's audience. Yes,
/// and everyone the storms catch winds up here; no, and the old woman wonders
/// why there are so many storms.
static void Suhalla_AskIfBroughtBySandstorm(s32 actorId) {
  s32 firstMessage = MsgSuhallaBroughtSuhallaSandstorm;
  Event_SetMessageId(firstMessage);
  FieldMessage_ShowAtActor(actorId, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
    Event_WaitFrames(10);
    Event_SetMessageId(firstMessage + 1);
  } else {
    Event_SetMessageId(firstMessage + 2);
  }
  Event_ShowMessageAndWait(actorId, 0);
}

/// Growth on Suhalla's sprout: the plant grows, and its cell takes the metatile
/// behavior of the grown plant's cell. Sets FLAG_SUHALLA_SPROUT_GROWN.
static void Suhalla_GrowSprout(void) {
  MapGrid_CopyCellAttributes(25, 9, 1, 1, 4, 9);
  GameFlag_Set(FLAG_SUHALLA_SPROUT_GROWN);
}

/// Walking north into one of Suhalla's doors (SUHALLA_TO_INN,
/// SUHALLA_TO_HOUSE_WEST, SUHALLA_TO_HOUSE_NORTHEAST and SUHALLA_TO_HOUSE_EAST,
/// whose metatile behaviors are their exits' numbers): the door opens, the
/// leader steps through and the party leaves by that exit into the village's
/// buildings.
static void Suhalla_EnterDoor(void) {
  struct FieldWork *work = gFieldWork;
  s32 exitTrigger = work->stepTrigger;
  u16 cellX = gSuhallaDoorCells[exitTrigger][0];
  u16 cellZ = gSuhallaDoorCells[exitTrigger][1];

  Event_PlaySong(SE_DOOR_OPEN);
  MapGrid_AnimateCells(gSuhallaDoorOpenSteps, cellX, cellZ);
  // Walk through the opening while the exit transition counts down.
  Actor_WalkBy(ACTOR_PARTY_LEADER, 0, -16);
  gFieldWork->transitionFrames = 16;
  Import_EventSetExitRequest(exitTrigger);
}

/// The same through the wide door of SUHALLA_TO_SANCTUM, into Suhalla Sanctum.
static void Suhalla_EnterWideDoor(void) {
  struct FieldWork *work = gFieldWork;
  s32 exitTrigger = work->stepTrigger;
  u16 cellX = gSuhallaDoorCells[exitTrigger][0];
  u16 cellZ = gSuhallaDoorCells[exitTrigger][1];

  Event_PlaySong(SE_DOOR_OPEN);
  MapGrid_AnimateCells(gSuhallaWideDoorOpenSteps, cellX, cellZ);
  Actor_WalkBy(ACTOR_PARTY_LEADER, 0, -16);
  gFieldWork->transitionFrames = 16;
  Import_EventSetExitRequest(exitTrigger);
}

/// Suhalla's doors, people, treasure and sprout, before or after Babi's
/// audience.
const struct Trigger *Scene_GetTriggers(void) {
  if (GameFlag_Get(FLAG_BABI_SPOKE_AFTER_COLOSSO) != 0) {
    return gSuhallaTriggersLater;
  }
  return gSuhallaTriggers;
}

/// Sets Suhalla up as the party enters: the screen opens with the backdrop
/// fade, and the sprout is drawn grown if Growth was used on it before a
/// return that keeps the party's position. SUHALLA_AFTER_BABI_SPOKE sets
/// FLAG_BABI_SPOKE_AFTER_COLOSSO.
s32 Scene_Initialize(void) {
  struct FieldWork *work;

  if (gSaveBlock.entrance == SUHALLA_AFTER_BABI_SPOKE) {
    GameFlag_Set(FLAG_BABI_SPOKE_AFTER_COLOSSO);
  }

  Suhalla_PlaceHeart();
  work = gFieldWork;
  work->transition = SCENE_TRANSITION(TRANSITION_BACKDROP_FADE, 0);
  work->transitionFrames = 24;

  if (GameFlag_Get(FLAG_SUHALLA_SPROUT_GROWN) != 0) {
    Suhalla_GrowSprout();
    Import_ActorSetAnimation(ACTOR_SPROUT, SPROUT_ANIMATION_GROWN);
  }
  return 0;
}

struct SceneEntrance gSuhallaEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 172, 0, 149, FACING_SOUTH, 0, -1, -1,
     -1, -1, 0},
    {SUHALLA_FROM_INN, CONDITION_ALWAYS, 136, 0, 152, FACING_SOUTH, 0, -1, -1,
     -1, -1, 0},
    {SUHALLA_FROM_SANCTUM, CONDITION_ALWAYS, 256, 0, 120, FACING_SOUTH, 0, -1,
     -1, -1, -1, 0},
    {SUHALLA_FROM_HOUSE_WEST, CONDITION_ALWAYS, 88, 0, 296, FACING_SOUTH, 0, -1,
     -1, -1, -1, 0},
    {SUHALLA_FROM_HOUSE_NORTHEAST, CONDITION_ALWAYS, 216, 0, 280, FACING_SOUTH,
     0, -1, -1, -1, -1, 0},
    {SUHALLA_FROM_HOUSE_EAST, CONDITION_ALWAYS, 296, 0, 296, FACING_SOUTH, 0,
     -1, -1, -1, -1, 0},
    {SUHALLA_SIXTH_UNUSED, CONDITION_ALWAYS, 120, 0, 272, FACING_EAST, 0, -1,
     -1, -1, -1, 0},
    {SUHALLA_FROM_WORLD_MAP, CONDITION_ALWAYS, 40, 0, 176, FACING_EAST, 0, -1,
     -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

u32 gSuhallaExits[] = {
    SCENE_EXITS(Suhalla),
    SCENE_EXIT(SUHALLA_TO_INN, TimberRoomsA, TIMBER_ROOMS_A_INN),
    SCENE_EXIT(SUHALLA_TO_SANCTUM, TimberRoomsA, TIMBER_ROOMS_A_SANCTUM),
    SCENE_EXIT(SUHALLA_TO_HOUSE_WEST, TimberRoomsA, TIMBER_ROOMS_A_HOUSE_WEST),
    SCENE_EXIT(SUHALLA_TO_HOUSE_NORTHEAST, TimberRoomsA,
               TIMBER_ROOMS_A_HOUSE_NORTHEAST),
    SCENE_EXIT(SUHALLA_TO_HOUSE_EAST, TimberRoomsA, TIMBER_ROOMS_A_HOUSE_EAST),
    SCENE_EXIT(SUHALLA_TO_WORLD_MAP, WorldMap, WORLD_MAP_FROM_SUHALLA),
    SCENE_EXIT(SUHALLA_TO_WORLD_MAP_NORTH, WorldMap,
               WORLD_MAP_FROM_SUHALLA_NORTH),
    SCENE_EXIT(SUHALLA_TO_WORLD_MAP_EAST, WorldMap,
               WORLD_MAP_FROM_SUHALLA_EAST),
    SCENE_EXITS_END,
};

// clang-format off
struct ActorTemplate gSuhallaActorTemplates[] = {
    { SPRITE_YOUNG_MAN_WITH_BROWN_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(104), 0, PIXELS(184), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(184), 0, PIXELS(304), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_MAN_IN_WHITE_TURBAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(296), 0, PIXELS(328), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_WITH_CANE, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(248), 0, PIXELS(168), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(104), 0, PIXELS(320), FACING_SOUTHEAST, TALK_FACING_PARTY, 0 },
    { SPRITE_BOY_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(72), 0, PIXELS(112), FACING_NORTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SPRITE_GIRL_WITH_PIGTAILS, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(168), 0, PIXELS(208), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(72), 0, PIXELS(144), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END },
};

struct ActorTemplate gSuhallaActorTemplatesLater[] = {
    { SPRITE_YOUNG_MAN_WITH_BROWN_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(104), 0, PIXELS(184), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(184), 0, PIXELS(320), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SPRITE_MAN_IN_WHITE_TURBAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(296), 0, PIXELS(328), FACING_NORTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(88), 0, PIXELS(336), FACING_SOUTHEAST, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_WITH_CANE, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(248), 0, PIXELS(168), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(104), 0, PIXELS(320), FACING_SOUTHEAST, TALK_FACING_PARTY, 0 },
    { SPRITE_BOY_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(72), 0, PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_GIRL_WITH_PIGTAILS, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(168), 0, PIXELS(208), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(72), 0, PIXELS(144), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_ALDERWATCH_AJA, FLAG_SUHALLA_GATE_ATTACK_SEEN, MOVEMENT_TYPE_STAND,
        PIXELS(152), 0, PIXELS(248), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_SOLDIER, FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN, MOVEMENT_TYPE_STAND,
        PIXELS(168), 0, PIXELS(248), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_KEGARE, FLAG_KEGARE_SUHALLA_MET, MOVEMENT_TYPE_STAND,
        PIXELS(216), 0, PIXELS(184), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_WOMAN_WITH_PURPLE_HAIR, FLAG_AJA_HEART_SUHALLA_MET, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END },
};

/// The cell each door's opening is drawn at, by metatile behavior.
s16 gSuhallaDoorCells[][2] = {
    { 0, 0 }, { 8, 7 }, { 15, 5 }, { 5, 16 }, { 13, 15 }, { 18, 16 },
};

u16 gSuhallaDoorOpenSteps[] = {
    MAPGRID_ANIMATION_STEP(25, 0, 1, 2, 8), MAPGRID_ANIMATION_STEP(26, 0, 1, 2, 1), MAPGRID_ANIMATION_STEPS_END,
};

u16 gSuhallaWideDoorOpenSteps[] = {
    MAPGRID_ANIMATION_STEP(26, 2, 2, 2, 8), MAPGRID_ANIMATION_STEP(28, 2, 2, 2, 1), MAPGRID_ANIMATION_STEPS_END,
};

struct Trigger gSuhallaTriggers[] = {
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_INN, CONDITION_ALWAYS, EVENT(Suhalla_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_SANCTUM, CONDITION_ALWAYS, EVENT(Suhalla_EnterWideDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_HOUSE_WEST, CONDITION_ALWAYS, EVENT(Suhalla_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_HOUSE_NORTHEAST, CONDITION_ALWAYS, EVENT(Suhalla_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_HOUSE_EAST, CONDITION_ALWAYS, EVENT(Suhalla_EnterDoor) },
    { TRIGGER_EXIT, 10, CONDITION_ALWAYS, SUHALLA_TO_WORLD_MAP },
    { TRIGGER_EXIT, 11, CONDITION_ALWAYS, SUHALLA_TO_WORLD_MAP_NORTH },
    { TRIGGER_EXIT, 12, CONDITION_ALWAYS, SUHALLA_TO_WORLD_MAP_EAST },
    { TRIGGER_TALK, ACTOR_MAN_THIS_IS_SUHALLA, CONDITION_ALWAYS, MSGNO(MsgSuhallaThisIsSuhallaDontTryCrossing) },
    { TRIGGER_TALK, ACTOR_WOMAN_ASKING_ABOUT_LALIVERO, CONDITION_ALWAYS, EVENT(Suhalla_AskIfGoingToLalivero) },
    { TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA, CONDITION_ALWAYS, MSGNO(MsgSuhallaWeGondowansWillNeverTrustAnyone) },
    { TRIGGER_TALK, ACTOR_OLD_MAN_ON_DESERT_SPIRITS, CONDITION_ALWAYS, MSGNO(MsgSuhallaItHasBeenSaidForAges) },
    { TRIGGER_TALK, ACTOR_OLD_WOMAN_ON_SOUTHERN_GONDOWAN, CONDITION_ALWAYS, MSGNO(MsgSuhallaYouCantGetToSouthernGondowan) },
    { TRIGGER_TALK, ACTOR_BOY_ON_TOLBI_FESTIVALS, CONDITION_ALWAYS, MSGNO(MsgSuhallaTheWorkersSayTherereHugeFestivals) },
    { TRIGGER_TALK, ACTOR_GIRL_SANDSTORMS_INCREASED, CONDITION_ALWAYS, MSGNO(MsgSuhallaTheSandstormsSuddenlyIncreasedIHope) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_MAN_THIS_IS_SUHALLA, CONDITION_ALWAYS, MSGNO(MsgSuhallaTheSuhallaHasLongBeenKnown) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_ASKING_ABOUT_LALIVERO, CONDITION_ALWAYS, MSGNO(MsgSuhallaThePeopleOfLaliveroHaveBeen) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_MAN_NEVER_TRUSTING_ANGARA, CONDITION_ALWAYS, MSGNO(MsgSuhallaTheRulerOfTolbiTookA) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_MAN_ON_DESERT_SPIRITS, CONDITION_ALWAYS, MSGNO(MsgSuhallaIKnowTheDesertSpiritsWill) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_WOMAN_ON_SOUTHERN_GONDOWAN, CONDITION_ALWAYS, MSGNO(MsgSuhallaSouthernGondowanIsGuardedByThe) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_BOY_ON_TOLBI_FESTIVALS, CONDITION_ALWAYS, MSGNO(MsgSuhallaIveHeardThatTolbisColossoIs) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_GIRL_SANDSTORMS_INCREASED, CONDITION_ALWAYS, MSGNO(MsgSuhallaNoneOfTheGrownUpsIn) },
    { EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_SUHALLA_CHEST_HARD_NUT, FIND_ITEM(ITEM_HARD_NUT) },
    { EXAMINE_TRIGGER(EXAMINE_JAR), 101, FLAG_SUHALLA_JAR_LUCKY_MEDAL, FIND_ITEM(ITEM_LUCKY_MEDAL) },
    { EXAMINE_TRIGGER(EXAMINE_JAR), 102, FLAG_SUHALLA_JAR_COINS, FIND_COINS(5) },
    { PSYNERGY_ON_ACTOR(ABILITY_GROWTH), ACTOR_SPROUT, FLAG_SUHALLA_SPROUT_GROWN, EVENT(Suhalla_GrowSprout) },
    { TRIGGERS_END },
};

struct Trigger gSuhallaTriggersLater[] = {
    { TRIGGER_TALK, ACTOR_WEYARD_KEGARE, FLAG_KEGARE_SUHALLA_MET, EVENT(Suhalla_KegareRoadExchange) },
    { TRIGGER_TALK, ACTOR_WEYARD_HEART, FLAG_AJA_HEART_SUHALLA_MET, EVENT(Suhalla_AjaHeartExchange) },
    { TRIGGER_TALK, ACTOR_WEYARD_CAPTAIN, IF_FLAG_SET(FLAG_SUHALLA_GATE_ATTACK_SEEN), MSGNO(MsgWeyardSuhallaCaptainAfter) },
    { TRIGGER_TALK, ACTOR_WEYARD_AJA, FLAG_WEYARD_AJA_COMMAND_WITNESSED, EVENT(Suhalla_WitnessAjaCommand) },
    { TRIGGER_TALK, ACTOR_WEYARD_CAPTAIN, FLAG_WEYARD_AJA_COMMAND_WITNESSED, EVENT(Suhalla_WitnessAjaCommand) },
    { TRIGGER_TALK, ACTOR_WEYARD_AJA, CONDITION_ALWAYS, MSGNO(MsgWeyardSuhallaAjaRepeat) },
    { TRIGGER_TALK, ACTOR_WEYARD_CAPTAIN, CONDITION_ALWAYS, MSGNO(MsgWeyardSuhallaCaptainRepeat) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEYARD_AJA, FLAG_WEYARD_AJA_COMMAND_WITNESSED, MSGNO(MsgWeyardSuhallaAjaThoughtBefore) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEYARD_AJA, CONDITION_ALWAYS, MSGNO(MsgWeyardSuhallaAjaThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEYARD_CAPTAIN, IF_FLAG_SET(FLAG_SUHALLA_GATE_ATTACK_SEEN), MSGNO(MsgWeyardSuhallaCaptainAfterThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEYARD_CAPTAIN, IF_FLAG_SET(FLAG_WEYARD_AJA_COMMAND_WITNESSED), MSGNO(MsgWeyardSuhallaCaptainAfterThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEYARD_CAPTAIN, CONDITION_ALWAYS, MSGNO(MsgWeyardSuhallaCaptainThought) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_INN, CONDITION_ALWAYS, EVENT(Suhalla_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_SANCTUM, CONDITION_ALWAYS, EVENT(Suhalla_EnterWideDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_HOUSE_WEST, CONDITION_ALWAYS, EVENT(Suhalla_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_HOUSE_NORTHEAST, CONDITION_ALWAYS, EVENT(Suhalla_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), SUHALLA_TO_HOUSE_EAST, CONDITION_ALWAYS, EVENT(Suhalla_EnterDoor) },
    { TRIGGER_EXIT, 10, CONDITION_ALWAYS, SUHALLA_TO_WORLD_MAP },
    { TRIGGER_EXIT, 11, CONDITION_ALWAYS, SUHALLA_TO_WORLD_MAP_NORTH },
    { TRIGGER_EXIT, 12, CONDITION_ALWAYS, SUHALLA_TO_WORLD_MAP_EAST },
    { TRIGGER_TALK, ACTOR_MAN_THIS_IS_SUHALLA, CONDITION_ALWAYS, MSGNO(MsgSuhallaWelcomeToSuhallaIBetThe) },
    { TRIGGER_TALK, ACTOR_WOMAN_ASKING_ABOUT_LALIVERO, CONDITION_ALWAYS, MSGNO(MsgSuhallaTheDesertIsEnvelopedInSandstorms) },
    { TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA, IF_FLAG_SET(FLAG_WEYARD_AJA_SUHALLA_RELAY), MSGNO(MsgWeyardAjaSuhallaRelayRepeat) },
    { TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA, IF_FLAG_SET(FLAG_WEYARD_LALIVERO_ORDER_REVOKED), EVENT(Suhalla_RelayAjaOrder) },
    { TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA, IF_FLAG_SET(FLAG_WEYARD_AJA_EXECUTION_WITNESSED), MSGNO(MsgWeyardExecutionSuhallaAfter) },
    { TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA, IF_FLAG_SET(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED), MSGNO(MsgWeyardExecutionSuhallaAfter) },
    { TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA, IF_FLAG_SET(FLAG_WEYARD_GATE_HERB_GIVEN), MSGNO(MsgWeyardSuhallaHerbWitness) },
    { TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA, CONDITION_ALWAYS, MSGNO(MsgSuhallaSoldiersFromTolbiWereCaughtIn) },
    { TRIGGER_TALK, ACTOR_WOMAN_BROUGHT_BY_SANDSTORMS, CONDITION_ALWAYS, EVENT(Suhalla_GiveGateDressings) },
    { TRIGGER_TALK, ACTOR_OLD_MAN_ON_DESERT_SPIRITS, CONDITION_ALWAYS, MSGNO(MsgSuhallaThisSandstormIsTheFaultOf) },
    { TRIGGER_TALK, ACTOR_OLD_WOMAN_ON_SOUTHERN_GONDOWAN, CONDITION_ALWAYS, EVENT(Suhalla_AskIfBroughtBySandstorm) },
    { TRIGGER_TALK, ACTOR_BOY_ON_TOLBI_FESTIVALS, CONDITION_ALWAYS, MSGNO(MsgSuhallaWhyAreTheSandstormsAttackingHumans) },
    { TRIGGER_TALK, ACTOR_GIRL_SANDSTORMS_INCREASED, CONDITION_ALWAYS, MSGNO(MsgSuhallaThoseSoldiersKeptMumblingAboutMonsters) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_MAN_THIS_IS_SUHALLA, CONDITION_ALWAYS, MSGNO(MsgSuhallaIBetTheseWarriorsWereBrought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_ASKING_ABOUT_LALIVERO, CONDITION_ALWAYS, MSGNO(MsgSuhallaIWonderWhyThereAreSo) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_MAN_NEVER_TRUSTING_ANGARA, IF_FLAG_SET(FLAG_WEYARD_AJA_SUHALLA_RELAY), MSGNO(MsgWeyardAjaSuhallaRelayThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_MAN_NEVER_TRUSTING_ANGARA, IF_FLAG_SET(FLAG_WEYARD_GATE_HERB_GIVEN), MSGNO(MsgWeyardSuhallaHerbWitnessThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_MAN_NEVER_TRUSTING_ANGARA, CONDITION_ALWAYS, MSGNO(MsgSuhallaTheSoldiersFromTolbiWereCollapsing) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_BROUGHT_BY_SANDSTORMS, IF_FLAG_SET(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED), MSGNO(MsgWeyardGateDressingsVillageThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_BROUGHT_BY_SANDSTORMS, CONDITION_ALWAYS, MSGNO(MsgSuhallaAfterYouGetSwallowedByA) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_MAN_ON_DESERT_SPIRITS, CONDITION_ALWAYS, MSGNO(MsgSuhallaLatelyAllTheSandstormsHaveBeen) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_WOMAN_ON_SOUTHERN_GONDOWAN, CONDITION_ALWAYS, MSGNO(MsgSuhallaIfYouFightTheStormsYoull) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_BOY_ON_TOLBI_FESTIVALS, CONDITION_ALWAYS, MSGNO(MsgSuhallaGrownUpsSayTheSandstormsAttack) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_GIRL_SANDSTORMS_INCREASED, CONDITION_ALWAYS, MSGNO(MsgSuhallaTheySayTheSoldiersWereRavaged) },
    { EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_SUHALLA_CHEST_HARD_NUT, FIND_ITEM(ITEM_HARD_NUT) },
    { EXAMINE_TRIGGER(EXAMINE_JAR), 101, FLAG_SUHALLA_JAR_LUCKY_MEDAL, FIND_ITEM(ITEM_LUCKY_MEDAL) },
    { EXAMINE_TRIGGER(EXAMINE_JAR), 102, FLAG_SUHALLA_JAR_COINS, FIND_COINS(5) },
    { PSYNERGY_ON_ACTOR(ABILITY_GROWTH), ACTOR_SPROUT, FLAG_SUHALLA_SPROUT_GROWN, EVENT(Suhalla_GrowSprout) },
    { TRIGGERS_END },
};
// clang-format on
