/// @file Lalivero, the town by Babi Lighthouse, one scene with the area name
/// Lalivero: SceneId_Lalivero. Its buildings are lalivero_interiors.c. The
/// story brings the party here twice, and Lalivero_GetActorTemplates and
/// Lalivero_GetTriggers choose the town's people and triggers for each visit by
/// FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED, set at Venus Lighthouse's aerie.
///
/// On the first visit the party comes in from the World Map with Iodem, and
/// Lalivero_WatchWoundedSoldiers plays once
/// (FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN): two of Tolbi's soldiers lie beaten in
/// the street and tell Iodem that Sheba's captors went to the ruins beneath
/// Babi Lighthouse, with Faran after them. The townsfolk talk of Sheba, and the
/// guard at the wharf lets no one by.
///
/// On the second visit the party comes back through Faran's house. Its first
/// step onto step trigger 50 plays Lalivero_IodemGivesBlackOrb
/// (FLAG_IODEM_FAREWELL_SEEN), in which Iodem comes out of the house and gives
/// the party the Black Orb that sails Babi's ship;
/// Lalivero_TalkAboutIdejimaShip adds a few lines when FLAG_SAW_SHIP_AT_IDEJIMA
/// is set. The wharf's guard then lets the party through
/// (FLAG_LALIVERO_WHARF_OPEN), step trigger 51 turns it back toward the ship,
/// and a sign and three blocked cells close the north exit.
///
/// On both visits Torch, a Mars Djinni, waits until it joins;
/// Lalivero_EnterDoor opens the door or the Sanctum's gate before the leader
/// leaves by the touched step trigger's exit into SceneId_TimberRoomsB or
/// SceneId_TimberRoomsC; the World Map lies east and west; and a jar, a
/// stone pillar and a chest hold a Water of Life, a Psy Crystal and a Warrior's
/// Helm.

#include "save_block.h"
#include "djinn_ids.h"
#include "unit/scene/lalivero.h"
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
#include "scene_tables.h"
#include "event_inline.h"
#include "ash_warp.h"
#include "ashfall_naval_pilot.h"
#include "sarah_fight.h"
#include "heart_campaign.h"
#include "field_effect.h"
#include "item_ids.h"
#include "text/msg_ids.h"
#include "ability_ids.h"
#include "actor_script.h"
#include "songs.h"
#include "flags.h"
#include "heap.h"

static void Lalivero_TalkAboutIdejimaShip(void);

/// Entrances that set up the later visit, 90 as if the party had also
/// seen the ship at Idejima (FLAG_SAW_SHIP_AT_IDEJIMA). No exit leads to them
/// and the entrance table has no row for them (the aerie's exit leads
/// into Faran's house): only the debug scene selector, which exits to any
/// entrance from 0 to 99, reaches them.
enum { ENTRANCE_FROM_AERIE = 90, ENTRANCE_FROM_AERIE_QUIETLY = 91,
       ENTRANCE_FROM_KEGARE = 92 };
enum { KEGARE_X = 392, KEGARE_Z = 312, KEGARE_RETURN_Z = 328 };

/// The placed actors, numbered in the order of
/// gLaliveroActorTemplates. gLaliveroActorTemplatesAfterLighthouse,
/// for the later visit, places the same people in the same rows, then the sign
/// and the Black Orb; its rows for Garet, Ivan and Mia take their own actor ids
/// (Event_SpawnActorTemplates).
enum LaliveroActorId {
  /// Tolbi's soldiers, lying beaten in the street on the first visit. "Uhhnn...
  /// We were taken by surprise..."; later "Ha ha! I thought they had done me in
  /// for sure, but I'm all better now."
  /// ★ Named from what the player sees: a soldier in a helmet lying in the
  /// street (its render)
  ACTOR_WEST_SOLDIER = ACTOR_FIRST_PLACED,
  /// "They were terrible! We were no match..."
  /// ★ Named from what the player sees: a second soldier lying in the street
  /// (its render)
  ACTOR_EAST_SOLDIER,
  /// A young man with brown hair who sobs for Sheba (gLalivero_CryingScript).
  /// "Ohh... They took Sheba and headed for the ruins."
  /// ★ Named from the game: "Ohh... They took"
  /// (MsgLaliveroOhhTheyTookShebaHeaded)
  ACTOR_VILLAGER_THEY_TOOK_SHEBA,
  /// A woman with fair hair. "Sheba is our only hope. If something happens to
  /// her, Lalivero is finished."; later asks whether the party is leaving
  /// Lalivero.
  /// ★ Named from the game: "is our only hope."
  /// (MsgLaliveroActorIsOurOnlyHopeIf)
  ACTOR_WOMAN_OUR_ONLY_HOPE,
  /// A man in a white turban. "This all happened because Tolbi took Sheba away
  /// from us..."
  /// ★ Named from the game: "This all happened because Tolbi took"
  /// (MsgLaliveroThisAllHappenedBecauseTolbiTook)
  ACTOR_VILLAGER_BLAMING_TOLBI,
  /// A woman in a green dress. "Faran followed Sheba. I'm sure he'll rescue
  /// her."
  /// ★ Named from the game: "I'm sure he'll rescue her."
  /// (MsgLaliveroFaranFollowedActorImSureHell)
  ACTOR_WOMAN_TRUSTING_FARAN,
  /// An old man with a cane.
  /// ★ Named from the game: "The rumbling at the ruins must have been a
  /// warning..." (MsgLaliveroTheRumblingAtTheRuinsMust)
  ACTOR_OLD_MAN_RUMBLING_WARNING,
  /// An old woman.
  /// ★ Named from the game: "There was an earthquake at the ruins before this
  /// happened." (MsgLaliveroThereWasAnEarthquakeAtThe)
  ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE,
  /// A small boy with fair hair. "If I were bigger, I would have saved Sheba
  /// myself!"
  /// ★ Named from the game: "If I were bigger, I would have saved"
  /// (MsgLaliveroIfIWereBiggerIWould)
  ACTOR_BOY_IF_I_WERE_BIGGER,
  /// A little girl with orange pigtails. "I bet Sheba can use her powers to
  /// escape them."
  /// ★ Named from the game: "can use her powers to escape them."
  /// (MsgLaliveroIBetActorCanUseHer)
  ACTOR_GIRL_SHEBAS_POWERS,
  /// A soldier who keeps the door to Babi's ship. "Babi's most precious
  /// belonging is kept here. No one may enter!"
  /// ★ Named from the game: "Babi's most precious belonging is kept here. No
  /// one may enter!" (MsgLaliveroBabisMostPreciousBelongingIsKept)
  ACTOR_WHARF_GUARD,
  /// Three plants, SPRITE_SPROUT, the sprout Growth grows at Alpine Crossing
  /// and Suhalla Gate. Here they stand in animation 3, block nothing and no
  /// trigger answers them.
  /// ★ Named from what the player sees: small green sprouts on the edges of
  /// the rooftops (its render)
  ACTOR_FIRST_PLANT,
  /// Placed off the map until needed.
  /// ★ Named from the game: "Iodem of Tolbi"
  /// (MsgLaliveroIodemOfTolbiDoesntSeemToo)
  ACTOR_IODEM = ACTOR_FIRST_PLACED + 14,
  /// Torch, a Mars Djinni, placed until it joins.
  /// ★ Named from the game: "Torch" (MsgDjinnName)
  ACTOR_TORCH,
  /// Placed after Venus Lighthouse. "No trespassing. Danger beyond this point."
  /// ★ Named from the game: "No trespassing. Danger beyond this point."
  /// (MsgLaliveroNoTrespassingDangerBeyondThisPoint)
  ACTOR_NORTH_EXIT_SIGN,
  /// The orb Iodem holds out, drawn from its item icon.
  /// ★ Named from the game: "Black Orb" (MsgItemName)
  ACTOR_BLACK_ORB,
  /// Ash Jenna's optional farewell near the wharf after Venus Lighthouse. Her
  /// own sprite (SPRITE_ASH_JENNA) is not a party member's, so her row takes
  /// the placed slot after the Black Orb (Event_SpawnActorTemplates).
  ACTOR_LALIVERO_ASH_JENNA = ACTOR_BLACK_ORB + 1,
  /// Sarah, her last fight (stage 3, level 27), waiting by the wharf until she
  /// is beaten (FLAG_DARK_SARAH_LALIVERO_FOUGHT). Placed only in the
  /// post-Venus template, in the slot after Ash Jenna's.
  ACTOR_LALIVERO_SARAH = ACTOR_BLACK_ORB + 2,
  ACTOR_KEGARE_BEFORE_VENUS = ACTOR_FIRST_PLACED + 16,
  ACTOR_KEGARE_AFTER_VENUS = ACTOR_FIRST_PLACED + 20,
  // These two slots exist only in the first-visit roster. Slot 25 is
  // reserved for the Black Orb initialization shared by both visits.
  ACTOR_WEYARD_AJA = ACTOR_FIRST_PLACED + 18,
  ACTOR_WEYARD_CAPTAIN = ACTOR_FIRST_PLACED + 19,
  ACTOR_BURGUNDY_BEFORE_VENUS = ACTOR_FIRST_PLACED + 20,
  ACTOR_BURGUNDY_AFTER_VENUS = ACTOR_FIRST_PLACED + 21,
  ACTOR_AJA_GUARD_WEST = ACTOR_FIRST_PLACED + 21,
  ACTOR_AJA_GUARD_EAST = ACTOR_FIRST_PLACED + 22,
  ACTOR_AJA_DOWNFALL = ACTOR_FIRST_PLACED + 22,
  ACTOR_DOWNFALL_GUARD_WEST = ACTOR_FIRST_PLACED + 23,
  ACTOR_DOWNFALL_GUARD_EAST = ACTOR_FIRST_PLACED + 24
};

/// The door into the Lalivero Sanctum, a gate two cells wide.
enum LaliveroMetatileBehavior { MB_LALIVERO_SANCTUM_GATE = 6 };

/// A cell of the wall along the town's south edge (MB_WALL), whose
/// attributes Lalivero_SetupMap copies onto cells the party may not cross.
enum { WALL_CELL_X = 20, WALL_CELL_Y = 23 };

/// A chest searched while facing the given way.
#define EXAMINE_CHEST_FACING(facing)                                           \
  (EXAMINE_TRIGGER(EXAMINE_CHEST) | TRIGGER_FLAG_FACING | (facing))

/// An item icon's tiles: a 16-pixel square at 4 bits a pixel.
#define ICON_TILE_BYTES (16 * 16 / 2)

/// Lalivero, either visit: talking to Torch, a Mars Djinni, makes it join the
/// party.
static void Lalivero_TalkToTorch(void) {
  Djinn_JoinParty(ACTOR_TORCH, ELEMENT_MARS, DJINNI_INDEX(DJINNI_TORCH));
}

/// Optional post-Venus showdown with Ash Jenna, the evil alternate Jenna from
/// the sprite-animation canon. Her claim to come from a destroyed world is
/// unverified. She remains dangerous and unrepentant; this is NOT a redemption
/// scene. It follows the Tolbi encounter and callbacks Isaac's Lamakan choice,
/// without changing the original ending, lighthouse or ship state.
// Draft 2 section 4: the captain's confrontation is a mandatory first-visit
// scene. Jezera's old optional crossover is retired; its message/flag IDs
// remain reserved for legacy saves. These actors are event-local only.
static struct ActorTemplate sLaliveroCaptainActors[] = {
    { ACTOR_GARET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(264), 0, PIXELS(432), FACING_WEST, TALK_FACING_KEEP, 0 },
    { ACTOR_MIA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(208), 0, PIXELS(440), FACING_NORTH, TALK_FACING_KEEP, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(240), 0, PIXELS(400), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(264), 0, PIXELS(408), FACING_WEST, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END },
};

static void Lalivero_WitnessAjaExecution(void) {
  struct Actor *captain;
  s32 i;
  if (GameFlag_Get(FLAG_WEYARD_AJA_EXECUTION_WITNESSED) ||
      GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) ||
      !Actor_GetById(ACTOR_WEYARD_AJA) || !Actor_GetById(ACTOR_WEYARD_CAPTAIN)) return;
  Event_Start();
  Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(248), PIXELS(424));
  Event_SpawnActorTemplates(sLaliveroCaptainActors, ACTOR_AJA_GUARD_WEST);
  for (i = 1; i < 4; ++i) {
    if (gFieldWork->tables[i] == sLaliveroCaptainActors) {
      gFieldWork->tables[i] = 0;
      break;
    }
  }
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  FieldCamera_MoveWithinMapBounds(PIXELS(232), -1, PIXELS(424), 1);
  FieldCamera_WaitForArrival();
  Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_WEYARD_CAPTAIN, 0);
  Actor_FaceActor(ACTOR_WEYARD_CAPTAIN, ACTOR_WEYARD_AJA, 0);
  Event_SetMessageId(MsgWeyardExecutionCaptain01);
  Event_ShowMessageAndWait(ACTOR_WEYARD_CAPTAIN | SPEAKER_WINDOW_ABOVE, 0);
  Event_SetMessageId(MsgWeyardExecutionAja01);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  Event_SetMessageId(MsgWeyardExecutionCaptain02);
  Event_ShowMessageAndWait(ACTOR_WEYARD_CAPTAIN | SPEAKER_WINDOW_ABOVE, 0);
  Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_PARTY_LEADER, 0);
  // Eventforge: docs/aja/lalivero-round179-beats.json.
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_AJA, 0);
  Actor_FaceActor(ACTOR_WEYARD_CAPTAIN, ACTOR_WEYARD_AJA, 0);
  Event_WaitFrames(12);
  if (GameFlag_Get(FLAG_WEYARD_AJA_COMMAND_WITNESSED)) {
    Event_SetMessageId(MsgWeyardExecutionIsaacKnown);
  } else {
    Event_SetMessageId(MsgWeyardExecutionIsaacUnknown);
  }
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_RIGHT, 0);
  if (GameFlag_Get(FLAG_WEYARD_AJA_SUPPLY_WITNESSED)) {
    Event_SetMessageId(MsgWeyardExecutionPalaceIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_RIGHT, 0);
    Event_SetMessageId(MsgWeyardExecutionPalaceAja);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  }
  if (GameFlag_Get(FLAG_WEYARD_AJA_ACCOUNT_RETURNED)) {
    Event_SetMessageId(MsgWeyardExecutionKalayIsaac);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_RIGHT, 0);
    Event_SetMessageId(MsgWeyardExecutionKalayAja);
    Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  }
  Event_SetMessageId(MsgWeyardExecutionAja02);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_WEYARD_CAPTAIN, 0);
  Event_SetMessageId(MsgWeyardExecutionCaptain03);
  Event_ShowMessageAndWait(ACTOR_WEYARD_CAPTAIN | SPEAKER_WINDOW_ABOVE, 0);
  Event_SetMessageId(MsgWeyardExecutionAja03);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  // Eventforge approved new exchange; existing argument is retained above.
  Event_SetMessageId(MsgWeyardCaptainSeal);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  Event_SetMessageId(MsgWeyardCaptainVoice);
  Event_ShowMessageAndWait(ACTOR_WEYARD_CAPTAIN | SPEAKER_WINDOW_ABOVE, 0);
  Event_SetMessageId(MsgWeyardCaptainDifficulty);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  // Short forward strike and the existing wounded-soldier presentation.
  Actor_SetSpeed(ACTOR_WEYARD_AJA, PIXELS(2), PIXELS(1));
  Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 208, 416);
  Event_PlaySong(SE_HEAVY_IMPACT);
  captain = Actor_GetById(ACTOR_WEYARD_CAPTAIN);
  captain->collisionFlags = 0;
  captain->priorityFlags |= ACTOR_PRIORITY_UNDERFOOT;
  captain->sprite->flags = 0;
  captain->sprite->rotation = FACING_NORTH;
  Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 216, 416);
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_AJA, 0);
  Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_LEADER_STRIDE);
  Event_WaitFrames(12);
  Actor_WalkToAndWait(ACTOR_AJA_GUARD_WEST, 232, 408);
  Actor_WalkToAndWait(ACTOR_AJA_GUARD_EAST, 232, 432);
  Actor_FaceActor(ACTOR_AJA_GUARD_WEST, ACTOR_PARTY_LEADER, 0);
  Actor_FaceActor(ACTOR_AJA_GUARD_EAST, ACTOR_PARTY_LEADER, 0);
  Event_SetMessageId(MsgWeyardCaptainGaret);
  Event_ShowMessageAndWait(ACTOR_GARET | SPEAKER_WINDOW_ABOVE, 0);
  Event_SetMessageId(MsgWeyardCaptainSoldier);
  Event_ShowMessageAndWait(ACTOR_AJA_GUARD_WEST | SPEAKER_WINDOW_ABOVE, 0);
  Actor_WalkToAndWait(ACTOR_MIA, 208, 432);
  Actor_FaceActor(ACTOR_MIA, ACTOR_WEYARD_CAPTAIN, 0);
  Event_SetMessageId(MsgWeyardCaptainMia);
  Event_ShowMessageAndWait(ACTOR_MIA | SPEAKER_WINDOW_ABOVE, 0);
  Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_STAND);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 248, 440);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 192, 440);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 192, 432);
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEYARD_CAPTAIN, 0);
  Event_SetMessageId(MsgWeyardCaptainLast);
  Event_ShowMessageAndWait(ACTOR_WEYARD_CAPTAIN | SPEAKER_WINDOW_ABOVE, 0);
  Actor_FaceActor(ACTOR_WEYARD_AJA, ACTOR_PARTY_LEADER, 0);
  Event_SetMessageId(MsgWeyardCaptainChoice);
  Event_ShowMessageAndWait(ACTOR_WEYARD_AJA | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 216, 424);
  Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 104, 424);
  Actor_SetPosition(ACTOR_WEYARD_AJA, PIXELS(-64), PIXELS(-64));
  Actor_SetPosition(ACTOR_WEYARD_CAPTAIN, PIXELS(-64), PIXELS(-64));
  Actor_ReleaseById(ACTOR_GARET);
  Actor_ReleaseById(ACTOR_MIA);
  Actor_ReleaseById(ACTOR_AJA_GUARD_WEST);
  Actor_ReleaseById(ACTOR_AJA_GUARD_EAST);
  Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(248), PIXELS(424));
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  GameFlag_Set(FLAG_WEYARD_AJA_EXECUTION_WITNESSED);
  Event_End();
}

// Legacy post-Venus saves may predate the mandatory execution scene.
// The investigation concerns the local grain requisition, not Aja's larger plans.
static void Lalivero_OrderSay(s32 actor, s32 msg) {
  Event_SetMessageId(msg);
  Event_ShowMessageAndWait(actor, 0);
}

// A witness can speak before Venus, but the written order and local
// revocation remain a post-lighthouse investigation. Never gate Sheba's pursuit.
static void Lalivero_ResidentBeforeVenus(void) {
  Event_Start();
  Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgLaliveroThisAllHappenedBecauseTolbiTook);
  if (GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) &&
      GameFlag_Get(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN) &&
      GameFlag_Get(FLAG_WEYARD_AJA_EXECUTION_WITNESSED) &&
      !GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REVOKED)) {
    if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_WITNESS)) {
      Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgWeyardLaliveroOrderWitnessRepeat);
    } else {
      Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgWeyardLaliveroEarlyGrain);
      Event_SetMessageId(MsgWeyardLaliveroEarlyGrainChoice);
      FieldMessage_ShowAtActor(ACTOR_PARTY_LEADER, 0);
      if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
        Lalivero_OrderSay(ACTOR_PARTY_LEADER, MsgWeyardLaliveroOrderAskIndependent);
        Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgWeyardLaliveroOrderWitness);
        GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_WITNESS);
      } else {
        Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgWeyardLaliveroEarlyGrainLater);
      }
    }
  }
  Event_End();
}

// A witnessed execution now resolves at Iodem's farewell. Keep the old
// investigation available to legacy saves that never saw the captain scene.
static s32 Lalivero_OrderAwaitingDownfall(void) {
  return GameFlag_Get(FLAG_WEYARD_AJA_EXECUTION_WITNESSED) &&
      !GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REVOKED) &&
      !GameFlag_Get(FLAG_IODEM_FAREWELL_SEEN);
}

static void Lalivero_WestSoldierAfterVenus(void) {
  Event_Start();
  Event_SetMessageId(MsgLaliveroHaHaIThoughtTheyHad);
  Event_ShowMessageAndWait(ACTOR_WEST_SOLDIER, 0);
  if (GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN)) {
    Event_SetMessageId(MsgWeyardExecutionSoldierAfter);
    Event_ShowMessageAndWait(ACTOR_WEST_SOLDIER, 0);
    if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REVOKED)) {
      Lalivero_OrderSay(ACTOR_WEST_SOLDIER, MsgWeyardLaliveroOrderAfter);
    } else if (Lalivero_OrderAwaitingDownfall()) {
      // Do not let the retired errand consume the mandatory scene.
    } else if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_WITNESS) &&
               GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_COPY)) {
      Lalivero_OrderSay(ACTOR_PARTY_LEADER, MsgWeyardLaliveroOrderReturn);
      Lalivero_OrderSay(ACTOR_WEST_SOLDIER, MsgWeyardLaliveroOrderRefuse);
      Lalivero_OrderSay(ACTOR_WEST_SOLDIER, MsgWeyardLaliveroOrderBeyond);
      // Cross through the actual central arch opening, not the eastern wall.
      Actor_WalkToAndWait(ACTOR_EAST_SOLDIER, 248, 376);
      Actor_WalkToAndWait(ACTOR_EAST_SOLDIER, 248, 312);
      Actor_WalkToAndWait(ACTOR_EAST_SOLDIER, 280, 312);
      Actor_FaceDirection(ACTOR_EAST_SOLDIER, FACING_NORTH, 0);
      GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_REVOKED);
    } else if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_COPY)) {
      Lalivero_OrderSay(ACTOR_WEST_SOLDIER, MsgWeyardLaliveroOrderFindWitness);
    } else if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_WITNESS)) {
      // Early testimony does not imply the soldiers have received a request.
      GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_REQUEST);
      Lalivero_OrderSay(ACTOR_WEST_SOLDIER, MsgWeyardLaliveroOrderNeedCopy);
    } else {
      // Babi's warning at Suhalla has a concrete local consequence, but
      // the copy and the independent witness are still required.
      if (!GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REQUEST) &&
          GameFlag_Get(FLAG_WEYARD_CAMPAIGN_AJA_ORDERS)) {
        Lalivero_OrderSay(ACTOR_PARTY_LEADER, MsgWeyardAjaOrderDispatchAsk);
        Lalivero_OrderSay(ACTOR_WEST_SOLDIER, MsgWeyardAjaOrderDispatchReply);
      }
      Lalivero_OrderSay(ACTOR_WEST_SOLDIER, MsgWeyardLaliveroOrderRequest);
      GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_REQUEST);
    }
  }
  Event_End();
}

#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
/* Optional relief boat proposal, separate from the ending vessel. Available once the wounded-soldier briefing is complete, before Venus.
 * Retain the post-Venus offer for older saves; the ending vessel is independent. */
static void Lalivero_OfferCoastalReliefBoat(s32 actor) {
  if (!GameFlag_Get(FLAG_COLOSSO_OVER) ||
      !GameFlag_Get(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN)) return;
  if (GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) &&
      !GameFlag_Get(FLAG_IODEM_FAREWELL_SEEN)) return;
  if (GameFlag_Get(FLAG_ASHFALL_NAVAL_OWNED)) {
    Lalivero_OrderSay(actor | SPEAKER_WINDOW_BOTTOM_BAND, MsgWeyardCoastalReliefOwned);
    /* A dispatch carried from Veylan reaches the mainland relief crew only
     * after the owned hull is moored at the mainland registered berth. */
    if (GameFlag_Get(FLAG_VEYLAN_DISPATCH_ACCEPTED) &&
        !GameFlag_Get(FLAG_VEYLAN_DISPATCH_RECEIVED) &&
        GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL) &&
        !GameFlag_Get(FLAG_ASHFALL_NAVAL_EAST_DOCK) &&
        !GameFlag_Get(FLAG_ASHFALL_NAVAL_BEACH)) {
      Lalivero_OrderSay(actor | SPEAKER_WINDOW_BOTTOM_BAND, MsgVeylanDispatchMainland);
      GameFlag_Set(FLAG_VEYLAN_DISPATCH_RECEIVED);
    } else if (GameFlag_Get(FLAG_VEYLAN_DISPATCH_ACCEPTED) &&
               GameFlag_Get(FLAG_VEYLAN_DISPATCH_RECEIVED) &&
               !GameFlag_Get(FLAG_VEYLAN_MEDICAL_LOADED) &&
               GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL) &&
               !GameFlag_Get(FLAG_ASHFALL_NAVAL_EAST_DOCK) &&
               !GameFlag_Get(FLAG_ASHFALL_NAVAL_BEACH)) {
      Event_SetMessageId(MsgVeylanMedicalMainlandOffer);
      FieldMessage_ShowAtActor(actor | SPEAKER_WINDOW_BOTTOM_BAND, 0);
      if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
        Lalivero_OrderSay(actor | SPEAKER_WINDOW_BOTTOM_BAND, MsgVeylanMedicalMainlandDecline);
      } else if (PartyInventory_HasSpace() &&
                 PartyInventory_GiveItem(ITEM_VIAL, 0) != -1) {
        GameFlag_Set(FLAG_VEYLAN_MEDICAL_LOADED);
        Lalivero_OrderSay(actor | SPEAKER_WINDOW_BOTTOM_BAND, MsgVeylanMedicalMainlandLoaded);
      } else {
        Lalivero_OrderSay(actor | SPEAKER_WINDOW_BOTTOM_BAND, MsgVeylanMedicalMainlandFull);
      }
    }
  } else if (GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL)) {
    Lalivero_OrderSay(actor, MsgWeyardCoastalReliefDirections);
  } else {
    Lalivero_OrderSay(actor, MsgWeyardCoastalReliefBoat);
    Event_SetMessageId(MsgWeyardCoastalReliefOffer);
    FieldMessage_ShowAtActor(actor, 0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
      GameFlag_Set(FLAG_ASHFALL_NAVAL_TRIAL);
      Lalivero_OrderSay(actor, MsgWeyardCoastalReliefDirections);
    } else {
      Lalivero_OrderSay(actor, MsgWeyardCoastalReliefDecline);
    }
  }
}
#endif

/* The standing wharf guard authorizes the separate relief vessel; the
 * injured soldiers and the guarded Lemurian wharf remain untouched. */
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
static void Lalivero_WharfGuardBeforeVenus(void) {
  Event_Start();
  Lalivero_OrderSay(ACTOR_WHARF_GUARD, MsgLaliveroBabisMostPreciousBelongingIsKept);
  Lalivero_OfferCoastalReliefBoat(ACTOR_WHARF_GUARD);
  Event_End();
}
#endif

static void Lalivero_EastSoldierAfterVenus(void) {
  Event_Start();
  Lalivero_OrderSay(ACTOR_EAST_SOLDIER, MsgLaliveroIWillNeverLetMyGuard);
  if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REVOKED)) {
    Lalivero_OrderSay(ACTOR_EAST_SOLDIER, MsgWeyardLaliveroOrderNewPost);
  } else if (!Lalivero_OrderAwaitingDownfall() &&
             GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REQUEST)) {
    if (!GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_COPY)) {
      Lalivero_OrderSay(ACTOR_EAST_SOLDIER, MsgWeyardLaliveroOrderCopy);
      GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_COPY);
    } else {
      Lalivero_OrderSay(ACTOR_EAST_SOLDIER, MsgWeyardLaliveroOrderCopyRepeat);
    }
  }
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
  Lalivero_OfferCoastalReliefBoat(ACTOR_EAST_SOLDIER);
#endif
  Event_End();
}

static void Lalivero_ResidentAfterVenus(void) {
  Event_Start();
  Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgLaliveroISawTheBeaconOfVenus);
  if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REVOKED)) {
    Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgWeyardLaliveroOrderResidentAfter);
  } else if (!Lalivero_OrderAwaitingDownfall() &&
             GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REQUEST)) {
    if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_WITNESS)) {
      Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgWeyardLaliveroOrderWitnessRepeat);
    } else {
      Lalivero_OrderSay(ACTOR_PARTY_LEADER,
          GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_COPY) ?
          MsgWeyardLaliveroOrderAskWitness : MsgWeyardLaliveroOrderAskIndependent);
      Lalivero_OrderSay(ACTOR_VILLAGER_BLAMING_TOLBI, MsgWeyardLaliveroOrderWitness);
      GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_WITNESS);
    }
  }
  Event_End();
}

/// Optional pre-farewell exchange only while both actors are at their normal post-Venus anchors.
/// Generated by Eventforge (tools/ashfall_devkit/scene/eventforge.py); provisional until a native run.
static void Lalivero_SarahAshExchange(void) {
  const struct Actor *ash = Actor_GetById(ACTOR_LALIVERO_ASH_JENNA);
  const struct Actor *sarah = Actor_GetById(ACTOR_LALIVERO_SARAH);
  if (GameFlag_Get(FLAG_SARAH_ASH_EXCHANGE_WITNESSED) ||
      GameFlag_Get(FLAG_DARK_SARAH_LALIVERO_FOUGHT) ||
      !GameFlag_Get(FLAG_DARK_ASH_JENNA_TOLBI) ||
      !ash || !sarah || ash->x.part.pixel != 160 || ash->z.part.pixel != 240 ||
      sarah->x.part.pixel != 176 || sarah->z.part.pixel != 216) return;
  FieldCamera_MoveWithinMapBounds(PIXELS(152), -1, PIXELS(264), 1);
  FieldCamera_WaitForArrival();
  Actor_FaceActor(ACTOR_LALIVERO_SARAH, ACTOR_LALIVERO_ASH_JENNA, 8);
  Actor_FaceActor(ACTOR_LALIVERO_ASH_JENNA, ACTOR_LALIVERO_SARAH, 8);
  Event_SetMessageId(MsgSarahAshQuestion);
  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);
  Event_ShowMessageAndWait(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);
  Event_WaitFrames(12);
  Event_SetMessageId(MsgAshSarahReply);
  Event_ShowMessageAndWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
  Event_WaitFrames(12);
  Event_SetMessageId(MsgSarahAshResolve);
  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);
  Event_ShowMessageAndWait(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);
  Event_WaitFrames(12);
  Event_SetMessageId(MsgAshSarahTaunt);
  Event_ShowMessageAndWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);
  Event_WaitFrames(12);
  Event_SetMessageId(MsgSarahAshEnd);
  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);
  Event_ShowMessageAndWait(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);
  Event_WaitFrames(12);
  Actor_FaceDirection(ACTOR_LALIVERO_SARAH, FACING_SOUTH, 0);
  Actor_FaceActor(ACTOR_LALIVERO_ASH_JENNA, ACTOR_PARTY_LEADER, 8);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  GameFlag_Set(FLAG_SARAH_ASH_EXCHANGE_WITNESSED);
}

static void Lalivero_TalkToAshJenna(void) {
  Event_Start();
  Lalivero_SarahAshExchange();
  // Eventforge: docs/ash_jenna/lalivero-round176-beats.json (caller owns wrapper).
  Actor_FaceActor(ACTOR_LALIVERO_ASH_JENNA, ACTOR_PARTY_LEADER, 0);
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_LALIVERO_ASH_JENNA, 0);
  Event_WaitFrames(12);
  // The dock decoy predates Colosso; the later false lead is independent.
  Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_ASH_DOCKS_DECOY) ?
      MsgWeyardAshCodaDockRecall : MsgDarkLaliveroAshWatch);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroIsaacFall);
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroAshSurvival);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroIsaacSearch);
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroAshSearch);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroIsaacResolve);
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  // A witnessed confrontation needs no second confession.
  Event_SetMessageId(GameFlag_Get(FLAG_DARK_ASH_GATE_FOUGHT) ?
      MsgWeyardAshCodaGateRecall : MsgDarkLaliveroAshWaiting);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  Event_SetMessageId(GameFlag_Get(FLAG_DARK_ASH_GATE_FOUGHT) ?
      MsgWeyardAshCodaGateReply : MsgDarkLaliveroIsaacWiseOne);
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroAshBelief);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroIsaacEvidence);
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroAshBurden);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroIsaacInnocents);
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroAshStrangers);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  if (GameFlag_Get(FLAG_DARK_ASH_GATE_FOUGHT)) {
    Event_SetMessageId(MsgWeyardAshIsaacMedicine);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardAshMedicineAnswer);
    Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  }
  // The barricade letter is physical evidence; never assume Isaac found it.
  if (GameFlag_Get(FLAG_WEYARD_ASH_CACHE_FOUND)) {
    Event_SetMessageId(MsgWeyardAshLetterRecall);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardAshLetterReply);
    Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  }
  // Only recall the false lead if Isaac actually witnessed it in Tolbi.
  if (GameFlag_Get(FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD)) {
    Event_SetMessageId(MsgWeyardAshLeadConsequenceIsaac);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardAshLeadConsequenceJenna);
    Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  }
  if (GameFlag_Get(FLAG_WEYARD_ASH_WARNING_DELIVERED)) {
    Event_SetMessageId(MsgWeyardAshWarningLaliveroIsaac);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardAshWarningLaliveroReply);
    Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  }
  // Giving aid is independent of challenging Ash Jenna at the gate.
  if (GameFlag_Get(FLAG_WEYARD_GATE_HERB_GIVEN)) {
    Event_SetMessageId(MsgWeyardAshReliefIsaac);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardAshReliefJenna);
    Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
    Event_SetMessageId(MsgWeyardAshReliefAnswer);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  }
  // The actual handover, not the dispatch choice or possession of cloth,
  // is the consequence Isaac can report. Preserve the two sources of aid.
  if (GameFlag_Get(FLAG_WEYARD_GATE_DRESSINGS_DELIVERED)) {
    Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_GATE_COURIER_DRESSINGS) ?
        MsgWeyardAshCourierClothIsaac : MsgWeyardAshVillageClothIsaac);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardAshClothReply);
    Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
    Event_SetMessageId(MsgWeyardAshClothResolve);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  }
  // A separate act of aid: even if Isaac never fought at the gate.
  if (GameFlag_Get(FLAG_WEYARD_GATE_PLY_AID)) {
    Event_SetMessageId(MsgWeyardAshGatePlyIsaac);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardAshGatePlyAnswer);
    Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
    Event_SetMessageId(MsgWeyardAshGatePlyResolve);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  }
  Event_SetMessageId(MsgDarkLaliveroAshJenna);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroIsaacOthers);
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroAshOwnPath);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  if (GameFlag_Get(FLAG_JEZERA_ASH_TOLBI_MET)) {
    Event_SetMessageId(MsgDarkLaliveroIsaacProof);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgJezeraAshRecall);
    Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  }
  // Eventforge: docs/ash_jenna/lalivero-choice-reveal-ending.json.
  Event_SetMessageId(MsgDarkLaliveroIsaacPromise);
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
  Event_SetMessageId(MsgDarkLaliveroAshFarewell);
  Event_ShowMessageThenWait(ACTOR_LALIVERO_ASH_JENNA | SPEAKER_WINDOW_BOTTOM_BAND, 0, 20);
  Actor_FaceDirection(ACTOR_LALIVERO_ASH_JENNA, FACING_EAST, 0);
  Event_WaitFrames(20);
  AshWarp_Out(ACTOR_LALIVERO_ASH_JENNA);
  Actor_SetPosition(ACTOR_LALIVERO_ASH_JENNA, PIXELS(-9), PIXELS(488));
  GameFlag_Set(FLAG_DARK_ASH_JENNA_LALIVERO);
  Event_End();
}

const struct SceneEntrance *Lalivero_GetEntrances(void) {
  return gLaliveroEntrances;
}

const struct SceneExitRegion *Lalivero_GetRegions(void) { return NULL; }

const u32 *Lalivero_GetExits(void) { return gLaliveroExits; }

/// The actor and trigger tables are chosen BEFORE Lalivero_Initialize runs.
/// On the first entrance back from Venus the permanent story flag may still
/// be unset; recognize the entry itself so Ash Jenna, the north exit sign,
/// and the Black Orb exist in the correct post-Venus roster from frame one.
static s32 Lalivero_IsPostVenusState(void) {
  return GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) != 0 ||
         gSaveBlock.entrance == ENTRANCE_FROM_AERIE ||
         gSaveBlock.entrance == ENTRANCE_FROM_AERIE_QUIETLY;
}

/// The townsfolk, who stand differently once the party is back from Venus.
const struct ActorTemplate *Lalivero_GetActorTemplates(void) {
  if (Lalivero_IsPostVenusState()) {
    return gLaliveroActorTemplatesAfterLighthouse;
  }
  return gLaliveroActorTemplates;
}

/// Lalivero, the first visit: the young man mourning Sheba stops sobbing to say
/// she was taken to the ruins, faces north again and goes back to sobbing.
static void Lalivero_TalkToVillagerTheyTookSheba(s32 actorId) {
  void Actor_FaceDirection();

  struct Actor *actor;

  actor = Actor_Get(actorId);
  actor->scaleX = 0x10000;
  actor = Actor_Get(actorId);
  actor->scaleY = 0x10000;
  Event_SetMessageId(MsgLaliveroOhhTheyTookShebaHeaded);
  Event_ShowMessage(actorId, 0);
  Actor_FaceDirection(actorId, FACING_NORTH, 0);
  Event_WaitFrames(20);
  Actor_SetScript(actorId, gLalivero_CryingScript);
}

/// Lalivero, after Venus Lighthouse: the woman with fair hair asks whether the
/// party is leaving Lalivero, and wishes it well either way.
static void Lalivero_WomanAsksIfLeaving(s32 actorId) {
  s32 message = MsgLaliveroLeavingLalivero;
  Event_SetMessageId(message);
  FieldMessage_ShowAtActor(actorId, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
    Event_WaitFrames(10);
    Event_SetMessageId(message + 1);
  } else {
    Event_SetMessageId(message + 2);
  }
  Event_ShowMessageAndWait(actorId, 0);
}

/// Lalivero, after Venus Lighthouse: the guard at the wharf's door ("I was
/// told to let you in if you showed up...") lets the party through and steps
/// aside (sets FLAG_LALIVERO_WHARF_OPEN).
static void Lalivero_WharfGuardLetsPartyThrough(void) {

  GameFlag_Set(FLAG_LALIVERO_WHARF_OPEN);
  Event_SetMessageId(MsgLaliveroWasToldLetInIf);
  Event_ShowMessageAndWait(ACTOR_WHARF_GUARD, 0);
  Actor_SetSpeed(ACTOR_WHARF_GUARD, 0x10000, 0x8000);
  Actor_WalkByAndWait(ACTOR_WHARF_GUARD, -16, 0);
  Actor_ArmCallback(ACTOR_WHARF_GUARD, FACING_EAST, 0);
  Event_WaitFrames(10);
}

/// The leader walks through one of Lalivero's doors. As the leader walks into a
/// doorway, the door (or the Sanctum's gate) swings open, the leader steps in
/// and the exit of the touched step trigger is taken.
static void Lalivero_EnterDoor(void) {
  s32 door = gFieldWork->stepTrigger;
  s32 x = gLaliveroDoorCells[door][0];
  s32 y = gLaliveroDoorCells[door][1];

  Actor_GetById(ACTOR_PARTY_LEADER)->motionFlags = ACTOR_FALLS;
  Sound_PlaySong(SE_DOOR_OPEN);
  if (door == MB_LALIVERO_SANCTUM_GATE) {
    MapGrid_AnimateCells(gLaliveroGateOpenSteps, (u16)x, (u16)y);
    Actor_WalkBy(ACTOR_PARTY_LEADER, 0, -16);
  } else {
    MapGrid_AnimateCells(gLaliveroDoorOpenSteps, (u16)x, (u16)y);
    Actor_CenterAndWalk(ACTOR_PARTY_LEADER, 2, -16);
  }
  Event_WaitFrames(10);
  gFieldWork->transitionFrames = 16;
  Import_EventSetExitRequest(door);
}

/// Lalivero: a doorway with no door (step triggers 8 and 11); leave by the
/// touched step trigger's exit.
static void Lalivero_EnterDoorway(void) {
  struct FieldWork *work = gFieldWork;
  s16 *trigger = (s16 *)&work->stepTrigger;
  s32 exit = *trigger;

  work->transitionFrames = 16;
  Import_EventSetExitRequest(exit);
}

/// Lalivero, the first visit, arriving from the World Map: the party and Iodem
/// find more of Tolbi's soldiers beaten in the street. Iodem asks whether they
/// fought a group of six; there were seven, the same group the soldiers had
/// been following, and one of them was Sheba, with the scholar Kraden
/// protecting her. They headed for the ruins beneath Babi Lighthouse, and
/// Faran, the master of Lalivero, followed them in. The soldiers send the party
/// on, and Iodem sets off for Babi Lighthouse.
static void Lalivero_WatchWoundedSoldiers(void) {
  struct Actor *leader;

  Event_Start();
  Event_SetMessageId(MsgLaliveroMoreTolbisSoldiersLayDefeated);
  // The party walks in from the south; the two soldiers lie on the ground.
  Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(248), PIXELS(424));
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
  Import_ActorSetAnimation(ACTOR_WEST_SOLDIER, 0);
  Import_ActorSetAnimation(ACTOR_EAST_SOLDIER, 0);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  Event_WaitFrames(20);
  // Iodem steps out from the party and looks them over.
  FieldActor_LaunchFromLeader(ACTOR_IODEM, 8, -16, FACING_NORTH);
  Actor_WaitForMoveById(ACTOR_IODEM);
  Event_WaitFrames(20);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_WINCE, 60);
  Actor_SetSpeed(ACTOR_IODEM, 0x10000, 0x8000);
  Actor_WalkByAndWait(ACTOR_IODEM, 0, -16);
  Event_WaitFrames(10);
  Actor_FaceActor(ACTOR_IODEM, ACTOR_WEST_SOLDIER, 40);
  Actor_FaceActor(ACTOR_IODEM, ACTOR_EAST_SOLDIER, 40);
  Actor_FaceActor(ACTOR_IODEM, ACTOR_WEST_SOLDIER, 40);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH, 0);
  Event_WaitFrames(30);
  Event_OpenMessage(ACTOR_IODEM, 0);
  Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0);
  Event_WaitFrames(30);
  // The soldiers know Iodem's voice: seven attackers took Sheba.
  Actor_RunRepeatedMotion(ACTOR_WEST_SOLDIER, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_WEST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_FaceActor(ACTOR_IODEM, ACTOR_WEST_SOLDIER, 30);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Import_ActorSetAnimation(ACTOR_WEST_SOLDIER, ANIM_STAND);
  Event_WaitFrames(20);
  Actor_RunRepeatedMotion(ACTOR_WEST_SOLDIER, 2);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_WEST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_EAST_SOLDIER, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_EAST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_FaceActor(ACTOR_IODEM, ACTOR_EAST_SOLDIER, 0);
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_EAST_SOLDIER, 30);
  Import_ActorSetAnimation(ACTOR_EAST_SOLDIER, ANIM_STAND);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_SMILE, 40);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_PARTY_LEADER, ANIM_NOD);
  Event_WaitFrames(20);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH, 0);
  Event_WaitFrames(30);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_EAST_SOLDIER, 2);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_EAST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_WINCE, 50);
  Actor_FaceActor(ACTOR_IODEM, ACTOR_EAST_SOLDIER, 20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_WEST_SOLDIER, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_WEST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH, 0);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_PARTY_LEADER, ANIM_NOD);
  Event_WaitFrames(20);
  Event_WaitFrames(20);
  // Iodem paces while they tell where the attackers went.
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_WINCE, 50);
  Actor_SetSpeed(ACTOR_IODEM, 0x1cccc, 0xe666);
  Actor_WalkToAndWait(ACTOR_IODEM, 256, 360);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_IODEM, FACING_EAST, 0);
  Event_WaitFrames(30);
  Actor_FaceDirection(ACTOR_IODEM, FACING_WEST, 0);
  Event_WaitFrames(30);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTH, 0);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_EAST_SOLDIER, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_EAST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 40);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTHEAST, 0);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_EAST_SOLDIER, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_EAST_SOLDIER, 0);
  Event_WaitFrames(20);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Actor_SetSpeed(ACTOR_IODEM, 0x19999, 0xcccc);
  Actor_WalkToAndWait(ACTOR_IODEM, 256, 384);
  Actor_FaceDirection(ACTOR_IODEM, FACING_EAST, 0);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_WEST_SOLDIER, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_WEST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_IODEM, FACING_WEST, 0);
  Event_WaitFrames(40);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetSpeed(ACTOR_IODEM, 0x13333, 0x9999);
  // Iodem resolves to follow; the soldiers send the party on.
  Actor_WalkByAndWait(ACTOR_IODEM, 0, 16);
  Event_WaitFrames(10);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_WINCE, 80);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_QUESTION, 80);
  Actor_FaceActor(ACTOR_IODEM, ACTOR_WEST_SOLDIER, 40);
  Actor_FaceActor(ACTOR_IODEM, ACTOR_EAST_SOLDIER, 40);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH, 0);
  Event_WaitFrames(30);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_EAST_SOLDIER, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_EAST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_IODEM, FACING_EAST, 0);
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_EAST_SOLDIER, 30);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_WEST_SOLDIER, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_WEST_SOLDIER, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_IODEM, FACING_WEST, 0);
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_WEST_SOLDIER, 70);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH, 0);
  Event_WaitFrames(40);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
  Event_WaitFrames(40);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_PARTY_LEADER, ANIM_NOD);
  Event_WaitFrames(20);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  // Cross-check the Suhalla testimony with Iodem before he rejoins.
  // The earlier soldier did not identify the attackers. Do not equate
  // the two accounts or change the original route on legacy saves.
  if (GameFlag_Get(FLAG_WEYARD_GATE_WARNING_RECORDED)) {
    Event_SetMessageId(MsgWeyardLaliveroGateReport);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgWeyardLaliveroGateIodem);
    Event_ShowMessageAndWait(ACTOR_IODEM, 0);
  }
  // Independent testimony gathered on the journey informs the search.
  // None of these reports identifies Sheba's abductors or changes the route.
  if (GameFlag_Get(FLAG_WEYARD_SARAH_PUBLIC_NOTICE)) {
    Event_SetMessageId(MsgWeyardLaliveroSearchSarah);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgWeyardLaliveroSearchSarahReply);
    Event_ShowMessageAndWait(ACTOR_IODEM, 0);
  }
  if (GameFlag_Get(FLAG_WEYARD_ASH_WARNING_DELIVERED)) {
    Event_SetMessageId(MsgWeyardLaliveroSearchAsh);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgWeyardLaliveroSearchAshReply);
    Event_ShowMessageAndWait(ACTOR_IODEM, 0);
  }
  // The miner personally confirms both faces when the shop hold clears.
  // The coated-house witness is a separate account, not a prerequisite.
  if (GameFlag_Get(FLAG_WEYARD_ALTIN_SHOP_CLEARED)) {
    Event_SetMessageId(MsgWeyardLaliveroSearchKegare);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgWeyardLaliveroSearchKegareReply);
    Event_ShowMessageAndWait(ACTOR_IODEM, 0);
  }
  // Iodem walks back into the leader.
  Actor_SetSpeed(ACTOR_IODEM, 0x13333, 0x9999);
  Import_ActorSetAnimation(ACTOR_IODEM, ANIM_WALK);
  leader = Actor_Get(ACTOR_PARTY_LEADER);
  if (leader != 0) {
    Actor_SetDestination(ACTOR_IODEM, leader->x.part.pixel,
                         leader->z.part.pixel);
  }
  Actor_WaitForMoveById(ACTOR_IODEM);
  Actor_SetPosition(ACTOR_IODEM, 0, 0);
  Event_WaitFrames(10);
  Event_End();
}

/// Draft 2 section 5: mandatory before original farewell when execution witnessed; synchronized guard arrival and collective refusal. Seal/grave props and blade pose remain outstanding.
/// Generated by Eventforge (tools/ashfall_devkit/scene/eventforge.py); provisional until a native run.
static void Lalivero_AjaDownfall(void) {
  // Existing revocation flag is the shared story consequence. Legacy saves
  // that already resolved the errand keep that resolution and never replay it.
  if (!GameFlag_Get(FLAG_WEYARD_AJA_EXECUTION_WITNESSED) ||
      GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REVOKED) ||
      GameFlag_Get(FLAG_IODEM_FAREWELL_SEEN)) return;
  Event_Start();
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 104, 376);
  FieldCamera_MoveWithinMapBounds(PIXELS(172), -1, PIXELS(368), 1);
  FieldCamera_WaitForArrival();
  Actor_SetPosition(ACTOR_AJA_DOWNFALL, PIXELS(184), PIXELS(368));
  Actor_SetPosition(ACTOR_WEST_SOLDIER, PIXELS(216), PIXELS(368));
  Actor_SetPosition(ACTOR_EAST_SOLDIER, PIXELS(216), PIXELS(392));
  Actor_SetPosition(ACTOR_VILLAGER_BLAMING_TOLBI, PIXELS(184), PIXELS(352));
  Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(120), PIXELS(376));
  Actor_SetPosition(ACTOR_GARET, PIXELS(104), PIXELS(392));
  Actor_SetPosition(ACTOR_IVAN, PIXELS(136), PIXELS(392));
  Actor_SetPosition(ACTOR_MIA, PIXELS(152), PIXELS(392));
  Actor_SetPosition(ACTOR_IODEM, PIXELS(88), PIXELS(368));
  Actor_SetPosition(ACTOR_DOWNFALL_GUARD_WEST, PIXELS(88), PIXELS(352));
  Actor_SetPosition(ACTOR_DOWNFALL_GUARD_EAST, PIXELS(88), PIXELS(384));
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_AJA_DOWNFALL, 0);
  Actor_FaceActor(ACTOR_GARET, ACTOR_AJA_DOWNFALL, 0);
  Actor_FaceActor(ACTOR_IVAN, ACTOR_AJA_DOWNFALL, 0);
  Actor_FaceActor(ACTOR_MIA, ACTOR_AJA_DOWNFALL, 0);
  Actor_FaceActor(ACTOR_WEST_SOLDIER, ACTOR_AJA_DOWNFALL, 0);
  Actor_FaceActor(ACTOR_EAST_SOLDIER, ACTOR_AJA_DOWNFALL, 0);
  Actor_FaceActor(ACTOR_AJA_DOWNFALL, ACTOR_WEST_SOLDIER, 0);
  Event_WaitFrames(24);
  Event_SetMessageId(MsgWeyardDownfallLoad);
  Event_ShowMessageAndWait(ACTOR_AJA_DOWNFALL | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  Event_WaitFrames(48);
  Event_SetMessageId(MsgWeyardDownfallOrders);
  Event_ShowMessageAndWait(ACTOR_AJA_DOWNFALL | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  Actor_FaceActor(ACTOR_WEST_SOLDIER, ACTOR_AJA_DOWNFALL, 0);
  Event_SetMessageId(MsgWeyardDownfallBuried);
  Event_ShowMessageAndWait(ACTOR_WEST_SOLDIER | SPEAKER_WINDOW_ABOVE, 0);
  Actor_FaceActor(ACTOR_EAST_SOLDIER, ACTOR_AJA_DOWNFALL, 0);
  Event_SetMessageId(MsgWeyardDownfallBors);
  Event_ShowMessageAndWait(ACTOR_EAST_SOLDIER | SPEAKER_WINDOW_ABOVE, 0);
  Event_SetMessageId(MsgWeyardDownfallWounded);
  Event_ShowMessageAndWait(ACTOR_AJA_DOWNFALL | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  Actor_FaceActor(ACTOR_VILLAGER_BLAMING_TOLBI, ACTOR_AJA_DOWNFALL, 0);
  Event_SetMessageId(MsgWeyardDownfallTable);
  Event_ShowMessageAndWait(ACTOR_VILLAGER_BLAMING_TOLBI | SPEAKER_WINDOW_ABOVE, 0);
  Actor_WalkTo(ACTOR_IODEM, 152, 368);
  Actor_WalkTo(ACTOR_DOWNFALL_GUARD_WEST, 104, 352);
  Actor_WalkTo(ACTOR_DOWNFALL_GUARD_EAST, 104, 384);
  Actor_WaitForMoveById(ACTOR_IODEM);
  Actor_WaitForMoveById(ACTOR_DOWNFALL_GUARD_WEST);
  Actor_WaitForMoveById(ACTOR_DOWNFALL_GUARD_EAST);
  Actor_FaceActor(ACTOR_AJA_DOWNFALL, ACTOR_IODEM, 0);
  Event_SetMessageId(MsgWeyardDownfallIodem);
  Event_ShowMessageAndWait(ACTOR_IODEM | SPEAKER_WINDOW_ABOVE, 0);
  Actor_FaceActor(ACTOR_AJA_DOWNFALL, ACTOR_WEST_SOLDIER, 0);
  Event_WaitFrames(12);
  Actor_FaceActor(ACTOR_AJA_DOWNFALL, ACTOR_VILLAGER_BLAMING_TOLBI, 0);
  Event_WaitFrames(12);
  Actor_FaceActor(ACTOR_AJA_DOWNFALL, ACTOR_PARTY_LEADER, 0);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 160, 376);
  Actor_WalkTo(ACTOR_WEST_SOLDIER, 208, 368);
  Actor_WalkTo(ACTOR_EAST_SOLDIER, 208, 392);
  Actor_WalkTo(ACTOR_VILLAGER_BLAMING_TOLBI, 176, 352);
  Actor_WaitForMoveById(ACTOR_WEST_SOLDIER);
  Actor_WaitForMoveById(ACTOR_EAST_SOLDIER);
  Actor_WaitForMoveById(ACTOR_VILLAGER_BLAMING_TOLBI);
  Event_WaitFrames(18);
  Actor_FaceActor(ACTOR_AJA_DOWNFALL, ACTOR_PARTY_LEADER, 0);
  Event_SetMessageId(MsgWeyardDownfallMany);
  Event_ShowMessageAndWait(ACTOR_AJA_DOWNFALL | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_RIGHT, 0);
  Event_SetMessageId(MsgWeyardDownfallSeal);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_ABOVE, 0);
  Event_WaitFrames(30);
  Event_SetMessageId(MsgWeyardDownfallLittle);
  Event_ShowMessageAndWait(ACTOR_AJA_DOWNFALL | SPEAKER_WINDOW_ABOVE | SPEAKER_PORTRAIT_LEFT, 0);
  Actor_WalkToAndWait(ACTOR_AJA_DOWNFALL, 184, 360);
  Actor_WalkToAndWait(ACTOR_AJA_DOWNFALL, 280, 360);
  Actor_SetPosition(ACTOR_AJA_DOWNFALL, PIXELS(-64), PIXELS(-64));
  Actor_FaceActor(ACTOR_GARET, ACTOR_IVAN, 0);
  Event_SetMessageId(MsgWeyardDownfallGaret);
  Event_ShowMessageAndWait(ACTOR_GARET | SPEAKER_WINDOW_ABOVE, 0);
  Actor_FaceActor(ACTOR_IVAN, ACTOR_GARET, 0);
  Event_SetMessageId(MsgWeyardDownfallIvan);
  Event_ShowMessageAndWait(ACTOR_IVAN | SPEAKER_WINDOW_ABOVE, 0);
  // Restore the original farewell's anchors and legacy east soldier post.
  Actor_SetPosition(ACTOR_WEST_SOLDIER, PIXELS(216), PIXELS(376));
  Actor_FaceDirection(ACTOR_WEST_SOLDIER, FACING_SOUTH, 0);
  Actor_SetPosition(ACTOR_EAST_SOLDIER, PIXELS(280), PIXELS(312));
  Actor_FaceDirection(ACTOR_EAST_SOLDIER, FACING_NORTH, 0);
  Actor_SetPosition(ACTOR_VILLAGER_BLAMING_TOLBI, PIXELS(304), PIXELS(200));
  Actor_FaceDirection(ACTOR_VILLAGER_BLAMING_TOLBI, FACING_SOUTH, 0);
  Actor_SetPosition(ACTOR_IODEM, PIXELS(-64), PIXELS(-64));
  Actor_SetPosition(ACTOR_DOWNFALL_GUARD_WEST, PIXELS(-64), PIXELS(-64));
  Actor_SetPosition(ACTOR_DOWNFALL_GUARD_EAST, PIXELS(-64), PIXELS(-64));
  Actor_SetPosition(ACTOR_GARET, 0, 0);
  Actor_SetPosition(ACTOR_IVAN, 0, 0);
  Actor_SetPosition(ACTOR_MIA, 0, 0);
  Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(104), PIXELS(376));
  GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_REVOKED);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  Event_End();
}

/// Lalivero, step trigger 50 after Venus Lighthouse, until Iodem has spoken
/// (FLAG_IODEM_FAREWELL_SEEN): Garet stops the leader, for Iodem asked them to
/// wait. Iodem comes out of Faran's house and tells the party that the misty
/// island they saw from the lighthouse may be Lemuria, which could save Babi's
/// life. The party promised Babi to find it, though it means first to find
/// Jenna, whom it is searching for, and Iodem gives it the Black Orb that
/// sails Babi's ship. Garet is glad to see the ocean at last.
static void Lalivero_IodemGivesBlackOrb(void) {
  struct Actor *leader;

  Lalivero_AjaDownfall();
  GameFlag_Set(FLAG_IODEM_FAREWELL_SEEN);
  Event_Start();
  Event_SetMessageId(MsgLaliveroWhereGoingIsaacIodemAsked);
  // Garet reminds the leader that Iodem asked them to wait; the answer
  // picks Mia's reply.
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 104, 376);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_EAST, 0);
  FieldActor_LaunchFromLeader(ACTOR_GARET, -32, 0, FACING_EAST);
  FieldActor_LaunchFromLeader(ACTOR_MIA, -16, 16, FACING_NORTHEAST);
  Actor_LaunchFromLeader(ACTOR_IVAN, 0, 16, FACING_NORTH);
  Actor_WaitForMoveById(ACTOR_GARET);
  Event_WaitFrames(30);
  Event_OpenMessage(ACTOR_GARET, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_WEST, 0);
  Event_WaitFrames(10);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
    Event_WaitFrames(20);
    Actor_SetAnimationAndWait(ACTOR_MIA, ANIM_SHAKE_HEAD);
    Event_WaitFrames(20);
    Event_ShowMessage(ACTOR_MIA, 0);
    gFieldWork->message += 1;
  } else {
    Event_WaitFrames(20);
    Actor_SetAnimationAndWait(ACTOR_MIA, ANIM_SHAKE_HEAD);
    Event_WaitFrames(20);
    gFieldWork->message += 1;
    Event_ShowMessage(ACTOR_MIA, 0);
  }
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_SMILE, 40);
  Event_ShowMessage(ACTOR_IVAN, 0);
  Event_WaitFrames(10);
  Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_NOD);
  Event_WaitFrames(40);
  Import_ActorSetAnimation(ACTOR_GARET, ANIM_NOD);
  Import_ActorSetAnimation(ACTOR_IVAN, ANIM_NOD);
  Actor_SetAnimationAndWait(ACTOR_MIA, ANIM_NOD);
  Event_WaitFrames(30);
  // The party lines up facing Iodem's door.
  Actor_WalkByAndWait(ACTOR_PARTY_LEADER, -16, 0);
  Actor_WalkBy(ACTOR_IVAN, 0, -16);
  Actor_WalkBy(ACTOR_MIA, 0, -8);
  Actor_WalkByAndWait(ACTOR_PARTY_LEADER, 0, -16);
  Import_ActorSetAnimation(ACTOR_MIA, ANIM_STAND);
  Import_ActorSetAnimation(ACTOR_IVAN, ANIM_STAND);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
  Actor_FaceDirection(ACTOR_GARET, FACING_NORTH, 0);
  Actor_FaceDirection(ACTOR_MIA, FACING_NORTH, 0);
  Actor_FaceDirection(ACTOR_IVAN, FACING_NORTH, 0);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH, 0);
  Event_WaitFrames(80);
  // Iodem comes out: the door opens (cells 34, 0 drawn at 4, 18) and closes
  // behind him (cells 32, 0).
  Actor_SetSpeed(ACTOR_IODEM, 0xcccc, 0x6666);
  Actor_GetById(ACTOR_IODEM)->motionFlags = ACTOR_FALLS;
  Actor_SetSpritePriority(ACTOR_IODEM, 2);
  MapGrid_CopyCellsLayered(34, 0, 1, 2, 4, 18);
  Event_PlaySong(SE_DOOR_OPEN);
  Event_WaitFrames(20);
  Actor_SetPosition(ACTOR_IODEM, PIXELS(72), PIXELS(312));
#if TBS_PATCH_2
  Actor_GetById(ACTOR_IODEM)->targetZ = ACTOR_NO_TARGET;
  Actor_SetPosition(ACTOR_IODEM, PIXELS(72), PIXELS(312));
#endif
  Event_WaitFrames(20);
#if TBS_PATCH_2
  Actor_WalkToAndWait(ACTOR_IODEM, 72, 328);
#else
  Actor_WalkByAndWait(ACTOR_IODEM, 0, 16);
#endif
  // The door shuts.
  MapGrid_CopyCellIndexRect(32, 0, 1, 2, 4, 18);
  Event_PlaySong(SE_DOOR_CLOSE);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_NOD);
  Import_ActorSetAnimation(ACTOR_GARET, ANIM_NOD);
  Import_ActorSetAnimation(ACTOR_IVAN, ANIM_NOD);
  Actor_SetAnimationAndWait(ACTOR_MIA, ANIM_NOD);
  Event_WaitFrames(40);
  Actor_WalkByAndWait(ACTOR_IODEM, 16, 0);
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH, 0);
  Event_WaitFrames(20);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_MIA, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_MIA, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_GARET, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_GARET, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_WINCE, 40);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 40);
  Event_ShowMessage(ACTOR_IVAN, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_LinkPair(ACTOR_GARET, ACTOR_PARTY_LEADER, 0);
  Actor_LinkPair(ACTOR_MIA, ACTOR_IVAN, 0);
  Event_WaitFrames(60);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
  Actor_FaceDirection(ACTOR_GARET, FACING_NORTH, 0);
  Actor_FaceDirection(ACTOR_IVAN, FACING_NORTH, 0);
  Actor_FaceDirection(ACTOR_MIA, FACING_NORTH, 0);
  Event_WaitFrames(40);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_WINCE, 40);
  Event_ShowMessage(ACTOR_MIA, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_GARET, FACING_NORTHEAST, 0);
  Event_WaitFrames(20);
  Event_OpenMessage(ACTOR_GARET, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
    Event_WaitFrames(20);
    Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_SHAKE_HEAD);
    Event_WaitFrames(20);
    Event_ShowMessage(ACTOR_IODEM, 0);
    gFieldWork->message += 1;
  } else {
    Event_WaitFrames(20);
    Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_SHAKE_HEAD);
    Event_WaitFrames(20);
    gFieldWork->message += 1;
    Event_ShowMessage(ACTOR_IODEM, 0);
  }
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_WINCE, 40);
  Event_ShowMessage(ACTOR_IVAN, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_GARET, FACING_NORTH, 0);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_LIGHT_BULB, 50);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(20);
  // Iodem takes out the Black Orb.
  Actor_SetPosition(ACTOR_BLACK_ORB, PIXELS(88), PIXELS(332));
  Event_ShowMessage(ACTOR_PARTY_LEADER, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 40);
  Actor_Jump(ACTOR_MIA, 4, 13);
  Actor_Jump(ACTOR_MIA, 4, 30);
  Event_ShowMessage(ACTOR_MIA, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IODEM, 0);
  // Arriving through the aerie, the party also talks about the ship they saw
  // at Idejima.
  if (GameFlag_Get(FLAG_SAW_SHIP_AT_IDEJIMA) != 0) {
    Lalivero_TalkAboutIdejimaShip();
  }
  Event_SetMessageId(MsgLaliveroBabiToldMeShipAncients);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 40);
  Event_ShowMessage(ACTOR_GARET, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(20);
  Actor_SetAnimationAndWait(ACTOR_IVAN, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IVAN, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  // He holds the orb out, the leader takes it, and he steps back.
  Actor_SetSpeed(ACTOR_BLACK_ORB, 0xcccc, 0x6666);
  Actor_SetDestinationOffset(ACTOR_BLACK_ORB, 0, 16);
  Actor_WalkByAndWait(ACTOR_IODEM, 0, 16);
  Event_WaitFrames(30);
  Actor_SetPosition(ACTOR_BLACK_ORB, 0, 0);
  gFieldWork->message += 1;
  PartyInventory_GiveItem(ITEM_BLACK_ORB, 0);
  Event_WaitFrames(10);
  Actor_Get(ACTOR_IODEM)->steeringFlags &= ~ACTOR_FACES_MOTION;
  Actor_WalkByAndWait(ACTOR_IODEM, 0, -16);
  Actor_Get(ACTOR_IODEM)->steeringFlags |= ACTOR_FACES_MOTION;
  Actor_FaceDirection(ACTOR_IODEM, FACING_SOUTH + 0x100, 0);
  Event_WaitFrames(30);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_IODEM, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 40);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(20);
  Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_NOD);
  Import_ActorSetAnimation(ACTOR_GARET, ANIM_NOD);
  Import_ActorSetAnimation(ACTOR_IVAN, ANIM_NOD);
  Actor_SetAnimationAndWait(ACTOR_MIA, ANIM_NOD);
  Event_WaitFrames(50);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);
  Event_WaitFrames(30);
  // Iodem goes back inside.
  Actor_WalkByAndWait(ACTOR_IODEM, -16, 0);
  Actor_FaceDirection(ACTOR_IODEM, FACING_NORTH, 0);
  Event_WaitFrames(20);
  MapGrid_CopyCellsLayered(34, 0, 1, 2, 4, 18);
  Event_PlaySong(SE_DOOR_OPEN);
  Event_WaitFrames(10);
  Actor_WalkByAndWait(ACTOR_IODEM, 0, -16);
  Actor_SetPosition(ACTOR_IODEM, 0, 0);
  Event_WaitFrames(10);
  // The door shuts.
  MapGrid_CopyCellIndexRect(32, 0, 1, 2, 4, 18);
  Event_PlaySong(SE_DOOR_CLOSE);
  Event_WaitFrames(50);
  // The others are eager to sail, then walk back into the leader.
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_SOUTH, 0);
  Actor_FaceActor(ACTOR_GARET, ACTOR_PARTY_LEADER, 0);
  Actor_FaceActor(ACTOR_IVAN, ACTOR_PARTY_LEADER, 0);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_GARET, 0);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_MIA, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_MIA, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IVAN, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IVAN, 0);
  Event_WaitFrames(10);
  // Only Isaac knows the exact words from the optional Ash Jenna encounter.
  if (GameFlag_Get(FLAG_DARK_ASH_JENNA_LALIVERO)) {
    Event_SetMessageId(MsgWeyardFarewellAshQuestion);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardFarewellGaretAnswer);
    Event_ShowMessageThenWait(ACTOR_GARET, 0, 20);
    Event_SetMessageId(MsgWeyardFarewellIsaacTrust);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
    Event_SetMessageId(MsgWeyardFarewellGaretPromise);
    Event_ShowMessageThenWait(ACTOR_GARET, 0, 20);
  }
  Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_NOD);
  Event_WaitFrames(40);
  Import_ActorSetAnimation(ACTOR_GARET, ANIM_NOD);
  Import_ActorSetAnimation(ACTOR_IVAN, ANIM_NOD);
  Actor_SetAnimationAndWait(ACTOR_MIA, ANIM_NOD);
  Event_WaitFrames(30);
  Actor_SetSpeed(ACTOR_GARET, 0x13333, 0x9999);
  Actor_SetSpeed(ACTOR_MIA, 0x13333, 0x9999);
  Actor_SetSpeed(ACTOR_IVAN, 0x13333, 0x9999);
  Import_ActorSetAnimation(ACTOR_GARET, ANIM_WALK);
  leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (leader != 0) {
    Actor_SetDestination(ACTOR_GARET, leader->x.part.pixel,
                         leader->z.part.pixel);
  }
  Actor_WaitForMoveById(ACTOR_GARET);
  Actor_SetPosition(ACTOR_GARET, 0, 0);
  Import_ActorSetAnimation(ACTOR_MIA, ANIM_WALK);
  leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (leader != 0) {
    Actor_SetDestination(ACTOR_MIA, leader->x.part.pixel, leader->z.part.pixel);
  }
  Actor_WaitForMoveById(ACTOR_MIA);
  Actor_SetPosition(ACTOR_MIA, 0, 0);
  Import_ActorSetAnimation(ACTOR_IVAN, ANIM_WALK);
  leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (leader != 0) {
    Actor_SetDestination(ACTOR_IVAN, leader->x.part.pixel,
                         leader->z.part.pixel);
  }
  Actor_WaitForMoveById(ACTOR_IVAN);
  Actor_SetPosition(ACTOR_IVAN, 0, 0);
  Event_WaitFrames(10);
  Event_End();
}

/// The ship the party saw at Idejima was not Babi's, which is here in
/// Lalivero, but, Garet guesses, Saturos's.
static void Lalivero_TalkAboutIdejimaShip(void) {
  Event_SetMessageId(MsgLaliveroThoughtShipWeSawAt);
  Event_WaitFrames(20);
  Actor_RunRepeatedMotion(ACTOR_IODEM, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_SHAKE_HEAD);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_ShowEmote(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_ShowEmote(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_ShowEmote(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 55);
  Event_WaitFrames(10);
  Actor_RunRepeatedMotion(ACTOR_GARET, 2);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_GARET, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_SHAKE_HEAD);
  Event_WaitFrames(20);
  Event_ShowMessage(ACTOR_IODEM, 0);
  Event_WaitFrames(10);
  Actor_ShowEmote(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_WINCE, 40);
  Event_ShowMessage(ACTOR_MIA, 0);
  Event_WaitFrames(10);
  Actor_SetAnimationAndWait(ACTOR_GARET, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_GARET, 0);
  Event_WaitFrames(10);
  Actor_FaceDirection(ACTOR_IVAN, FACING_WEST, 0);
  Event_WaitFrames(65);
  Actor_FaceDirection(ACTOR_IVAN, FACING_NORTH, 0);
  Event_WaitFrames(40);
  Actor_SetAnimationAndWait(ACTOR_IVAN, ANIM_NOD);
  Event_WaitFrames(30);
  Event_ShowMessage(ACTOR_IVAN, 0);
}

/// Lalivero, step trigger 51 after Venus Lighthouse: Garet turns the leader
/// back toward Babi's ship and the wharf the guard was keeping.
static void Lalivero_TurnBackToTheShip(void) {
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
  if (GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) &&
      GameFlag_Get(FLAG_IODEM_FAREWELL_SEEN) &&
      GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL)) return;
#endif
  Event_Start();
  Event_SetMessageId(MsgLaliveroWhereGoingArentWeTaking);
  Event_ShowMessage(ACTOR_GARET, 0);
  Actor_WalkByAndWait(ACTOR_PARTY_LEADER, 0, -16);
  Event_End();
}

/// What the party can talk to, touch and search, which changes once they are
/// back from Venus Lighthouse.
const struct Trigger *Lalivero_GetTriggers(void) {
  if (Lalivero_IsPostVenusState()) {
    return gLaliveroTriggersAfterLighthouse;
  }
  return gLaliveroTriggers;
}

/// Sarah in Lalivero, her last fight (stage 3, level 27): a battle Isaac can
/// pick or leave. A defeat comes back here and she waits.
/* Local relief and Kalay's registry can be established in either order.
 * Only a witnessed resident handover authorizes Isaac to carry the list. */
/* Complete the return delivery even if Sarah has already departed. */
static void Lalivero_SarahOilReceipt(void) {
  if (!GameFlag_Get(FLAG_WEYARD_SARAH_RELIEF_DELIVERED) ||
      !GameFlag_Get(FLAG_WEYARD_SARAH_LALIVERO_RELIEF) ||
      !GameFlag_Get(FLAG_WEYARD_SARAH_OIL_CARRIED)) return;
  if (GameFlag_Get(FLAG_WEYARD_SARAH_OIL_DELIVERED)) {
    Event_SetMessageId(MsgWeyardSarahOilRepeat);
  } else {
    Event_SetMessageId(MsgWeyardSarahOilReceipt);
    GameFlag_Set(FLAG_WEYARD_SARAH_OIL_DELIVERED);
  }
  Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
}

/* A separate resident's thanks for the completed shore-watch delivery.
 * Do not consume the reward flag if the inventory is full. */
static void Lalivero_SarahShoreReward(void) {
  Event_Start();
  Event_SetMessageId(MsgLaliveroICantBelieveYouEscapedVenus);
  Event_ShowMessageAndWait(ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE, 0);
  if (GameFlag_Get(FLAG_WEYARD_SARAH_OIL_DELIVERED) &&
      GameFlag_Get(FLAG_WEYARD_SARAH_LALIVERO_RELIEF) &&
      GameFlag_Get(FLAG_WEYARD_SARAH_RELIEF_DELIVERED) &&
      GameFlag_Get(FLAG_WEYARD_SARAH_OIL_CARRIED)) {
    if (GameFlag_Get(FLAG_WEYARD_SARAH_SHORE_REWARD)) {
      Event_SetMessageId(MsgSarahShoreRewardRepeat);
    } else if (PartyInventory_GiveItem(ITEM_WATER_OF_LIFE, 0) != -1) {
      GameFlag_Set(FLAG_WEYARD_SARAH_SHORE_REWARD);
      Event_SetMessageId(MsgSarahShoreRewardGiven);
    } else {
      Event_SetMessageId(MsgSarahShoreRewardFull);
    }
    Event_ShowMessageAndWait(ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE, 0);
  }
  Event_End();
}

static void Lalivero_SarahReliefHandover(void) {
  if (!GameFlag_Get(FLAG_WEYARD_SARAH_KALAY_NOTICE) ||
      !GameFlag_Get(FLAG_WEYARD_SARAH_LALIVERO_RELIEF) ||
      GameFlag_Get(FLAG_WEYARD_SARAH_RELIEF_CARRIED) ||
      GameFlag_Get(FLAG_WEYARD_SARAH_RELIEF_DELIVERED)) return;
  Event_SetMessageId(MsgWeyardSarahReliefNamesAfterDeparture);
  Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
  Event_SetMessageId(MsgWeyardSarahLaliveroNamesAccept);
  Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
  GameFlag_Set(FLAG_WEYARD_SARAH_RELIEF_CARRIED);
}

static void Lalivero_WomanAfterVenus(void) {
  Event_Start();
  Event_SetMessageId(MsgLaliveroTheExplosionInTheVenusRuins);
  Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
  Event_SetMessageId(MsgWeyardSarahSearchBoatsWitness);
  Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
  // The post-Venus roster places Sarah nearby. This action needs no battle.
  if (!GameFlag_Get(FLAG_WEYARD_SARAH_LALIVERO_RELIEF) &&
      !GameFlag_Get(FLAG_DARK_SARAH_LALIVERO_FOUGHT) &&
      Actor_GetById(ACTOR_LALIVERO_SARAH)) {
    Actor_FaceActor(ACTOR_WOMAN_TRUSTING_FARAN, ACTOR_LALIVERO_SARAH, 0);
    Actor_FaceActor(ACTOR_LALIVERO_SARAH, ACTOR_WOMAN_TRUSTING_FARAN, 0);
    Event_SetMessageId(MsgWeyardSarahLaliveroAsk);
    Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
    // Cut to Sarah for her reply, then return to the resident and leader.
    // The wider separation at her new safe standing point would otherwise
    // put her behind the top message window. No actors are moved here.
    FieldCamera_MoveTo(PIXELS(176), 0, PIXELS(224), 0);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT,
               MsgWeyardSarahLaliveroGive);
    if (GameFlag_Get(FLAG_WEYARD_SARAH_KALAY_NOTICE)) {
      SARAH_SAYS(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT,
                 MsgWeyardSarahLaliveroSendNames);
    }
    FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgWeyardSarahLaliveroAccept);
    Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
    GameFlag_Set(FLAG_WEYARD_SARAH_LALIVERO_RELIEF);
    Actor_FaceDirection(ACTOR_LALIVERO_SARAH, FACING_SOUTH, 0);
    Actor_FaceActor(ACTOR_WOMAN_TRUSTING_FARAN, ACTOR_PARTY_LEADER, 0);
  } else if (GameFlag_Get(FLAG_WEYARD_SARAH_LALIVERO_RELIEF)) {
    // Sarah arranged the relief before departing, even if Isaac never
    // witnessed the exchange. Never address the removed Sarah actor.
    Event_SetMessageId(MsgWeyardSarahLaliveroRepeat);
    Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
  } else if (GameFlag_Get(FLAG_DARK_SARAH_LALIVERO_FOUGHT)) {
    Event_SetMessageId(MsgWeyardSarahReliefAfterDeparture);
    Event_ShowMessageAndWait(ACTOR_WOMAN_TRUSTING_FARAN, 0);
    GameFlag_Set(FLAG_WEYARD_SARAH_LALIVERO_RELIEF);
  }
  Lalivero_SarahReliefHandover();
  Lalivero_SarahOilReceipt();
  Event_End();
}

// The brothers' request in Kalay is fulfilled before the optional spar.
// The reunion must have been witnessed; a registry entry alone is not enough.
/* Stage only the optional rivalry, not the resident handover above or other
 * Lalivero scenes. The south approach no longer stands under the palm. */
static void Lalivero_SarahFrame(void) {
  const struct Actor *leader = Actor_Get(ACTOR_PARTY_LEADER);
  s32 z = leader->z.part.pixel + 16;
  s32 minimum = leader->z.part.pixel >= 208 ? 248 : 232;
  if (z < minimum) z = minimum;
  FieldCamera_MoveTo(PIXELS(176), 0, PIXELS(z), 0);
}
#undef SARAH_SCENE_SPEAKER_FLAGS
#undef SARAH_SCENE_FRAME
#define SARAH_SCENE_SPEAKER_FLAGS (SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT)
#define SARAH_SCENE_FRAME() Lalivero_SarahFrame()

static void Lalivero_SarahReunionReport(void) {
  if (!GameFlag_Get(FLAG_WEYARD_SARAH_TRAVELER_REUNITED) ||
      GameFlag_Get(FLAG_WEYARD_SARAH_REUNION_REPORTED)) return;
  SARAH_ISAAC_SAYS(MsgWeyardSarahReunionReportIsaac);
  SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahReunionReportQuestion);
  SARAH_ISAAC_SAYS(MsgWeyardSarahReunionReportAnswer);
  SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahReunionReportSarah);
  GameFlag_Set(FLAG_WEYARD_SARAH_REUNION_REPORTED);
}

/* The anonymous archive report is independent of the Mournhollow cargo lead.
 * No household names, identities or conclusions about Sheba are shared. */
static void Lalivero_SarahGaolReport(void) {
  if (!GameFlag_Get(FLAG_GAOL_REPORT_SHARED) ||
      GameFlag_Get(FLAG_WEYARD_SARAH_GAOL_SHARED)) return;
  SARAH_ISAAC_SAYS(MsgWeyardSarahGaolReportIsaac);
  SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahGaolReportSarah);
  SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahGaolReportPlan);
  GameFlag_Set(FLAG_WEYARD_SARAH_GAOL_SHARED);
}

/* The last meeting still accepts newly earned evidence. A strap first
 * reported here has not already been investigated by Sarah. */
static void Lalivero_SarahLamakanReports(void) {
  if (GameFlag_Get(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_TRACKS_SHARED)) {
    SARAH_ISAAC_SAYS(MsgWeyardSarahTracksIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahTracksLateReply);
    GameFlag_Set(FLAG_WEYARD_SARAH_TRACKS_SHARED);
  }
  if (GameFlag_Get(FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED) &&
      GameFlag_Get(FLAG_LAMAKAN_UPPER_TRACE_RECORDED) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED)) {
    SARAH_ISAAC_SAYS(MsgWeyardSarahUpperTrace);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahStrapLateReply);
    GameFlag_Set(FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED);
    /* This is the final meeting: record the alternative disposition of
     * the clue, not the earlier caravan interviews. */
    GameFlag_Set(FLAG_WEYARD_SARAH_UPPER_TRACE_FOLLOWUP);
  }
}

static void Lalivero_SarahWatchPayoff(void) {
  // Earlier relay only: a late first report below cannot claim an answer.
  // Eventforge: docs/sarah/lalivero-road-watch-round185.json.
  if (GameFlag_Get(FLAG_WEYARD_SARAH_XIAN_WATCH) &&
      GameFlag_Get(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED)) {
    Actor_FaceActor(ACTOR_LALIVERO_SARAH, ACTOR_PARTY_LEADER, 0);
    Event_WaitFrames(8);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgSarahXianWatchPayoff);
    Event_WaitFrames(8);
    SARAH_ISAAC_SAYS(MsgSarahXianWatchPayoffIsaac);
    Event_WaitFrames(8);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgSarahXianWatchPayoffReply);
  }
}

/// Optional witnessed exchange follow-up, after Sarah's greeting; caller owns event wrapper.
/// Generated by Eventforge (tools/ashfall_devkit/scene/eventforge.py); provisional until a native run.
static void Lalivero_SarahAshFollowup(void) {
  if (!GameFlag_Get(FLAG_SARAH_ASH_EXCHANGE_WITNESSED) ||
      GameFlag_Get(FLAG_SARAH_ASH_FOLLOWUP_DONE)) return;
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_LALIVERO_SARAH, 8);
  Actor_FaceActor(ACTOR_LALIVERO_SARAH, ACTOR_PARTY_LEADER, 8);
  Event_SetMessageId(MsgSarahAshFollowupIsaac);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Event_WaitFrames(8);
  Event_SetMessageId(MsgSarahAshFollowupSarah);
  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);
  Event_ShowMessageAndWait(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);
  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);
  GameFlag_Set(FLAG_SARAH_ASH_FOLLOWUP_DONE);
}

static void Lalivero_TalkToSarah(void) {
  s32 returning = GameFlag_Get(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED);
  Event_Start();
  SARAH_SCENE_FRAME();
  // Late delivery remains possible if Isaac already sparred in Tolbi.
  if (GameFlag_Get(FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED) &&
      GameFlag_Get(FLAG_WEYARD_SARAH_ROUTE_RELAY_TAKEN) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_ROUTE_RELAY_DELIVERED)) {
    SARAH_ISAAC_SAYS(MsgWeyardSarahRouteReport);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahRouteResponse);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahRoutePlan);
    GameFlag_Set(FLAG_WEYARD_SARAH_ROUTE_RELAY_DELIVERED);
  }
  // Keep the investigation open when the player returns after declining.
  if (!returning) {
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgDarkSarahLaliveroGreet);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahLaliveroHome);
  } else {
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahLaliveroReturn);
  }
  Lalivero_SarahAshFollowup();
  /* The party only knows what it witnessed at Venus, not either fate.
   * Share the account once; older saves can still tell Sarah on return. */
  if (GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED)) {
    SARAH_ISAAC_SAYS(MsgWeyardSarahVenusFallReport);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahVenusFallReply);
    SARAH_ISAAC_SAYS(MsgWeyardSarahFelixWitness);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahFelixReply);
    if (GameFlag_Get(FLAG_SARAH_EMPYROR_TOLBI_MET)) {
      SARAH_ISAAC_SAYS(MsgSarahEmpyrorRecallIsaac);
      SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgSarahEmpyrorRecallSarah);
    }
    if (GameFlag_Get(FLAG_WEYARD_SHEBA_REQUEST_SHARED))
      SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahShebaFallPromise);
    Lalivero_SarahWatchPayoff();
    GameFlag_Set(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED);
  }
  if (!returning)
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahSearchBoats);
  if (GameFlag_Get(FLAG_WEYARD_SHEBA_REQUEST_TAKEN) &&
      !GameFlag_Get(FLAG_WEYARD_SHEBA_REQUEST_SHARED)) {
    SARAH_ISAAC_SAYS(MsgWeyardSarahShebaRequestLate);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahShebaPromiseLate);
    GameFlag_Set(FLAG_WEYARD_SHEBA_REQUEST_SHARED);
  }
  Lalivero_SarahReunionReport();
  if (GameFlag_Get(FLAG_WEYARD_SARAH_XIAN_WATCH) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED)) {
    SARAH_ISAAC_SAYS(MsgSarahXianRelayIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgSarahXianRelayAnswer);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgSarahXianRelayPlan);
    GameFlag_Set(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED);
  }
  Lalivero_SarahGaolReport();
  Lalivero_SarahLamakanReports();
  if (GameFlag_Get(FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_UPPER_TRACE_FOLLOWUP)) {
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahStrapFollowup);
    SARAH_ISAAC_SAYS(MsgWeyardSarahStrapIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahStrapReply);
    GameFlag_Set(FLAG_WEYARD_SARAH_UPPER_TRACE_FOLLOWUP);
  }
  if (GameFlag_Get(FLAG_WEYARD_MOGALL_RECORD_READ) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_MOGALL_SHARED)) {
    SARAH_ISAAC_SAYS(MsgWeyardMogallRecordSarahIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardMogallRecordSarahReply);
    GameFlag_Set(FLAG_WEYARD_SARAH_MOGALL_SHARED);
  }
  /* Rescue may be earned after the record was reported. */
  if (GameFlag_Get(FLAG_WEYARD_MOGALL_RECORD_READ) &&
      GameFlag_Get(FLAG_WEYARD_MOGALL_RESCUE_DONE) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_RESCUE_SHARED)) {
    SARAH_ISAAC_SAYS(MsgWeyardMogallRescueSarahIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardMogallRescueSarahReply);
    GameFlag_Set(FLAG_WEYARD_SARAH_RESCUE_SHARED);
  }
  /* A missed Kalay contact must not close the earned escort investigation. */
  if (GameFlag_Get(FLAG_WEYARD_MOGALL_ESCORT_DONE) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_ESCORT_SHARED)) {
    SARAH_ISAAC_SAYS(MsgSarahEscortIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgSarahEscortLateReply);
    GameFlag_Set(FLAG_WEYARD_SARAH_ESCORT_SHARED);
  }
  if (GameFlag_Get(FLAG_MOURNHOLLOW_CLERK_COMPARED) &&
      !GameFlag_Get(FLAG_WEYARD_SARAH_MOURNHOLLOW_SHARED)) {
    SARAH_ISAAC_SAYS(MsgWeyardSarahMournhollowIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahMournhollowReply);
    GameFlag_Set(FLAG_WEYARD_SARAH_MOURNHOLLOW_SHARED);
  }
  if (GameFlag_Get(FLAG_WEYARD_SARAH_PUBLIC_NOTICE)) {
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahBoatNotice);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahBoatReply);
    if (GameFlag_Get(FLAG_WEYARD_KALAY_LIST_PRIVACY))
      SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahPrivateNotices);
  }
  if (GameFlag_Get(FLAG_WEYARD_SARAH_LALIVERO_RELIEF)) {
    SARAH_ISAAC_SAYS(MsgWeyardSarahReliefIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahReliefAnswer);
  }
  if (!returning) {
    SARAH_ISAAC_SAYS(MsgDarkSarahLaliveroIsaac);
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgDarkSarahLaliveroChallenge);
  } else {
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahLaliveroRetrySpar);
  }
  Event_SetMessageId(MsgWeyardSarahSparChoice);
  FieldMessage_ShowAtActor(ACTOR_LALIVERO_SARAH | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahLaliveroDefer);
    Event_End();
    return;
  }
  SARAH_START_BATTLE(3, SceneId_Lalivero);
  Event_End();
}

static s32 Lalivero_KegareActor(void) {
  return GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED)
      ? ACTOR_KEGARE_AFTER_VENUS : ACTOR_KEGARE_BEFORE_VENUS;
}

// No actor is moved or spawned. Require proximity and a common ground layer.
static s32 Lalivero_KegareNear(const struct Actor *a, const struct Actor *b) {
  s32 dx, dz;
  if (!a || !b || a->layer != b->layer || a->groundHeight != b->groundHeight)
    return 0;
  dx = a->x.part.pixel - b->x.part.pixel;
  dz = a->z.part.pixel - b->z.part.pixel;
  return dx >= -72 && dx <= 72 && dz >= -48 && dz <= 48;
}

// Stage the actual party Mia, not a second NPC impersonating her. Only the
// checked flat street approaches are supported; elsewhere keep the original
// portrait-only dialogue. The later town already has a parked party actor.
static struct ActorTemplate sLaliveroKegareMiaTemplates[] = {
    { ACTOR_MIA, IF_FLAG_SET(FLAG_IN_PARTY(MIA)), MOVEMENT_TYPE_STAND,
      0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END },
};

static s32 Lalivero_KegareMiaLaneClear(s32 actor, s32 x, s32 z) {
  s32 i;
  for (i = ACTOR_FIRST_PLACED; i <= ACTOR_LAST_ID; ++i) {
    struct Actor *other = Actor_GetById(i);
    if (i != actor && other && other->collisionFlags && other->layer == 0) {
      s32 dx = other->x.part.pixel - x;
      s32 dz = other->z.part.pixel - z;
      if (dx >= -16 && dx <= 16 && dz >= -16 && dz <= 16)
        return 0;
    }
  }
  return 1;
}

static s32 Lalivero_StageKegareMia(s32 actor) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  struct Actor *doubleActor = Actor_GetById(actor);
  struct Actor *mia = Actor_GetById(ACTOR_MIA);
  s32 x, z, i, staged;
  if (!GameFlag_Get(FLAG_IN_PARTY(MIA)) ||
      gSaveBlock.leaderActorId != ACTOR_PARTY_LEADER || !leader || !doubleActor ||
      leader->layer != 0 || doubleActor->layer != 0 ||
      leader->groundHeight != doubleActor->groundHeight ||
      doubleActor->x.part.pixel != KEGARE_X || doubleActor->z.part.pixel != KEGARE_Z ||
      leader->x.part.pixel < 384 || leader->x.part.pixel > 400)
    return 0;
  if (leader->z.part.pixel >= 320 && leader->z.part.pixel <= 344)
    z = 328;
  else if (leader->z.part.pixel >= 288 && leader->z.part.pixel <= 304)
    z = 296;
  else
    return 0;
  // Avoid moving a party actor already used by another event.
  if (mia && (mia->x.fixed != 0 || mia->z.fixed != 0 || !mia->sprite)) return 0;
  x = leader->x.part.pixel <= KEGARE_X ? 408 : 376;
  if (z == 328 && leader->x.part.pixel <= KEGARE_X &&
      Lalivero_KegareMiaLaneClear(actor, 424, z)) x = 424;
  if (!Lalivero_KegareMiaLaneClear(actor, x, z)) return 0;
  staged = mia ? 2 : 1;
  if (!mia) {
    Event_CallWithLastActiveActorId(sLaliveroKegareMiaTemplates);
    // The temporary actor is owned by this event, not by later Psynergy
    // respawns. Keep the scene's other template registrations unchanged.
    for (i = 1; i < 4; ++i) {
      if (gFieldWork->tables[i] == sLaliveroKegareMiaTemplates) {
        gFieldWork->tables[i] = 0;
        break;
      }
    }
    mia = Actor_GetById(ACTOR_MIA);
    if (!mia || !mia->sprite) {
      if (mia) Actor_ReleaseById(ACTOR_MIA);
      return 0;
    }
  }
  Actor_SetPosition(ACTOR_MIA, leader->x.fixed, leader->z.fixed);
  Actor_SetSpeed(ACTOR_MIA, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkToAndWait(ACTOR_MIA, x, z);
  Actor_FaceActor(ACTOR_MIA, actor, 0);
  Actor_FaceActor(actor, ACTOR_MIA, 0);
  Event_WaitFrames(12);
  return staged;
}

static void Lalivero_UnstageKegareMia(s32 staged) {
  struct Actor *leader;
  if (!staged) return;
  leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (leader)
    Actor_WalkToAndWait(ACTOR_MIA, leader->x.part.pixel, leader->z.part.pixel);
  if (staged == 1)
    Actor_ReleaseById(ACTOR_MIA);
  else
    Actor_SetPosition(ACTOR_MIA, 0, 0);
}

// Optional conversation, separate from the battle and its aftermath.
static void Lalivero_OldManAfterVenus(void) {
  s32 actor = ACTOR_KEGARE_AFTER_VENUS;
  struct Actor *doubleActor = Actor_GetById(actor);
  struct Actor *man = Actor_GetById(ACTOR_OLD_MAN_RUMBLING_WARNING);
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  Event_Start();
  Event_SetMessageId(MsgLaliveroThePeninsulaBehindVenusLighthouseIs);
  Event_ShowMessageAndWait(ACTOR_OLD_MAN_RUMBLING_WARNING, 0);
  if (GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)) {
    if (GameFlag_Get(FLAG_WEYARD_KEGARE_NAME_SHARED)) {
      Event_SetMessageId(MsgWeyardKegareNameRemembered);
      Event_ShowMessageAndWait(ACTOR_OLD_MAN_RUMBLING_WARNING, 0);
    } else {
      Event_SetMessageId(GameFlag_Get(FLAG_DARK_KEGARE_WON)
          ? MsgWeyardKegareTrustAfterWin : MsgWeyardKegareTrustRepeat);
      Event_ShowMessageAndWait(ACTOR_OLD_MAN_RUMBLING_WARNING, 0);
      if (GameFlag_Get(FLAG_DARK_KEGARE_WON) &&
          GameFlag_Get(FLAG_MIA_JOINED_PARTY) &&
          GameFlag_Get(FLAG_IN_PARTY(MIA))) {
        Event_SetMessageId(MsgWeyardKegareNameMia);
        Event_ShowMessageAndWait(ACTOR_MIA, 0);
        Event_SetMessageId(MsgWeyardKegareNameMan);
        Event_ShowMessageAndWait(ACTOR_OLD_MAN_RUMBLING_WARNING, 0);
        GameFlag_Set(FLAG_WEYARD_KEGARE_NAME_SHARED);
      }
    }
  } else if (GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) &&
             GameFlag_Get(FLAG_COLOSSO_OVER) &&
             GameFlag_Get(FLAG_MIA_JOINED_PARTY) &&
             GameFlag_Get(FLAG_IN_PARTY(MIA)) &&
             GameFlag_Get(FLAG_IN_PARTY(IVAN)) &&
             !GameFlag_Get(FLAG_DARK_KEGARE_MET) &&
             !GameFlag_Get(FLAG_DARK_KEGARE_BEATEN) &&
             !GameFlag_Get(FLAG_DARK_KEGARE_PENDING) &&
             !GameFlag_Get(FLAG_DARK_KEGARE_WON) &&
             Lalivero_KegareNear(doubleActor, man) &&
             Lalivero_KegareNear(doubleActor, leader)) {
    Actor_FaceActor(ACTOR_OLD_MAN_RUMBLING_WARNING, actor, 0);
    Actor_FaceActor(actor, ACTOR_OLD_MAN_RUMBLING_WARNING, 0);
    Event_SetMessageId(MsgWeyardKegareTrustMan);
    Event_ShowMessageAndWait(ACTOR_OLD_MAN_RUMBLING_WARNING, 0);
    Event_SetMessageId(MsgWeyardKegareTrustClaim);
    Event_ShowMessageAndWait(actor, 0);
    Event_SetMessageId(MsgWeyardKegareTrustMia);
    Event_ShowMessageAndWait(ACTOR_MIA, 0);
    Actor_ShowEmote(ACTOR_OLD_MAN_RUMBLING_WARNING, EMOTE_IN_FRONT | EMOTE_QUESTION, 40);
    Event_SetMessageId(MsgWeyardKegareTrustDoubt);
    Event_ShowMessageAndWait(ACTOR_OLD_MAN_RUMBLING_WARNING, 0);
    Actor_FaceActor(actor, ACTOR_PARTY_LEADER, 0);
    Event_SetMessageId(MsgWeyardKegareTrustAnswer);
    Event_ShowMessageAndWait(actor, 0);
    Event_SetMessageId(MsgWeyardKegareTrustIvan);
    Event_ShowMessageAndWait(ACTOR_IVAN, 0);
    Event_SetMessageId(MsgWeyardKegareTrustRefusal);
    Event_ShowMessageAndWait(actor, 0);
    GameFlag_Set(FLAG_WEYARD_KEGARE_LALIVERO_TRUST);
    Actor_FaceDirection(actor, FACING_SOUTH, 0);
    Actor_FaceActor(ACTOR_OLD_MAN_RUMBLING_WARNING, ACTOR_PARTY_LEADER, 0);
  }
  Event_End();
}

static s32 Lalivero_FrameKegare(s32 actor, s32 staged);
static s32 Lalivero_KegareSpeaker(s32 speaker, s32 framed);

/// Kegare's farewell after a successful battle.
static void Lalivero_KegareAftermath(void) {
  s32 actor = Lalivero_KegareActor();
  s32 beat, staged, framed;
  Event_Start();
  Actor_SetPosition(actor, PIXELS(KEGARE_X), PIXELS(KEGARE_Z));
  Actor_FaceActor(actor, ACTOR_PARTY_LEADER, 0);
  Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_NORMAL);
  MapGrid_CenterOnFollowedPoint();
  WaitFrames(1);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  staged = Lalivero_StageKegareMia(actor);
  framed = Lalivero_FrameKegare(actor, staged);
  Event_SetMessageId(MsgDarkKegareBeaten);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
  Event_SetMessageId(MsgDarkKegareMiaAfter);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
  Event_SetMessageId(MsgDarkKegareSelf);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
  Event_SetMessageId(MsgDarkKegareMiaChance);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
  // Only recall the man Kegare helped if the party witnessed the exchange.
  // Her decision to stay with him was her own, not an act of impersonation.
  if (GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)) {
    Event_SetMessageId(MsgWeyardKegareFarewellMia);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
    Event_SetMessageId(MsgWeyardKegareFarewellAnswer);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    Event_SetMessageId(MsgWeyardKegareNameRequest);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
  }
  Event_SetMessageId(MsgDarkKegareSmile);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
  Event_SetMessageId(MsgDarkKegareMiaName);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
  Event_SetMessageId(MsgDarkKegareEnvy);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
  Event_WaitFrames(24);
  Event_PlaySong(SE_WARP);
  // A restrained flicker using existing actor color modes, not a global fade.
  for (beat = 0; beat < 3; ++beat) {
    Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_HIDDEN);
    Event_WaitFrames(3 + beat * 3);
    Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_NORMAL);
    Event_WaitFrames(4 - beat);
  }
  Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_HIDDEN);
  Actor_SetPosition(actor, PIXELS(-64), PIXELS(-64));
  Event_WaitFrames(16);
  Event_SetMessageId(MsgDarkKegareMiaReflects);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
  if (GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)) {
    Event_SetMessageId(MsgWeyardKegareAfterIsaac);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_PARTY_LEADER, framed), 0, 20);
    Event_SetMessageId(MsgWeyardKegareAfterMia);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
    Event_SetMessageId(MsgWeyardKegareAfterIsaacReply);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_PARTY_LEADER, framed), 0, 20);
    Event_SetMessageId(MsgWeyardKegareAfterMiaReply);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
  }
  else if (GameFlag_Get(FLAG_WEYARD_ALTIN_MEDICINE_REPLACED)) {
    Event_SetMessageId(MsgWeyardKegareRestoredAfterIsaac);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_PARTY_LEADER, framed), 0, 20);
    Event_SetMessageId(MsgWeyardKegareRestoredAfterMia);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
  }
  if (framed) FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  Lalivero_UnstageKegareMia(staged);
  Event_End();
}

// Keep the three actors in the lower half of the frame on the verified
// southern approach. Other approaches retain the existing fallback.
static s32 Lalivero_FrameKegare(s32 actor, s32 staged) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  struct Actor *mia = Actor_GetById(ACTOR_MIA);
  if (!staged || !leader || !mia || leader->z.part.pixel < 320 ||
      mia->x.part.pixel < 408 ||
      !Lalivero_KegareMiaLaneClear(actor, 376, 328) ||
      !Lalivero_KegareMiaLaneClear(actor, 376, 344) ||
      !Lalivero_KegareMiaLaneClear(actor, 328, 344) ||
      !Lalivero_KegareMiaLaneClear(actor, 328, 328)) return 0;
  Actor_SetSpeed(actor, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkToAndWait(actor, 376, 328);
  Actor_WalkToAndWait(actor, 376, 344);
  Actor_WalkToAndWait(actor, 328, 344);
  Actor_WalkToAndWait(actor, 328, 328);
  Actor_FaceActor(actor, ACTOR_MIA, 0);
  Actor_FaceActor(ACTOR_MIA, actor, 0);
  Actor_FaceActor(ACTOR_PARTY_LEADER, actor, 0);
  FieldCamera_MoveWithinMapBounds(PIXELS(384), -1, PIXELS(304), 0);
  return 1;
}

static s32 Lalivero_KegareSpeaker(s32 speaker, s32 framed) {
  if (!framed) return speaker;
  return speaker | SPEAKER_WINDOW_ABOVE |
      (speaker == ACTOR_MIA ? SPEAKER_PORTRAIT_RIGHT : SPEAKER_PORTRAIT_LEFT);
}

/// Kegare, a demon from another age wearing Mia's face, challenges the party.
/// Her battle is slot 2 of ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI; a win returns
/// to Lalivero with FLAG_DARK_KEGARE_FOUGHT set, and she is gone.
static void Lalivero_TalkToKegare(void) {
  s32 actor = Lalivero_KegareActor();
  s16 oldSpecial, oldMusic;
  s32 staged, framed;
  if (!GameFlag_Get(FLAG_COLOSSO_OVER) ||
      GameFlag_Get(FLAG_DARK_KEGARE_BEATEN) ||
      GameFlag_Get(FLAG_DARK_KEGARE_PENDING) ||
      !Actor_GetById(actor) || !GameFlag_Get(FLAG_IN_PARTY(MIA)) ||
      gFieldWork->encounter != 0 || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
      GameFlag_Get(FLAG_LINK_BATTLE))
    return;
  Event_Start();
  Actor_FaceActor(actor, ACTOR_PARTY_LEADER, 0);
  // Declining the challenge must not consume the optional witness scene,
  // start a battle, or mark Kegare's first confrontation as witnessed.
  Event_SetMessageId(MsgWeyardKegareChallengeChoice);
  FieldMessage_ShowAtActor(actor, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
    Event_SetMessageId(MsgWeyardKegareChallengeDefer);
    Event_ShowMessageAndWait(actor, 0);
    // Mia answers for herself without consuming the confrontation or battle.
    // Use the same safe lanes and portrait framing as the accepted challenge.
    staged = Lalivero_StageKegareMia(actor);
    framed = Lalivero_FrameKegare(actor, staged);
    Event_SetMessageId(MsgWeyardKegareMiaDefer);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
    if (framed) {
      Actor_WalkToAndWait(actor, 328, 344);
      Actor_WalkToAndWait(actor, 376, 344);
      Actor_WalkToAndWait(actor, 376, 328);
      Actor_WalkToAndWait(actor, KEGARE_X, KEGARE_Z);
      Actor_SetPosition(actor, PIXELS(KEGARE_X), PIXELS(KEGARE_Z));
      FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
    }
    Lalivero_UnstageKegareMia(staged);
    Actor_FaceDirection(actor, FACING_SOUTH, 0);
    Event_End();
    return;
  }
  staged = Lalivero_StageKegareMia(actor);
  framed = Lalivero_FrameKegare(actor, staged);
  // The encounter memory means the first confrontation already happened.
  // Retrying must not introduce Kegare or recount earlier testimony again.
  if (GameFlag_Get(FLAG_DARK_KEGARE_MET)) {
    Event_SetMessageId(MsgWeyardKegareChallengeReturn);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
  } else {
    GameFlag_Set(FLAG_DARK_KEGARE_MET);
    if (!staged) Actor_FaceActor(actor, ACTOR_PARTY_LEADER, 0);
    if (GameFlag_Get(FLAG_KEGARE_ALTIN_GATE_WON)) {
      // Older saves record the forest meeting, not necessarily a victory.
      Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) ?
          MsgKegareRoadOpening : MsgKegareAltinOnlyOpening);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
      Event_SetMessageId((GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) &&
          GameFlag_Get(FLAG_KEGARE_MOGALL_WON)) ?
          MsgKegareRoadMia : MsgKegareAltinOnlyMia);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
    } else if (GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY)) {
      Event_SetMessageId(MsgWeyardKegareReunionOpening);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
      Event_SetMessageId(MsgWeyardKegareReunionForest);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
    } else if (GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)) {
      Event_SetMessageId(MsgWeyardKegareTrustBattle);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    } else {
      Event_SetMessageId(MsgDarkKegareRise);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
      Event_SetMessageId(MsgDarkKegareIsaac);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_PARTY_LEADER, framed), 0, 20);
    }
    // Both earlier introduction routes can coexist with the witnessed dispute.
    if (GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST) &&
        GameFlag_Get(FLAG_JEZERA_KEGARE_LALIVERO_MET)) {
      Event_SetMessageId(MsgJezeraKegareChallengeMia);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
      Event_SetMessageId(MsgJezeraKegareChallengeKegare);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    }
    // The earlier disguise was witnessed, but her real name was not.
    Event_SetMessageId((GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) ||
        GameFlag_Get(FLAG_KEGARE_ALTIN_GATE_WON) ||
        GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)) ?
        MsgWeyardKegareReunionName : MsgDarkKegareName);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    if (GameFlag_Get(FLAG_WEYARD_MIA_DOUBLE_WITNESSED)) {
      Event_SetMessageId(MsgWeyardKegareLaliveroRecall);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
    }
    if (GameFlag_Get(FLAG_WEYARD_KEGARE_WARNING_DELIVERED)) {
      Event_SetMessageId(MsgWeyardKegareRouteMia);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
      Event_SetMessageId(MsgWeyardKegareRouteAnswer);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    }
    if (GameFlag_Get(FLAG_WEYARD_KEGARE_ALTIN_WITNESSED)) {
      Event_SetMessageId(MsgWeyardKegareAltinMia);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
      Event_SetMessageId(MsgWeyardKegareAltinAnswer);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    }
    if (GameFlag_Get(FLAG_KEGARE_SUHALLA_MET)) {
      Event_SetMessageId(MsgKegareSuhallaMiaRecall);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
      Event_SetMessageId(MsgKegareSuhallaAnswer);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    }
    // The stolen supplies and the earlier impersonation are distinct witnesses.
    if (GameFlag_Get(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES)) {
      Event_SetMessageId(MsgWeyardKegareMedicineMia);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
      Event_SetMessageId(MsgWeyardKegareMedicineAnswer);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
      if (GameFlag_Get(FLAG_WEYARD_ALTIN_SHOP_CLEARED)) {
        Event_SetMessageId(MsgWeyardKegareMinerMia);
        Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
        Event_SetMessageId(MsgWeyardKegareMinerAnswer);
        Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
      }
      // Restitution is optional; Mia cannot claim to have donated if she did not.
      if (GameFlag_Get(FLAG_WEYARD_ALTIN_MEDICINE_REPLACED)) {
        Event_SetMessageId(MsgWeyardKegareRestitutionMia);
        Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
        Event_SetMessageId(MsgWeyardKegareRestitutionAnswer);
        Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
      }
    }
    if (GameFlag_Get(FLAG_WEYARD_KEGARE_XIAN_RELIEF)) {
      if (GameFlag_Get(FLAG_WEYARD_XIAN_MANIFEST_DECIDED)) {
        Event_SetMessageId(GameFlag_Get(FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS) ?
            MsgWeyardKegareManifestMia : MsgWeyardKegareManifestNamed);
        Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
        Event_SetMessageId(MsgWeyardKegareManifestAnswer);
      } else {
        Event_SetMessageId(MsgWeyardKegareManifestUnrecorded);
        Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
        Event_SetMessageId(MsgWeyardKegareManifestUnrecordedAnswer);
      }
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    }
    Event_SetMessageId((GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) ||
        GameFlag_Get(FLAG_KEGARE_ALTIN_GATE_WON) ||
        GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)) ?
        MsgWeyardKegareReunionMia : MsgDarkKegareMiaRefutes);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
    Event_SetMessageId((GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) ||
        GameFlag_Get(FLAG_KEGARE_ALTIN_GATE_WON) ||
        GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST)) ?
        MsgWeyardKegareReunionThreat : MsgDarkKegareThreatens);
    Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
  }
  Event_SetMessageId(MsgDarkKegareMiaResolves);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
  if (staged) {
    // Eventforge: Mia looks to Isaac before committing to the fight.
    Actor_FaceActor(ACTOR_MIA, ACTOR_PARTY_LEADER, 0);
    Event_WaitFrames(12);
  }
  Event_SetMessageId(MsgDarkKegareIsaacReady);
  Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_PARTY_LEADER, framed), 0, 20);
  if (framed) {
    Actor_WalkToAndWait(actor, 328, 344);
    Actor_WalkToAndWait(actor, 376, 344);
    Actor_WalkToAndWait(actor, 376, 328);
    Actor_WalkToAndWait(actor, KEGARE_X, KEGARE_Z);
    Actor_SetPosition(actor, PIXELS(KEGARE_X), PIXELS(KEGARE_Z));
    FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  }
  Lalivero_UnstageKegareMia(staged);
  // Only a confirmed request for the single-enemy campaign formation may
  // own the aftermath. Preserve any unrelated battle already queued.
  if (gFieldWork->encounter != 0 || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
      GameFlag_Get(FLAG_LINK_BATTLE)) {
    Event_End();
    return;
  }
  oldSpecial = gSaveBlock.special;
  oldMusic = gSaveBlock.battleMusic;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 2);
  if (gFieldWork->encounter != FORMATION_KEGARE_CAMPAIGN) {
    gFieldWork->encounter = 0;
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
    Event_End();
    return;
  }
  gSaveBlock.sequenceResult = 0;
  GameFlag_Set(FLAG_DARK_KEGARE_FOUGHT);
  GameFlag_Set(FLAG_DARK_KEGARE_PENDING);
  gFieldWork->transition =
      SCENE_TRANSITION(TRANSITION_WINDOW, WINDOW_TRANSITION_BARS);
  Event_SetAfterBattleDestination((s32)&SceneId_Lalivero,
                                  ENTRANCE_FROM_KEGARE);
  // A defeat goes to the restart point (the last Sanctum).
  Event_SetDefeatDestination(-1, -1);
  Battle_SetType(BATTLE_TYPE_SCRIPTED);
  Event_End();
}

// R354: a separate optional dispute after the actual trust exchange. Neither
// first contact nor the challenge is consumed by this conversation.
static s32 Lalivero_JezeraKegareAvailable(void) {
  return GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) &&
      GameFlag_Get(FLAG_COLOSSO_OVER) &&
      GameFlag_Get(FLAG_MOONLIGHT_ATTACK_SEEN) &&
      GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_MET) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_BEATEN) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_PENDING) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_WON) &&
      !GameFlag_Get(FLAG_JEZERA_KEGARE_LALIVERO_MET);
}

static void Lalivero_JezeraKegareExchange(void) {
  const struct Actor *jezera = Actor_GetById(ACTOR_BURGUNDY_AFTER_VENUS);
  const struct Actor *kegare = Actor_GetById(ACTOR_KEGARE_AFTER_VENUS);
  if (!Lalivero_JezeraKegareAvailable() || !jezera || !kegare ||
      jezera->x.part.pixel != 440 || jezera->z.part.pixel != 352 ||
      kegare->x.part.pixel != KEGARE_X || kegare->z.part.pixel != KEGARE_Z) {
    Event_Start();
    Event_SetMessageId(MsgMoonlightLaliveroAfterVisitor);
    Event_ShowMessageAndWait(ACTOR_BURGUNDY_AFTER_VENUS, 0);
    Event_End();
    return;
  }
  Event_Start();
  FieldCamera_MoveWithinMapBounds(PIXELS(416), -1, PIXELS(376), 1);
  FieldCamera_WaitForArrival();
  Actor_FaceActor(ACTOR_BURGUNDY_AFTER_VENUS, ACTOR_KEGARE_AFTER_VENUS, 8);
  Event_SetMessageId(GameFlag_Get(FLAG_JEZERA_KEGARE_XIAN_MET) ?
      MsgJezeraXianRecall : MsgJezeraKegareScorn);
  Event_ShowMessageAndWait(ACTOR_BURGUNDY_AFTER_VENUS | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Actor_FaceActor(ACTOR_KEGARE_AFTER_VENUS, ACTOR_BURGUNDY_AFTER_VENUS, 8);
  Event_SetMessageId(MsgJezeraKegareRetort);
  Event_ShowMessageAndWait(ACTOR_KEGARE_AFTER_VENUS | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_KEGARE_AFTER_VENUS, 8);
  Event_SetMessageId(MsgJezeraKegareIsaac);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Actor_FaceActor(ACTOR_KEGARE_AFTER_VENUS, ACTOR_PARTY_LEADER, 8);
  Event_SetMessageId(MsgJezeraKegareKegare);
  Event_ShowMessageAndWait(ACTOR_KEGARE_AFTER_VENUS | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Actor_FaceActor(ACTOR_BURGUNDY_AFTER_VENUS, ACTOR_KEGARE_AFTER_VENUS, 8);
  Event_SetMessageId(MsgJezeraKegareJezera);
  Event_ShowMessageAndWait(ACTOR_BURGUNDY_AFTER_VENUS | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_BURGUNDY_AFTER_VENUS, 8);
  Event_SetMessageId(MsgJezeraKegareIsaacReply);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Actor_FaceActor(ACTOR_KEGARE_AFTER_VENUS, ACTOR_PARTY_LEADER, 8);
  Event_SetMessageId(MsgJezeraKegareKegareReply);
  Event_ShowMessageAndWait(ACTOR_KEGARE_AFTER_VENUS | SPEAKER_WINDOW_BOTTOM_BAND, 0);
  Actor_FaceDirection(ACTOR_KEGARE_AFTER_VENUS, FACING_SOUTH, 0);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  GameFlag_Set(FLAG_JEZERA_KEGARE_LALIVERO_MET);
  Event_End();      // control and the camera return to the leader
}


static void Lalivero_SetupKegare(void) {
  s32 actor = Lalivero_KegareActor();
  if (GameFlag_Get(FLAG_DARK_KEGARE_BEATEN) &&
      !GameFlag_Get(FLAG_DARK_KEGARE_WON))
    GameFlag_Clear(FLAG_DARK_KEGARE_BEATEN);
  if (GameFlag_Get(FLAG_DARK_KEGARE_WON)) {
    GameFlag_Set(FLAG_DARK_KEGARE_BEATEN);
    GameFlag_Clear(FLAG_DARK_KEGARE_PENDING);
    return;
  }
  if (GameFlag_Get(FLAG_DARK_KEGARE_PENDING) &&
      GameFlag_Get(FLAG_DARK_KEGARE_FOUGHT) &&
      GameFlag_Get(FLAG_COLOSSO_OVER) &&
      gSaveBlock.entrance == ENTRANCE_FROM_KEGARE &&
      gSaveBlock.sequenceResult == 1 &&
      !GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
    GameFlag_Set(FLAG_DARK_KEGARE_BEATEN);
    GameFlag_Set(FLAG_DARK_KEGARE_WON);
    GameFlag_Clear(FLAG_DARK_KEGARE_PENDING);
    Lalivero_KegareAftermath();
    return;
  }
  // A loss, flight or stale pending state never counts as a win.
  GameFlag_Clear(FLAG_DARK_KEGARE_PENDING);
  GameFlag_Clear(FLAG_DARK_KEGARE_FOUGHT);
  if (GameFlag_Get(FLAG_COLOSSO_OVER)) {
    Actor_SetPosition(actor, PIXELS(KEGARE_X), PIXELS(KEGARE_Z));
    Actor_FaceDirection(actor, FACING_SOUTH, 0);
    Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_NORMAL);
  }
}

/// Sets Lalivero up as the party enters: the Black Orb Iodem will hold out,
/// the wounded soldiers of the first visit (and its event), or the sign at
/// the north exit after Venus Lighthouse.
s32 Lalivero_Initialize(void) {
  struct Actor *actor;
  struct Sprite *sprite;
  GlyphTransfer *icon;

  // Coming back from the lighthouse switches the town to its later state.
  if (gSaveBlock.entrance == ENTRANCE_FROM_AERIE) {
    GameFlag_Set(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED);
    GameFlag_Set(FLAG_SAW_SHIP_AT_IDEJIMA);
  }
  if (gSaveBlock.entrance == ENTRANCE_FROM_AERIE_QUIETLY) {
    GameFlag_Set(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED);
  }
  gFieldWork->transition = SCENE_TRANSITION(TRANSITION_BACKDROP_FADE, 0);
  gFieldWork->transitionFrames = 24;

  // The three plants stand in animation 3 and block nothing.
  Import_ActorSetAnimation(ACTOR_FIRST_PLANT, 3);
  Actor_Get(ACTOR_FIRST_PLANT)->collisionFlags = 0;
  Actor_SetSpriteFlags(Actor_Get(ACTOR_FIRST_PLANT), 0);
  Import_ActorSetAnimation(ACTOR_FIRST_PLANT + 1, 3);
  Actor_Get(ACTOR_FIRST_PLANT + 1)->collisionFlags = 0;
  Actor_SetSpriteFlags(Actor_Get(ACTOR_FIRST_PLANT + 1), 0);
  Import_ActorSetAnimation(ACTOR_FIRST_PLANT + 2, 3);
  Actor_Get(ACTOR_FIRST_PLANT + 2)->collisionFlags = 0;
  Actor_SetSpriteFlags(Actor_Get(ACTOR_FIRST_PLANT + 2), 0);
  Actor_SetSpriteFlags(Actor_Get(ACTOR_BLACK_ORB), 0);

  // The Black Orb Iodem hands over is drawn from its item icon, floating
  // 10 pixels up.
  actor = (struct Actor *)Actor_Get(ACTOR_BLACK_ORB);
  actor->retainSpriteCache = 1;
  actor->motionFlags = 0;
  sprite = actor->sprite;
  actor->y.fixed = PIXELS(10);
  sprite->count = 0;
  sprite->image.fullColor = 0;
  sprite->image.palette = 0;
  icon = AllocHeapSlot(HEAP_SLOT_GLYPH_TRANSFER, sizeof(GlyphTransfer));
  Icon_DrawItem(ITEM_BLACK_ORB);
  VramCache_Load(sprite->slot, ICON_TILE_BYTES, icon->tiles);
  FreeHeapSlot(HEAP_SLOT_GLYPH_TRANSFER);

  if (GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED)) {
    // A sign now stands at the north exit, and the three open cells of the
    // gap in the north wall become wall, closing the way north.
    Actor_SetSpriteFlags(Actor_Get(ACTOR_NORTH_EXIT_SIGN), 0);
    Actor_Get(ACTOR_NORTH_EXIT_SIGN)->collisionFlags = 0;
    MapGrid_CopyCellAttributes(WALL_CELL_X, WALL_CELL_Y, 1, 1, 14, 4);
    MapGrid_CopyCellAttributes(WALL_CELL_X, WALL_CELL_Y, 1, 1, 15, 4);
    MapGrid_CopyCellAttributes(WALL_CELL_X, WALL_CELL_Y, 1, 1, 16, 4);
    if (GameFlag_Get(FLAG_LALIVERO_WHARF_OPEN)) {
      Actor_SetPosition(ACTOR_WHARF_GUARD, PIXELS(56), PIXELS(184));
    }
    if (GameFlag_Get(FLAG_WEYARD_LALIVERO_ORDER_REVOKED)) {
      Actor_SetPosition(ACTOR_EAST_SOLDIER, PIXELS(280), PIXELS(312));
      Actor_FaceDirection(ACTOR_EAST_SOLDIER, FACING_NORTH, 0);
    }
    // A reachable, optional closing conversation, not a route-blocking event.
    // The actor is otherwise parked outside the playable map.
    if (GameFlag_Get(FLAG_DARK_ASH_JENNA_TOLBI) != 0 &&
        GameFlag_Get(FLAG_DARK_ASH_JENNA_LALIVERO) == 0) {
      // Stand on the open lane rather than the blocked garden edge.
      Actor_SetPosition(ACTOR_LALIVERO_ASH_JENNA, PIXELS(160), PIXELS(240));
      Actor_FaceDirection(ACTOR_LALIVERO_ASH_JENNA, FACING_SOUTH, 0);
      Actor_ConfigureSpriteColor(ACTOR_LALIVERO_ASH_JENNA,
                                 SPRITE_COLOR_NORMAL);
    }
    // Back from Sarah's battle: she walks east along the open street by the
    // wharf, off the screen.
    if (SARAH_PENDING_AT(3)) {
      SARAH_AFTERMATH_BY(ACTOR_LALIVERO_SARAH, 176, 240,
                         MsgDarkSarahLaliveroBeaten,
                         FLAG_DARK_SARAH_LALIVERO_FOUGHT,
                         SARAH_WALK_EAST(ACTOR_LALIVERO_SARAH, 144));
    }
  } else {
    // The first visit: the two soldiers lie on the ground, drawn under the
    // party with their own collision off, and the two cells each covers
    // become wall instead. The third cell copied, at x 78, lies outside the
    // town's 32 columns, where the camera never goes, and changes nothing.
    actor = (struct Actor *)Actor_Get(ACTOR_WEST_SOLDIER);
    actor->collisionFlags = 0;
    actor->priorityFlags |= ACTOR_PRIORITY_UNDERFOOT;
    actor->sprite->flags = 0;
    actor->sprite->rotation = FACING_NORTH;
    actor = (struct Actor *)Actor_Get(ACTOR_EAST_SOLDIER);
    actor->collisionFlags = 0;
    actor->priorityFlags |= ACTOR_PRIORITY_UNDERFOOT;
    actor->sprite->flags = 0;
    actor->sprite->rotation = FACING_SOUTH;
    MapGrid_CopyCellAttributes(20, 23, 1, 1, 13, 23);
    MapGrid_CopyCellAttributes(20, 23, 1, 1, 14, 23);
    MapGrid_CopyCellAttributes(20, 23, 1, 1, 78, 23);
    MapGrid_CopyCellAttributes(20, 23, 1, 1, 17, 23);
    MapGrid_CopyCellAttributes(20, 23, 1, 1, 18, 23);
    if ((gSaveBlock.entrance == LALIVERO_FROM_WORLD_MAP_EAST ||
         gSaveBlock.entrance == LALIVERO_FROM_WORLD_MAP_WEST) &&
        !Event_GetFlag(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN)) {
      GameFlag_Set(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN);
      // The woman and the girl who wander nearest the soldiers stay put during
      // the event.
      actor = (struct Actor *)Actor_Get(ACTOR_WOMAN_OUR_ONLY_HOPE);
      actor->paused = 1;
      actor = (struct Actor *)Actor_Get(ACTOR_GIRL_SHEBAS_POWERS);
      actor->paused = 1;
      Lalivero_WatchWoundedSoldiers();
      actor = (struct Actor *)Actor_Get(ACTOR_WOMAN_OUR_ONLY_HOPE);
      actor->paused = 0;
      actor = (struct Actor *)Actor_Get(ACTOR_GIRL_SHEBAS_POWERS);
      actor->paused = 0;
    }
  }
  // Mandatory on fresh world-map arrival after the original briefing.
  // A legacy Continue inside town keeps its position; talk remains a fallback.
  if (!GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) &&
      GameFlag_Get(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN) &&
      !GameFlag_Get(FLAG_WEYARD_AJA_EXECUTION_WITNESSED)) {
    Actor_SetPosition(ACTOR_WEYARD_AJA, PIXELS(216), PIXELS(416));
    Actor_SetPosition(ACTOR_WEYARD_CAPTAIN, PIXELS(200), PIXELS(416));
    if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
        (gSaveBlock.entrance == LALIVERO_FROM_WORLD_MAP_EAST ||
         gSaveBlock.entrance == LALIVERO_FROM_WORLD_MAP_WEST))
      Lalivero_WitnessAjaExecution();
  }
  Lalivero_SetupKegare();
  if (Lalivero_JezeraKegareAvailable() &&
      Actor_GetById(ACTOR_BURGUNDY_AFTER_VENUS) &&
      Actor_GetById(ACTOR_KEGARE_AFTER_VENUS))
    Actor_SetPosition(ACTOR_BURGUNDY_AFTER_VENUS, PIXELS(440), PIXELS(352));
  return 0;
}

/// The sobbing of ACTOR_VILLAGER_THEY_TOOK_SHEBA: the sprite squashes and
/// stretches twice, then rests 80 frames.
s32 gLalivero_CryingScript[] = {
    SC_SET(SW_SCALE_X, 0x10000),
    SC_SET(SW_SCALE_Y, 0x10000),
    SC_ADD(SW_SCALE_X, -0x4000),
    SC_ADD(SW_SCALE_Y, 0x2000),
    SC_WAIT(2),
    SC_ADD(SW_SCALE_X, 0x2000),
    SC_ADD(SW_SCALE_Y, -0x1000),
    SC_WAIT(2),
    SC_ADD(SW_SCALE_X, 0x1000),
    SC_ADD(SW_SCALE_Y, -2048),
    SC_WAIT(2),
    SC_ADD(SW_SCALE_X, 0x1000),
    SC_ADD(SW_SCALE_Y, -2048),
    SC_WAIT(4),
    SC_ADD(SW_SCALE_X, -0x4000),
    SC_ADD(SW_SCALE_Y, 0x2000),
    SC_WAIT(2),
    SC_ADD(SW_SCALE_X, 0x2000),
    SC_ADD(SW_SCALE_Y, -0x1000),
    SC_WAIT(2),
    SC_ADD(SW_SCALE_X, 0x1000),
    SC_ADD(SW_SCALE_Y, -2048),
    SC_WAIT(2),
    SC_ADD(SW_SCALE_X, 0x1000),
    SC_ADD(SW_SCALE_Y, -2048),
    SC_WAIT(80),
    SC_LOOP(SC_FOREVER, SC_TOP),
};

struct SceneEntrance gLaliveroEntrances[] = {
    {0, CONDITION_ALWAYS, 172, 0, 149, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_C_NORTHWEST, CONDITION_ALWAYS, 72, 0, 184,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_B_WEST, CONDITION_ALWAYS, 152, 0, 216,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_C_NORTHEAST, CONDITION_ALWAYS, 200, 0, 168,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_B_NORTHWEST, CONDITION_ALWAYS, 296, 0, 168,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_B_NORTH, CONDITION_ALWAYS, 360, 0, 168,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_B_NORTHEAST, CONDITION_ALWAYS, 432, 0, 152,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_C_SOUTHWEST, CONDITION_ALWAYS, 72, 0, 328,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_C_SOUTH, CONDITION_ALWAYS, 104, 0, 312,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_B_SOUTH, CONDITION_ALWAYS, 360, 0, 280,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_B_SOUTHEAST, CONDITION_ALWAYS, 440, 0, 328,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_TIMBER_ROOMS_B_EAST_SOUTHEAST, CONDITION_ALWAYS, 424, 0, 264,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_WORLD_MAP_EAST, CONDITION_ALWAYS, 248, 0, 416, FACING_NORTH,
     0, -1, -1, -1, -1, 0},
    {LALIVERO_FROM_WORLD_MAP_WEST, CONDITION_ALWAYS, 248, 0, 64, FACING_SOUTH,
     0, -1, -1, -1, -1, 0},
    {ENTRANCE_FROM_KEGARE, CONDITION_ALWAYS, KEGARE_X, 0, KEGARE_RETURN_Z,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SARAH_RETURN_ENTRANCE, CONDITION_ALWAYS, 172, 0, 149, FACING_SOUTH, 0,
     -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

u32 gLaliveroExits[] = {
    SCENE_EXITS(Lalivero),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_C_NORTHWEST, TimberRoomsC,
               TIMBER_ROOMS_C_FROM_LALIVERO_NORTHWEST),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_B_WEST, TimberRoomsB,
               TIMBER_ROOMS_B_FROM_LALIVERO_WEST),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_C_NORTHEAST, TimberRoomsC,
               TIMBER_ROOMS_C_FROM_LALIVERO_NORTHEAST),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_B_NORTHWEST, TimberRoomsB,
               TIMBER_ROOMS_B_FROM_LALIVERO_NORTHWEST),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_B_NORTH, TimberRoomsB,
               TIMBER_ROOMS_B_FROM_LALIVERO_NORTH),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_B_NORTHEAST, TimberRoomsB,
               TIMBER_ROOMS_B_FROM_LALIVERO_NORTHEAST),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_C_SOUTHWEST, TimberRoomsC,
               TIMBER_ROOMS_C_FROM_LALIVERO_SOUTHWEST),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_C_SOUTH, TimberRoomsC,
               TIMBER_ROOMS_C_FROM_LALIVERO_SOUTH),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_B_SOUTH, TimberRoomsB,
               TIMBER_ROOMS_B_FROM_LALIVERO_SOUTH),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_B_SOUTHEAST, TimberRoomsB,
               TIMBER_ROOMS_B_FROM_LALIVERO_SOUTHEAST),
    SCENE_EXIT(LALIVERO_TO_TIMBER_ROOMS_B_EAST_SOUTHEAST, TimberRoomsB,
               TIMBER_ROOMS_B_FROM_LALIVERO_EAST_SOUTHEAST),
    SCENE_EXIT(LALIVERO_TO_WORLD_MAP_EAST, WorldMap,
               WORLD_MAP_FROM_LALIVERO_EAST),
    SCENE_EXIT(LALIVERO_TO_WORLD_MAP_WEST, WorldMap,
               WORLD_MAP_FROM_LALIVERO_WEST),
    SCENE_EXITS_END,
};

// clang-format off
struct ActorTemplate gLaliveroActorTemplates[] = {
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(224), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(288), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_YOUNG_MAN_WITH_BROWN_HAIR, CONDITION_ALWAYS, (s32)gLalivero_CryingScript,
        PIXELS(248), 0, PIXELS(96), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(312), 0, PIXELS(280), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_MAN_IN_WHITE_TURBAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(304), 0, PIXELS(200), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(136), 0, PIXELS(296), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_WITH_CANE, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(440), 0, PIXELS(296), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(408), 0, PIXELS(168), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_BOY_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(200), 0, PIXELS(184), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_GIRL_WITH_PIGTAILS, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(248), 0, PIXELS(280), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(72), 0, PIXELS(184), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(152), 0, PIXELS(160), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(344), 0, PIXELS(128), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(440), 0, PIXELS(400), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_IODEM, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_EAST, TALK_FACING_KEEP, 0 },
    { MARS_DJINNI, FLAG_DJINNI(DJINNI_TORCH), MOVEMENT_TYPE_STAND,
        PIXELS(200), 0, PIXELS(136), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_KEGARE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_BLANK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_ALDERWATCH_AJA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_EAST, TALK_FACING_KEEP, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_WEST, TALK_FACING_KEEP, 0 },
    { SPRITE_MOONLIGHT_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MOVEMENT_TYPE_STAND,
        PIXELS(376), 0, PIXELS(184), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END },
};

struct ActorTemplate gLaliveroActorTemplatesAfterLighthouse[] = {
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(216), 0, PIXELS(376), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(280), 0, PIXELS(376), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SPRITE_YOUNG_MAN_WITH_BROWN_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(248), 0, PIXELS(112), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(312), 0, PIXELS(296), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_MAN_IN_WHITE_TURBAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(304), 0, PIXELS(200), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(136), 0, PIXELS(296), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_WITH_CANE, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(440), 0, PIXELS(296), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(408), 0, PIXELS(168), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_BOY_WITH_FAIR_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(200), 0, PIXELS(184), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_GIRL_WITH_PIGTAILS, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER,
        PIXELS(248), 0, PIXELS(232), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(72), 0, PIXELS(184), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(152), 0, PIXELS(160), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(344), 0, PIXELS(128), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPROUT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(440), 0, PIXELS(400), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_IODEM, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_EAST, TALK_FACING_KEEP, 0 },
    { MARS_DJINNI, FLAG_DJINNI(DJINNI_TORCH), MOVEMENT_TYPE_STAND,
        PIXELS(200), 0, PIXELS(136), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(248), 0, PIXELS(80), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_BLANK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    // After the Black Orb: the unrepentant alternate Jenna wears Jenna's
    // recognizable field sprite, shaded grey, not a random NPC appearance.
    // Lalivero_Initialize reveals her only after Tolbi and before the coda.
    { SPRITE_ASH_JENNA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    // Sarah, waiting by the wharf until she is beaten.
    { SPRITE_SARAH, FLAG_DARK_SARAH_LALIVERO_FOUGHT, MOVEMENT_TYPE_STAND,
        PIXELS(176), 0, PIXELS(216), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { ACTOR_GARET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        0, 0, 0, FACING_EAST, TALK_FACING_PARTY, 0 },
    { ACTOR_IVAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        0, 0, 0, FACING_EAST, TALK_FACING_PARTY, 0 },
    { ACTOR_MIA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        0, 0, 0, FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_KEGARE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MOVEMENT_TYPE_STAND,
        PIXELS(376), 0, PIXELS(184), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_ALDERWATCH_AJA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_WEST, TALK_FACING_KEEP, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_EAST, TALK_FACING_KEEP, 0 },
    { SPRITE_SOLDIER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
        PIXELS(-64), 0, PIXELS(-64), FACING_EAST, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END },
};

s16 gLaliveroDoorCells[][2] = {
    { 0, 0 }, { 4, 9 }, { 9, 11 }, { 12, 8 }, { 18, 8 }, { 22, 8 }, { 26, 7 }, { 4, 18 },
    { 0, 0 }, { 22, 15 }, { 27, 18 }, { 0, 0 },
};

u16 gLaliveroDoorOpenSteps[] = {
    MAPGRID_ANIMATION_STEP(33, 0, 1, 2, 8), MAPGRID_ANIMATION_STEP(34, 0, 1, 2, 1), MAPGRID_ANIMATION_STEPS_END,
};

u16 gLaliveroGateOpenSteps[] = {
    MAPGRID_ANIMATION_STEP(34, 2, 2, 2, 8), MAPGRID_ANIMATION_STEP(36, 2, 2, 2, 1), MAPGRID_ANIMATION_STEPS_END,
};

struct Trigger gLaliveroTriggers[] = {
    { TRIGGER_TALK, ACTOR_BURGUNDY_BEFORE_VENUS, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MSGNO(MsgMoonlightLaliveroVisitor) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_BURGUNDY_BEFORE_VENUS, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MSGNO(MsgMoonlightLaliveroVisitorMind) },
    { TRIGGER_TALK, ACTOR_WEYARD_AJA, FLAG_WEYARD_AJA_EXECUTION_WITNESSED, EVENT(Lalivero_WitnessAjaExecution) },
    { TRIGGER_TALK, ACTOR_WEYARD_CAPTAIN, FLAG_WEYARD_AJA_EXECUTION_WITNESSED, EVENT(Lalivero_WitnessAjaExecution) },
    { TRIGGER_TALK, ACTOR_WEYARD_AJA, CONDITION_ALWAYS, MSGNO(MsgWeyardExecutionAjaRepeat) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEYARD_AJA, CONDITION_ALWAYS, MSGNO(MsgWeyardExecutionAjaThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEYARD_CAPTAIN, FLAG_WEYARD_AJA_EXECUTION_WITNESSED, MSGNO(MsgWeyardExecutionCaptainThought) },
    { TRIGGER_TALK, ACTOR_KEGARE_BEFORE_VENUS, FLAG_DARK_KEGARE_BEATEN, EVENT(Lalivero_TalkToKegare) },
    { TRIGGER_EXIT, 20, CONDITION_ALWAYS, LALIVERO_TO_WORLD_MAP_EAST },
    { TRIGGER_EXIT, 21, CONDITION_ALWAYS, LALIVERO_TO_WORLD_MAP_WEST },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 1, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 2, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 3, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 4, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 5, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 6, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 7, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { TRIGGER_STEP, 8, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoorway) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 9, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 10, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { TRIGGER_STEP, 11, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoorway) },
    { TRIGGER_TALK, ACTOR_WEST_SOLDIER, CONDITION_ALWAYS, MSGNO(MsgLaliveroUhhnnWeWereTakenBySurprise) },
    { TRIGGER_TALK, ACTOR_EAST_SOLDIER, CONDITION_ALWAYS, MSGNO(MsgLaliveroTheyWereTerribleWeWereNo) },
    { TRIGGER_TALK, ACTOR_VILLAGER_THEY_TOOK_SHEBA, CONDITION_ALWAYS, EVENT(Lalivero_TalkToVillagerTheyTookSheba) },
    { TRIGGER_TALK, ACTOR_WOMAN_OUR_ONLY_HOPE, CONDITION_ALWAYS, MSGNO(MsgLaliveroActorIsOurOnlyHopeIf) },
    { TRIGGER_TALK, ACTOR_VILLAGER_BLAMING_TOLBI, CONDITION_ALWAYS, EVENT(Lalivero_ResidentBeforeVenus) },
    { TRIGGER_TALK, ACTOR_WOMAN_TRUSTING_FARAN, CONDITION_ALWAYS, MSGNO(MsgLaliveroFaranFollowedActorImSureHell) },
    { TRIGGER_TALK, ACTOR_OLD_MAN_RUMBLING_WARNING, CONDITION_ALWAYS, MSGNO(MsgLaliveroTheRumblingAtTheRuinsMust) },
    { TRIGGER_TALK, ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE, CONDITION_ALWAYS, MSGNO(MsgLaliveroThereWasAnEarthquakeAtThe) },
    { TRIGGER_TALK, ACTOR_BOY_IF_I_WERE_BIGGER, CONDITION_ALWAYS, MSGNO(MsgLaliveroIfIWereBiggerIWould) },
    { TRIGGER_TALK, ACTOR_GIRL_SHEBAS_POWERS, CONDITION_ALWAYS, MSGNO(MsgLaliveroIBetActorCanUseHer) },
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
    { TRIGGER_TALK, ACTOR_WHARF_GUARD, CONDITION_ALWAYS, EVENT(Lalivero_WharfGuardBeforeVenus) },
#else
    { TRIGGER_TALK, ACTOR_WHARF_GUARD, CONDITION_ALWAYS, MSGNO(MsgLaliveroBabisMostPreciousBelongingIsKept) },
#endif
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEST_SOLDIER, CONDITION_ALWAYS, MSGNO(MsgLaliveroIfOnlyTheyDidntHaveActor) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_EAST_SOLDIER, CONDITION_ALWAYS, MSGNO(MsgLaliveroTheyUsedFireOnUsThats) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_VILLAGER_THEY_TOOK_SHEBA, CONDITION_ALWAYS, MSGNO(MsgLaliveroCursesWeCouldntStopActorAnd) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_OUR_ONLY_HOPE, CONDITION_ALWAYS, MSGNO(MsgLaliveroWhatDoTheyPlanToDo) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_VILLAGER_BLAMING_TOLBI, CONDITION_ALWAYS, MSGNO(MsgLaliveroWeNeverShouldHaveLetTolbi) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_TRUSTING_FARAN, CONDITION_ALWAYS, MSGNO(MsgLaliveroFaranStillDoesNotReturnWhat) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_MAN_RUMBLING_WARNING, CONDITION_ALWAYS, MSGNO(MsgLaliveroWeHaveSeenManyOmensOf) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE, CONDITION_ALWAYS, MSGNO(MsgLaliveroTheStonesWeStackedForThe) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_BOY_IF_I_WERE_BIGGER, CONDITION_ALWAYS, MSGNO(MsgLaliveroITriedToStepInFront) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_GIRL_SHEBAS_POWERS, CONDITION_ALWAYS, MSGNO(MsgLaliveroTheyAllHaveALessonComing) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WHARF_GUARD, CONDITION_ALWAYS, MSGNO(MsgLaliveroIWonderWhatBabisMostPrecious) },
    { TRIGGER_TALK, ACTOR_TORCH, CONDITION_ALWAYS, EVENT(Lalivero_TalkToTorch) },
    { EXAMINE_TRIGGER(EXAMINE_JAR), 100, FLAG_LALIVERO_WATER_OF_LIFE, FIND_ITEM(ITEM_WATER_OF_LIFE) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_PILLAR), 101, FLAG_LALIVERO_PSY_CRYSTAL, FIND_ITEM(ITEM_PSY_CRYSTAL) },
    // XXX (no evidence): why this chest opens only facing west, when
    // gLaliveroTriggersAfterLighthouse opens it from any side; the chest and the
    // ground around it are the same on both visits.
    { EXAMINE_CHEST_FACING(FACING_WEST), 102, FLAG_LALIVERO_WARRIORS_HELM, FIND_ITEM(ITEM_WARRIORS_HELM) },
    { TRIGGERS_END },
};

struct Trigger gLaliveroTriggersAfterLighthouse[] = {
    { TRIGGER_TALK, ACTOR_BURGUNDY_AFTER_VENUS, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), EVENT(Lalivero_JezeraKegareExchange) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_BURGUNDY_AFTER_VENUS, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MSGNO(MsgMoonlightLaliveroAfterVisitorMind) },
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
    { TRIGGER_EXIT, 20, IF_FLAG_SET(FLAG_ASHFALL_NAVAL_TRIAL), LALIVERO_TO_WORLD_MAP_EAST },
#endif
    { TRIGGER_TALK, ACTOR_KEGARE_AFTER_VENUS, FLAG_DARK_KEGARE_BEATEN, EVENT(Lalivero_TalkToKegare) },
    { TRIGGER_STEP, 50, FLAG_IODEM_FAREWELL_SEEN, EVENT(Lalivero_IodemGivesBlackOrb) },
    { TRIGGER_STEP, 51, CONDITION_ALWAYS, EVENT(Lalivero_TurnBackToTheShip) },
    // A completed coda cannot retrigger; the actor is only placed after Tolbi.
    { TRIGGER_TALK, ACTOR_LALIVERO_ASH_JENNA, FLAG_DARK_ASH_JENNA_LALIVERO,
      EVENT(Lalivero_TalkToAshJenna) },
    { TRIGGER_TALK, ACTOR_LALIVERO_SARAH, FLAG_DARK_SARAH_LALIVERO_FOUGHT,
      EVENT(Lalivero_TalkToSarah) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 1, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 2, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 3, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 4, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 5, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 6, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 7, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { TRIGGER_STEP, 8, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoorway) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 9, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 10, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoor) },
    { TRIGGER_STEP, 11, CONDITION_ALWAYS, EVENT(Lalivero_EnterDoorway) },
    { TRIGGER_TALK, ACTOR_WHARF_GUARD, FLAG_LALIVERO_WHARF_OPEN, EVENT(Lalivero_WharfGuardLetsPartyThrough) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 0x400 | ACTOR_WHARF_GUARD, FLAG_LALIVERO_WHARF_OPEN, EVENT(Lalivero_WharfGuardLetsPartyThrough) },
    { TRIGGER_TALK, ACTOR_WEST_SOLDIER, CONDITION_ALWAYS, EVENT(Lalivero_WestSoldierAfterVenus) },
    { TRIGGER_TALK, ACTOR_EAST_SOLDIER, CONDITION_ALWAYS, EVENT(Lalivero_EastSoldierAfterVenus) },
    { TRIGGER_TALK, ACTOR_VILLAGER_THEY_TOOK_SHEBA, CONDITION_ALWAYS, MSGNO(MsgLaliveroWhereCouldActorBeNowIm) },
    { TRIGGER_TALK, ACTOR_WOMAN_OUR_ONLY_HOPE, CONDITION_ALWAYS, EVENT(Lalivero_WomanAsksIfLeaving) },
    { TRIGGER_TALK, ACTOR_VILLAGER_BLAMING_TOLBI, CONDITION_ALWAYS, EVENT(Lalivero_ResidentAfterVenus) },
    { TRIGGER_TALK, ACTOR_WOMAN_TRUSTING_FARAN, CONDITION_ALWAYS, EVENT(Lalivero_WomanAfterVenus) },
    { TRIGGER_TALK, ACTOR_OLD_MAN_RUMBLING_WARNING, CONDITION_ALWAYS, EVENT(Lalivero_OldManAfterVenus) },
    { TRIGGER_TALK, ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE, CONDITION_ALWAYS, EVENT(Lalivero_SarahShoreReward) },
    { TRIGGER_TALK, ACTOR_BOY_IF_I_WERE_BIGGER, CONDITION_ALWAYS, MSGNO(MsgLaliveroIfYouDefeatedThatEvilBunch) },
    { TRIGGER_TALK, ACTOR_GIRL_SHEBAS_POWERS, CONDITION_ALWAYS, MSGNO(MsgLaliveroActorJumpedIntoTheOceanFrom) },
    { TRIGGER_TALK, ACTOR_NORTH_EXIT_SIGN, CONDITION_ALWAYS, MSGNO(MsgLaliveroNoTrespassingDangerBeyondThisPoint) },
    { TRIGGER_TALK, ACTOR_WHARF_GUARD, CONDITION_ALWAYS, MSGNO(MsgLaliveroApparentlyAShipHasBeenDocked) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WEST_SOLDIER, CONDITION_ALWAYS, MSGNO(MsgLaliveroIAmAllHealedNowBut) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_EAST_SOLDIER, IF_FLAG_SET(FLAG_WEYARD_LALIVERO_ORDER_REVOKED), MSGNO(MsgWeyardLaliveroOrderThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_EAST_SOLDIER, CONDITION_ALWAYS, MSGNO(MsgLaliveroIWantedToBeAPart) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_VILLAGER_THEY_TOOK_SHEBA, CONDITION_ALWAYS, MSGNO(MsgLaliveroIfActorUsedHerGreatPowers) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_OUR_ONLY_HOPE, CONDITION_ALWAYS, MSGNO(MsgLaliveroAfterEverythingThatsHappenedLaliveroNo) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_VILLAGER_BLAMING_TOLBI, IF_FLAG_SET(FLAG_WEYARD_LALIVERO_ORDER_REVOKED), MSGNO(MsgWeyardLaliveroGrainWitnessMind) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_VILLAGER_BLAMING_TOLBI, CONDITION_ALWAYS, MSGNO(MsgLaliveroVenusLighthouseHasBeenTheSymbol) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_TRUSTING_FARAN, IF_FLAG_SET(FLAG_WEYARD_SARAH_LALIVERO_RELIEF), MSGNO(MsgWeyardSarahLaliveroThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WOMAN_TRUSTING_FARAN, CONDITION_ALWAYS, MSGNO(MsgLaliveroIodemOfTolbiDoesntSeemToo) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_MAN_RUMBLING_WARNING, IF_FLAG_SET(FLAG_WEYARD_KEGARE_NAME_SHARED), MSGNO(MsgWeyardKegareNameThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_MAN_RUMBLING_WARNING, IF_FLAG_SET(FLAG_WEYARD_KEGARE_LALIVERO_TRUST), MSGNO(MsgWeyardKegareTrustThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_MAN_RUMBLING_WARNING, CONDITION_ALWAYS, MSGNO(MsgLaliveroTheOceanIsSoRoughSince) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE, IF_FLAG_SET(FLAG_WEYARD_SARAH_SHORE_REWARD), MSGNO(MsgSarahShoreRewardThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_OLD_WOMAN_EARLIER_EARTHQUAKE, CONDITION_ALWAYS, MSGNO(MsgLaliveroVenusLighthouseIsStillStandingStrong) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_BOY_IF_I_WERE_BIGGER, CONDITION_ALWAYS, MSGNO(MsgLaliveroYouMustBeGreatWarriorsTo) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_GIRL_SHEBAS_POWERS, CONDITION_ALWAYS, MSGNO(MsgLaliveroActorWouldBeFineEvenAfter) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_WHARF_GUARD, CONDITION_ALWAYS, MSGNO(MsgLaliveroThisSureSeemsLikeAStrange) },
    { TRIGGER_TALK, ACTOR_TORCH, CONDITION_ALWAYS, EVENT(Lalivero_TalkToTorch) },
    { EXAMINE_TRIGGER(EXAMINE_JAR), 100, FLAG_LALIVERO_WATER_OF_LIFE, FIND_ITEM(ITEM_WATER_OF_LIFE) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_PILLAR), 101, FLAG_LALIVERO_PSY_CRYSTAL, FIND_ITEM(ITEM_PSY_CRYSTAL) },
    { EXAMINE_TRIGGER(EXAMINE_CHEST), 102, FLAG_LALIVERO_WARRIORS_HELM, FIND_ITEM(ITEM_WARRIORS_HELM) },
    { TRIGGERS_END },
};
// clang-format on
