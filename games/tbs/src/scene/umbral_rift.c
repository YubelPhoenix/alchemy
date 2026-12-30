/// Umbral Rift: an optional dungeon added by Golden Sun: Ashfall.
///
/// A dungeon entrance in the fields outside Vale, available after Colosso.
/// This first version holds only the throne hall (UmbralThrone, map 0xba),
/// rebuilt from the Hydros statue hall with its pillared approach doubled.
#include "unit/scene/umbral_rift.h"
#include "script_operands.h"
#include "djinn_ids.h"
#include "flags.h"
#include "character_ids.h"
#include "save_block.h"
#include "heap_slots.h"
#include "scene_ids.h"
#include "unit/overworld/overworld.h"
#include "unit/window/window.h"
#include "unit/overworld/event_commands.h"
#include "unit/field/field.h"
#include "unit/runtime/runtime.h"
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
#include "event_inline.h"
#include "world_state.h"
#include "scene_tables.h"
#include "actor.h"
#include "call.h"
#include "text/msg_ids.h"
#include "ability_ids.h"
#include "actor_script.h"
#include "fixed_math.h"
#include "palbuf.h"
#include "scene.h"
#include "songs.h"
#include "io_reg.h"
#include "audio_engine_symbols.h"
#include "item_ids.h"
#include "common/actor_facing.h"
#include "editor_exporttrial_tables.h"
#include "heart_campaign.h"
#include "sprite_ids.h"
#include "frame.h"
#include "engine_call.h"
#include "forbidden_sanctum.inc"


enum {
  UMBRAL_THRONE_FROM_RIFT_BATTLE = 1,
  /// Exit 1: the marked return seal at the hall's south end, back to the Beacon Chamber.
  UMBRAL_THRONE_TO_BEACON = 1,
};

/// The Fountain Hall: the first room inside the monolith (map 0xbb), Mercury
/// Lighthouse's fountain room in obsidian. Its jewel is the rift's black
/// crystal, the seal on the way to the throne.
enum {
  UMBRAL_FOUNTAIN_FROM_LEFT_ARCH = 1,
  UMBRAL_FOUNTAIN_FROM_RIGHT_ARCH = 2,
  UMBRAL_FOUNTAIN_FROM_CAUSEWAY = 3,
};
enum {
  /// Exit 1: the stair at the south end, out to the monolith.
  UMBRAL_FOUNTAIN_TO_WORLD_MAP = 1,
  /// Exit 2: the left arch, into the Twin Maze.
  UMBRAL_FOUNTAIN_TO_LEFT_ARCH = 2,
  /// Exit 3: the right arch, the shortcut back from the Memory Room's stair.
  UMBRAL_FOUNTAIN_TO_RIGHT_ARCH = 3,
  /// Exit 4: through the rift light at the pool, once the seal is lit.
  UMBRAL_FOUNTAIN_TO_CAUSEWAY = 4,
};

/// The Twin Maze (map row 0xbc): Sol Sanctum's maze pieces rebuilt as
/// long parallel corridors in obsidian. In at the south-east door, out at the
/// north-east door into the Memory Room.
enum {
  UMBRAL_MAZE_FROM_TOP_DOOR = 1,
  UMBRAL_MAZE_FROM_RITUAL = 2,
};
enum {
  UMBRAL_MAZE_TO_FOUNTAIN = 1,
  UMBRAL_MAZE_TO_TOP_DOOR = 2,
  /// The east door at the end of the middle corridor, into the Ritual Room.
  UMBRAL_MAZE_TO_RITUAL = 3,
};

/// The Ritual Room (map row 0xc1): a small chamber of Mercury Lighthouse in
/// obsidian, off the maze's east door, with a pentagram burned into its floor
/// (new tiles in graphics/tileset/umbral_ritual) and a chest in its left
/// alcove: the first trace of whoever else has been using the Rift.
enum {
  /// Exit 1: the arch back to the maze.
  UMBRAL_RITUAL_TO_MAZE = 1,
};
/// Entrance 1: back under the arch after the fight with Karis.
enum { UMBRAL_RITUAL_FROM_KARIS_BATTLE = 1 };
/// The chest at the pentagram's heart, where the Wraith stood (treasure spot
/// and trigger subject 100).
enum { UMBRAL_RITUAL_CHEST = 100 };
/// The first row of the pentagram, just inside the arch.
enum { UMBRAL_RITUAL_STEP = 0x20 };
/// The Vengeful Wraith (Dark Dawn's Karis), standing black at the
/// pentagram's heart until she is beaten.
enum {
  ACTOR_RITUAL_KARIS = ACTOR_FIRST_PLACED,
  /// The same woman with her hood off, off the map until the fight is won.
  ACTOR_RITUAL_UNHOODED
};
/// Animations of SPRITE_WRAITH_UNHOODED: the hood slipping back, eyes shut.
enum { UNHOODED_HOOD_FALLS = 3, UNHOODED_EYES_SHUT = 4 };

/// The Memory Room (map row 0xbd): Isaac's house in Vale, rebuilt in obsidian
/// inside the rift. In at the front door from the maze; the stair at the top
/// left comes out at the Fountain Hall's right arch: the shortcut back.
enum {
  UMBRAL_MEMORY_FROM_STAIR = 1,
  UMBRAL_MEMORY_FROM_ARCHIVE = 2,
};
enum {
  UMBRAL_MEMORY_TO_MAZE = 1,
  UMBRAL_MEMORY_TO_STAIR = 2,
  UMBRAL_MEMORY_TO_ARCHIVE = 3,
};

/// The Causeway (map row 0xbe): Mercury Lighthouse's long hall in obsidian, a
/// walk between void pools up to the throne. A rift light at its foot restores
/// the party.
enum {
  UMBRAL_CAUSEWAY_FROM_THRONE = 1,
};
enum {
  UMBRAL_CAUSEWAY_TO_FOUNTAIN = 1,
  UMBRAL_CAUSEWAY_TO_THRONE = 2,
};

/// The Crossbone room (map row 0xc0) links the Fountain Hall and maze.
/// The party enters through one door and leaves through the other.
enum {
  UMBRAL_CROSSBONE_FROM_MAZE = 1,
};
enum {
  /// Exit 1: the left door, back to the Fountain Hall.
  UMBRAL_CROSSBONE_TO_FOUNTAIN = 1,
  /// Exit 2: the right door, on to the maze.
  UMBRAL_CROSSBONE_TO_MAZE = 2,
};

/// The Beacon Chamber (map row 0xbf): Venus Lighthouse's beacon chamber in
/// obsidian, a place the party has never seen, between the Causeway and the
/// Throne Hall. The Causeway's door comes out at the arch in the lower room; a
/// bridge over the drop leads up to the beacon, whose violet flame opens on
/// the Throne Hall.
enum {
  UMBRAL_BEACON_FROM_THRONE = 1,
};
enum {
  /// Exit 1: the arch in the lower room, back to the Causeway.
  UMBRAL_BEACON_TO_CAUSEWAY = 1,
  /// Exit 2: through the beacon (requested by UmbralRift_EnterBeacon).
  UMBRAL_BEACON_TO_THRONE = 2,
};
/// The chamber floor halfway up (first sight of the beacon) and the cells
/// before the beacon.
enum { UMBRAL_BEACON_SIGHT_STEP = 0x20, UMBRAL_BEACON_STEP = 0x21 };

// Appended intermediate chamber: old map/scene numbers and doorway positions stay stable.
enum { UMBRAL_FRACTURED_FROM_MAZE = 1 };
enum { UMBRAL_FRACTURED_TO_CROSSBONE = 1, UMBRAL_FRACTURED_TO_MAZE = 2,
       UMBRAL_FRACTURED_VALE_STEP = 38, UMBRAL_FRACTURED_KALAY_STEP = 39,
       UMBRAL_FRACTURED_GATE_STEP = 40 };
enum { ACTOR_FRACTURED_VALE = ACTOR_FIRST_PLACED, ACTOR_FRACTURED_KALAY, ACTOR_FRACTURED_WRAITH };

enum { UMBRAL_ARCHIVE_TO_MEMORY = 1 };
enum { ACTOR_ARCHIVE_WEST = ACTOR_FIRST_PLACED, ACTOR_ARCHIVE_EAST, ACTOR_ARCHIVE_REWARD };

// The Nexus is appended rather than renumbering old scenes and saved positions.
enum { UMBRAL_NEXUS_FROM_BEACON = 1 };
enum { UMBRAL_NEXUS_TO_CAUSEWAY = 1, UMBRAL_NEXUS_TO_BEACON = 2,
       UMBRAL_NEXUS_GATE_STEP = 0x25 };
enum { ACTOR_NEXUS_WEST = ACTOR_FIRST_PLACED, ACTOR_NEXUS_EAST,
       ACTOR_NEXUS_SUPPORT_WEST, ACTOR_NEXUS_SUPPORT_EAST };

/// The one placed actor in each of the Fountain Hall (the rift light that
/// opens on the seal), the Memory Room (the dark orb) and the Causeway (the
/// light that restores the party).
enum { ACTOR_RIFT_FEATURE = ACTOR_FIRST_PLACED };
enum { UMBRAL_CAUSEWAY_WEST_STEP = 0x22, UMBRAL_CAUSEWAY_EAST_STEP = 0x23 };
/// ??? and Heart where they are glimpsed: after the feature in the Fountain
/// Hall and Memory Room, the only actors in the Twin Maze.
enum { ACTOR_PAIR_MYSTERY = ACTOR_FIRST_PLACED + 1, ACTOR_PAIR_HEART };
enum { ACTOR_MAZE_MYSTERY = ACTOR_FIRST_PLACED, ACTOR_MAZE_HEART, ACTOR_MAZE_WRAITH };
enum { UMBRAL_WRAITH_APPROACH_STEP = 0x24 };

enum {
  ACTOR_RIFT_MYSTERY = ACTOR_FIRST_PLACED,
  ACTOR_RIFT_HEART,
};

/// A won fight returns here (UMBRAL_THRONE_FROM_RIFT_BATTLE); a lost one goes
/// to the last Sanctum and leaves the pair waiting for a rematch.
static void UmbralRift_Aftermath(void);
static void UmbralRift_PairEcho(s32 mystery, s32 heart, s32 flag, s32 facing);
static void UmbralRift_PairShow(s32 mystery, s32 heart);
static void UmbralRift_KarisAftermath(void);
static void UmbralRift_PairDark(void);
static void UmbralRift_WraithPrepare(s32 actor);

/// The floor cells before each echo of ??? and Heart.
enum { UMBRAL_ECHO_STEP = 0x20 };

#define UMBRAL_SCENE_IS(name) ((s16)gSaveBlock.sceneId == (s32)&SceneId_##name)

/// One line of dialogue. Each line closes the party's portraits after it, as
/// Kolima_HeartSays does: left up, a portrait outlives its event (it stayed
/// on screen into the field and the menu), and the next line by the same
/// speaker opened an empty frame beside it.
static void UmbralRift_Say(s32 message, s32 actor) {
  s32 heartSpeaking = UMBRAL_SCENE_IS(UmbralThrone) && actor == ACTOR_RIFT_HEART;
  if (UMBRAL_SCENE_IS(UmbralThrone) &&
      GameFlag_Get(FLAG_DARK_RIFT_BEATEN) == 0) {
    Actor_ConfigureSpriteColor(ACTOR_RIFT_MYSTERY, SPRITE_COLOR_NORMAL);
    Actor_ConfigureSpriteColor(ACTOR_RIFT_HEART, SPRITE_COLOR_NORMAL);
  }
  // The silhouette uses a generic sprite; select Heart's existing mugshot.
  if (heartSpeaking)
    GameFlag_Set(FLAG_DARK_HEART_SPEAKING);
  Event_SetMessageId(message);
  if (UMBRAL_SCENE_IS(UmbralThrone) && !GameFlag_Get(FLAG_DARK_RIFT_BEATEN))
    Event_ShowMessageThenWait(actor | SPEAKER_WINDOW_BOTTOM_BAND |
        (heartSpeaking ? SPEAKER_PORTRAIT_RIGHT : SPEAKER_PORTRAIT_LEFT), 0, 20);
  else if (UMBRAL_SCENE_IS(UmbralRitual) &&
           !GameFlag_Get(FLAG_DARK_RIFT_KARIS_FOUGHT) &&
           !GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN))
    Event_ShowMessageThenWait(actor | SPEAKER_WINDOW_BOTTOM_BAND |
                             SPEAKER_PORTRAIT_LEFT, 0, 20);
  else
    Event_ShowMessageThenWait(actor, 0, 20);
  if (UMBRAL_SCENE_IS(UmbralThrone) &&
      GameFlag_Get(FLAG_DARK_RIFT_BEATEN) == 0) {
    Actor_ConfigureSpriteColor(ACTOR_RIFT_MYSTERY, SPRITE_COLOR_NORMAL);
    Actor_ConfigureSpriteColor(ACTOR_RIFT_HEART, SPRITE_COLOR_NORMAL);
  }
  if (heartSpeaking) {
    Portrait_CloseWindow(actor);
    GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);
  } else if (GameFlag_Get(FLAG_DARK_WRAITH_SPEAKING) != 0) {
    Portrait_CloseWindow(actor);
  } else {
    Portrait_CloseWindow(ACTOR_PARTY_LEADER);
    Portrait_CloseWindow(ACTOR_GARET);
    Portrait_CloseWindow(ACTOR_IVAN);
    Portrait_CloseWindow(ACTOR_MIA);
  }
}

static void UmbralRift_FountainDialogue(void) {
  UmbralRift_Say(MsgDarkRiftFountain003, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftFountain006, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftFountain007, ACTOR_PARTY_LEADER);
}

static void UmbralRift_MazeDialogue(void) {
  UmbralRift_Say(MsgDarkRiftMaze002, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftMaze001, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftMaze003, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftMaze005, ACTOR_MIA);
}

static void UmbralRift_MemoryDialogue(void) {
  UmbralRift_Say(MsgDarkRiftMemory001, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftMemory002, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftMemory004, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftMemory005, ACTOR_GARET);
  if (GameFlag_Get(FLAG_DARK_RIFT_SEAL_LIT) == 0) {
    UmbralRift_Say(MsgDarkRiftMemory006, ACTOR_IVAN);
    UmbralRift_Say(MsgDarkRiftMemory007, ACTOR_PARTY_LEADER);
    UmbralRift_Say(MsgDarkRiftMemory008, ACTOR_IVAN);
  }
}

static void UmbralRift_OrbDialogue(void) {
  UmbralRift_Say(MsgDarkRiftOrb001, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftOrb002, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftOrb003, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftOrb004, ACTOR_PARTY_LEADER);
}

// Called inside the gateway interaction, before changing rooms.
static void UmbralRift_GateEvent(void) {
  UmbralRift_Say(MsgDarkRiftGate001, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftGate002, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftGate003, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftGate004, ACTOR_PARTY_LEADER);
  GameFlag_Set(FLAG_DARK_RIFT_GATE_SEEN);
}

static void UmbralRift_CausewayEvent(void) {
  Event_Start();
  // Run from the scene's start-up: bring the picture in before anyone speaks,
  // or the lines would play over a black screen.
  MapGrid_CenterOnFollowedPoint();
  WaitFrames(1);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  UmbralRift_Say(MsgDarkRiftCauseway002, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftCauseway003, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftCauseway004, ACTOR_PARTY_LEADER);
  GameFlag_Set(FLAG_DARK_RIFT_CAUSEWAY_SEEN);
  Event_End();
}

static void UmbralRift_CloseAnchor(void) {
  UmbralRift_Say(MsgDarkRiftSeal001, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftSeal002, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftSeal003, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftSeal004, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftSeal005, ACTOR_IVAN);
  Sound_PlaySong(SE_WARP);
  MapGrid_SetShake(PIXELS(3), PIXELS(3), Q16_ONE);
  PaletteFade_SetTarget(RGB(31, 31, 31), PALETTES_ALL);
  PaletteFade_StartInterpolation(2);
  Event_WaitFrames(10);
  PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolation(16);
  MapGrid_SetShake(-1, -1, 9 * Q16_ONE / 10);
  MapGrid_WaitForShakeToSettle();
  Actor_ConfigureSpriteColor(ACTOR_RIFT_FEATURE, SPRITE_COLOR_BLACK);
  UmbralRift_Say(MsgDarkRiftSeal007, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftSeal009, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftSeal010, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftSeal011, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftSeal015, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftSeal018, ACTOR_GARET);
  GameFlag_Set(FLAG_DARK_RIFT_ANCHOR_SEALED);
}


/// The native field sprite supplies Menardi's portrait and voice. The normal
/// event message handler resolves the placed actor's sprite and closes its
/// portrait; no global portrait override or new mugshot resource is needed.
static void UmbralRift_AtroposSay(s32 message, s32 actor) {
  Event_SetMessageId(message);
  Event_ShowMessageThenWait(actor, 0, 20);
}

/// An optional, player-initiated encounter, with no main Rift flag changes.
static void UmbralRift_ChallengeAtropos(void) {
  s16 oldSpecial, oldMusic;
  if (GameFlag_Get(FLAG_DARK_ATROPOS_BEATEN) ||
      GameFlag_Get(FLAG_DARK_ATROPOS_PENDING) ||
      GameFlag_Get(FLAG_LINK_BATTLE) || gFieldWork->encounter != 0 ||
      gFieldWork->mode != ACTOR_SYSTEM_MAP)
    return;
  Event_Start();
  // Approaching the altar is optional. Ask before the approved dialogue
  // begins, so declining neither changes character knowledge nor starts a fight.
  Event_SetMessageId(MsgRiftAtroposApproachChoice);
  Event_OpenMessage(ACTOR_PARTY_LEADER, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
    Event_End();
    return;
  }
  UmbralRift_AtroposSay(MsgDarkAtroposIntro001, ACTOR_PARTY_LEADER);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro002, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro003, ACTOR_GARET);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro004, ACTOR_MIA);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro005, ACTOR_IVAN);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro006, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro007, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro008, ACTOR_PARTY_LEADER);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro009, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro010, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro011, ACTOR_GARET);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro012, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro013, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro014, ACTOR_MIA);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro015, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro016, ACTOR_IVAN);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro017, ACTOR_PARTY_LEADER);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro018, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposIntro019, ACTOR_HARMEL_ATROPOS);
  // Local spectral pulse before the battle; never tint the party or room.
  Event_PlaySong(SE_WARP);
  Actor_ConfigureSpriteColor(ACTOR_HARMEL_ATROPOS, SPRITE_COLOR_BLUE_TINT);
  Event_WaitFrames(12);
  Actor_ConfigureSpriteColor(ACTOR_HARMEL_ATROPOS, SPRITE_COLOR_NORMAL);
  Event_WaitFrames(4);
  // Zone 108 slot 0 is formation 391 (Atropos alone). A rejected
  // request must not leave the challenge pending or change the battle cue.
  oldSpecial = gSaveBlock.special;
  oldMusic = gSaveBlock.battleMusic;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_HARMEL_ATROPOS, 0);
  if (gFieldWork->encounter != 391) {
    gFieldWork->encounter = 0;
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
    Event_End();
    return;
  }
  // The pending stamp belongs only to this confirmed battle request.
  // Invalidate a previous encounter result before a new duel can award victory.
  gSaveBlock.sequenceResult = 0;
  GameFlag_Set(FLAG_DARK_ATROPOS_PENDING);
  Event_SetAfterBattleDestination((s32)&SceneId_HarmelChapel, HARMEL_CHAPEL_FROM_ATROPOS);
  Event_SetDefeatDestination(-1, -1);
  Battle_SetType(BATTLE_TYPE_SCRIPTED);
  Event_End();
}

/// Only called after a solo victory; the actor is still present to speak.
static void UmbralRift_AtroposAftermath(void) {
  Event_Start();
  MapGrid_CenterOnFollowedPoint();
  WaitFrames(1);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  UmbralRift_AtroposSay(MsgDarkAtroposVictory001, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory002, ACTOR_PARTY_LEADER);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory003, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory004, ACTOR_GARET);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory005, ACTOR_HARMEL_ATROPOS);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory006, ACTOR_MIA);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory007, ACTOR_HARMEL_ATROPOS);
  // The one hint that her counting once had a reason.
  UmbralRift_AtroposSay(MsgAtroposPurposeGaret, ACTOR_GARET);
  UmbralRift_AtroposSay(MsgAtroposPurposeReply, ACTOR_HARMEL_ATROPOS);
  Event_WaitFrames(30);
  // Use the native per-actor tint and warp cue; leave the actor hidden.
  Event_PlaySong(SE_WARP);
  Actor_ConfigureSpriteColor(ACTOR_HARMEL_ATROPOS, SPRITE_COLOR_BLUE_TINT);
  Event_WaitFrames(16);
  Actor_ConfigureSpriteColor(ACTOR_HARMEL_ATROPOS, SPRITE_COLOR_WHITE);
  Event_WaitFrames(4);
  Actor_ConfigureSpriteColor(ACTOR_HARMEL_ATROPOS, SPRITE_COLOR_HIDDEN);
  Actor_SetPosition(ACTOR_HARMEL_ATROPOS, PIXELS(-9), PIXELS(488));
  UmbralRift_AtroposSay(MsgDarkAtroposVictory008, ACTOR_GARET);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory009, ACTOR_IVAN);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory010, ACTOR_MIA);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory011, ACTOR_IVAN);
  UmbralRift_AtroposSay(MsgDarkAtroposVictory012, ACTOR_PARTY_LEADER);
  GameFlag_Set(FLAG_DARK_ATROPOS_BEATEN);
  GameFlag_Clear(FLAG_DARK_ATROPOS_PENDING);
  Event_End();
}

// Only the explicit battle destination with one defeated enemy counts as
// victory. A flee result (999), stale save stamp or ordinary reentry does not.
// Formation 389 contains exactly two opponents. A stale save, flee,
// partial result or ordinary return must not open the anchor.
static s32 UmbralRift_ThroneVictoryReturn(void) {
  return UMBRAL_SCENE_IS(UmbralThrone) &&
      gSaveBlock.entrance == UMBRAL_THRONE_FROM_RIFT_BATTLE &&
      gSaveBlock.sequenceResult == 2 &&
      !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
      GameFlag_Get(FLAG_DARK_RIFT_FOUGHT) &&
      !GameFlag_Get(FLAG_DARK_RIFT_BEATEN);
}

static s32 UmbralRift_KarisVictoryReturn(void) {
  return UMBRAL_SCENE_IS(UmbralRitual) &&
      gSaveBlock.entrance == UMBRAL_RITUAL_FROM_KARIS_BATTLE &&
      gSaveBlock.sequenceResult == 1 &&
      !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
      GameFlag_Get(FLAG_DARK_RIFT_KARIS_FOUGHT) &&
      !GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN);
}

static s32 UmbralRift_KarisRewardAvailable(void) {
  return UMBRAL_SCENE_IS(UmbralRitual) &&
      (GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN) ||
       UmbralRift_KarisVictoryReturn());
}

// Fractured worlds: independently materialize the bridges from native state strips.
// The two discovery flags are the sole saved state; no extra save bits needed.
struct RiftStrip { s32 x, y, width, dx, dy; };
#include "rift_fractured_strips.inc"
#include "rift_nexus_strips.inc"
static void UmbralRift_ApplyFracturedBridge(const struct RiftStrip *s) {
  for (; s->x >= 0; ++s)
    MapGrid_CopyMetatileCellsRect(s->x, s->y, s->width, 1, s->dx, s->dy);
}

// Each memory leaves a trail to the old court. The pieces wait beside the map,
// torn where they meet it (map_factory/rift_tear.py). The inscription at
// (33,35) stays put.
static const struct RiftStrip sValeCourtFloor[] = {
  {88, 16, 5, 15, 36},
  {88, 17, 18, 15, 37},
  {88, 18, 1, 15, 38},
  {94, 18, 3, 21, 38},
  {102, 18, 2, 29, 38},
  {104, 16, 2, 31, 36},
  {-1, 0, 0, 0, 0}
};
static const struct RiftStrip sKalayCourtFloor[] = {
  {90, 20, 2, 35, 32},
  {89, 21, 2, 34, 33},
  {89, 22, 3, 34, 34},
  {89, 23, 2, 34, 35},
  {88, 24, 2, 33, 36},
  {88, 25, 1, 33, 37},
  {-1, 0, 0, 0, 0}
};

static void UmbralRift_RestoreCourtFloor(void) {
  if (GameFlag_Get(FLAG_RIFT_FRACTURED_VALE))
    UmbralRift_ApplyFracturedBridge(sValeCourtFloor);
  if (GameFlag_Get(FLAG_RIFT_FRACTURED_KALAY))
    UmbralRift_ApplyFracturedBridge(sKalayCourtFloor);
}

// The two fragments meet only after both anchors are charged. Rebuild the
// joint path on Continue from the same two flags, without a new save bit.
static void UmbralRift_ApplyNexusConvergence(void) {
  if (GameFlag_Get(FLAG_RIFT_NEXUS_WEST) && GameFlag_Get(FLAG_RIFT_NEXUS_EAST))
    UmbralRift_ApplyFracturedBridge(sNexusConvergenceBridge);
}

// During the second Reveal cast, before the screen mask, the joint floor
// grows from the southern shore.
// Each row includes its overlay strip before the next video frame; the
// saved-state initializer above still reconstructs the complete bridge at once.
static void UmbralRift_AnimateNexusConvergence(void) {
  const struct RiftStrip *s;
  s32 row;
  FieldCamera_MoveWithinMapBounds(PIXELS(328), -1, PIXELS(320), 1);
  FieldCamera_WaitForArrival();
  WaitFrames(8);
  for (row = 23; row >= 11; --row) {
    if (row == 17) {
      FieldCamera_MoveWithinMapBounds(PIXELS(328), -1, PIXELS(224), 1);
      FieldCamera_WaitForArrival();
    }
    for (s = sNexusConvergenceBridge; s->x >= 0; ++s) {
      if (s->dy == row)
        MapGrid_CopyMetatileCellsRect(s->x, s->y, s->width, 1, s->dx, s->dy);
    }
    WaitFrames(5);
  }
  // Light the northern socket only after the floor is fully joined.
  for (s = sNexusConvergenceBridge; s->x >= 0; ++s)
    if (s->dy == 6)
      MapGrid_CopyMetatileCellsRect(s->x, s->y, s->width, 1, s->dx, s->dy);
  WaitFrames(12);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  FieldCamera_WaitForArrival();
}

// The Venus reliquary is physically separated from the Mercury ritual hall.
// Open the two-tile passage only after the actual Wraith victory, including
// Continue from older cartridges. The three raw layer strips share the same
// flag; no separate gate or migration bit can disagree with the reward.
static void UmbralRift_OpenRitualAnnex(void) {
  MapGrid_CopyMetatileCellsRect(96, 100, 1, 2, 15, 8);
  MapGrid_CopyMetatileCellsRect(97, 100, 1, 2, 49, 8);
  MapGrid_CopyMetatileCellsRect(98, 100, 1, 2, 15, 24);
}

#include "rift_refraction.inc"

// R654 seals empty fragment edges and the exposed eastern wall, and adds
// three solid furnishing bases. A cartridge saved on one of those cells must resume
// on a nearby intact floor, without granting a discovery or moving other saves.
static void UmbralRift_SettleFracturedPosition(void) {
  struct Actor *leader;
  s32 x, z, safeX, safeZ;
  if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) return;
  leader = Actor_Get(ACTOR_PARTY_LEADER);
  if (leader == NULL) return;
  x = leader->x.part.pixel / 16;
  z = leader->z.part.pixel / 16;
  if (x >= 36 && x <= 37 && z >= 7 && z <= 17) {
    safeX = 520;
    safeZ = 280;
  } else if (x == 25 && z >= 16 && z <= 17) {
    safeX = 392;
    safeZ = 264;
  } else if (x >= 4 && x <= 5 && z == 17) {
    safeX = 120;
    safeZ = 280;
  } else if (x >= 13 && x <= 15 && z == 34) {
    safeX = 200;
    safeZ = 568;
  } else return;
  Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(safeX), PIXELS(safeZ));
  MapGrid_CenterOnFollowedPoint();
}

s32 UmbralRift_Initialize(void) {
  if (UMBRAL_SCENE_IS(UmbralNexus)) {
    sNexusRefractionTick=0;
    Task_AddFrame(UmbralRift_UpdateRefraction,TASK_PASS_FRAME);
  }
  if (UMBRAL_SCENE_IS(ForbiddenSanctum)) { ForbiddenSanctum_Initialize(); return 0; }
  if (UMBRAL_SCENE_IS(EditorExportTrial) || UMBRAL_SCENE_IS(HarmelChapel)) {
    GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
    GameFlag_Set(FLAG_RETREAT_BLOCKED);
    if (UMBRAL_SCENE_IS(HarmelChapel)) {
      Sound_PlaySong(MUS_SILENCE);
      if (GameFlag_Get(FLAG_DARK_ATROPOS_BEATEN) == 0) {
        if (GameFlag_Get(FLAG_DARK_ATROPOS_PENDING)) {
          // A real solo victory returns one defeated enemy; 999 means fled.
          // Normal entry or an interrupted save must not finish the duel.
          if (gSaveBlock.entrance == HARMEL_CHAPEL_FROM_ATROPOS &&
              !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
              gSaveBlock.sequenceResult == 1)
            UmbralRift_AtroposAftermath();
          else
            GameFlag_Clear(FLAG_DARK_ATROPOS_PENDING);
        }
      }
    } else Sound_PlaySong(MUS_UMBRAL_RIFT);
    return 0;
  }
  // Continue restores placed-actor snapshots after the templates are loaded.
  // The Archive east record moved in Round 116; only migrate its old anchor.
  // Keep the leader position, the other records and all quest flags intact.
  if (UMBRAL_SCENE_IS(UmbralArchive)) {
    struct Actor *east = Actor_Get(ACTOR_ARCHIVE_EAST);
    struct Actor *west = Actor_Get(ACTOR_ARCHIVE_WEST);
    if (east && east->x.fixed == PIXELS(440) && east->z.fixed == PIXELS(216))
      Actor_SetPosition(ACTOR_ARCHIVE_EAST, PIXELS(680), PIXELS(216));
    // The west record needs a clear reading space away from the shelf.
    if (west && west->x.fixed == PIXELS(136) && west->z.fixed == PIXELS(280))
      Actor_SetPosition(ACTOR_ARCHIVE_WEST, PIXELS(152), PIXELS(280));
  }
  // The two Wraith glimpses are independent of the throne pair. A cleared
  // Ritual duel suppresses both even on legacy saves with no sighting flags.
  if (UMBRAL_SCENE_IS(UmbralFractured))
    UmbralRift_WraithPrepare(ACTOR_FRACTURED_WRAITH);
  if (UMBRAL_SCENE_IS(UmbralMaze))
    UmbralRift_WraithPrepare(ACTOR_MAZE_WRAITH);
  // Reconstruct earned bridges on every entry, including native Continue.
  if (UMBRAL_SCENE_IS(UmbralFractured)) {
    if (GameFlag_Get(FLAG_RIFT_FRACTURED_VALE)) {
      UmbralRift_ApplyFracturedBridge(sFracturedWestBridge);
      UmbralRift_ApplyFracturedBridge(sFracturedWestReturn);
    }
    if (GameFlag_Get(FLAG_RIFT_FRACTURED_KALAY))
      UmbralRift_ApplyFracturedBridge(sFracturedEastBridge);
    if (GameFlag_Get(FLAG_RIFT_FRACTURED_VALE) && GameFlag_Get(FLAG_RIFT_FRACTURED_KALAY))
      UmbralRift_ApplyFracturedBridge(sFracturedAncientJoin);
    UmbralRift_RestoreCourtFloor();
    UmbralRift_SettleFracturedPosition();
  }
  // The anchors and gate sockets remember each independently charged light.
  if (UMBRAL_SCENE_IS(UmbralNexus)) {
    if (GameFlag_Get(FLAG_RIFT_NEXUS_WEST))
      UmbralRift_ApplyFracturedBridge(sNexusWestSignal);
    if (GameFlag_Get(FLAG_RIFT_NEXUS_EAST))
      UmbralRift_ApplyFracturedBridge(sNexusEastSignal);
    UmbralRift_ApplyNexusConvergence();
    if (GameFlag_Get(FLAG_RIFT_NEXUS_WEST) && GameFlag_Get(FLAG_RIFT_NEXUS_EAST)) {
      if (GameFlag_Get(FLAG_RIFT_NEXUS_SUPPORT_WEST)) {
        Actor_SetPosition(ACTOR_NEXUS_SUPPORT_WEST, PIXELS(248), PIXELS(360));
        UmbralRift_ApplyFracturedBridge(sNexusLateralWest);
      }
      if (GameFlag_Get(FLAG_RIFT_NEXUS_SUPPORT_EAST)) {
        Actor_SetPosition(ACTOR_NEXUS_SUPPORT_EAST, PIXELS(392), PIXELS(360));
        UmbralRift_ApplyFracturedBridge(sNexusLateralEast);
      }
    }
  }
  // Reaching the Memory Room by its front door (from the maze) opens the
  // Fountain Hall's right arch as the way back to it.
  if (UMBRAL_SCENE_IS(UmbralMemory) && gSaveBlock.entrance == ENTRANCE_DEFAULT)
    GameFlag_Set(FLAG_DARK_RIFT_SHORTCUT_OPEN);
  // The Fountain Hall's right arch is drawn bricked up (and solid) in the map;
  // once the shortcut is open, copy the open doorway (stored off-screen at
  // cells 20,20 and 20,21) back into the arch.
  if (UMBRAL_SCENE_IS(UmbralFountain) &&
      GameFlag_Get(FLAG_DARK_RIFT_SHORTCUT_OPEN) != 0)
    MapGrid_CopyMetatileCellsRect(20, 20, 1, 2, 13, 3);
  // ??? and Heart, drawn in black, stand in each room on the way until the
  // party walks up to them (the step triggers below); then they speak of
  // nothing, flicker out, and are gone for good.
  if (UMBRAL_SCENE_IS(UmbralFountain) &&
      GameFlag_Get(FLAG_DARK_RIFT_PAIR_FOUNTAIN) == 0)
    UmbralRift_PairShow(ACTOR_PAIR_MYSTERY, ACTOR_PAIR_HEART);
  if (UMBRAL_SCENE_IS(UmbralMaze) && GameFlag_Get(FLAG_DARK_RIFT_PAIR_MAZE) == 0)
    UmbralRift_PairShow(ACTOR_MAZE_MYSTERY, ACTOR_MAZE_HEART);
  if (UMBRAL_SCENE_IS(UmbralMemory) &&
      GameFlag_Get(FLAG_DARK_RIFT_PAIR_MEMORY) == 0)
    UmbralRift_PairShow(ACTOR_PAIR_MYSTERY, ACTOR_PAIR_HEART);
  // Show each scene once and keep the closed anchor dark on later visits.
  if (UMBRAL_SCENE_IS(UmbralCauseway) &&
      gSaveBlock.entrance == ENTRANCE_DEFAULT &&
      GameFlag_Get(FLAG_DARK_RIFT_CAUSEWAY_SEEN) == 0)
    UmbralRift_CausewayEvent();
  if (UMBRAL_SCENE_IS(UmbralFountain) &&
      GameFlag_Get(FLAG_DARK_RIFT_ANCHOR_SEALED) != 0)
    Actor_ConfigureSpriteColor(ACTOR_RIFT_FEATURE, SPRITE_COLOR_BLACK);
  if (UMBRAL_SCENE_IS(UmbralThrone) && GameFlag_Get(FLAG_DARK_RIFT_BEATEN) == 0 &&
      !UmbralRift_ThroneVictoryReturn()) {
    GameFlag_Clear(FLAG_DARK_RIFT_FOUGHT);
    UmbralRift_PairDark();
  }
  // Karis stands in the Ritual Room's pentagram until beaten; back from
  // her fight (a win: a loss goes to the restart point), she fades.
  if (UMBRAL_SCENE_IS(UmbralRitual) &&
      GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN) == 0) {
    if (UmbralRift_KarisVictoryReturn())
      UmbralRift_KarisAftermath();
    else {
      // No reward trigger is installed until a real victory. Reset stale
      // pending state so a rejected request or interrupted attempt is retryable.
      GameFlag_Clear(FLAG_DARK_RIFT_KARIS_FOUGHT);
      Actor_ConfigureSpriteColor(ACTOR_RITUAL_KARIS, SPRITE_COLOR_NORMAL);
      // She stands on the pentagram, drawn above the floor's markings.
      Actor_SetSpritePriority(ACTOR_RITUAL_KARIS, 1);
    }
  }
  if (UMBRAL_SCENE_IS(UmbralRitual) &&
      GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN))
    UmbralRift_OpenRitualAnnex();
  // Back from the fight on the dais. A loss is handled by the restart point
  // (the fight flag is cleared there), so only a win returns here.
  if (UmbralRift_ThroneVictoryReturn())
    UmbralRift_Aftermath();
  return 0;
}

/// Flickers two actors between seen and gone.
static void UmbralRift_FlickerOut(s32 a, s32 b) {
  s32 i, colour = a == b ? SPRITE_COLOR_BLACK : SPRITE_COLOR_NORMAL; /* the Wraith alone is black */
  for (i = 0; i < 6; i++) {
    Actor_ConfigureSpriteColor(a, SPRITE_COLOR_HIDDEN);
    Actor_ConfigureSpriteColor(b, SPRITE_COLOR_HIDDEN);
    Event_WaitFrames(3 + i);
    Actor_ConfigureSpriteColor(a, colour);
    Actor_ConfigureSpriteColor(b, colour);
    Event_WaitFrames(6 - i);
  }
}

// Keep the same silhouette as the Ritual Room. Missing actors are normal
// once a sighting flag is set; never spawn a second Wraith after victory.
static void UmbralRift_WraithPrepare(s32 actor) {
  if (!Actor_GetById(actor)) return;
  if (GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN)) {
    Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_HIDDEN);
    Actor_SetPosition(actor, PIXELS(-9), PIXELS(488));
  } else {
    Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_BLACK);
    Actor_SetSpritePriority(actor, 1);
  }
}

static void UmbralRift_WraithVanish(s32 actor, s32 seen) {
  UmbralRift_FlickerOut(actor, actor);
  Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_HIDDEN);
  Actor_SetPosition(actor, PIXELS(-9), PIXELS(488));
  GameFlag_Set(seen);
}

// A silent first glimpse, distinct from the two historical echoes. The
// gate still opens normally; the apparition never controls access.
static void UmbralRift_WraithGlimpse(void) {
  if (GameFlag_Get(FLAG_RIFT_WRAITH_GLIMPSED) ||
      GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN) ||
      !Actor_GetById(ACTOR_FRACTURED_WRAITH)) return;
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
  Event_WaitFrames(45);
  Actor_FaceDirection(ACTOR_FRACTURED_WRAITH, FACING_NORTH, 0);
  Event_WaitFrames(20);
  UmbralRift_WraithVanish(ACTOR_FRACTURED_WRAITH, FLAG_RIFT_WRAITH_GLIMPSED);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
}

// Near the Ritual arch she addresses Ivan, not Isaac. No name or family
// relationship is disclosed. The player can enter the duel regardless.
/* At the gate to Nereth ??? told them who she is, of her world, and that the Wraith is Ivan's daughter: from then on nobody asks. */
#define RIFT_GATE_TOLD GameFlag_Get(FLAG_NERETH_GATE_TOLD)
static void UmbralRift_WraithApproach(void) {
  if (GameFlag_Get(FLAG_RIFT_WRAITH_APPROACHED) ||
      GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN) ||
      !Actor_GetById(ACTOR_MAZE_WRAITH)) return;
  Event_Start();
  // The door's overhang clips Isaac at the trigger cells. Step back onto
  // the clear corridor before framing the apparition and Ivan's reply.
  Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 392, 280);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_EAST, 0);
  Actor_FaceDirection(ACTOR_MAZE_WRAITH, FACING_WEST, 0);
  Event_WaitFrames(20);
  UmbralRift_Say(MsgRiftWraithApproach, ACTOR_MAZE_WRAITH);
  UmbralRift_Say(RIFT_GATE_TOLD ? MsgRiftGateIvanKnows : MsgRiftWraithIvanQuestion, ACTOR_IVAN);
  Actor_FaceDirection(ACTOR_MAZE_WRAITH, FACING_NORTH, 0);
  Event_WaitFrames(36);
  UmbralRift_WraithVanish(ACTOR_MAZE_WRAITH, FLAG_RIFT_WRAITH_APPROACHED);
  Event_End();
}

/// ??? and Heart stand there as the room fades in, a moment, then flicker
/// and are gone; `flag` keeps them gone.
/// ??? and Heart, waiting where the party will find them.
/// Nothing is said here: the start-up must not open message windows while
/// the area's name is still on screen.
static void UmbralRift_PairShow(s32 mystery, s32 heart) {
  Event_Start();
  Actor_ConfigureSpriteColor(mystery, SPRITE_COLOR_NORMAL);
  Actor_ConfigureSpriteColor(heart, SPRITE_COLOR_NORMAL);
  Event_End();
}

/// The party walks up to the echo: the leader turns to face it, the party
/// reacts, it flickers out, and `flag` keeps it gone.
static void UmbralRift_PairEcho(s32 mystery, s32 heart, s32 flag, s32 facing) {
  Event_Start();
  Actor_FaceDirection(ACTOR_PARTY_LEADER, facing, 0);
  Event_WaitFrames(30);
  // The silhouettes are echoes of where they walked earlier.
  Sound_PlaySong(SE_WARP);
  if (flag == FLAG_DARK_RIFT_PAIR_FOUNTAIN)
    UmbralRift_FountainDialogue();
  else if (flag == FLAG_DARK_RIFT_PAIR_MAZE)
    UmbralRift_MazeDialogue();
  else if (flag == FLAG_DARK_RIFT_PAIR_MEMORY)
    UmbralRift_MemoryDialogue();
  UmbralRift_FlickerOut(mystery, heart);
  Actor_ConfigureSpriteColor(mystery, SPRITE_COLOR_HIDDEN);
  Actor_ConfigureSpriteColor(heart, SPRITE_COLOR_HIDDEN);
  Actor_SetPosition(mystery, PIXELS(-9), PIXELS(488));
  Actor_SetPosition(heart, PIXELS(-9), PIXELS(488));
  if (flag == FLAG_DARK_RIFT_PAIR_FOUNTAIN) {
    UmbralRift_Say(MsgDarkRiftFountain008, ACTOR_GARET);
    UmbralRift_Say(MsgDarkRiftFountain009, ACTOR_PARTY_LEADER);
  } else if (flag == FLAG_DARK_RIFT_PAIR_MAZE) {
    UmbralRift_Say(MsgDarkRiftMaze008, ACTOR_GARET);
    UmbralRift_Say(MsgDarkRiftMaze009, ACTOR_PARTY_LEADER);
  } else if (flag == FLAG_DARK_RIFT_PAIR_MEMORY) {
    UmbralRift_Say(MsgDarkRiftMemory003, ACTOR_MIA);
  }
  GameFlag_Set(flag);
  Event_End();
}

/// Step triggers on the floor before each echo (metatile behavior
/// UMBRAL_ECHO_STEP): the leader turns toward them as the scene plays.
static void UmbralRift_ApproachFountainEcho(void) {
  UmbralRift_PairEcho(ACTOR_PAIR_MYSTERY, ACTOR_PAIR_HEART,
                      FLAG_DARK_RIFT_PAIR_FOUNTAIN, FACING_WEST);
}
static void UmbralRift_ApproachMazeEcho(void) {
  UmbralRift_PairEcho(ACTOR_MAZE_MYSTERY, ACTOR_MAZE_HEART,
                      FLAG_DARK_RIFT_PAIR_MAZE, FACING_WEST);
}
static void UmbralRift_ApproachMemoryEcho(void) {
  UmbralRift_PairEcho(ACTOR_PAIR_MYSTERY, ACTOR_PAIR_HEART,
                      FLAG_DARK_RIFT_PAIR_MEMORY, FACING_NORTH);
}

/// ??? and Heart on the dais, drawn in black.
static void UmbralRift_PairDark(void) {
  Event_Start();
  Actor_ConfigureSpriteColor(ACTOR_RIFT_MYSTERY, SPRITE_COLOR_NORMAL);
  Actor_ConfigureSpriteColor(ACTOR_RIFT_HEART, SPRITE_COLOR_NORMAL);
  Event_End();
}

/// Post-battle dialogue comes before ??? and Heart leave. Isaac speaks first.
static void UmbralRift_Aftermath(void) {
  s32 debt, advance;
  Event_Start();
  FieldCamera_MoveWithinMapBounds(PIXELS(352), PIXELS(12), PIXELS(160), 0);
  MapGrid_CenterOnFollowedPoint();
  WaitFrames(1);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  Actor_ConfigureSpriteColor(ACTOR_RIFT_MYSTERY, SPRITE_COLOR_NORMAL);
  Actor_ConfigureSpriteColor(ACTOR_RIFT_HEART, SPRITE_COLOR_NORMAL);
  UmbralRift_Say(MsgDarkRiftPost001, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftPost002, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPost003, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftPost004, ACTOR_RIFT_MYSTERY);
  // Eventforge: Heart addresses her commander after the defeat.
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, 8);
  Event_WaitFrames(12);
  UmbralRift_Say(MsgDarkRiftPost005, ACTOR_RIFT_HEART);
  UmbralRift_Say(MsgDarkRiftPost006, ACTOR_RIFT_MYSTERY);
  // She looks away before answering; the commander does not move.
  Actor_FaceDirection(ACTOR_RIFT_HEART, FACING_SOUTH, 8);
  Event_WaitFrames(20);
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, 8);
  UmbralRift_Say(MsgDarkRiftPost007, ACTOR_RIFT_HEART);
  UmbralRift_Say(MsgDarkRiftPost018, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftPost019, ACTOR_RIFT_MYSTERY);
  Event_WaitFrames(30);
  UmbralRift_Say(MsgDarkRiftPost010, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftPost011, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPost012, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftPost013, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPost014, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftPost015, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPost016, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftPost017, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPost020, ACTOR_RIFT_HEART);
  // Heart can invoke Suhalla only after the actual duel was won.
  // Eventforge: on the normal victory-return anchors she starts toward Isaac.
  // Do not move her through the party if an unexpected return position is loaded.
  debt = GameFlag_Get(FLAG_DARK_HEART_BEATEN);
  advance = debt &&
      Actor_Get(ACTOR_PARTY_LEADER)->x.part.pixel == 328 &&
      Actor_Get(ACTOR_PARTY_LEADER)->z.part.pixel == 144 &&
      Actor_Get(ACTOR_RIFT_HEART)->x.part.pixel == 376 &&
      Actor_Get(ACTOR_RIFT_HEART)->z.part.pixel == 152;
  if (debt) {
    if (advance) {
      Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_PARTY_LEADER, 8);
      Actor_SetSpeed(ACTOR_RIFT_HEART, PIXELS(1), PIXELS(1) / 2);
      Actor_WalkToAndWait(ACTOR_RIFT_HEART, 360, 152);
      Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_PARTY_LEADER, 8);
      Event_WaitFrames(8);
    }
    UmbralRift_Say(MsgWeyardRiftHeartDebt, ACTOR_RIFT_HEART);
  }
  Actor_FaceActor(ACTOR_RIFT_MYSTERY, ACTOR_RIFT_HEART, 8);
  Event_WaitFrames(8);
  UmbralRift_Say(MsgWeyardRiftHeartOrder, ACTOR_RIFT_MYSTERY);
  if (advance) {
    Actor_SetSpeed(ACTOR_RIFT_HEART, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_RIFT_HEART, 376, 152);
  }
  Actor_FaceDirection(ACTOR_RIFT_HEART, FACING_SOUTH, 8);
  Event_WaitFrames(18);
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, 8);
  UmbralRift_Say(MsgDarkRiftPost021, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPost022, ACTOR_RIFT_HEART);
  Event_WaitFrames(20);
  UmbralRift_FlickerOut(ACTOR_RIFT_MYSTERY, ACTOR_RIFT_HEART);
  Actor_ConfigureSpriteColor(ACTOR_RIFT_MYSTERY, SPRITE_COLOR_HIDDEN);
  Actor_ConfigureSpriteColor(ACTOR_RIFT_HEART, SPRITE_COLOR_HIDDEN);
  Actor_SetPosition(ACTOR_RIFT_MYSTERY, PIXELS(-9), PIXELS(488));
  Actor_SetPosition(ACTOR_RIFT_HEART, PIXELS(-9), PIXELS(488));
  GameFlag_Set(FLAG_DARK_RIFT_BEATEN);
  // Any unseen echoes have dissipated with the pair's departure. Do not
  // replay first-sighting dialogue after the party knows what they are.
  GameFlag_Set(FLAG_DARK_RIFT_PAIR_FOUNTAIN);
  GameFlag_Set(FLAG_DARK_RIFT_PAIR_MAZE);
  GameFlag_Set(FLAG_DARK_RIFT_PAIR_MEMORY);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  UmbralRift_Say(MsgDarkRiftPost025, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftPost026, ACTOR_PARTY_LEADER);
  Event_End();
}

/// ??? remains a silhouette, and Heart never reveals her scarred face.
static void UmbralRift_TalkToMystery(void) {
  s16 oldSpecial, oldMusic;
  if (GameFlag_Get(FLAG_DARK_RIFT_BEATEN) ||
      gFieldWork->encounter != 0 || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
      GameFlag_Get(FLAG_LINK_BATTLE)) return;
  Event_Start();
  Actor_ConfigureSpriteColor(ACTOR_RIFT_MYSTERY, SPRITE_COLOR_NORMAL);
  Actor_ConfigureSpriteColor(ACTOR_RIFT_HEART, SPRITE_COLOR_NORMAL);
  // The southern Heart approach leaves Isaac directly in front of her.
  // The floor strip below her is unobstructed; move him onto the center
  // aisle before the dialogue, without crossing Heart or the dais stairs.
  if (Actor_Get(ACTOR_PARTY_LEADER)->x.part.pixel >= 352 &&
      Actor_Get(ACTOR_PARTY_LEADER)->x.part.pixel < 400 &&
      Actor_Get(ACTOR_PARTY_LEADER)->z.part.pixel >= 160 &&
      Actor_Get(ACTOR_PARTY_LEADER)->z.part.pixel < 192) {
    Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 344,
                        Actor_Get(ACTOR_PARTY_LEADER)->z.part.pixel);
    Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 344, 144);
  }
  // Either actor can initiate the audience. Address the actual party position.
  Actor_FaceActor(ACTOR_RIFT_MYSTERY, ACTOR_PARTY_LEADER, 0);
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_PARTY_LEADER, 0);
  // Eventforge: establishing shot; inline because this audience owns the event.
  FieldCamera_MoveWithinMapBounds(PIXELS(352), PIXELS(12), PIXELS(128), 1);
  FieldCamera_WaitForArrival();
  Event_WaitFrames(24);
  FieldCamera_MoveWithinMapBounds(PIXELS(352), PIXELS(12), PIXELS(160), 1);
  FieldCamera_WaitForArrival();
  Event_WaitFrames(8);
  if (RIFT_GATE_TOLD)
    UmbralRift_Say(MsgRiftGatePlans, ACTOR_PARTY_LEADER);
  else if (GameFlag_Get(FLAG_DARK_MYSTERY_DONE) || GameFlag_Get(FLAG_WEYARD_PAIR_EARLY))
    UmbralRift_Say(MsgDarkRiftValeKnown, ACTOR_PARTY_LEADER);
  else
    UmbralRift_Say(MsgDarkRiftPre001, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftPre002, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre007, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftPre008, ACTOR_RIFT_MYSTERY);
  if (RIFT_GATE_TOLD) {
    UmbralRift_Say(MsgRiftGatePlaces, ACTOR_PARTY_LEADER);
    UmbralRift_Say(MsgRiftGateLeft, ACTOR_RIFT_MYSTERY);
  } else {
    UmbralRift_Say(MsgDarkRiftPre005, ACTOR_GARET);
    UmbralRift_Say(MsgDarkRiftPre006, ACTOR_RIFT_MYSTERY);
    UmbralRift_Say(MsgDarkRiftPre009, ACTOR_PARTY_LEADER);
    UmbralRift_Say(MsgDarkRiftPre010, ACTOR_RIFT_MYSTERY);
  }
  if (GameFlag_Get(FLAG_DARK_FINALE_DONE) != 0) {
    UmbralRift_Say(MsgDarkRiftPre003, ACTOR_PARTY_LEADER);
    UmbralRift_Say(MsgDarkRiftPre004, ACTOR_RIFT_MYSTERY);
  }
  if (GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN) != 0) {
    UmbralRift_Say(RIFT_GATE_TOLD ? MsgRiftGateDaughter : MsgDarkRiftPre076, ACTOR_IVAN);
    UmbralRift_Say(RIFT_GATE_TOLD ? MsgRiftGateNotForgotten : MsgDarkRiftPre077, ACTOR_RIFT_MYSTERY);
  }
  if (GameFlag_Get(FLAG_DARK_MYSTERY_DONE) != 0) {
    UmbralRift_Say(MsgDarkRiftKnownWarning, ACTOR_PARTY_LEADER);
    UmbralRift_Say(MsgDarkRiftKnownAnswer, ACTOR_RIFT_MYSTERY);
  }
  // A meeting, a known name and a completed duel are distinct experiences.
  if (GameFlag_Get(FLAG_DARK_HEART_BEATEN) || GameFlag_Get(FLAG_WEYARD_PAIR_KALAY) ||
      ((GameFlag_Get(FLAG_WEYARD_PAIR_EARLY) || GameFlag_Get(FLAG_DARK_HEART_MET)) &&
       GameFlag_Get(FLAG_DARK_MYSTERY_DONE)))
    UmbralRift_Say(MsgDarkRiftPre017, ACTOR_PARTY_LEADER);
  else if (GameFlag_Get(FLAG_DARK_MYSTERY_DONE))
    UmbralRift_Say(MsgDarkRiftHeartHeard, ACTOR_PARTY_LEADER);
  else if (GameFlag_Get(FLAG_WEYARD_PAIR_EARLY) || GameFlag_Get(FLAG_DARK_HEART_MET) ||
      GameFlag_Get(FLAG_HEART_GONDOWAN_WON))
    UmbralRift_Say(MsgWeyardRiftHeartEarly, ACTOR_PARTY_LEADER);
  else
    UmbralRift_Say(MsgDarkRiftPre019, ACTOR_PARTY_LEADER);
  if (GameFlag_Get(FLAG_WEYARD_SURVEY_EVIDENCE_SHARED)) {
    UmbralRift_Say(MsgWeyardSurveyRiftIsaac, ACTOR_PARTY_LEADER);
    UmbralRift_Say(MsgWeyardSurveyRiftReply, ACTOR_RIFT_MYSTERY);
  }
  UmbralRift_Say(MsgDarkRiftPre020, ACTOR_RIFT_MYSTERY);
  if (GameFlag_Get(FLAG_DARK_RIFT_PAIR_FOUNTAIN) != 0 ||
      GameFlag_Get(FLAG_DARK_RIFT_PAIR_MAZE) != 0 ||
      GameFlag_Get(FLAG_DARK_RIFT_PAIR_MEMORY) != 0) {
    UmbralRift_Say(MsgDarkRiftPre021, ACTOR_IVAN);
    UmbralRift_Say(MsgDarkRiftPre022, ACTOR_RIFT_MYSTERY);
  }
  if (GameFlag_Get(FLAG_RIFT_WEST_TRACE_READ) &&
      GameFlag_Get(FLAG_RIFT_EAST_TRACE_READ)) {
    UmbralRift_Say(MsgRiftTraceIsaac, ACTOR_PARTY_LEADER);
    UmbralRift_Say(MsgRiftTraceMystery, ACTOR_RIFT_MYSTERY);
    UmbralRift_Say(MsgRiftTraceHeart, ACTOR_RIFT_HEART);
  }
  // Heart confronts the face she recognizes, not the woman commanding her.
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_PARTY_LEADER, 12);
  UmbralRift_Say(MsgDarkRiftPre023, ACTOR_RIFT_HEART);
  if (RIFT_GATE_TOLD)
    UmbralRift_Say(MsgRiftGateHeart, ACTOR_PARTY_LEADER);
  else if (GameFlag_Get(FLAG_DARK_HEART_MET) || GameFlag_Get(FLAG_DARK_HEART_BEATEN))
    UmbralRift_Say(MsgDarkRiftHeartKnown, ACTOR_PARTY_LEADER);
  else if (GameFlag_Get(FLAG_WEYARD_PAIR_EARLY))
    UmbralRift_Say(MsgWeyardRiftHeartEarlyIsaac, ACTOR_PARTY_LEADER);
  else
    UmbralRift_Say(MsgDarkRiftPre024, ACTOR_PARTY_LEADER);
  // A defeated Heart already knows Isaac is not Matthew; the resemblance
  // still provokes her. Preserve the original exchange on every other route.
  if (GameFlag_Get(FLAG_DARK_HEART_BEATEN) && !RIFT_GATE_TOLD)
    UmbralRift_Say(MsgRiftHeartSuhallaRecognition, ACTOR_RIFT_HEART);
  else
    UmbralRift_Say(MsgDarkRiftPre025, ACTOR_RIFT_HEART);
  // The rebuke interrupts Heart and redirects their attention to one another.
  Actor_FaceActor(ACTOR_RIFT_MYSTERY, ACTOR_RIFT_HEART, 8);
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, 12);
  UmbralRift_Say(MsgDarkRiftPre028, ACTOR_RIFT_MYSTERY);
  if (GameFlag_Get(FLAG_DARK_HEART_BEATEN))
    UmbralRift_Say(MsgRiftMysterySuhallaRebuke, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre029, ACTOR_RIFT_HEART);
  UmbralRift_Say(MsgDarkRiftPre030, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre038, ACTOR_RIFT_MYSTERY);

  Sound_PlaySong(SE_THUNDER_LOUD);
  PaletteFade_SetTarget(RGB(31, 31, 31), PALETTES_ALL);
  PaletteFade_StartInterpolation(1);
  MapGrid_SetShake(PIXELS(4), PIXELS(4), Q16_ONE);
  Event_WaitFrames(8);
  PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolation(16);
  MapGrid_SetShake(-1, -1, 9 * Q16_ONE / 10);
  MapGrid_WaitForShakeToSettle();
  // Eventforge: the recoil stays on the lower floor. Skip the walk if Isaac
  // approached from Heart's side, so the script never pushes through him.
  if (Actor_Get(ACTOR_PARTY_LEADER)->x.part.pixel < 352 ||
      Actor_Get(ACTOR_PARTY_LEADER)->z.part.pixel < 112 ||
      Actor_Get(ACTOR_PARTY_LEADER)->z.part.pixel > 192) {
    FieldCamera_MoveWithinMapBounds(PIXELS(352), PIXELS(12), PIXELS(160), 1);
    FieldCamera_WaitForArrival();
    Actor_SetSpeed(ACTOR_RIFT_HEART, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_RIFT_HEART, 392, 152);
    Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, 0);
    Event_WaitFrames(12);
    Actor_SetSpeed(ACTOR_RIFT_HEART, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_RIFT_HEART, 376, 152);
    FieldCamera_MoveWithinMapBounds(PIXELS(352), PIXELS(12), PIXELS(160), 1);
    FieldCamera_WaitForArrival();
  }
  Actor_ConfigureSpriteColor(ACTOR_RIFT_HEART, SPRITE_COLOR_NORMAL);
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, 12);
  UmbralRift_Say(MsgDarkRiftPre039, ACTOR_RIFT_HEART);
  UmbralRift_Say(MsgDarkRiftPre040, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre041, ACTOR_RIFT_HEART);
  UmbralRift_Say(MsgDarkRiftPre051, ACTOR_RIFT_HEART);
  UmbralRift_Say(MsgDarkRiftPre052, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre042, ACTOR_RIFT_MYSTERY);
  Event_WaitFrames(30);
  // Only the revised Mercury reunion establishes this fact on-screen.
  // Legacy saves retain the original question rather than assume knowledge.
  if (GameFlag_Get(FLAG_WEYARD_ALEX_DISCLOSED))
    UmbralRift_Say(MsgWeyardRiftAlexFriend, ACTOR_MIA);
  else
    UmbralRift_Say(MsgDarkRiftPre047, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftPre048, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre049, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre050, ACTOR_RIFT_MYSTERY);
  Event_WaitFrames(20);
  UmbralRift_Say(MsgDarkRiftPre054, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre055, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre056, ACTOR_RIFT_HEART);
  UmbralRift_Say(MsgDarkRiftPre057, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre058, ACTOR_RIFT_HEART);
  UmbralRift_Say(MsgDarkRiftPre059, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre060, ACTOR_RIFT_HEART);
  Event_WaitFrames(30);
  UmbralRift_Say(MsgDarkRiftPre065, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre067, ACTOR_RIFT_MYSTERY);
  Actor_ConfigureSpriteColor(ACTOR_RIFT_HEART, SPRITE_COLOR_NORMAL);
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, 12);
  UmbralRift_Say(MsgDarkRiftPre070, ACTOR_RIFT_HEART);
  Actor_FaceActor(ACTOR_RIFT_MYSTERY, ACTOR_PARTY_LEADER, 12);
  UmbralRift_Say(MsgDarkRiftPre080, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftPre081, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre011, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftPre012, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre013, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftPre014, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre087, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftPre088, ACTOR_GARET);
  UmbralRift_Say(MsgDarkRiftPre015, ACTOR_PARTY_LEADER);
  UmbralRift_Say(MsgDarkRiftPre016, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre089, ACTOR_RIFT_MYSTERY);
  UmbralRift_Say(MsgDarkRiftPre090, ACTOR_PARTY_LEADER);
  Actor_FaceActor(ACTOR_RIFT_MYSTERY, ACTOR_RIFT_HEART, 8);
  UmbralRift_Say(MsgDarkRiftPre093, ACTOR_RIFT_MYSTERY);
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, 8);
  UmbralRift_Say(MsgDarkRiftPre094, ACTOR_RIFT_HEART);
  // They face Isaac together only once the order has been accepted.
  Actor_FaceActor(ACTOR_RIFT_MYSTERY, ACTOR_PARTY_LEADER, 0);
  Actor_FaceActor(ACTOR_RIFT_HEART, ACTOR_PARTY_LEADER, 12);
  oldSpecial = gSaveBlock.special;
  oldMusic = gSaveBlock.battleMusic;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 7);
  // Only a confirmed request may set the pending fight and reset its result.
  if (gFieldWork->encounter == 389) {
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_DARK_RIFT_FOUGHT);
    Event_SetAfterBattleDestination((s32)&SceneId_UmbralThrone,
                                    UMBRAL_THRONE_FROM_RIFT_BATTLE);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gFieldWork->encounter = 0;
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}

static struct SceneEntrance sUmbralThroneEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 328, 0, 616, FACING_NORTH, 0, -1, -1,
     -1, -1, 0},
    {UMBRAL_THRONE_FROM_RIFT_BATTLE, CONDITION_ALWAYS, 328, 0, 144,
     FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

static u32 sUmbralThroneExits[] = {
    SCENE_EXITS(UmbralThrone),
    SCENE_EXIT(UMBRAL_THRONE_TO_BEACON, UmbralBeacon, UMBRAL_BEACON_FROM_THRONE),
    SCENE_EXITS(UmbralFountain),
    SCENE_EXIT(UMBRAL_FOUNTAIN_TO_WORLD_MAP, WorldMap, WORLD_MAP_FROM_UMBRAL_RIFT),
    SCENE_EXIT(UMBRAL_FOUNTAIN_TO_LEFT_ARCH, UmbralCrossbone, ENTRANCE_DEFAULT),
    SCENE_EXIT(UMBRAL_FOUNTAIN_TO_RIGHT_ARCH, UmbralMemory, UMBRAL_MEMORY_FROM_STAIR),
    SCENE_EXIT(UMBRAL_FOUNTAIN_TO_CAUSEWAY, UmbralCauseway, ENTRANCE_DEFAULT),
    SCENE_EXITS(UmbralMaze),
    SCENE_EXIT(UMBRAL_MAZE_TO_FOUNTAIN, UmbralFractured, UMBRAL_FRACTURED_FROM_MAZE),
    SCENE_EXIT(UMBRAL_MAZE_TO_TOP_DOOR, UmbralMemory, ENTRANCE_DEFAULT),
    SCENE_EXIT(UMBRAL_MAZE_TO_RITUAL, UmbralRitual, ENTRANCE_DEFAULT),
    SCENE_EXIT(EDITOR_MAZE_TO_HARMEL_WEST, EditorExportTrial, ENTRANCE_DEFAULT),
    SCENE_EXIT(EDITOR_MAZE_TO_HARMEL_EAST, EditorExportTrial, EDITOR_HARMEL_FROM_EAST),
    SCENE_EXITS(UmbralMemory),
    SCENE_EXIT(UMBRAL_MEMORY_TO_MAZE, UmbralMaze, UMBRAL_MAZE_FROM_TOP_DOOR),
    SCENE_EXIT(UMBRAL_MEMORY_TO_STAIR, UmbralFountain, UMBRAL_FOUNTAIN_FROM_RIGHT_ARCH),
    SCENE_EXIT(UMBRAL_MEMORY_TO_ARCHIVE, UmbralArchive, ENTRANCE_DEFAULT),
    SCENE_EXITS(UmbralArchive),
    SCENE_EXIT(UMBRAL_ARCHIVE_TO_MEMORY, UmbralMemory, UMBRAL_MEMORY_FROM_ARCHIVE),
    SCENE_EXITS(UmbralCauseway),
    SCENE_EXIT(UMBRAL_CAUSEWAY_TO_FOUNTAIN, UmbralFountain, UMBRAL_FOUNTAIN_FROM_CAUSEWAY),
    SCENE_EXIT(UMBRAL_CAUSEWAY_TO_THRONE, UmbralNexus, ENTRANCE_DEFAULT),
    SCENE_EXITS(UmbralNexus),
    SCENE_EXIT(UMBRAL_NEXUS_TO_CAUSEWAY, UmbralCauseway, UMBRAL_CAUSEWAY_FROM_THRONE),
    SCENE_EXIT(UMBRAL_NEXUS_TO_BEACON, UmbralBeacon, ENTRANCE_DEFAULT),
    SCENE_EXITS(UmbralRitual),
    SCENE_EXIT(UMBRAL_RITUAL_TO_MAZE, UmbralMaze, UMBRAL_MAZE_FROM_RITUAL),
    SCENE_EXIT(2, ForbiddenSanctum, ENTRANCE_DEFAULT),
    SCENE_EXITS(ForbiddenSanctum),
    SCENE_EXIT(1, UmbralRitual, 2),
    SCENE_EXITS(UmbralCrossbone),
    SCENE_EXIT(UMBRAL_CROSSBONE_TO_FOUNTAIN, UmbralFountain, UMBRAL_FOUNTAIN_FROM_LEFT_ARCH),
    SCENE_EXIT(UMBRAL_CROSSBONE_TO_MAZE, UmbralFractured, ENTRANCE_DEFAULT),
    SCENE_EXITS(UmbralFractured),
    SCENE_EXIT(UMBRAL_FRACTURED_TO_CROSSBONE, UmbralCrossbone, UMBRAL_CROSSBONE_FROM_MAZE),
    SCENE_EXIT(UMBRAL_FRACTURED_TO_MAZE, UmbralMaze, ENTRANCE_DEFAULT),
    SCENE_EXITS(UmbralBeacon),
    SCENE_EXIT(UMBRAL_BEACON_TO_CAUSEWAY, UmbralNexus, UMBRAL_NEXUS_FROM_BEACON),
    SCENE_EXIT(UMBRAL_BEACON_TO_THRONE, UmbralThrone, ENTRANCE_DEFAULT),
    SCENE_EXITS(EditorExportTrial),
    SCENE_EXIT(EDITOR_HARMEL_TO_MAZE_WEST, UmbralMaze, EDITOR_MAZE_FROM_HARMEL_WEST),
    SCENE_EXIT(EDITOR_HARMEL_TO_MAZE_EAST, UmbralMaze, EDITOR_MAZE_FROM_HARMEL_EAST),
    SCENE_EXIT(EDITOR_HARMEL_TO_CHAPEL, HarmelChapel, ENTRANCE_DEFAULT),
    SCENE_EXITS(HarmelChapel),
    SCENE_EXIT(EDITOR_CHAPEL_TO_HARMEL, EditorExportTrial, EDITOR_HARMEL_FROM_CHAPEL),
    SCENE_EXITS_END,
};

static struct ActorTemplate sUmbralThroneActorTemplates[] = {
    // ??? commands the centered dais; Heart stands below, east of its stairs.
    // Both remain accessible from the original approach, and neither blocks the return seal.
    {SPRITE_MYSTERY_SEEN, FLAG_DARK_RIFT_BEATEN, MOVEMENT_TYPE_STAND,
     PIXELS(328), 0, PIXELS(104), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_HEART, FLAG_DARK_RIFT_BEATEN, MOVEMENT_TYPE_STAND,
     PIXELS(376), 0, PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};

static struct Trigger sUmbralThroneTriggers[] = {
    {TRIGGER_TALK, ACTOR_RIFT_MYSTERY, FLAG_DARK_RIFT_BEATEN,
     EVENT(UmbralRift_TalkToMystery)},
    {TRIGGER_TALK, ACTOR_RIFT_HEART, FLAG_DARK_RIFT_BEATEN,
     EVENT(UmbralRift_TalkToMystery)},
    {TRIGGER_EXIT, UMBRAL_THRONE_TO_BEACON, CONDITION_ALWAYS,
     UMBRAL_THRONE_TO_BEACON},
    {TRIGGERS_END},
};

static struct SceneEntrance sUmbralFountainEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 136, 0, 232, FACING_NORTH, 0, -1, -1,
     -1, -1, 0},
    {UMBRAL_FOUNTAIN_FROM_LEFT_ARCH, CONDITION_ALWAYS, 56, 0, 88, FACING_SOUTH,
     0, -1, -1, -1, -1, 0},
    {UMBRAL_FOUNTAIN_FROM_RIGHT_ARCH, CONDITION_ALWAYS, 216, 0, 88,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {UMBRAL_FOUNTAIN_FROM_CAUSEWAY, CONDITION_ALWAYS, 136, 0, 232,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

static struct ActorTemplate sUmbralFountainActorTemplates[] = {
    // The rift light at the pool's edge, before the statue: there once the
    // Memory Room's orb is lit.
    {SPRITE_FLOATING_LIGHT, IF_FLAG_SET(FLAG_DARK_RIFT_SEAL_LIT),
     MOVEMENT_TYPE_STAND, PIXELS(136), 0, PIXELS(200), FACING_SOUTH,
     TALK_FACING_KEEP, 0},
    // ??? and Heart on the ledge toward the left arch, the first time.
    {SPRITE_MYSTERY_SEEN, FLAG_DARK_RIFT_PAIR_FOUNTAIN, MOVEMENT_TYPE_STAND,
     PIXELS(56), 0, PIXELS(184), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_HEART, FLAG_DARK_RIFT_PAIR_FOUNTAIN,
     MOVEMENT_TYPE_STAND, PIXELS(80), 0, PIXELS(192), FACING_SOUTH,
     TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};

static struct ActorTemplate sUmbralMazeActorTemplates[] = {
    // Stage the echoes on the west floor, away from the Crossbone arrival.
    {SPRITE_MYSTERY_SEEN, FLAG_DARK_RIFT_PAIR_MAZE, MOVEMENT_TYPE_STAND,
     PIXELS(296), 0, PIXELS(520), FACING_EAST, TALK_FACING_KEEP, 0},
    {SPRITE_HEART, FLAG_DARK_RIFT_PAIR_MAZE,
     MOVEMENT_TYPE_STAND, PIXELS(272), 0, PIXELS(520), FACING_EAST,
     TALK_FACING_KEEP, 0},
    {SPRITE_VENGEFUL_WRAITH, FLAG_RIFT_WRAITH_APPROACHED,
     MOVEMENT_TYPE_STAND, PIXELS(440), 0, PIXELS(280), FACING_WEST,
     TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};

static struct ActorTemplate sUmbralMemoryActorTemplates[] = {
    // The dark orb, against the back wall: out of the walkway (row 10) that
    // joins the two halves of the room, so it no longer blocks the stair.
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), 0,
     PIXELS(98), FACING_SOUTH, TALK_FACING_KEEP, 0},
    // ??? and Heart in the middle of Isaac's home, the first time (gone after
    // the echo, so they never block the walkway).
    {SPRITE_MYSTERY_SEEN, FLAG_DARK_RIFT_PAIR_MEMORY, MOVEMENT_TYPE_STAND,
     PIXELS(104), 0, PIXELS(166), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_HEART, FLAG_DARK_RIFT_PAIR_MEMORY,
     MOVEMENT_TYPE_STAND, PIXELS(168), 0, PIXELS(166), FACING_SOUTH,
     TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};

static struct ActorTemplate sUmbralCausewayActorTemplates[] = {
    // The rift light at the foot of the causeway, beside the walk.
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(104),
     0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0},
    // Each pool shows a dormant Sol seal or a floating Mercury light.
    // The positions are off the walking loops; flags choose one actor per pool.
    {SPRITE_SUN_DISC, FLAG_RIFT_CAUSEWAY_WEST, MOVEMENT_TYPE_STAND, PIXELS(72),
     0, PIXELS(200), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FLOATING_LIGHT, IF_FLAG_SET(FLAG_RIFT_CAUSEWAY_WEST), MOVEMENT_TYPE_STAND, PIXELS(72),
     0, PIXELS(200), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_SUN_DISC, FLAG_RIFT_CAUSEWAY_EAST, MOVEMENT_TYPE_STAND, PIXELS(168),
     0, PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FLOATING_LIGHT, IF_FLAG_SET(FLAG_RIFT_CAUSEWAY_EAST), MOVEMENT_TYPE_STAND, PIXELS(168),
     0, PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};

/// The first interaction after the fight seals the anchor; later visits can
/// still use the gateway to explore the stabilized rooms.
static void UmbralRift_EnterRiftLight(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_DARK_RIFT_BEATEN) != 0 &&
      GameFlag_Get(FLAG_DARK_RIFT_ANCHOR_SEALED) == 0)
    UmbralRift_CloseAnchor();
  else {
    if (GameFlag_Get(FLAG_DARK_RIFT_GATE_SEEN) == 0)
      UmbralRift_GateEvent();
    Import_EventSetExitRequest(UMBRAL_FOUNTAIN_TO_CAUSEWAY);
  }
  Event_End();
}

/// The dark orb lights, and the seal in the Fountain Hall opens.
static void UmbralRift_LightOrb(void) {
  Event_Start();
  Actor_ConfigureSpriteColor(ACTOR_RIFT_FEATURE, SPRITE_COLOR_WHITE);
  Event_WaitFrames(20);
  Actor_ConfigureSpriteColor(ACTOR_RIFT_FEATURE, SPRITE_COLOR_NORMAL);
  Sound_PlaySong(SE_WARP);
  GameFlag_Set(FLAG_DARK_RIFT_SEAL_LIT);
  UmbralRift_OrbDialogue();
  Event_End();
}

/// Crossing the narrow outer ledges closes two independent resonance paths.
/// No changes to the anchor, Wraith or story progression. Either order works.
static void UmbralRift_ChargeCauseway(s32 step) {
  s32 flag;
  if (step == UMBRAL_CAUSEWAY_WEST_STEP) {
    flag = FLAG_RIFT_CAUSEWAY_WEST;
  } else if (step == UMBRAL_CAUSEWAY_EAST_STEP) {
    flag = FLAG_RIFT_CAUSEWAY_EAST;
  } else return;
  if (GameFlag_Get(flag)) return;
  GameFlag_Set(flag);
  // Re-evaluate the three placed decorations only; the party is not respawned.
  Actor_Respawn();
  Sound_PlaySong(SE_WARP);
}

/// The rest point remains freely available. Both charged ledges condense
/// one portable crystal; a full bag leaves the claim available for retry.
static void UmbralRift_Rest(void) {
  Event_Start();
  Actor_ConfigureSpriteColor(ACTOR_RIFT_FEATURE, SPRITE_COLOR_WHITE);
  Party_RestoreHpPp(1);
  Event_WaitFrames(20);
  Actor_ConfigureSpriteColor(ACTOR_RIFT_FEATURE, SPRITE_COLOR_NORMAL);
  if (!GameFlag_Get(FLAG_RIFT_CAUSEWAY_CLAIMED)) {
    if (!GameFlag_Get(FLAG_RIFT_CAUSEWAY_WEST) ||
        !GameFlag_Get(FLAG_RIFT_CAUSEWAY_EAST)) {
      FieldMessage_Show(MsgRiftCausewayCircuitHint, 1);
    } else if (PartyInventory_Add(ITEM_PSY_CRYSTAL) == -1) {
      FieldMessage_Show(MsgRiftCausewayCircuitFull, 1);
    } else {
      GameFlag_Set(FLAG_RIFT_CAUSEWAY_CLAIMED);
      FieldMessage_Show(MsgRiftCausewayCircuitDone, 1);
      ItemDisplay_ShowItem(ITEM_PSY_CRYSTAL, 3);
    }
  }
  Event_End();
}

static struct Trigger sUmbralFountainTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_FOUNTAIN_TO_WORLD_MAP, CONDITION_ALWAYS,
     UMBRAL_FOUNTAIN_TO_WORLD_MAP},
    {TRIGGER_EXIT, UMBRAL_FOUNTAIN_TO_LEFT_ARCH, CONDITION_ALWAYS,
     UMBRAL_FOUNTAIN_TO_LEFT_ARCH},
    // The right arch is a shortcut only once the Memory Room has been reached
    // through the maze; before that it leads nowhere.
    {TRIGGER_EXIT, UMBRAL_FOUNTAIN_TO_RIGHT_ARCH,
     IF_FLAG_SET(FLAG_DARK_RIFT_SHORTCUT_OPEN), UMBRAL_FOUNTAIN_TO_RIGHT_ARCH},
    {TRIGGER_TALK, ACTOR_RIFT_FEATURE, IF_FLAG_SET(FLAG_DARK_RIFT_SEAL_LIT),
     EVENT(UmbralRift_EnterRiftLight)},
    {TRIGGER_STEP, UMBRAL_ECHO_STEP, FLAG_DARK_RIFT_PAIR_FOUNTAIN,
     EVENT(UmbralRift_ApproachFountainEcho)},
    {TRIGGERS_END},
};

static struct SceneEntrance sUmbralMazeEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 424, 0, 504, FACING_NORTH, 0, -1, -1,
     -1, -1, 0},
    {UMBRAL_MAZE_FROM_TOP_DOOR, CONDITION_ALWAYS, 552, 0, 56, FACING_SOUTH, 0,
     -1, -1, -1, -1, 0},
    // Back out of the Ritual Room, below the east door.
    {UMBRAL_MAZE_FROM_RITUAL, CONDITION_ALWAYS, 424, 0, 280, FACING_SOUTH, 0,
     -1, -1, -1, -1, 0},
    {EDITOR_MAZE_FROM_HARMEL_WEST, CONDITION_ALWAYS, 296, 0, 56, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {EDITOR_MAZE_FROM_HARMEL_EAST, CONDITION_ALWAYS, 440, 0, 56, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

static struct Trigger sUmbralMazeTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_MAZE_TO_FOUNTAIN, CONDITION_ALWAYS,
     UMBRAL_MAZE_TO_FOUNTAIN},
    {TRIGGER_EXIT, UMBRAL_MAZE_TO_TOP_DOOR, CONDITION_ALWAYS,
     UMBRAL_MAZE_TO_TOP_DOOR},
    {TRIGGER_EXIT, UMBRAL_MAZE_TO_RITUAL, CONDITION_ALWAYS,
     UMBRAL_MAZE_TO_RITUAL},
    {TRIGGER_EXIT, EDITOR_MAZE_TO_HARMEL_WEST, CONDITION_ALWAYS, EDITOR_MAZE_TO_HARMEL_WEST},
    {TRIGGER_EXIT, EDITOR_MAZE_TO_HARMEL_EAST, CONDITION_ALWAYS, EDITOR_MAZE_TO_HARMEL_EAST},
    {TRIGGER_STEP, UMBRAL_ECHO_STEP, FLAG_DARK_RIFT_PAIR_MAZE,
     EVENT(UmbralRift_ApproachMazeEcho)},
    {TRIGGER_STEP, UMBRAL_WRAITH_APPROACH_STEP, FLAG_RIFT_WRAITH_APPROACHED,
     EVENT(UmbralRift_WraithApproach)},
    {TRIGGER_TALK, ACTOR_MAZE_WRAITH, FLAG_RIFT_WRAITH_APPROACHED,
     EVENT(UmbralRift_WraithApproach)},
    {TRIGGERS_END},
};

static void UmbralRift_EnterArchive(void) {
  Event_Start();
  Event_SetMessageId(MsgRiftArchiveOffer);
  Event_OpenMessage(ACTOR_PARTY_LEADER, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
    Sound_PlaySong(SE_WARP);
    Import_EventSetExitRequest(UMBRAL_MEMORY_TO_ARCHIVE);
  }
  Event_End();
}

static struct SceneEntrance sUmbralMemoryEntrances[] = {
    // Distinct entrance: does not grant the Maze shortcut on return.
    {UMBRAL_MEMORY_FROM_ARCHIVE, CONDITION_ALWAYS, 80, 0, 256, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 80, 0, 256, FACING_NORTH, 0, -1, -1,
     -1, -1, 0},
    {UMBRAL_MEMORY_FROM_STAIR, CONDITION_ALWAYS, 72, 0, 104, FACING_SOUTH, 0,
     -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

static struct Trigger sUmbralMemoryTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_MEMORY_TO_MAZE, CONDITION_ALWAYS,
     UMBRAL_MEMORY_TO_MAZE},
    {TRIGGER_EXIT, UMBRAL_MEMORY_TO_STAIR, CONDITION_ALWAYS,
     UMBRAL_MEMORY_TO_STAIR},
    {TRIGGER_TALK, ACTOR_RIFT_FEATURE, FLAG_DARK_RIFT_SEAL_LIT,
     EVENT(UmbralRift_LightOrb)},
    {TRIGGER_TALK, ACTOR_RIFT_FEATURE, IF_FLAG_SET(FLAG_DARK_RIFT_SEAL_LIT),
     EVENT(UmbralRift_EnterArchive)},
    {TRIGGER_STEP, UMBRAL_ECHO_STEP, FLAG_DARK_RIFT_PAIR_MEMORY,
     EVENT(UmbralRift_ApproachMemoryEcho)},
    {TRIGGERS_END},
};

static struct SceneEntrance sUmbralCausewayEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 120, 0, 264, FACING_NORTH, 0, -1, -1,
     -1, -1, 0},
    {UMBRAL_CAUSEWAY_FROM_THRONE, CONDITION_ALWAYS, 120, 0, 88, FACING_SOUTH, 0,
     -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

static struct Trigger sUmbralCausewayTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_CAUSEWAY_TO_FOUNTAIN, CONDITION_ALWAYS,
     UMBRAL_CAUSEWAY_TO_FOUNTAIN},
    {TRIGGER_EXIT, UMBRAL_CAUSEWAY_TO_THRONE, CONDITION_ALWAYS,
     UMBRAL_CAUSEWAY_TO_THRONE},
    {TRIGGER_STEP, UMBRAL_CAUSEWAY_WEST_STEP, FLAG_RIFT_CAUSEWAY_WEST, EVENT(UmbralRift_ChargeCauseway)},
    {TRIGGER_STEP, UMBRAL_CAUSEWAY_EAST_STEP, FLAG_RIFT_CAUSEWAY_EAST, EVENT(UmbralRift_ChargeCauseway)},
    {TRIGGER_TALK, ACTOR_RIFT_FEATURE, CONDITION_ALWAYS, EVENT(UmbralRift_Rest)},
    {TRIGGERS_END},
};

/// Karis speaks: seen at last in her own cloak, no longer a black shape.
static void UmbralRift_KarisSay(s32 message, s32 actor) {
  Actor_ConfigureSpriteColor(ACTOR_RITUAL_KARIS, SPRITE_COLOR_NORMAL);
  // Her own lines show her mugshot; the party's keep theirs.
  if (actor == ACTOR_RITUAL_KARIS)
    GameFlag_Set(FLAG_DARK_WRAITH_SPEAKING);
  UmbralRift_Say(message, actor);
  GameFlag_Clear(FLAG_DARK_WRAITH_SPEAKING);
  Actor_ConfigureSpriteColor(ACTOR_RITUAL_KARIS, SPRITE_COLOR_NORMAL);
}

// Only an actual spoken encounter changes this greeting. The silent
// Fractured Hall glimpse cannot establish that she knows Ivan's name.
static void UmbralRift_RitualGreeting(void) {
  if (GameFlag_Get(FLAG_RIFT_WRAITH_APPROACHED)) {
    UmbralRift_KarisSay(MsgRiftWraithRitualRecognizes, ACTOR_RITUAL_KARIS);
    UmbralRift_KarisSay(RIFT_GATE_TOLD ? MsgRiftGateWhatDid : MsgRiftWraithRitualIvan, ACTOR_IVAN);
    UmbralRift_KarisSay(MsgRiftWraithRitualReply, ACTOR_RITUAL_KARIS);
  } else {
    UmbralRift_KarisSay(MsgDarkRiftKaris001, ACTOR_RITUAL_KARIS);
    UmbralRift_KarisSay(RIFT_GATE_TOLD ? MsgRiftGateIvanKnows : MsgDarkRiftKaris002, ACTOR_IVAN);
    UmbralRift_KarisSay(MsgDarkRiftKaris003, ACTOR_RITUAL_KARIS);
  }
}

/// The Wraith recognizes Ivan, despises his companions, and attacks.
static void UmbralRift_SeeRitual(void) {
  s16 oldSpecial, oldMusic;
  if (GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN) ||
      GameFlag_Get(FLAG_DARK_RIFT_KARIS_FOUGHT) ||
      gFieldWork->encounter != 0 || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
      GameFlag_Get(FLAG_LINK_BATTLE)) return;
  Event_Start();
  // Frame both figures above the fixed dialogue band without moving either.
  FieldCamera_MoveWithinMapBounds(PIXELS(136), -1, PIXELS(144), 1);
  FieldCamera_WaitForArrival();
  UmbralRift_RitualGreeting();
  UmbralRift_KarisSay(MsgDarkRiftKaris010, ACTOR_GARET);
  UmbralRift_KarisSay(MsgDarkRiftKaris011, ACTOR_RITUAL_KARIS);
  UmbralRift_KarisSay(MsgDarkRiftKaris012, ACTOR_MIA);
  UmbralRift_KarisSay(MsgDarkRiftKaris013, ACTOR_RITUAL_KARIS);
  UmbralRift_KarisSay(MsgDarkRiftKaris014, ACTOR_PARTY_LEADER);
  UmbralRift_KarisSay(MsgDarkRiftKaris006, ACTOR_RITUAL_KARIS);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  oldSpecial = gSaveBlock.special;
  oldMusic = gSaveBlock.battleMusic;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_UMBRAL_KARIS, 0);
  // Zone 107 slot zero is the single Wraith formation (390).
  if (gFieldWork->encounter == 390) {
    // Discard any result from a previous encounter only after the new request
    // has been confirmed. A stale result cannot authorize this reward.
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_DARK_RIFT_KARIS_FOUGHT);
    Event_SetAfterBattleDestination((s32)&SceneId_UmbralRitual,
                                    UMBRAL_RITUAL_FROM_KARIS_BATTLE);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gFieldWork->encounter = 0;
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}

/// After the fight the Wraith reveals her relationship to Ivan, then fades.
static void UmbralRift_KarisAftermath(void) {
  Event_Start();
  // The chest is registered on a verified victory return, but must remain
  // hidden until the Wraith fades during this cutscene.
  TreasureSpot_SetPosition(UMBRAL_RITUAL_CHEST, 0, 0);
  // Ivan stands with Isaac: it is him she is speaking to.
  Actor_SetPosition(ACTOR_IVAN, PIXELS(156), PIXELS(76));
  Actor_ConfigureSpriteColor(ACTOR_IVAN, SPRITE_COLOR_NORMAL);
  Actor_SetSpritePriority(ACTOR_IVAN, 1);
  Actor_FaceDirection(ACTOR_IVAN, FACING_SOUTH, 0);
  // The scene is still dark here: bring it in first, as the dais does.
  MapGrid_CenterOnFollowedPoint();
  WaitFrames(1);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  UmbralRift_KarisSay(MsgDarkRiftKaris004, ACTOR_RITUAL_KARIS);
  Event_WaitFrames(40);
  UmbralRift_KarisSay(MsgDarkRiftKaris015, ACTOR_RITUAL_KARIS);
  // Her hood falls, and Ivan sees her. She looks at him a while; then she
  // turns away from him, toward the player, to say what she calls him.
  Event_WaitFrames(20);
  Actor_SetPosition(ACTOR_RITUAL_UNHOODED, PIXELS(136), PIXELS(120));
  Actor_SetSpritePriority(ACTOR_RITUAL_UNHOODED, 1);
  Actor_FaceDirection(ACTOR_RITUAL_UNHOODED, FACING_NORTH, 0);
  Import_ActorSetAnimation(ACTOR_RITUAL_UNHOODED, UNHOODED_HOOD_FALLS);
  Actor_ConfigureSpriteColor(ACTOR_RITUAL_KARIS, SPRITE_COLOR_HIDDEN);
  Actor_SetPosition(ACTOR_RITUAL_KARIS, PIXELS(-9), PIXELS(488));
  Event_WaitFrames(50);
  Actor_SetSpeed(ACTOR_IVAN, PIXELS(2) / 5, PIXELS(1) / 5);
  Actor_WalkToAndWait(ACTOR_IVAN, 156, 92);
  Import_ActorSetAnimation(ACTOR_IVAN, ANIM_STAND);
  Event_WaitFrames(50);
  Import_ActorSetAnimation(ACTOR_RITUAL_UNHOODED, ANIM_STAND);
  Actor_FaceDirection(ACTOR_RITUAL_UNHOODED, FACING_WEST, 0);
  Event_WaitFrames(14);
  Actor_FaceDirection(ACTOR_RITUAL_UNHOODED, FACING_SOUTH, 0);
  Event_WaitFrames(60);
  Import_ActorSetAnimation(ACTOR_RITUAL_UNHOODED, UNHOODED_EYES_SHUT);
  Event_WaitFrames(30);
  UmbralRift_Say(MsgDarkRiftKaris016, ACTOR_RITUAL_UNHOODED);
  Event_WaitFrames(60);
  UmbralRift_FlickerOut(ACTOR_RITUAL_UNHOODED, ACTOR_RITUAL_UNHOODED);
  Actor_ConfigureSpriteColor(ACTOR_RITUAL_UNHOODED, SPRITE_COLOR_HIDDEN);
  Actor_SetPosition(ACTOR_RITUAL_UNHOODED, PIXELS(-9), PIXELS(488));
  // Where she stood, the chest she leaves behind.
  TreasureSpot_SetPosition(UMBRAL_RITUAL_CHEST, -1, -1);
  GameFlag_Set(FLAG_DARK_RIFT_KARIS_BEATEN);
  if (RIFT_GATE_TOLD) {
    Actor_ShowEmote(ACTOR_IVAN, EMOTE_ELLIPSIS, 60);
    UmbralRift_Say(MsgRiftGateFought, ACTOR_IVAN);
    UmbralRift_Say(MsgRiftGateHadTo, ACTOR_GARET);
    UmbralRift_Say(MsgRiftGateDad, ACTOR_IVAN);
    UmbralRift_Say(MsgRiftGateAllRight, ACTOR_MIA);
    UmbralRift_Say(MsgRiftGateFindAgain, ACTOR_IVAN);
    goto comforted;
  }
  UmbralRift_Say(MsgDarkRiftKaris005, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftKaris017, ACTOR_GARET);
  // Only the spoken Maze encounter gives Ivan her exact words.
  if (GameFlag_Get(FLAG_RIFT_WRAITH_APPROACHED))
    UmbralRift_Say(MsgRiftWraithIvanAge, ACTOR_IVAN);
  // He cannot say "never" of the woman he saw on the lake or at the Observatory.
  else if (GameFlag_Get(FLAG_BLACKMERE_WRAITH_SEEN) ||
           GameFlag_Get(FLAG_OBSERVATORY_FIGURES_SEEN))
    UmbralRift_Say(MsgRiftWraithIvanSeen, ACTOR_IVAN);
  else
    UmbralRift_Say(GameFlag_Get(FLAG_RIFT_WRAITH_GLIMPSED) ?
                   MsgRiftWraithIvanAfter : MsgDarkRiftKaris018, ACTOR_IVAN);
  UmbralRift_Say(MsgDarkRiftKaris019, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftKaris020, ACTOR_IVAN);
comforted:
  UmbralRift_Say(MsgDarkRiftKaris021, ACTOR_PARTY_LEADER);
  Actor_WalkToAndWait(ACTOR_IVAN, 136, 72);
  Actor_SetPosition(ACTOR_IVAN, 0, 0);
  GameFlag_Set(FLAG_DARK_RIFT_RITUAL_SEEN);
  Event_End();
}

static struct SceneEntrance sUmbralRitualEntrances[] = {
    // Through the maze's east door, under the arch.
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 136, 0, 72, FACING_SOUTH, 0, -1, -1,
     -1, -1, 0},
    {UMBRAL_RITUAL_FROM_KARIS_BATTLE, CONDITION_ALWAYS, 136, 0, 72,
     FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {2, CONDITION_ALWAYS, 424, 0, 72, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

static struct ActorTemplate sUmbralRitualActorTemplates[] = {
    // Karis at the pentagram's heart, facing the arch: her own sprite, with no
    // portrait of its own (her lines show her mugshot,
    // FLAG_DARK_WRAITH_SPEAKING), and Mia's young woman's voice.
    {SPRITE_VENGEFUL_WRAITH, FLAG_DARK_RIFT_KARIS_BEATEN,
     MOVEMENT_TYPE_STAND, PIXELS(136), 0, PIXELS(120), FACING_NORTH,
     TALK_FACING_KEEP, 0},
    {SPRITE_WRAITH_UNHOODED, FLAG_DARK_RIFT_KARIS_BEATEN,
     MOVEMENT_TYPE_STAND, PIXELS(-9), 0, PIXELS(488), FACING_NORTH,
     TALK_FACING_KEEP, 0},
    // Ivan himself, out beside Isaac for what follows the fight.
    {ACTOR_IVAN, FLAG_DARK_RIFT_KARIS_BEATEN, MOVEMENT_TYPE_STAND, 0, 0, 0,
     FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};

static struct Trigger sUmbralRitualTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_RITUAL_TO_MAZE, CONDITION_ALWAYS,
     UMBRAL_RITUAL_TO_MAZE},
    {TRIGGER_STEP, UMBRAL_RITUAL_STEP, FLAG_DARK_RIFT_RITUAL_SEEN,
     EVENT(UmbralRift_SeeRitual)},
    {TRIGGER_TALK, ACTOR_RITUAL_KARIS, FLAG_DARK_RIFT_KARIS_BEATEN,
     EVENT(UmbralRift_SeeRitual)},
    {TRIGGERS_END},
};

static struct Trigger sUmbralRitualRewardTriggers[] = {
    {TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_DARK_RIFT_KARIS_BEATEN), 2},
    {TRIGGER_EXIT, UMBRAL_RITUAL_TO_MAZE, CONDITION_ALWAYS,
     UMBRAL_RITUAL_TO_MAZE},
    {EXAMINE_TRIGGER(EXAMINE_CHEST), UMBRAL_RITUAL_CHEST, FLAG_CHEST_UMBRAL_RITUAL,
     FIND_ITEM(ITEM_KIKUICHIMONJI)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 50, IF_FLAG_SET(FLAG_DARK_RIFT_KARIS_BEATEN),
     EVENT(ForbiddenSanctum_ReadInscription)},
    {TRIGGERS_END},
};

#define UMBRAL_IN_RITUAL() \
  ((s16)gSaveBlock.sceneId == (s32)&SceneId_UmbralRitual)

static struct SceneEntrance sUmbralCrossboneEntrances[] = {
    // Through the Fountain Hall's left arch, at the left door.
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 152, 0, 504, FACING_NORTH, 0, -1, -1,
     -1, -1, 0},
    // Back from the maze, at the right door.
    {UMBRAL_CROSSBONE_FROM_MAZE, CONDITION_ALWAYS, 456, 0, 504, FACING_NORTH, 0,
     -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

/* Optional traces lie away from the door cells. Reveal records local
 * discoveries; examination records evidence for the throne conversation.
 * Neither trace is needed for either exit or for the existing anchor. */
enum { ACTOR_RIFT_WEST_TRACE = ACTOR_FIRST_PLACED, ACTOR_RIFT_EAST_TRACE };
static void UmbralRift_RevealTraces(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 x,z;
  if (!leader) return;
  x=leader->x.part.pixel; z=leader->z.part.pixel;
  if (x>=144 && x<=192 && z>=112 && z<=160)
    GameFlag_Set(FLAG_RIFT_WEST_TRACE_REVEALED);
  else if (x>=448 && x<=496 && z>=96 && z<=144)
    GameFlag_Set(FLAG_RIFT_EAST_TRACE_REVEALED);
}
static void UmbralRift_ReadTrace(s32 revealed, s32 read, s32 other, s32 message) {
  Event_Start();
  if (GameFlag_Get(read)) {
    FieldMessage_Show(GameFlag_Get(other) ? MsgRiftTraceCompleteRecall :
                                           MsgRiftTraceRepeat,1);
  }
  else if (!GameFlag_Get(revealed)) FieldMessage_Show(MsgRiftTraceHint,1);
  else {
    FieldMessage_Show(message,1);
    GameFlag_Set(read);
    if (GameFlag_Get(other)) FieldMessage_Show(MsgRiftTraceCompare,1);
  }
  Event_End();
}
static void UmbralRift_ReadWestTrace(void) {
  UmbralRift_ReadTrace(FLAG_RIFT_WEST_TRACE_REVEALED, FLAG_RIFT_WEST_TRACE_READ,
                       FLAG_RIFT_EAST_TRACE_READ, MsgRiftTraceWest);
}
static void UmbralRift_ReadEastTrace(void) {
  UmbralRift_ReadTrace(FLAG_RIFT_EAST_TRACE_REVEALED, FLAG_RIFT_EAST_TRACE_READ,
                       FLAG_RIFT_WEST_TRACE_READ, MsgRiftTraceEast);
}
static struct ActorTemplate sUmbralCrossboneActorTemplates[] = {
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(168), 0, PIXELS(136), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(472), 0, PIXELS(120), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};

static struct Trigger sUmbralCrossboneTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_CROSSBONE_TO_FOUNTAIN, CONDITION_ALWAYS,
     UMBRAL_CROSSBONE_TO_FOUNTAIN},
    {TRIGGER_EXIT, UMBRAL_CROSSBONE_TO_MAZE, CONDITION_ALWAYS,
     UMBRAL_CROSSBONE_TO_MAZE},
    {TRIGGER_TALK, ACTOR_RIFT_WEST_TRACE, CONDITION_ALWAYS, EVENT(UmbralRift_ReadWestTrace)},
    {TRIGGER_TALK, ACTOR_RIFT_EAST_TRACE, CONDITION_ALWAYS, EVENT(UmbralRift_ReadEastTrace)},
    {PSYNERGY_ANYWHERE(ABILITY_REVEAL, PSYNERGY_PHASE_ACTS), 0, CONDITION_ALWAYS, EVENT(UmbralRift_RevealTraces)},
    {TRIGGERS_END},
};

#define UMBRAL_IN_CROSSBONE() \
  ((s16)gSaveBlock.sceneId == (s32)&SceneId_UmbralCrossbone)

/// The first look at the beacon, halfway up the chamber.
static void UmbralRift_SeeBeacon(void) {
  Event_Start();
  Sound_PlaySong(SE_WARP);
  Event_WaitFrames(20);
  UmbralRift_Say(MsgDarkRiftBeacon002, ACTOR_MIA);
  UmbralRift_Say(MsgDarkRiftBeacon004, ACTOR_IVAN);
  GameFlag_Set(FLAG_DARK_RIFT_BEACON_SEEN);
  Event_End();
}

/// Through the beacon and out in the Throne Hall; the party talks it over the
/// first time.
static void UmbralRift_EnterBeacon(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_DARK_RIFT_BEACON_CROSSED) == 0) {
    UmbralRift_Say(MsgDarkRiftCross002, ACTOR_IVAN);
    UmbralRift_Say(MsgDarkRiftReturnGateHint, ACTOR_IVAN);
    UmbralRift_Say(MsgDarkRiftCross004, ACTOR_PARTY_LEADER);
    GameFlag_Set(FLAG_DARK_RIFT_BEACON_CROSSED);
  }
  Sound_PlaySong(SE_WARP);
  MapGrid_SetShake(PIXELS(2), PIXELS(2), Q16_ONE);
  Event_WaitFrames(16);
  Import_EventSetExitRequest(UMBRAL_BEACON_TO_THRONE);
  Event_End();
}

static struct SceneEntrance sUmbralBeaconEntrances[] = {
    // Through the Causeway's door, out of the arch in the lower room.
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 200, 0, 360, FACING_SOUTH, 0, -1, -1,
     -1, -1, 0},
    // Back out of the Throne Hall, below the beacon.
    {UMBRAL_BEACON_FROM_THRONE, CONDITION_ALWAYS, 168, 0, 152, FACING_SOUTH, 0,
     -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};

static struct ActorTemplate sUmbralBeaconActorTemplates[] = {
    {SCENE_TABLE_END},
};

static struct Trigger sUmbralBeaconTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_BEACON_TO_CAUSEWAY, CONDITION_ALWAYS,
     UMBRAL_BEACON_TO_CAUSEWAY},
    {TRIGGER_STEP, UMBRAL_BEACON_SIGHT_STEP, FLAG_DARK_RIFT_BEACON_SEEN,
     EVENT(UmbralRift_SeeBeacon)},
    {TRIGGER_STEP, UMBRAL_BEACON_STEP, CONDITION_ALWAYS,
     EVENT(UmbralRift_EnterBeacon)},
    {TRIGGERS_END},
};

// Reveal must be cast within two cells of each light. A remote cast cannot
// charge either anchor; the two flags persist independently in cartridge saves.
static void UmbralRift_NexusReveal(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 x, z, flag = 0;
  if (!leader) return;
  x = leader->x.part.pixel;
  z = leader->z.part.pixel;
  if (x >= 120 && x <= 184 && z >= 344 && z <= 408)
    flag = FLAG_RIFT_NEXUS_WEST;
  else if (x >= 456 && x <= 520 && z >= 344 && z <= 408)
    flag = FLAG_RIFT_NEXUS_EAST;
  if (flag && !GameFlag_Get(flag)) {
    GameFlag_Set(flag);
    UmbralRift_ApplyFracturedBridge(flag == FLAG_RIFT_NEXUS_WEST ?
        sNexusWestSignal : sNexusEastSignal);
    Sound_PlaySong(SE_WARP);
    if (GameFlag_Get(FLAG_RIFT_NEXUS_WEST) && GameFlag_Get(FLAG_RIFT_NEXUS_EAST))
      UmbralRift_AnimateNexusConvergence();
  }
}
// Optional lateral shortcuts: the original north-south route and legacy gate stay open.
// Supports are moved into visible sockets only after the two Reveal anchors join the Nexus.
static s32 UmbralRift_NexusJoined(void) {
  return GameFlag_Get(FLAG_RIFT_NEXUS_WEST) && GameFlag_Get(FLAG_RIFT_NEXUS_EAST);
}
static void UmbralRift_SupportHint(s32 west) {
  s32 flag = west ? FLAG_RIFT_NEXUS_SUPPORT_WEST : FLAG_RIFT_NEXUS_SUPPORT_EAST;
  Event_Start();
  FieldMessage_Show(GameFlag_Get(flag) ? MsgRiftSupportRepeat :
    !UmbralRift_NexusJoined() ? MsgRiftSupportDormant :
    west ? MsgRiftSupportWestHint : MsgRiftSupportEastHint, 1);
  Event_End();
}
static void UmbralRift_SupportWestTalk(void) { UmbralRift_SupportHint(1); }
static void UmbralRift_SupportEastTalk(void) { UmbralRift_SupportHint(0); }
static void UmbralRift_SupportFinish(s32 west) {
  Event_Start();
  Sound_PlaySong(SE_WARP);
  UmbralRift_ApplyFracturedBridge(west ? sNexusLateralWest : sNexusLateralEast);
  GameFlag_Set(west ? FLAG_RIFT_NEXUS_SUPPORT_WEST : FLAG_RIFT_NEXUS_SUPPORT_EAST);
  Event_WaitFrames(12);
  FieldMessage_Show(MsgRiftSupportAligned, 1);
  Event_End();
}
static void UmbralRift_SupportMove(void) {
  struct Actor *support = Actor_GetById(ACTOR_NEXUS_SUPPORT_WEST);
  if (!support) return;
  if (GameFlag_Get(FLAG_RIFT_NEXUS_SUPPORT_WEST)) {
    Actor_SetPosition(ACTOR_NEXUS_SUPPORT_WEST, PIXELS(248), PIXELS(360));
    return;
  }
  if (UmbralRift_NexusJoined() && support->x.fixed == PIXELS(248) && support->z.fixed == PIXELS(360)) {
    UmbralRift_SupportFinish(1);
    return;
  }
  Actor_SetPosition(ACTOR_NEXUS_SUPPORT_WEST, PIXELS(232), PIXELS(360));
  UmbralRift_SupportHint(1);
}
static void UmbralRift_SupportForce(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  if (!leader || GameFlag_Get(FLAG_RIFT_NEXUS_SUPPORT_EAST)) return;
  if (!UmbralRift_NexusJoined() || leader->x.part.pixel <= 408 ||
      leader->z.part.pixel < 352 || leader->z.part.pixel > 368) {
    UmbralRift_SupportHint(0);
    return;
  }
  Actor_SetPosition(ACTOR_NEXUS_SUPPORT_EAST, PIXELS(392), PIXELS(360));
  UmbralRift_SupportFinish(0);
}
static void UmbralRift_NexusWest(void) {
  Event_Start();
  FieldMessage_Show(GameFlag_Get(FLAG_RIFT_NEXUS_WEST) ? MsgRiftNexusWest : MsgRiftNexusHint, 1);
  Event_End();
}
static void UmbralRift_NexusEast(void) {
  Event_Start();
  FieldMessage_Show(GameFlag_Get(FLAG_RIFT_NEXUS_EAST) ? MsgRiftNexusEast : MsgRiftNexusHint, 1);
  Event_End();
}
static void UmbralRift_NexusGate(void) {
  Event_Start();
  // Existing saves that reached the throne already can use the shortcut.
  if (GameFlag_Get(FLAG_DARK_RIFT_BEACON_CROSSED) ||
      (GameFlag_Get(FLAG_RIFT_NEXUS_WEST) && GameFlag_Get(FLAG_RIFT_NEXUS_EAST))) {
    Sound_PlaySong(SE_WARP);
    Import_EventSetExitRequest(UMBRAL_NEXUS_TO_BEACON);
  } else {
    FieldMessage_Show(MsgRiftNexusGate, 1);
    // Step off the repeatable seal before returning field control. The
    // reciprocal Beacon entrance is on the same flat, unobstructed aisle.
    Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 328, 136);
  }
  Event_End();
}
static struct SceneEntrance sUmbralNexusEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 328, 0, 632, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {UMBRAL_NEXUS_FROM_BEACON, CONDITION_ALWAYS, 328, 0, 136, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static struct ActorTemplate sUmbralNexusActorTemplates[] = {
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(152), 0, PIXELS(376), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(488), 0, PIXELS(376), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(232), 0, PIXELS(360), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(408), 0, PIXELS(360), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
static struct Trigger sUmbralNexusTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_NEXUS_TO_CAUSEWAY, CONDITION_ALWAYS, UMBRAL_NEXUS_TO_CAUSEWAY},
    {TRIGGER_STEP, UMBRAL_NEXUS_GATE_STEP, CONDITION_ALWAYS, EVENT(UmbralRift_NexusGate)},
    {TRIGGER_TALK, ACTOR_NEXUS_WEST, CONDITION_ALWAYS, EVENT(UmbralRift_NexusWest)},
    {TRIGGER_TALK, ACTOR_NEXUS_EAST, CONDITION_ALWAYS, EVENT(UmbralRift_NexusEast)},
    {TRIGGER_TALK, ACTOR_NEXUS_SUPPORT_WEST, CONDITION_ALWAYS, EVENT(UmbralRift_SupportWestTalk)},
    {TRIGGER_TALK, ACTOR_NEXUS_SUPPORT_EAST, CONDITION_ALWAYS, EVENT(UmbralRift_SupportEastTalk)},
    {PSYNERGY_ON_ACTOR(ABILITY_MOVE), ACTOR_NEXUS_SUPPORT_WEST, CONDITION_ALWAYS, EVENT(UmbralRift_SupportMove)},
    {PSYNERGY_ON_ACTOR(ABILITY_FORCE), ACTOR_NEXUS_SUPPORT_EAST, FLAG_RIFT_NEXUS_SUPPORT_EAST, EVENT(UmbralRift_SupportForce)},
    {PSYNERGY_ANYWHERE(ABILITY_REVEAL, PSYNERGY_PHASE_BEFORE_CAST), 0, CONDITION_ALWAYS, EVENT(UmbralRift_NexusReveal)},
    {TRIGGERS_END},
};

// Two visible bridge rows grow together from their home fragment toward the
// centre. Hidden packed overlay cells are restored as a unit at the end;
// the final grid is identical to the existing saved-state reconstruction.
static void UmbralRift_AnimateFracturedBridge(const struct RiftStrip *strips,
                                             s32 east) {
  const struct RiftStrip *s;
  s32 i, offset;
  for (i = 0; i < strips->width; ++i) {
    offset = east ? strips->width - 1 - i : i;
    for (s = strips; s->x >= 0; ++s) {
      if (s->dy == 18 || s->dy == 19)
        MapGrid_CopyMetatileCellsRect(s->x + offset, s->y, 1, 1,
                                     s->dx + offset, s->dy);
    }
    Event_WaitFrames(4);
  }
  for (s = strips; s->x >= 0; ++s)
    if (s->dy != 18 && s->dy != 19)
      MapGrid_CopyMetatileCellsRect(s->x, s->y, s->width, 1, s->dx, s->dy);
}

// Two inhabited-world fragments, preserved but emptied. No identity or world is disclosed.
// A player can approach either light or speak to it; no PP or optional item is required.
static void UmbralRift_FracturedRemember(s32 flag, s32 message) {
  Event_Start();
  if (!GameFlag_Get(flag)) {
    GameFlag_Set(flag);
    FieldMessage_Show(message, 1);
    // Eventforge camera beats: frame the separated path, then let the
    // donor world's floor materialize in the void. Original gates stay put.
    if (flag == FLAG_RIFT_FRACTURED_VALE) {
      FieldCamera_MoveWithinMapBounds(PIXELS(248), -1, PIXELS(304), 1);
      FieldCamera_WaitForArrival();
      Event_WaitFrames(12);
      Sound_PlaySong(SE_WARP);
      UmbralRift_AnimateFracturedBridge(sFracturedWestBridge, 0);
      // A torn Vale gallery below the original bridge joins the west court.
      // Eventforge camera beat; the same saved memory restores both bridges.
      FieldCamera_MoveWithinMapBounds(PIXELS(176), -1, PIXELS(472), 1);
      FieldCamera_WaitForArrival();
      Event_PlaySong(SE_WARP);
      {
        s32 row;
        const struct RiftStrip *s;
        for (row = 31; row >= 27; --row) {
          for (s = sFracturedWestReturn; s->x >= 0; ++s)
            if (s->dy == row)
              MapGrid_CopyMetatileCellsRect(s->x, s->y, s->width, 1, s->dx, s->dy);
          Event_WaitFrames(6);
        }
      }
      Event_WaitFrames(24);
    } else {
      FieldCamera_MoveWithinMapBounds(PIXELS(448), -1, PIXELS(304), 1);
      FieldCamera_WaitForArrival();
      Event_WaitFrames(12);
      Sound_PlaySong(SE_WARP);
      UmbralRift_AnimateFracturedBridge(sFracturedEastBridge, 1);
    }
    UmbralRift_RestoreCourtFloor();
    Event_WaitFrames(48);
    // The ancient court is already accessible by the southern path. Only
    // when both memories agree does its stone physically meet Kalay's floor.
    if (GameFlag_Get(FLAG_RIFT_FRACTURED_VALE) && GameFlag_Get(FLAG_RIFT_FRACTURED_KALAY)) {
      s32 row;
      const struct RiftStrip *s;
      FieldCamera_MoveWithinMapBounds(PIXELS(576), -1, PIXELS(472), 1);
      FieldCamera_WaitForArrival();
      Sound_PlaySong(SE_WARP);
      for (row = 31; row >= 27; --row) {
        for (s = sFracturedAncientJoin; s->x >= 0; ++s)
          if (s->dy == row)
            MapGrid_CopyMetatileCellsRect(s->x, s->y, s->width, 1, s->dx, s->dy);
        Event_WaitFrames(8);
      }
      Event_WaitFrames(24);
    }
    FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
    FieldCamera_WaitForArrival();
  } else {
    FieldMessage_Show(MsgRiftFracturedRepeat, 1);
  }
  Event_End();
}
static void UmbralRift_FracturedVale(void) {
  UmbralRift_FracturedRemember(FLAG_RIFT_FRACTURED_VALE, MsgRiftFracturedVale);
}
static void UmbralRift_FracturedKalay(void) {
  UmbralRift_FracturedRemember(FLAG_RIFT_FRACTURED_KALAY, MsgRiftFracturedKalay);
}
static void UmbralRift_FracturedGate(void) {
  Event_Start();
  // Previously reached Maze/Memory saves must retain their route.
  if (GameFlag_Get(FLAG_DARK_RIFT_PAIR_MAZE) ||
      GameFlag_Get(FLAG_DARK_RIFT_SHORTCUT_OPEN) ||
      (GameFlag_Get(FLAG_RIFT_FRACTURED_VALE) && GameFlag_Get(FLAG_RIFT_FRACTURED_KALAY))) {
    Sound_PlaySong(SE_WARP);
    UmbralRift_WraithGlimpse();
    Import_EventSetExitRequest(UMBRAL_FRACTURED_TO_MAZE);
  } else {
    FieldMessage_Show(MsgRiftFracturedGate, 1);
    // Leave the step trigger before returning input. The safe retreat is the
    // same flat tile used by the reciprocal Maze entrance, south of the seal.
    Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 376, 120);
  }
  Event_End();
}
static struct SceneEntrance sUmbralFracturedEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 376, 0, 632, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {UMBRAL_FRACTURED_FROM_MAZE, CONDITION_ALWAYS, 376, 0, 120, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static struct ActorTemplate sUmbralFracturedActors[] = {
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(120), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(520), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_VENGEFUL_WRAITH, FLAG_RIFT_WRAITH_GLIMPSED,
     MOVEMENT_TYPE_STAND, PIXELS(392), 0, PIXELS(56), FACING_SOUTH,
     TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
// A third fragment is optional: it cannot unlock or alter the two bridges.
static void UmbralRift_FracturedAncientMemory(void) {
  s32 vale = GameFlag_Get(FLAG_RIFT_FRACTURED_VALE);
  s32 kalay = GameFlag_Get(FLAG_RIFT_FRACTURED_KALAY);
  Event_Start();
  if (vale && kalay)
    FieldMessage_Show(MsgRiftAncientJoined, 1);
  else if (vale)
    FieldMessage_Show(MsgRiftCourtVale, 1);
  else if (kalay)
    FieldMessage_Show(MsgRiftCourtKalay, 1);
  else
    FieldMessage_Show(MsgRiftFracturedAncientMemory, 1);
  Event_End();
}
static struct Trigger sUmbralFracturedTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_FRACTURED_TO_CROSSBONE, CONDITION_ALWAYS, UMBRAL_FRACTURED_TO_CROSSBONE},
    {TRIGGER_STEP, UMBRAL_FRACTURED_VALE_STEP, FLAG_RIFT_FRACTURED_VALE, EVENT(UmbralRift_FracturedVale)},
    {TRIGGER_STEP, UMBRAL_FRACTURED_KALAY_STEP, FLAG_RIFT_FRACTURED_KALAY, EVENT(UmbralRift_FracturedKalay)},
    {TRIGGER_TALK, ACTOR_FRACTURED_VALE, CONDITION_ALWAYS, EVENT(UmbralRift_FracturedVale)},
    {TRIGGER_TALK, ACTOR_FRACTURED_KALAY, CONDITION_ALWAYS, EVENT(UmbralRift_FracturedKalay)},
    {TRIGGER_STEP, UMBRAL_FRACTURED_GATE_STEP, CONDITION_ALWAYS, EVENT(UmbralRift_FracturedGate)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, EVENT(UmbralRift_FracturedAncientMemory)},
    {TRIGGERS_END},
};

// Optional archive: two records can be read in either order. The return is never gated.
// The talk target is already acquired and paused by Scene_TalkToActor.
// Float the record clear of the reader and the dialogue window. From the
// north, lift and move it sideways so the shelves cannot hide it. Restore
// the original anchor before releasing the event (interaction range unchanged).
static s32 UmbralRift_ArchiveRaise(s32 id, s32 *restingX) {
  struct Actor *light = Actor_Get(id);
  struct Actor *leader = Actor_Get(ACTOR_PARTY_LEADER);
  s32 restingY = light->y.fixed;
  s32 dx = leader->x.fixed - light->x.fixed;
  *restingX = light->x.fixed;
  if (dx > -PIXELS(12) && dx < PIXELS(12)) {
    if (leader->z.fixed >= light->z.fixed)
      light->y.fixed += PIXELS(20);
    else {
      light->x.fixed -= PIXELS(20);
      light->y.fixed += PIXELS(28);
    }
  }
  return restingY;
}
static void UmbralRift_ArchiveRecord(s32 actor, s32 flag, s32 msg) {
  s32 x, y;
  Event_Start();
  y = UmbralRift_ArchiveRaise(actor, &x);
  FieldMessage_Show(msg, 1);
  GameFlag_Set(flag);
  Actor_Get(actor)->x.fixed = x;
  Actor_Get(actor)->y.fixed = y;
  Event_End();
}
static void UmbralRift_ArchiveWest(void) {
  UmbralRift_ArchiveRecord(ACTOR_ARCHIVE_WEST, FLAG_RIFT_ARCHIVE_WEST, MsgRiftArchiveWest);
}
static void UmbralRift_ArchiveEast(void) {
  UmbralRift_ArchiveRecord(ACTOR_ARCHIVE_EAST, FLAG_RIFT_ARCHIVE_EAST, MsgRiftArchiveEast);
}
static void UmbralRift_ArchiveReward(void) {
  s32 x, y;
  Event_Start();
  y = UmbralRift_ArchiveRaise(ACTOR_ARCHIVE_REWARD, &x);
  if (GameFlag_Get(FLAG_RIFT_ARCHIVE_CLAIMED)) {
    FieldMessage_Show(MsgRiftArchiveEmpty, 1);
  } else if (!GameFlag_Get(FLAG_RIFT_ARCHIVE_WEST) || !GameFlag_Get(FLAG_RIFT_ARCHIVE_EAST)) {
    FieldMessage_Show(MsgRiftArchiveHint, 1);
  } else if (PartyInventory_Add(ITEM_WATER_OF_LIFE) == -1) {
    FieldMessage_Show(MsgRiftArchiveFull, 1);
  } else {
    GameFlag_Set(FLAG_RIFT_ARCHIVE_CLAIMED);
    FieldMessage_Show(MsgRiftArchiveReward, 1);
    ItemDisplay_ShowItem(ITEM_WATER_OF_LIFE, 3);
  }
  // It also says where the Forbidden Sanctum is, and why to go.
  if (GameFlag_Get(FLAG_RIFT_ARCHIVE_CLAIMED)) {
    FieldMessage_Show(MsgTwinPointer, 1);
    if (!GameFlag_Get(FLAG_TWIN_POINTED) && !GameFlag_Get(FLAG_TWIN_SWORD))
      UmbralRift_Say(MsgTwinIsaacBehind, ACTOR_PARTY_LEADER);
    GameFlag_Set(FLAG_TWIN_POINTED);
  }
  Actor_Get(ACTOR_ARCHIVE_REWARD)->x.fixed = x;
  Actor_Get(ACTOR_ARCHIVE_REWARD)->y.fixed = y;
  Event_End();
}
static struct SceneEntrance sUmbralArchiveEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 312, 0, 568, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static struct ActorTemplate sUmbralArchiveActors[] = {
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(152), 0, PIXELS(280), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(680), 0, PIXELS(216), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FLOATING_LIGHT, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(312), 0, PIXELS(120), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
static struct Trigger sUmbralArchiveTriggers[] = {
    {TRIGGER_EXIT, UMBRAL_ARCHIVE_TO_MEMORY, CONDITION_ALWAYS, UMBRAL_ARCHIVE_TO_MEMORY},
    {TRIGGER_TALK, ACTOR_ARCHIVE_WEST, CONDITION_ALWAYS, EVENT(UmbralRift_ArchiveWest)},
    {TRIGGER_TALK, ACTOR_ARCHIVE_EAST, CONDITION_ALWAYS, EVENT(UmbralRift_ArchiveEast)},
    {TRIGGER_TALK, ACTOR_ARCHIVE_REWARD, CONDITION_ALWAYS, EVENT(UmbralRift_ArchiveReward)},
    {TRIGGERS_END},
};

#define UMBRAL_IN_NEXUS() ((s16)gSaveBlock.sceneId == (s32)&SceneId_UmbralNexus)
#define UMBRAL_IN_BEACON() ((s16)gSaveBlock.sceneId == (s32)&SceneId_UmbralBeacon)

#define UMBRAL_IN_CAUSEWAY() \
  ((s16)gSaveBlock.sceneId == (s32)&SceneId_UmbralCauseway)

#define UMBRAL_IN_MEMORY() \
  ((s16)gSaveBlock.sceneId == (s32)&SceneId_UmbralMemory)
#define UMBRAL_IN_MAZE() \
  ((s16)gSaveBlock.sceneId == (s32)&SceneId_UmbralMaze)
#define UMBRAL_IN_FOUNTAIN() \
  ((s16)gSaveBlock.sceneId == (s32)&SceneId_UmbralFountain)

const struct SceneEntrance *Scene_GetEntrances(void) {
  if (UMBRAL_SCENE_IS(ForbiddenSanctum)) return sForbiddenSanctumEntrances;
  if (UMBRAL_SCENE_IS(HarmelChapel)) return sHarmelChapelEntrances;
  if (UMBRAL_SCENE_IS(EditorExportTrial)) return sEditorTrialEntrances;
  return UMBRAL_IN_RITUAL()      ? sUmbralRitualEntrances
         : UMBRAL_IN_CROSSBONE() ? sUmbralCrossboneEntrances
         : UMBRAL_SCENE_IS(UmbralArchive) ? sUmbralArchiveEntrances
         : UMBRAL_SCENE_IS(UmbralFractured) ? sUmbralFracturedEntrances
         : UMBRAL_IN_NEXUS()    ? sUmbralNexusEntrances
         : UMBRAL_IN_BEACON()   ? sUmbralBeaconEntrances
         : UMBRAL_IN_CAUSEWAY() ? sUmbralCausewayEntrances
         : UMBRAL_IN_MEMORY()   ? sUmbralMemoryEntrances
         : UMBRAL_IN_MAZE()     ? sUmbralMazeEntrances
         : UMBRAL_IN_FOUNTAIN() ? sUmbralFountainEntrances
                                : sUmbralThroneEntrances;
}
const struct SceneExitRegion *Scene_GetExitRegions(void) {
  return NULL;
}
const u32 *Scene_GetExits(void) { return sUmbralThroneExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) {
  if (UMBRAL_SCENE_IS(ForbiddenSanctum)) return sForbiddenSanctumActors;
  if (UMBRAL_SCENE_IS(HarmelChapel)) return sHarmelChapelActors;
  if (UMBRAL_SCENE_IS(EditorExportTrial)) return sEditorTrialActors;
  return UMBRAL_IN_RITUAL()      ? sUmbralRitualActorTemplates
         : UMBRAL_IN_CROSSBONE() ? sUmbralCrossboneActorTemplates
         : UMBRAL_SCENE_IS(UmbralArchive) ? sUmbralArchiveActors
         : UMBRAL_SCENE_IS(UmbralFractured) ? sUmbralFracturedActors
         : UMBRAL_IN_NEXUS()    ? sUmbralNexusActorTemplates
         : UMBRAL_IN_BEACON()   ? sUmbralBeaconActorTemplates
         : UMBRAL_IN_CAUSEWAY() ? sUmbralCausewayActorTemplates
         : UMBRAL_IN_MEMORY()   ? sUmbralMemoryActorTemplates
         : UMBRAL_IN_FOUNTAIN() ? sUmbralFountainActorTemplates
         : UMBRAL_IN_MAZE()     ? sUmbralMazeActorTemplates
                                : sUmbralThroneActorTemplates;
}
const struct Trigger *Scene_GetTriggers(void) {
  if (UMBRAL_SCENE_IS(ForbiddenSanctum)) return sForbiddenSanctumTriggers;
  if (UMBRAL_SCENE_IS(HarmelChapel)) return sHarmelChapelTriggers;
  if (UMBRAL_SCENE_IS(EditorExportTrial)) return sEditorTrialTriggers;
  return UMBRAL_IN_RITUAL()      ? (UmbralRift_KarisRewardAvailable() ?
                                      sUmbralRitualRewardTriggers : sUmbralRitualTriggers)
         : UMBRAL_IN_CROSSBONE() ? sUmbralCrossboneTriggers
         : UMBRAL_SCENE_IS(UmbralArchive) ? sUmbralArchiveTriggers
         : UMBRAL_SCENE_IS(UmbralFractured) ? sUmbralFracturedTriggers
         : UMBRAL_IN_NEXUS()    ? sUmbralNexusTriggers
         : UMBRAL_IN_BEACON()   ? sUmbralBeaconTriggers
         : UMBRAL_IN_CAUSEWAY() ? sUmbralCausewayTriggers
         : UMBRAL_IN_MEMORY()   ? sUmbralMemoryTriggers
         : UMBRAL_IN_MAZE()     ? sUmbralMazeTriggers
         : UMBRAL_IN_FOUNTAIN() ? sUmbralFountainTriggers
                                : sUmbralThroneTriggers;
}
