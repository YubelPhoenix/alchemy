/* Ashfall's longer story scenes, in the main ROM: the rooms' overlays have no space for them. See include/story_scenes.h.
 * Every scene plays once and is remembered (docs/ashfall-plot-audit.md). */
#include "types.h"
#include "eventforge_walk.h"
#include "actor.h"
#include "scene_tables.h"
#include "event_layer.h"
#include "save_block.h"
#include "flags.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "songs.h"
#include "resource_ids.h"
#include "audio_engine_symbols.h"
#include "item_ids.h"
#include "game/character_ids.h"
#include "fixed_math.h"
#include "text/msg_ids.h"
#include "ashfall_lower_world.h"
#include "nereth_beach_codec.h"
#include "heap_slots.h"
#include "field/fx_work.h"
#include "io_reg.h"
#include "palbuf.h"
#include "enemy_ids.h"
#include "heart_campaign.h"
#include "battle.h"
#include "farcall/game.h"
#include "farcall/overworld.h"
#include "farcall/field.h"
#include "farcall/sound.h"
#include "farcall/window.h"
#include "farcall/shop.h"
#include "farcall/runtime.h"
#include "story_scenes.h"


/* A conversation is a table of who says what, after how many frames. */
struct StoryLine { s16 who, wait; s32 message; };
#define LINES_END {0, 0, 0}

/* Garet's row stands before Venus Lighthouse's own actors: Sarah's row is one further on than her number. */
enum { ACTOR_TOWER_SARAH = ACTOR_FIRST_PLACED + 16, ACTOR_TOWER_ASH = ACTOR_FIRST_PLACED + 13 };
/* The flag that brings up her own portrait, or 0. It must stay set until the window has closed, or the portrait is left behind. */
static s32 Story_Voice(s32 who) {
  if (who == ACTOR_TOWER_SARAH && gSaveBlock.sceneId == (s32)&SceneId_VenusLighthouseGroundFloor) return FLAG_DARK_SARAH_SPEAKING;
  if ((who == ACTOR_SARAH_IN_VAULT && gSaveBlock.sceneId == (s32)&SceneId_Vault) ||
      (who == ACTOR_SARAH_IN_KALAY && gSaveBlock.sceneId == (s32)&SceneId_Kalay)) return FLAG_DARK_SARAH_SPEAKING;
  if (who == ACTOR_TWIN_KEGARE && gSaveBlock.sceneId == (s32)&SceneId_LamakanDesertSmog && !GameFlag_GetFar(FLAG_KEGARE_AS_MIA)) return FLAG_DARK_KEGARE_SPEAKING;
  if ((who == ACTOR_TOWER_ASH && gSaveBlock.sceneId == (s32)&SceneId_VenusLighthouseFourthFloor) ||
      (who == ACTOR_ALPINE_ASH && gSaveBlock.sceneId == (s32)&SceneId_AlpineCrossing)) return FLAG_DARK_ASH_JENNA_SPEAKING;
  return 0;
}
static void Story_Speak(s32 who, s32 message, s32 question) {
  s32 speaker = who | SPEAKER_WINDOW_BOTTOM_BAND;
  s32 voice = Story_Voice(who);
  if (who == ACTOR_PARTY_LEADER) speaker |= SPEAKER_PORTRAIT_LEFT;
  if (voice || (who == ACTOR_NERETH_EMPYROR && gSaveBlock.sceneId == (s32)&SceneId_TunnelRuinsGreatStatue)) speaker |= SPEAKER_PORTRAIT_RIGHT;
  if (voice) GameFlag_SetFar(voice);
  Event_SetMessageIdFar(message);
  if (question) {
    FieldMessage_ShowAtActorFar(speaker, 0);
    return; /* Story_Ask ends it */
  }
  Event_ShowMessageThenWaitFar(speaker, 0, 12);
  /* As UmbralRift_Say: the friends share one place on the screen, so each portrait goes before the next comes. */
  if (who == ACTOR_PARTY_LEADER || who == ACTOR_GARET || who == ACTOR_IVAN || who == ACTOR_MIA) Portrait_CloseWindowFar(who);
  if (voice) GameFlag_ClearFar(voice);
}
/* Eventforge's lines (story_*.inc): who speaks looks at who is spoken to, who looks back; -1 is nobody. */
static void Story_Turn(s32 who, s32 to) {
  if (to < 0) return;
  Actor_SetAngleTowardFar(to, who, 0);
  Actor_SetAngleTowardFar(who, to, 10);
}
static void Story_Say(s32 who, s32 to, s32 message) {
  Story_Turn(who, to);
  Story_Speak(who, message, 0);
}
static void Story_Play(const struct StoryLine *line) {
  for (; line->message; line++) {
    if (line->wait) Event_WaitFramesFar(line->wait);
    Story_Speak(line->who, line->message, 0);
  }
}
/* Whether the answer is yes. */
static s32 Story_Ask(s32 who, s32 message) {
  s32 yes, voice = Story_Voice(who);
  Story_Speak(who, message, 1);
  yes = Event_AskYesNoWithActorAnimationFar(ACTOR_PARTY_LEADER, 0) == 0;
  if (voice) GameFlag_ClearFar(voice);
  return yes;
}
static void Story_Walk(s32 who, s32 x, s32 z) {
  Actor_ResetAndSetPositionInMode2Far(who, x, z);
  Actor_WaitForMoveByIdFar(who);
}
static void Story_Open(s32 x, s32 z, s32 who) {
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Event_WaitFramesFar(20);
  Story_Walk(ACTOR_PARTY_LEADER, x, z);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, who, 0);
}
static void Story_Place(s32 who, s32 x, s32 z) {
  Actor_SetHorizontalPositionWithTerrainFar(who, PIXELS(x), PIXELS(z));
}
/* A row that is placed by a scene alone: there, or absent whatever the flag says. */
static s32 Story_Presence(s32 here) {
  if (here) return CONDITION_ALWAYS;
  return GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN) ? FLAG_NERETH_DOOR_SEEN : IF_FLAG_SET(FLAG_NERETH_DOOR_SEEN);
}
/* Her warp, as ash_warp.h; SPRITE_ASH_JENNA carries her colours already. */
static void Story_AshLeaves(s32 who) {
  s32 beat;
  Sound_PlaySongFar(SE_WARP);
  for (beat = 0; beat < 4; beat++) {
    Actor_ConfigureSpriteColorFar(who, SPRITE_COLOR_WHITE);
    Event_WaitFramesFar(3);
    Actor_ConfigureSpriteColorFar(who, SPRITE_COLOR_NORMAL);
    Event_WaitFramesFar(3);
  }
  Actor_ConfigureSpriteColorFar(who, SPRITE_COLOR_HIDDEN);
  Story_Place(who, -64, -64); /* and her shadow with her */
}

/* ---- Venus Lighthouse. The two people who are inside it when the party climbs, before the original summit, which this does not touch.
 * Sarah: the front hall, beside the wounded scholar. No Psynergy, no way up: she heard the girl through the door and cannot follow.
 * Ash Jenna: the carved tree, the last room before the summit. She does not fight here. ---- */
static s32 Tower_SarahWaits(void) {
  return gSaveBlock.sceneId == (s32)&SceneId_VenusLighthouseGroundFloor &&
         gSaveBlock.entrance == VENUS_LIGHTHOUSE_GROUND_FLOOR_FROM_VENUS_LIGHTHOUSE_ENTRY && !GameFlag_GetFar(FLAG_TOWER_SARAH_MET) &&
         !GameFlag_GetFar(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) && !GameFlag_GetFar(FLAG_DARK_SARAH_LALIVERO_FOUGHT);
}
/* She is known from Tolbi; whoever never met her there does not meet her here. */
static s32 Tower_AshWaits(void) {
  return gSaveBlock.sceneId == (s32)&SceneId_VenusLighthouseFourthFloor &&
         gSaveBlock.entrance == VENUS_LIGHTHOUSE_FOURTH_FLOOR_PSYNERGY_STONE_FROM_WALL_SWITCHES &&
         GameFlag_GetFar(FLAG_DARK_ASH_JENNA_TOLBI) && !GameFlag_GetFar(FLAG_DARK_ASH_JENNA_LALIVERO) &&
         !GameFlag_GetFar(FLAG_TOWER_ASH_MET) && !GameFlag_GetFar(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED);
}
void Tower_Arrange(struct ActorTemplate *sarah, struct ActorTemplate *ash) {
  sarah->condition = Story_Presence(Tower_SarahWaits());
  ash->condition = Story_Presence(Tower_AshWaits());
}
#define S ACTOR_TOWER_SARAH
#define A ACTOR_TOWER_ASH
#define I ACTOR_PARTY_LEADER
#define G ACTOR_GARET
#define V ACTOR_IVAN
#define M ACTOR_MIA
static const struct StoryLine sSarahKnown[] = {{S, 0, MSGNO(MsgTowerSarahHoldStill)}, {G, 0, MSGNO(MsgTowerGaretSarah)}, LINES_END};
static const struct StoryLine sSarahStranger[] = {{S, 0, MSGNO(MsgTowerSarahHoldStill)}, {G, 0, MSGNO(MsgTowerGaretStranger)}, LINES_END};
static const struct StoryLine sSarahHeard[] = {{S, 0, MSGNO(MsgTowerSarahLyingDown)}, {S, 0, MSGNO(MsgTowerSarahHeard)}, {I, 0, MSGNO(MsgTowerIsaacSheba)}, LINES_END};
static const struct StoryLine sSarahDoor[] = {{S, 24, MSGNO(MsgTowerSarahDoor)}, {V, 0, MSGNO(MsgTowerIvanDoor)}, LINES_END};
static const struct StoryLine sSarahTold[] = {{I, 0, MSGNO(MsgTowerIsaacTakeHim)}, {S, 0, MSGNO(MsgTowerSarahTold)}, LINES_END};
static const struct StoryLine sSarahDecides[] = {{I, 0, MSGNO(MsgTowerIsaacYours)}, {S, 40, MSGNO(MsgTowerSarahDecides)}, LINES_END};
static const struct StoryLine sSarahLast[] = {{S, 0, MSGNO(MsgTowerSarahFirstTime)}, {S, 0, MSGNO(MsgTowerSarahDontTell)}, {M, 0, MSGNO(MsgTowerMiaPromise)}, LINES_END};
static const struct StoryLine sAshStairs[] = {{A, 30, MSGNO(MsgTowerAshStairs)}, {A, 40, MSGNO(MsgTowerAshLate)}, {M, 0, MSGNO(MsgTowerMiaWho)}, {A, 0, MSGNO(MsgTowerAshEveryone)}, {I, 0, MSGNO(MsgTowerIsaacSorry)}, LINES_END};
static const struct StoryLine sAshAnswer[] = {{I, 0, MSGNO(MsgTowerIsaacNobody)}, {A, 0, MSGNO(MsgTowerAshSaidThat)}, {G, 0, MSGNO(MsgTowerGaretNotAlone)}, LINES_END};
#undef S
#undef A
#undef I
#undef G
#undef V
#undef M
/* Any meeting counts, not only a win in Vault: her offers to spar can all be refused. */
static s32 Tower_KnowsSarah(void) {
  static const u16 sMeetings[] = {FLAG_DARK_SARAH_VAULT_FOUGHT, FLAG_DARK_SARAH_FOUGHT, FLAG_DARK_SARAH_TOLBI_FOUGHT, FLAG_WEYARD_SARAH_IMIL_SHELTER,
                                  FLAG_WEYARD_SARAH_KALAY_NOTICE, FLAG_WEYARD_SARAH_LIST_REQUEST, FLAG_WEYARD_SARAH_LIST_CLOSED, FLAG_SURVEY_SARAH_HEART_MET};
  u32 k;
  for (k = 0; k < sizeof(sMeetings) / sizeof(sMeetings[0]); k++)
    if (GameFlag_GetFar(sMeetings[k])) return 1;
  return 0;
}
static void Tower_MeetSarah(void) {
  Event_StartFar();
  Story_Open(120, 168, ACTOR_TOWER_SARAH);
  Story_Play(Tower_KnowsSarah() ? sSarahKnown : sSarahStranger);
  Actor_SetAngleTowardFar(ACTOR_TOWER_SARAH, ACTOR_PARTY_LEADER, 0);
  Story_Play(sSarahHeard);
  Actor_ArmCallbackFar(ACTOR_TOWER_SARAH, FACING_NORTH, 0);
  Story_Play(sSarahDoor);
  Actor_SetAngleTowardFar(ACTOR_TOWER_SARAH, ACTOR_PARTY_LEADER, 0);
  Story_Speak(ACTOR_TOWER_SARAH, MsgTowerSarahTorn, 0);
  if (Story_Ask(ACTOR_TOWER_SARAH, MsgTowerSarahAsks)) {
    GameFlag_SetFar(FLAG_TOWER_SARAH_TOLD);
    Story_Play(sSarahTold);
  } else {
    Story_Play(sSarahDecides);
  }
  Story_Play(sSarahLast);
  Actor_ArmCallbackFar(ACTOR_TOWER_SARAH, FACING_SOUTH, 0);
  GameFlag_SetFar(FLAG_TOWER_SARAH_MET);
  Event_EndFar();
}
void Tower_TalkToSarah(void) {
  Event_StartFar();
  Story_Speak(ACTOR_TOWER_SARAH, MsgTowerSarahGo, 0);
  Event_EndFar();
}
static void Tower_MeetAsh(void) {
  Event_StartFar();
  Story_Open(584, 776, ACTOR_TOWER_ASH);
  Story_Speak(ACTOR_GARET, MsgTowerGaretNotHer, 0);
  Actor_SetAngleTowardFar(ACTOR_TOWER_ASH, ACTOR_PARTY_LEADER, 0);
  Story_Speak(ACTOR_TOWER_ASH, MsgTowerAshOneMore, 0);
  Story_Speak(ACTOR_PARTY_LEADER, MsgTowerIsaacMove, 0);
  Actor_ArmCallbackFar(ACTOR_TOWER_ASH, FACING_SOUTH, 0);
  Story_Play(sAshStairs);
  Actor_SetAngleTowardFar(ACTOR_TOWER_ASH, ACTOR_PARTY_LEADER, 0);
  Story_Speak(ACTOR_TOWER_ASH, MsgTowerAshChose, 0);
  if (Story_Ask(ACTOR_TOWER_ASH, MsgTowerAshAsks)) {
    GameFlag_SetFar(FLAG_TOWER_ASH_JENNA_FIRST);
    Story_Speak(ACTOR_TOWER_ASH, MsgTowerAshHonest, 0);
  } else {
    Story_Speak(ACTOR_TOWER_ASH, MsgTowerAshLiar, 0);
  }
  Story_Play(sAshAnswer);
  /* The only line in the tower she has no answer to. */
  Actor_ArmCallbackFar(ACTOR_TOWER_ASH, FACING_WEST, 0);
  Event_WaitFramesFar(70);
  Story_Speak(ACTOR_TOWER_ASH, MsgTowerAshClimb, 0);
  Story_AshLeaves(ACTOR_TOWER_ASH);
  Actor_SetHorizontalPositionWithTerrainFar(ACTOR_TOWER_ASH, PIXELS(-32), PIXELS(-32));
  Event_WaitFramesFar(30);
  Story_Speak(ACTOR_GARET, MsgTowerGaretCome, 0);
  GameFlag_SetFar(FLAG_TOWER_ASH_MET);
  Event_EndFar();
}
void Tower_OnArrival(void) {
  if (Tower_SarahWaits()) Tower_MeetSarah();
  else if (Tower_AshWaits()) Tower_MeetAsh();
}

/* ---- The Tunnel Ruins: the way to Nereth (author, 22 December 2026). It opens before the Fusion Dragon and closes with the story's own lock.
 * ??? waits at the wall once her fight outside Venus Lighthouse is over. No battle: she has seen how all four of them end, and this is the one road
 * she cannot see. An hour above is days below, so nobody abandons Sheba. Nobody else is in this scene (the author, 24 December 2026). ---- */
#define E ACTOR_NERETH_EMPYROR
#define I ACTOR_PARTY_LEADER
#define G ACTOR_GARET
#define V ACTOR_IVAN
#define M ACTOR_MIA
enum { CRACK_SHUT = 1, CRACK_SPLITS, CRACK_OPEN, PORTAL_X = 200, PORTAL_Z = 178 }; /* on the floor before the Great Statue, who can still be searched behind it */

static s32 Door_Open(void) { return GameFlag_GetFar(FLAG_LOWER_WORLD_DOOR_OPEN); }
static s32 Door_SheWaits(void) {
  return GameFlag_GetFar(FLAG_COLOSSO_OVER) && !GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN) && /* fought or not: she has left the lighthouse */
         !GameFlag_GetFar(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED);
}
/* The first climb back, once the party has been into a place below. */
static s32 Door_SheReturns(void) {
  s32 i;
  if (gSaveBlock.entrance != TUNNEL_RUINS_GREAT_STATUE_FROM_LOWER_WORLD || !GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN) ||
      GameFlag_GetFar(FLAG_NERETH_RETURN_SEEN)) return 0;
  for (i = 1; i < LOWER_PLACE_COUNT; i++)
    if (GameFlag_GetFar(LOWER_WORLD_FOUND_FLAG(i))) return 1;
  return 0;
}
/* The old driver of Goma Cave follows them down, whichever way they met. */
static s32 Seal_DriverIsComing(void) {
  return !GameFlag_GetFar(FLAG_SEAL_DRIVER) && (GameFlag_GetFar(FLAG_GOMA_DRIVERS_FED) || GameFlag_GetFar(FLAG_GOMA_DRIVERS_FOUGHT));
}
void NerethDoor_Arrange(struct ActorTemplate *crack) {
  s32 waits, known, i;
  /* A save from before the scene of 24 December has the gate open and has been told nothing of it: whoever has not gone down hears it now. */
  if (GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN) && !GameFlag_GetFar(FLAG_NERETH_GATE_TOLD) && !GameFlag_GetFar(FLAG_STAIR_WALKED) &&
      !GameFlag_GetFar(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED)) {
    GameFlag_ClearFar(FLAG_NERETH_DOOR_SEEN);
    GameFlag_ClearFar(FLAG_LOWER_WORLD_DOOR_OPEN);
  }
  waits = Door_SheWaits();
  known = waits || GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN);
  crack[ACTOR_NERETH_EMPYROR - ACTOR_NERETH_CRACK].condition = Story_Presence(waits || Door_SheReturns());
  for (i = ACTOR_NERETH_EMPTY; i < ACTOR_SEAL_DRIVER; i++) crack[i - ACTOR_NERETH_CRACK].condition = Story_Presence(0);
  crack[ACTOR_SEAL_DRIVER - ACTOR_NERETH_CRACK].condition = Story_Presence(known && (Seal_DriverIsComing() || GameFlag_GetFar(FLAG_SEAL_DRIVER)));
  for (i = 1; i <= 3; i++) crack[ACTOR_SEAL_DRIVER - ACTOR_NERETH_CRACK + i].condition = Story_Presence(waits || Door_SheReturns() || (known && Seal_DriverIsComing()));
}
static void Door_Animate(s32 who, s32 animation) {
  struct Actor *actor = Actor_GetByIdFar(who);
  if (actor != NULL) Actor_SelectAnimationFar(actor, animation);
}
/* A thing and not a person: no shadow, and nobody is stopped by it (the stair goes past the crack; the wall behind it is solid). */
static void Door_IsScenery(s32 who) {
  struct Actor *actor = Actor_GetByIdFar(who);
  if (actor == NULL) return;
  Actor_SetSpriteFlagsFar(actor, 0);
  actor->collisionFlags &= ~ACTOR_SOLID;
}
static void Door_Behaviour(s32 column, s32 row, s32 behaviour) {
  MapGrid_SetMetatileBehaviorAtFar(0, PIXELS(column * 16 + 8), PIXELS(row * 16 + 8), behaviour);
}
static void Door_OnTheFloor(s32 who) {
  if (Actor_GetByIdFar(who) != NULL) Actor_SetSpritePriorityFar(who, 1);
}
static void Door_Entrance(void) {
  s32 column;
  for (column = 11; column <= 13; column++) Door_Behaviour(column, PORTAL_Z / 16 - 1, MB_NERETH_CRACK);
}
/* Every way onto the floor before the statue: down from the ledge, and up from the south door. */
static void Door_Meeting(s32 behaviour) {
  s32 row;
  for (row = 9; row <= 17; row++) Door_Behaviour(9, row, behaviour);
  Door_Behaviour(12, 18, behaviour);
}
void NerethDoor_Enter(void) {
  /* Coming back up is leaving the world below. */
  GameFlag_ClearFar(FLAG_LOWER_WORLD_PARTY_BELOW);
  if (Door_Open()) {
    Door_Animate(ACTOR_NERETH_CRACK, CRACK_OPEN);
    Door_Entrance();
  }
  if (Seal_DriverIsComing()) Story_Place(ACTOR_SEAL_DRIVER, 8, 8);
  Door_IsScenery(ACTOR_NERETH_CRACK);
  if (Actor_GetByIdFar(ACTOR_NERETH_CRACK) != NULL) Actor_SetSpritePriorityFar(ACTOR_NERETH_CRACK, 1); /* or the statue is drawn over it */
  /* The circles on this floor are drawn over whoever has not stepped onto it (the cell at the foot of the ramp raises people above them). */
  if (gSaveBlock.entrance == TUNNEL_RUINS_GREAT_STATUE_FROM_LOWER_WORLD) Door_OnTheFloor(ACTOR_PARTY_LEADER);
  Door_OnTheFloor(ACTOR_NERETH_EMPYROR);
  if (Actor_GetByIdFar(ACTOR_NERETH_EMPYROR) != NULL) Actor_ConfigureSpriteColorFar(ACTOR_NERETH_EMPYROR, SPRITE_COLOR_NORMAL);
  if (Door_SheWaits()) {
    Door_Meeting(MB_NERETH_APPROACH);
  }
}
static void Door_SheLeaves(void) {
  Actor_ConfigureSpriteColorFar(ACTOR_NERETH_EMPYROR, SPRITE_COLOR_NORMAL | SPRITE_COLOR_BLINK);
  Event_WaitFramesFar(40);
  Actor_ConfigureSpriteColorFar(ACTOR_NERETH_EMPYROR, SPRITE_COLOR_HIDDEN);
  Story_Place(ACTOR_NERETH_EMPYROR, 8, 8);
}
static void Door_Splits(void) {
  Actor_ArmCallbackFar(ACTOR_NERETH_EMPYROR, FACING_NORTH, 20);
  Sound_PlaySongFar(SE_STONE_RUMBLE);
  MapGrid_SetScreenShakeFar(PIXELS(1), 0, Q16_ONE);
  Event_WaitFramesFar(40);
  Door_Animate(ACTOR_NERETH_CRACK, CRACK_SPLITS);
  Event_WaitFramesFar(24);
  Sound_PlaySongFar(SE_HEAVY_IMPACT);
  Door_Animate(ACTOR_NERETH_CRACK, CRACK_OPEN);
  MapGrid_SetScreenShakeFar(0, 0, 0);
  Event_WaitFramesFar(40);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, 0);
}
static void Seal_DriverArrives(void); /* below, with the drivers */
/* The other three come out from behind Isaac and stand with him, and go back when it is over: news like this is not for portraits alone. */
static void Door_Friends(s32 out) {
  static const s16 who[3] = {ACTOR_GARET, ACTOR_IVAN, ACTOR_MIA}, at[3][2] = {{208, 241}, {180, 240}, {160, 212}};
  s32 i;
  for (i = 0; i < 3; i++) {
    struct Actor *leader = Actor_GetByIdFar(ACTOR_PARTY_LEADER);
    if (out) {
      Actor_SetHorizontalPositionWithTerrainFar(who[i], leader->x.fixed, leader->z.fixed);
      Door_OnTheFloor(who[i]);
    }
    Story_Walk(who[i], out ? at[i][0] : leader->x.part.pixel, out ? at[i][1] : leader->z.part.pixel);
    if (out) Actor_SetAngleTowardFar(who[i], ACTOR_NERETH_EMPYROR, 0);
    else Story_Place(who[i], 0, 0);
  }
}
static void Door_Look(s32 z) {
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(z), 1);
  FieldCamera_WaitForArrivalFar();
}
#include "story_nereth_gate.inc"
#include "story_nereth_gate_return.inc"
/* Walking down to the landing: she is there, facing the wall. The author's own scene (24 December 2026): who she was, Isaac's son, Vale, Ivan's daughter,
 * and Mia, whom nobody forgot. */
void NerethDoor_Approach(void) {
  s32 i;
  if (!Door_SheWaits()) return;
  Event_StartFar();
  /* The floor before the statue; the view is moved down, so that the boxes do not cover them. */
  Story_Walk(ACTOR_PARTY_LEADER, 186, 208);
  Door_OnTheFloor(ACTOR_PARTY_LEADER);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, 0);
  FieldCamera_SetSpeedParametersFar(Q16_ONE * 2, Q16_ONE / 4);
  Door_Look(234);
  Door_Friends(1);
  if (GameFlag_GetFar(FLAG_DARK_MYSTERY_DONE) || GameFlag_GetFar(FLAG_DARK_HEART_MET) || GameFlag_GetFar(FLAG_DARK_HEART_BEATEN) ||
      GameFlag_GetFar(FLAG_WEYARD_PAIR_EARLY)) GameFlag_SetFar(FLAG_GATE_KNOWS_HEART);
  Gate_Scene();
  Door_Friends(0);
  Scene_PlayMusicFar();
  GameFlag_SetFar(FLAG_NERETH_GATE_TOLD);
  GameFlag_SetFar(FLAG_NERETH_DOOR_SEEN);
  GameFlag_SetFar(FLAG_LOWER_WORLD_DOOR_OPEN);
  Door_Entrance();
  Door_Meeting(0);
  Event_EndFar();
}
/* The wall before she has spoken: only a hairline. */
void NerethDoor_Listen(void) {
  if (Door_Open()) return;
  Event_StartFar();
  Event_SetMessageIdFar(MsgNerethCrackHum);
  Event_ShowMessageThenWaitFar(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND, 0, 8);
  if (!GameFlag_GetFar(FLAG_DARK_MYSTERY_DONE)) Story_Speak(ACTOR_IVAN, MsgNerethCrackHumIvan, 0);
  Event_EndFar();
}
/* The black tower outside Vale, the way into the Umbral Rift: shut until the gate to Nereth opens (the author, 25 December 2026), for nobody is to walk
 * into the Rift who has not been told who is there. A save that is past the gate, or past the lighthouse, finds it open. */
static s32 RiftTower_IsOpen(void) {
  return GameFlag_GetFar(FLAG_NERETH_GATE_TOLD) || GameFlag_GetFar(FLAG_STAIR_WALKED) || GameFlag_GetFar(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) ||
         GameFlag_GetFar(FLAG_DARK_RIFT_KARIS_BEATEN) || GameFlag_GetFar(FLAG_DARK_RIFT_BEATEN);
}
/* 1: go in. */
s32 RiftTower_Approach(void) {
  struct Actor *leader = Actor_GetByIdFar(ACTOR_PARTY_LEADER);
  if (RiftTower_IsOpen()) {
    if (GameFlag_GetFar(FLAG_NERETH_GATE_TOLD) && !GameFlag_GetFar(FLAG_RIFT_TOWER_ENTERED) && !GameFlag_GetFar(FLAG_DARK_RIFT_KARIS_BEATEN)) {
      Event_StartFar();
      WorldMap_FreezeFar();
      Story_Speak(ACTOR_IVAN, MsgRiftTowerOpen, 0);
      Story_Speak(ACTOR_GARET, MsgRiftTowerVale, 0);
      WorldMap_UnfreezeFar();
      GameFlag_SetFar(FLAG_RIFT_TOWER_ENTERED);
      Event_EndFar();
    }
    return 1;
  }
  Event_StartFar();
  WorldMap_FreezeFar(); /* the moving ground has no layer for a box: held still, the box and the portrait's frame are drawn */
  Story_Speak(ACTOR_GARET, MsgRiftTowerShut, 0);
  if (!GameFlag_GetFar(FLAG_RIFT_TOWER_SHUT)) {
    Story_Speak(ACTOR_IVAN, MsgRiftTowerIvan, 0);
    Story_Speak(ACTOR_PARTY_LEADER, MsgRiftTowerBack, 0);
    GameFlag_SetFar(FLAG_RIFT_TOWER_SHUT);
  }
  WorldMap_UnfreezeFar();
  Story_Walk(ACTOR_PARTY_LEADER, leader->x.part.pixel, leader->z.part.pixel + 20); /* a step back, or they would say it again */
  Event_EndFar();
  return 0;
}
void NerethDoor_GoDown(void) {
  /* As wide as it is drawn, and no wider: the three cells are half as wide again. */
  s32 off = Actor_GetByIdFar(ACTOR_PARTY_LEADER)->x.part.pixel - PORTAL_X;
  if (off < -13 || off > 13) return;
  if (Seal_DriverIsComing() && Actor_GetByIdFar(ACTOR_SEAL_DRIVER) != NULL) {
    Seal_DriverArrives();
    return;
  }
  Event_StartFar();
  Sound_PlaySongFar(SE_WARP);
  Event_SetExitRequestFar(TUNNEL_RUINS_GREAT_STATUE_TO_LOWER_WORLD);
  Event_EndFar();
}
void NerethDoor_OnArrival(void) {
  if (!Door_SheReturns()) return;
  Event_StartFar();
  Story_Place(ACTOR_NERETH_EMPYROR, 234, 208); /* out of the way of whoever comes up */
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Event_WaitFramesFar(30);
  Story_Walk(ACTOR_PARTY_LEADER, 186, 210);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, 0);
  FieldCamera_SetSpeedParametersFar(Q16_ONE * 2, Q16_ONE / 4);
  Door_Look(234);
  Door_Friends(1);
  Gate_Return();
  Door_Friends(0);
  GameFlag_SetFar(FLAG_NERETH_RETURN_SEEN);
  Event_EndFar();
}

/* ---- The violet crystal in three graveyards, larger each time. The man in it is the crypt keeper's eldest son (Hollow Crown): he went back to look
 * at a coffin that hummed, and his father had told him he was tired. ---- */
static const struct StoryLine sCrystalImil[] = {{G, 0, MSGNO(MsgNerethCrystalImilGaret)}, {M, 0, MSGNO(MsgNerethCrystalImilMia)}, {V, 30, MSGNO(MsgNerethCrystalImilIvan)}, LINES_END};
static const struct StoryLine sCrystalAltin[] = {{G, 0, MSGNO(MsgNerethCrystalAltinGaret)}, {V, 30, MSGNO(MsgNerethCrystalAltinIvan)}, {M, 0, MSGNO(MsgNerethCrystalAltinMia)}, LINES_END};
static const struct StoryLine sCrystalTolbi[] = {{G, 0, MSGNO(MsgNerethCrystalTolbiGaret)}, {V, 30, MSGNO(MsgNerethCrystalTolbiIvan)}, {I, 0, MSGNO(MsgNerethCrystalTolbiIsaac)}, {V, 0, MSGNO(MsgNerethCrystalTolbiIvanEnd)}, LINES_END};
static void Crystal_Listen(s32 flag, const struct StoryLine *lines) {
  Event_StartFar();
  if (GameFlag_GetFar(flag)) Story_Speak(ACTOR_IVAN, MsgNerethCrystalHums, 0);
  else Story_Play(lines);
  GameFlag_SetFar(flag);
  Event_EndFar();
}
void Crystal_ListenImil(void) { Crystal_Listen(FLAG_CRYSTAL_IMIL, sCrystalImil); }
void Crystal_ListenAltin(void) { Crystal_Listen(FLAG_CRYSTAL_ALTIN, sCrystalAltin); }
void Crystal_ListenTolbi(void) { Crystal_Listen(FLAG_CRYSTAL_TOLBI, sCrystalTolbi); }
#undef E
#undef D
#undef T
#undef I
#undef G
#undef V
#undef M

/* ---- Garet's own story. In Vale they say he will not speak of what happened the night of the storm (3937). He went back for a chest of toys, Isaac came
 * back for him, and they reached the river late. He is a good person who makes mistakes: every one of these is made for somebody else's sake.
 * One object carries it: the wooden knight from that chest, with a sun on his shield. ---- */
#define I ACTOR_PARTY_LEADER
#define G ACTOR_GARET
#define V ACTOR_IVAN
#define M ACTOR_MIA
enum { ACTOR_VALE_AARON = ACTOR_VALE_GARETS_BROTHER, B = ACTOR_LUNPA_BOY, W = ACTOR_VEYLAN_WREN };
static const struct StoryLine sKnight[] = {
    {ACTOR_VALE_AARON, 10, MSGNO(MsgGaretKnightTake)}, {G, 0, MSGNO(MsgGaretKnightKeep)}, {ACTOR_VALE_AARON, 0, MSGNO(MsgGaretKnightWent)},
    {G, 24, MSGNO(MsgGaretKnightStupid)}, {ACTOR_VALE_AARON, 0, MSGNO(MsgGaretKnightBring)}, {G, 0, MSGNO(MsgGaretKnightPromise)}, LINES_END};
static const struct StoryLine sLunpa[] = {
    {G, 0, MSGNO(MsgGaretLunpaUs)}, {B, 0, MSGNO(MsgGaretLunpaYou)}, {G, 0, MSGNO(MsgGaretLunpaShh)}, {M, 0, MSGNO(MsgGaretLunpaMia)}, {B, 0, MSGNO(MsgGaretLunpaHowMany)}, LINES_END};
static const struct StoryLine sLunpaYes[] = {{I, 0, MSGNO(MsgGaretLunpaForYes)}, {B, 0, MSGNO(MsgGaretLunpaForYesBoy)}, LINES_END};
static const struct StoryLine sLunpaNo[] = {{I, 0, MSGNO(MsgGaretLunpaForNo)}, {G, 0, MSGNO(MsgGaretLunpaForNoGaret)}, LINES_END};
static const struct StoryLine sLunpaEnd[] = {
    {B, 16, MSGNO(MsgGaretLunpaScared)}, {G, 0, MSGNO(MsgGaretLunpaScaredReply)}, {B, 0, MSGNO(MsgGaretLunpaStill)}, {G, 0, MSGNO(MsgGaretLunpaOnlyWay)}, {B, 0, MSGNO(MsgGaretLunpaTell)}, LINES_END};
static const struct StoryLine sStorm[] = {
    {V, 0, MSGNO(MsgGaretStormIvan)}, {G, 0, MSGNO(MsgGaretStormThumb)}, {G, 50, MSGNO(MsgGaretStormTold)}, {M, 40, MSGNO(MsgGaretStormChild)}, LINES_END};
static const struct StoryLine sStormYes[] = {{I, 30, MSGNO(MsgGaretStormYes)}, {G, 30, MSGNO(MsgGaretStormYesReply)}, LINES_END};
static const struct StoryLine sStormNo[] = {{I, 0, MSGNO(MsgGaretStormNo)}, {G, 0, MSGNO(MsgGaretStormNoReply)}, LINES_END};
static const struct StoryLine sStormEnd[] = {{V, 20, MSGNO(MsgGaretStormIvanAfter)}, {G, 0, MSGNO(MsgGaretStormGo)}, LINES_END};
static const struct StoryLine sWren[] = {
    {W, 0, MSGNO(MsgGaretWrenPapa)}, {G, 0, MSGNO(MsgGaretWrenReal)}, {W, 0, MSGNO(MsgGaretWrenNice)}, {G, 0, MSGNO(MsgGaretWrenShield)}, {W, 30, MSGNO(MsgGaretWrenArms)},
    {G, 0, MSGNO(MsgGaretWrenNose)}, {W, 0, MSGNO(MsgGaretWrenPeeled)}, LINES_END};
static const struct StoryLine sWrenYes[] = {
    {I, 0, MSGNO(MsgGaretWrenYes)}, {G, 20, MSGNO(MsgGaretWrenYesGive)}, {W, 30, MSGNO(MsgGaretWrenName)}, {G, 0, MSGNO(MsgGaretWrenNoName)}, {W, 0, MSGNO(MsgGaretWrenNamed)}, LINES_END};
static const struct StoryLine sWrenNo[] = {{I, 0, MSGNO(MsgGaretWrenNo)}, {G, 20, MSGNO(MsgGaretWrenNoGaret)}, LINES_END};
static const struct StoryLine sWrenDrawn[] = {{W, 0, MSGNO(MsgGaretWrenBigger)}, {G, 0, MSGNO(MsgGaretWrenAsBig)}, LINES_END};
static const struct StoryLine sLetterEnd[] = {{G, 0, MSGNO(MsgGaretLetterJenna)}, {M, 20, MSGNO(MsgGaretLetterMia)}, {G, 0, MSGNO(MsgGaretLetterHome)}, LINES_END};
static const struct StoryLine sLetterStop[] = {{G, 20, MSGNO(MsgGaretLetterStop)}, {I, 0, MSGNO(MsgGaretLetterDoor)}, LINES_END};
static const struct StoryLine sLetterListen[] = {{I, 0, MSGNO(MsgGaretLetterListen)}, {G, 0, MSGNO(MsgGaretLetterAllOfThem)}, LINES_END};
/* Vale, before they leave: his brother's own line first. */
void Garet_TalkToAaron(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_GARET_KNIGHT_LENT)) {
    Story_Speak(ACTOR_VALE_AARON, MsgGaretKnightAfter, 0);
  } else {
    Event_SetMessageIdFar(MsgValePleaseTakeCareOfMyBrother);
    Event_ShowMessageThenWaitFar(ACTOR_VALE_AARON, 0, 12);
    Story_Play(sKnight);
    GameFlag_SetFar(FLAG_GARET_KNIGHT_LENT);
  }
  Event_EndFar();
}
/* Lunpa, once Donpa has judged his son: the boy who can breathe again. */
void Garet_TalkToLunpaBoy(void) {
  Event_StartFar();
  Event_SetMessageIdFar(MsgLunpaVillageVillagerGReopened);
  Event_ShowMessageThenWaitFar(B, 0, 12);
  if (!GameFlag_GetFar(FLAG_GARET_LUNPA_TOLD)) {
    Story_Play(sLunpa);
    if (Story_Ask(G, MsgGaretLunpaForty)) {
      GameFlag_SetFar(FLAG_GARET_LUNPA_FORTY);
      Story_Play(sLunpaYes);
    } else Story_Play(sLunpaNo);
    Story_Play(sLunpaEnd);
    GameFlag_SetFar(FLAG_GARET_LUNPA_TOLD);
  }
  Event_EndFar();
}
/* The mouth of Altmiller Cave, coming in from outside. */
void Garet_TellOfTheStorm(void) {
  if (GameFlag_GetFar(FLAG_GARET_STORM_TOLD) || GameFlag_GetFar(FLAG_BABI_SAVED) || GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION)) return;
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Event_WaitFramesFar(30);
  Story_Speak(M, MsgGaretStormMia, 0);
  Story_Speak(G, GameFlag_GetFar(FLAG_GARET_KNIGHT_LENT) ? MsgGaretStormLent : MsgGaretStormHid, 0);
  Story_Play(sStorm);
  if (Story_Ask(G, MsgGaretStormAsk)) {
    GameFlag_SetFar(FLAG_GARET_STORM_BLAMED);
    Story_Play(sStormYes);
  } else Story_Play(sStormNo);
  Story_Play(sStormEnd);
  GameFlag_SetFar(FLAG_GARET_STORM_TOLD);
  Event_EndFar();
}
/* Port Veylan: a girl whose father came home once with a sunburnt nose. */
void Garet_TalkToWren(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_GARET_WREN_MET)) {
    Story_Speak(W, GameFlag_GetFar(FLAG_GARET_KNIGHT_GIVEN) ? MsgGaretWrenAfterGiven : MsgGaretWrenAfterDrawn, 0);
  } else {
    Story_Play(sWren);
    Event_WaitFramesFar(40);
    Story_Speak(G, GameFlag_GetFar(FLAG_GARET_KNIGHT_LENT) ? MsgGaretWrenPromise : MsgGaretWrenAarons, 0);
    if (Story_Ask(G, MsgGaretWrenAsk)) {
      GameFlag_SetFar(FLAG_GARET_KNIGHT_GIVEN);
      Story_Play(sWrenYes);
    } else {
      Story_Play(sWrenNo);
      FieldMessage_ShowFar(MsgGaretWrenDraws, 1);
      Story_Play(sWrenDrawn);
    }
    GameFlag_SetFar(FLAG_GARET_WREN_MET);
  }
  Event_EndFar();
}
/* Lalivero's wharf, before the guard lets them through to the ship. */
void Garet_WriteToAaron(void) {
  if (GameFlag_GetFar(FLAG_GARET_LETTER_WRITTEN)) return;
  Event_StartFar();
  Story_Speak(G, MsgGaretLetterWait, 0);
  Event_WaitFramesFar(40);
  Story_Speak(G, MsgGaretLetterDear, 0);
  Story_Speak(G, GameFlag_GetFar(FLAG_GARET_KNIGHT_GIVEN) ? (GameFlag_GetFar(FLAG_GARET_KNIGHT_LENT) ? MsgGaretLetterGiven : MsgGaretLetterGaveAway) :
      GameFlag_GetFar(FLAG_GARET_WREN_MET) ? MsgGaretLetterDrawn : MsgGaretLetterPocket, 0);
  if (GameFlag_GetFar(FLAG_GARET_LUNPA_TOLD))
    Story_Speak(G, GameFlag_GetFar(FLAG_GARET_LUNPA_FORTY) ? MsgGaretLetterForty : MsgGaretLetterFewer, 0);
  Story_Play(sLetterEnd);
  if (GameFlag_GetFar(FLAG_GARET_STORM_BLAMED)) Story_Play(sLetterStop);
  Story_Speak(G, GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN) ? MsgGaretLetterHer : MsgGaretLetterOld, 0);
  Story_Play(sLetterListen);
  /* What the runner's letters left them to answer. */
  if (GameFlag_GetFar(FLAG_LETTERS_READ)) {
    if (GameFlag_GetFar(FLAG_GOMA_DRIVERS_FOUGHT) && !GameFlag_GetFar(FLAG_GOMA_DRIVERS_OWNED)) {
      Story_Speak(G, MsgLetWharfDriver, 0);
      GameFlag_SetFar(FLAG_GOMA_DRIVERS_OWNED);
    }
    Story_Speak(M, GameFlag_GetFar(FLAG_MIA_CUP_KIND) ? MsgLetWharfAlex : MsgLetWharfCup, 0);
    Story_Speak(G, MsgLetWharfMom, 0);
    Story_Speak(I, MsgLetWharfFive, 0);
  }
  GameFlag_SetFar(FLAG_GARET_LETTER_WRITTEN);
  Event_EndFar();
}

/* ---- Goma Cave. Three men hold the way out: not looters, but the drivers of the robbed cart, starving beside flour that is not theirs.
 * Ivan hears it before anyone chooses. Feed them or fight them; Bilibin knows them, and asks. ---- */
#define O ACTOR_GOMA_OLD_DRIVER
#define P ACTOR_GOMA_DRIVER
#define Y ACTOR_GOMA_YOUNG_DRIVER
#define K ACTOR_BILIBIN_WELCOME
static const struct StoryLine sGomaMeet[] = {{O, 0, MSGNO(MsgGomaStop)}, {G, 0, MSGNO(MsgGomaGaretCart)}, {P, 0, MSGNO(MsgGomaSmiled)}, {V, 20, MSGNO(MsgGomaIvanHungry)}, {V, 0, MSGNO(MsgGomaIvanAfraid)}, LINES_END};
static const struct StoryLine sGomaEat[] = {{O, 50, MSGNO(MsgGomaBread)}, {Y, 0, MSGNO(MsgGomaSeal)}, {P, 0, MSGNO(MsgGomaDark)}, {O, 0, MSGNO(MsgGomaFlour)}, {G, 20, MSGNO(MsgGomaGaretSat)}, {O, 30, MSGNO(MsgGomaNotOurs)}, {O, 20, MSGNO(MsgGomaTell)}, LINES_END};
static const struct StoryLine sGomaBlows[] = {{I, 0, MSGNO(MsgGomaMove)}, {O, 0, MSGNO(MsgGomaThrough)}, LINES_END};
static const struct StoryLine sGomaAfter[] = {{G, 0, MSGNO(MsgGomaGaretBandits)}, {V, 0, MSGNO(MsgGomaIvanSacks)}, {O, 20, MSGNO(MsgGomaTakeIt)}, {G, 30, MSGNO(MsgGomaGaretGuarding)}, {I, 0, MSGNO(MsgGomaDidntAsk)}, {V, 0, MSGNO(MsgGomaIvanTold)}, LINES_END};
static const struct StoryLine sBread[] = {{G, 30, MSGNO(MsgBreadGaret)}, {I, 40, MSGNO(MsgBreadIsaac)}, LINES_END};
static const struct StoryLine sTownFed[] = {{K, 0, MSGNO(MsgGomaTownFed)}, {I, 0, MSGNO(MsgGomaTownHow)}, LINES_END};
static const struct StoryLine sTownOwn[] = {{I, 30, MSGNO(MsgGomaTownOwn)}, {K, 40, MSGNO(MsgGomaTownTold)}, LINES_END};
static const struct StoryLine sTownNobody[] = {{I, 20, MSGNO(MsgGomaTownNobody)}, {K, 0, MSGNO(MsgGomaTownWatch)}, LINES_END};

/* Vale, the door his mother will not open to him before his quest is done; the original scene has just ended. */
void Goma_BreadOnTheStep(void) {
  if (GameFlag_GetFar(FLAG_ISAAC_BREAD)) return;
  Event_StartFar();
  Event_WaitFramesFar(60);
  Sound_PlaySongFar(SE_DOOR_OPEN);
  FieldMessage_ShowFar(MsgBreadStep, 1);
  Story_Play(sBread);
  GameFlag_SetFar(FLAG_ISAAC_BREAD);
  Event_EndFar();
}
/* The other two come out from behind Isaac, and go back. */
static void Goma_Friends(s32 out) {
  s32 i;
  if (out) Story_Walk(I, 552, 274);
  if (out) {
    static const struct EventforgeWalk spread[] = {
      {G, 1, 0, 0, 526, 264}, {V, 1, 0, 0, 578, 264}
    };
    Story_Place(G, 544, 252);
    Story_Place(V, 560, 252);
    EVENTFORGE_WALK(spread);
    Actor_ArmCallbackFar(G, FACING_SOUTH, 0);
    Actor_ArmCallbackFar(V, FACING_SOUTH, 0);
  } else {
    for (i = 0; i < 2; i++) {
      Story_Walk(G + i, 552, 274);
      Story_Place(G + i, 0, 0);
    }
  }
  if (out) Actor_ArmCallbackFar(I, FACING_SOUTH, 0);
}
static void Goma_Leave(void) {
  static const struct EventforgeWalk leave[] = {
    {O, 1, 0, 0, 552, 370},
    {P, 1, 0, 0, 534, 370},
    {Y, 1, 0, 0, 570, 370}
  };
  s32 who;
  EVENTFORGE_WALK(leave);
  for (who = O; who <= Y; who++) Story_Place(who, -64, -64);
}
s32 Goma_MeetDrivers(void) {
  s32 blows;
  Event_StartFar();
  Goma_Friends(1);
  Story_Play(sGomaMeet);
  blows = !Story_Ask(G, MsgGomaAsk);
  if (blows) {
    Story_Play(sGomaBlows);
    GameFlag_SetFar(FLAG_GOMA_DRIVERS_FOUGHT);
  } else {
    Story_Speak(I, MsgGomaPutDown, 0);
    Story_Walk(I, 552, 284);
    Actor_SetAnimationAndWaitFar(I, ANIM_NOD);
    if (GameFlag_GetFar(FLAG_ISAAC_BREAD)) Story_Speak(I, MsgGomaMother, 0);
    else Story_Speak(G, MsgGomaSupper, 0);
    Story_Play(sGomaEat);
    GameFlag_SetFar(FLAG_GOMA_DRIVERS_FED);
    GameFlag_ClearFar(FLAG_GOMA_DRIVERS_FOUGHT);
    GameFlag_ClearFar(FLAG_WEYARD_GOMA_BRIDGE_PENDING);
    GameFlag_SetFar(FLAG_WEYARD_GOMA_BRIDGE_CLEARED);
    Goma_Leave();
    Goma_Friends(0);
  }
  Event_EndFar();
  return blows;
}
/* The room is entered again from the won fight; they sit clear of the way out. */
void Goma_AfterTheFight(void) {
  Event_StartFar();
  Story_Place(O, 536, 296);
  Story_Place(P, 582, 296);
  Story_Place(Y, 598, 294);
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Event_WaitFramesFar(40);
  Goma_Friends(1);
  Story_Play(sGomaAfter);
  Story_Walk(G, 534, 282);
  Actor_SetAnimationAndWaitFar(G, ANIM_NOD);
  Story_Speak(G, MsgGomaGetUp, 0);
  Goma_Friends(0);
  Event_EndFar();
}
static void Goma_Give(s32 item) {
  if (PartyInventory_GiveItemFar(item, 0) == -1) Story_Speak(K, MsgGomaTownFull, 0);
  else GameFlag_SetFar(FLAG_WEYARD_GOMA_BRIDGE_REWARDED);
}
void Goma_TalkInBilibin(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_WEYARD_GOMA_BRIDGE_REWARDED)) {
    Story_Speak(K, MsgGomaTownAfter, 0);
  } else if (GameFlag_GetFar(FLAG_GOMA_DRIVERS_FED)) {
    Story_Play(sTownFed);
    Story_Speak(K, MsgGomaTownAsleep, 0);
    Goma_Give(ITEM_POWER_BREAD);
  } else {
    if (!GameFlag_GetFar(FLAG_GOMA_DRIVERS_OWNED)) {
      Story_Speak(K, MsgGomaTownHurt, 0);
      if (Story_Ask(K, MsgGomaTownAsk)) {
        Story_Play(sTownOwn);
        GameFlag_SetFar(FLAG_GOMA_DRIVERS_OWNED);
      } else Story_Play(sTownNobody);
    }
    if (GameFlag_GetFar(FLAG_GOMA_DRIVERS_OWNED)) Goma_Give(ITEM_NUT);
  }
  if (!GameFlag_GetFar(FLAG_WEYARD_GOMA_CARGO_REPORTED)) {
    Story_Speak(K, MsgGomaTownSeal, 0);
    GameFlag_SetFar(FLAG_WEYARD_GOMA_CARGO_REPORTED);
  }
  if (GameFlag_GetFar(FLAG_WEYARD_ASH_TESTIMONY_REPORTED)) Story_Speak(K, MsgWeyardBilibinRoadWarningTalk, 0);
  Event_EndFar();
}

/* ---- Sarah. The young man in Vault told her he could not help. He saw a girl led by at night and put out his light; it was Jenna.
 * Ivan hears it, Isaac tells Sarah or does not, and she speaks of it in Kalay. ---- */
#undef S
#undef K
#define S ACTOR_SARAH_IN_VAULT
#define K ACTOR_SARAH_IN_KALAY
static const struct StoryLine sWitness[] = {{V, 30, MSGNO(MsgWitnessIvan)}, {G, 0, MSGNO(MsgWitnessGaret)}, {V, 20, MSGNO(MsgWitnessDark)}, LINES_END};
static const struct StoryLine sWitnessTold[] = {{I, 0, MSGNO(MsgWitnessYes)}, {S, 40, MSGNO(MsgWitnessCould)}, {G, 0, MSGNO(MsgWitnessFriend)}, {S, 40, MSGNO(MsgWitnessAnyway)}, {G, 0, MSGNO(MsgWitnessName)}, LINES_END};
static const struct StoryLine sWitnessHid[] = {{I, 30, MSGNO(MsgWitnessNo)}, {S, 0, MSGNO(MsgWitnessThanks)}, LINES_END};
static const struct StoryLine sWitnessAside[] = {{V, 0, MSGNO(MsgWitnessShould)}, {I, 20, MSGNO(MsgWitnessOurs)}, LINES_END};
static const struct StoryLine sKalayTold[] = {{K, 0, MSGNO(MsgKalayFerry)}, {K, 0, MSGNO(MsgKalayArguing)}, {G, 30, MSGNO(MsgKalayHer)}, {I, 30, MSGNO(MsgKalayThanks)}, LINES_END};
static const struct StoryLine sKalayHid[] = {{K, 0, MSGNO(MsgKalayBack)}, {I, 30, MSGNO(MsgKalayHope)}, {K, 40, MSGNO(MsgKalayMine)}, LINES_END};

/* End the spell inside its own event, or the friends would speak in thought bubbles. */
static void Story_EndMindRead(void) {
  extern void FieldPsynergy_FinishMindRead(void);
  static void (*const finish)(void) = FieldPsynergy_FinishMindRead;
  finish();
  ((struct FieldEffectWork *)gFieldEffectWork)->fieldPsynergy = 0;
}
/* His thought has just been shown. */
void Sarah_WitnessRead(void) {
  if (GameFlag_GetFar(FLAG_VAULT_WITNESS_READ)) return;
  Story_EndMindRead();
  Event_StartFar();
  Event_WaitFramesFar(30);
  Story_Play(sWitness);
  GameFlag_SetFar(FLAG_VAULT_WITNESS_READ);
  Event_EndFar();
}
/* Inside her own conversation, before she offers to spar. */
void Sarah_AskInVault(void) {
  if (GameFlag_GetFar(FLAG_VAULT_WITNESS_TOLD) || GameFlag_GetFar(FLAG_VAULT_WITNESS_HID)) return;
  if (!GameFlag_GetFar(FLAG_VAULT_WITNESS_READ)) {
    Story_Speak(S, MsgWitnessRoad, 0);
  } else if (Story_Ask(S, MsgWitnessAsks)) {
    Story_Play(sWitnessTold);
    GameFlag_SetFar(FLAG_VAULT_WITNESS_TOLD);
  } else {
    Story_Play(sWitnessHid);
    /* She looks to the road; they speak behind her back. */
    Actor_ArmCallbackFar(S, FACING_EAST, 0);
    Event_WaitFramesFar(50);
    Story_Play(sWitnessAside);
    Actor_SetAngleTowardFar(S, I, 20);
    GameFlag_SetFar(FLAG_VAULT_WITNESS_HID);
  }
}
/* What Isaac brings her in Kalay: each once, when it is known. Only what comes back later: the torn strap, and the man who leads her to Xian's lamp. */
struct SarahReport { s16 known, also, shared; s32 isaac, sarah; };
static const struct SarahReport sSarahReports[] = {
  {FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED, FLAG_LAMAKAN_UPPER_TRACE_RECORDED, FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED, MSGNO(MsgWeyardSarahUpperTrace), MSGNO(MsgWeyardSarahUpperTraceReply)},
  {FLAG_WEYARD_MOGALL_ESCORT_DONE, 0, FLAG_WEYARD_SARAH_ESCORT_SHARED, MSGNO(MsgSarahEscortIsaac), MSGNO(MsgSarahEscortReply)},
};
void Sarah_ReportsInKalay(void) {
  u32 i;
  if (!GameFlag_GetFar(FLAG_VAULT_WITNESS_KALAY) && (GameFlag_GetFar(FLAG_VAULT_WITNESS_TOLD) || GameFlag_GetFar(FLAG_VAULT_WITNESS_HID))) {
    Story_Play(GameFlag_GetFar(FLAG_VAULT_WITNESS_TOLD) ? sKalayTold : sKalayHid);
    GameFlag_SetFar(FLAG_VAULT_WITNESS_KALAY);
  }
  for (i = 0; i < sizeof(sSarahReports) / sizeof(*sSarahReports); i++) {
    const struct SarahReport *report = &sSarahReports[i];
    if (!GameFlag_GetFar(report->known) || (report->also && !GameFlag_GetFar(report->also)) || GameFlag_GetFar(report->shared)) continue;
    Story_Speak(I, report->isaac, 0);
    Story_Speak(K, report->sarah, 0);
    GameFlag_SetFar(report->shared);
  }
}

/* ---- Lamakan Desert. Two Mias come out of the haze, and Isaac must say which is his friend. One knows every word Mia ever said in Imil;
 * the other has forgotten, and sees that Garet is limping. The sides change from game to game. ---- */
#undef K
#define K ACTOR_TWIN_KEGARE
#define M ACTOR_MIA
static const struct StoryLine sTwinIntro[] = {{G, 0, MSGNO(MsgTwinFeet)}, {V, 40, MSGNO(MsgTwinWhere)}, LINES_END};
static const struct StoryLine sTwinBoth[] = {{K, 20, MSGNO(MsgTwinLost)}, {M, 0, MSGNO(MsgTwinNotMe)}, {G, 0, MSGNO(MsgTwinOhNo)}, {V, 50, MSGNO(MsgTwinSame)}, {I, 20, MSGNO(MsgTwinAsk)}, {K, 10, MSGNO(MsgTwinPerfect)}, {M, 50, MSGNO(MsgTwinForgot)}, {K, 0, MSGNO(MsgTwinPress)}, {M, 40, MSGNO(MsgTwinLimp)}, {G, 0, MSGNO(MsgTwinSand)}, LINES_END};
static const struct StoryLine sTwinRight[] = {{K, 40, MSGNO(MsgTwinHow)}, {I, 0, MSGNO(MsgTwinHadThem)}, {G, 0, MSGNO(MsgTwinFoot)}, {K, 30, MSGNO(MsgTwinWatched)}, LINES_END};
static const struct StoryLine sTwinRightAfter[] = {{M, 30, MSGNO(MsgTwinUnsure)}, {I, 40, MSGNO(MsgTwinAtFirst)}, {M, 20, MSGNO(MsgTwinHonest)}, LINES_END};
static const struct StoryLine sTwinWrong[] = {{M, 60, MSGNO(MsgTwinBoot)}, {G, 40, MSGNO(MsgTwinWrong)}, LINES_END};
static const struct StoryLine sTwinWrongAfter[] = {{M, 50, MSGNO(MsgTwinAllRight)}, {I, 0, MSGNO(MsgTwinIsnt)}, {M, 40, MSGNO(MsgTwinBag)}, LINES_END};

enum { TWIN_X = 938, TWIN_Z = 920 };
/* Kegare's row is made with Mia's figure and speaks with her portrait only while this flag stands. */
void Twin_Arrange(void) {
  if (gSaveBlock.sceneId == (s32)&SceneId_LamakanDesertSmog && gSaveBlock.entrance == LAMAKAN_DESERT_SMOG_FROM_LAMAKAN_DESERT_EAST &&
      !GameFlag_GetFar(FLAG_KEGARE_TWIN_SEEN) && !GameFlag_GetFar(FLAG_DARK_KEGARE_MET) && !GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION) &&
      GameFlag_GetFar(FLAG_IN_PARTY(ACTOR_MIA)) && GameFlag_GetFar(FLAG_IN_PARTY(ACTOR_IVAN)))
    GameFlag_SetFar(FLAG_KEGARE_AS_MIA);
  else GameFlag_ClearFar(FLAG_KEGARE_AS_MIA);
}
/* The night before, at the edge of the desert. Mia has no Reveal: she goes to look for water and is lost, and the one who comes back is Kegare. She
 * walks with them all day and the heat does nothing to her. What Mia hears through the crack is Archon Vaelen; nobody knows that yet. */
static const struct StoryLine sCampWater[] = {{G, 40, MSGNO(MsgCampNoWater)}, {M, 0, MSGNO(MsgCampMiaGoes)}, {I, 0, MSGNO(MsgCampNotFar)}, LINES_END};
static const struct StoryLine sCampBack[] = {{G, 10, MSGNO(MsgCampAWhile)}, {M, 20, MSGNO(MsgCampDark)}, {I, 0, MSGNO(MsgCampSleep)}, LINES_END};
static const struct StoryLine sCampOasis[] = {{G, 0, MSGNO(MsgCampOasis)}, {G, 0, MSGNO(MsgCampFoot)}, {V, 0, MSGNO(MsgCampGettingIn)}, {M, 20, MSGNO(MsgCampNotHot)},
                                              {G, 0, MSGNO(MsgCampCooking)}, {M, 0, MSGNO(MsgCampKeepMoving)}, LINES_END};
static const struct StoryLine sCampFoot[] = {{G, 0, MSGNO(MsgCampFoot)}, {M, 0, MSGNO(MsgCampKeepMoving)}, LINES_END};
static const struct StoryLine sCampAfter[] = {{M, 30, MSGNO(MsgCampSinceNight)}, {G, 0, MSGNO(MsgCampWhoWalked)}, {V, 20, MSGNO(MsgCampDidntCheck)}, {I, 0, MSGNO(MsgCampStayAlive)},
                                              {M, 0, MSGNO(MsgCampCrack)}, {M, 10, MSGNO(MsgCampWoman)}, {I, 0, MSGNO(MsgCampRoom)}, {M, 0, MSGNO(MsgCampKind)}, LINES_END};
enum { CAMP_X = 880, CAMP_Z = 906 }; /* the low ground; the sand round it is higher */
#define CAMP_NIGHT (PALETTE_TINT_CUSTOM | RGB(3, 4, 9))
static void Camp_Light(s32 tint, s32 frames) {
  /* The fire lights the four; only the desert is dark. */
  PaletteFade_SetTargetFar(tint == CAMP_NIGHT ? PALETTE_TINT_NONE : tint, PALETTES_ALL);
  if (tint == CAMP_NIGHT) PaletteFade_SetTargetFar(tint, PALETTES_BG);
  PaletteFade_StartInterpolationFar(frames);
  Event_WaitFramesFar(frames + 1);
}
static void Camp_Gather(void) {
  s32 who;
  for (who = G; who <= M; who++) {
    struct Actor *leader = Actor_GetByIdFar(I);
    Story_Walk(who, leader->x.part.pixel, leader->z.part.pixel);
    Story_Place(who, 0, 0);
  }
}
void Camp_OnArrival(void) {
  if (gSaveBlock.entrance != LAMAKAN_DESERT_EAST_FROM_WORLD_MAP || GameFlag_GetFar(FLAG_LAMAKAN_CAMP) || GameFlag_GetFar(FLAG_KEGARE_TWIN_SEEN) ||
      GameFlag_GetFar(FLAG_DARK_KEGARE_MET) || GameFlag_GetFar(FLAG_LAMAKAN_MANTICORE_BEATEN) || GameFlag_GetFar(FLAG_KALAY_REACHED) ||
      GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION) || !GameFlag_GetFar(FLAG_IN_PARTY(ACTOR_MIA)) || !GameFlag_GetFar(FLAG_IN_PARTY(ACTOR_IVAN)) ||
      !Actor_GetByIdFar(ACTOR_CAMP_FIRE)) return;
  Event_StartFar();
  GameFlag_SetFar(FLAG_LAMAKAN_CAMP);
  Story_Place(ACTOR_CAMP_FIRE, CAMP_X, CAMP_Z);
  Story_Place(I, CAMP_X, CAMP_Z + 36);
  Story_Place(G, CAMP_X - 32, CAMP_Z + 4);
  Story_Place(V, CAMP_X + 32, CAMP_Z + 4);
  Story_Place(M, CAMP_X, CAMP_Z - 26);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_ArmCallbackFar(G, FACING_EAST, 0);
  Actor_ArmCallbackFar(V, FACING_WEST, 0);
  Actor_ArmCallbackFar(M, FACING_SOUTH, 0);
  Camp_Light(CAMP_NIGHT, 1); /* it is night before the picture comes up */
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Story_Play(sCampWater);
  Story_Walk(M, CAMP_X - 8, CAMP_Z - 44);
  Story_Walk(M, CAMP_X - 8, CAMP_Z - 116);
  Story_Place(M, 0, 0);
  Event_WaitFramesFar(20);
  Camp_Light(RGB(0, 0, 0), 40);
  Event_WaitFramesFar(50);
  Camp_Light(CAMP_NIGHT, 40);
  Story_Place(M, CAMP_X - 8, CAMP_Z - 116);
  Story_Walk(M, CAMP_X, CAMP_Z - 24);
  Actor_SetAngleTowardFar(G, M, 0);
  Actor_SetAngleTowardFar(V, M, 0);
  Actor_SetAngleTowardFar(I, M, 0);
  Actor_SetAngleTowardFar(M, I, 0);
  Story_Play(sCampBack);
  Camp_Light(RGB(0, 0, 0), 50);
  Story_Place(ACTOR_CAMP_FIRE, -64, -64);
  Event_WaitFramesFar(60);
  Camp_Light(PALETTE_TINT_NONE, 50);
  GameFlag_SetFar(FLAG_KEGARE_WALKS);
  Camp_Gather();
  Event_EndFar();
}
/* While Isaac is in the water; the desert opens and closes the event, and shows the pool. */
void Camp_AtOasis(void) {
  struct Actor *leader = Actor_GetByIdFar(I);
  s32 x = leader->x.part.pixel, z = leader->z.part.pixel;
  GameFlag_SetFar(FLAG_LAMAKAN_OASIS_TALK);
  if (!Actor_GetByIdFar(M)) return;
  Story_Place(G, x, z);
  Story_Walk(G, x - 34, z + 6);
  Story_Place(V, x, z);
  Story_Walk(V, x + 30, z + 14);
  Story_Place(M, x + 6, z - 32);
  Actor_SetAngleTowardFar(G, I, 0);
  Actor_SetAngleTowardFar(V, M, 0);
  Actor_SetAngleTowardFar(M, I, 0);
  Story_Play(sCampOasis);
  Camp_Gather();
}
void Twin_OnArrival(void) {
  s32 side = (gFrameCount & 16) ? -26 : 26; /* where Mia stands */
  s32 wrong;
  if (!GameFlag_GetFar(FLAG_KEGARE_AS_MIA) || !Actor_GetByIdFar(K)) return;
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Story_Walk(I, 912, 978);
  Story_Walk(I, TWIN_X, TWIN_Z + 34);
  Story_Place(G, TWIN_X, TWIN_Z + 34);
  Story_Walk(G, TWIN_X - 24, TWIN_Z + 38);
  Story_Place(V, TWIN_X, TWIN_Z + 34);
  Story_Walk(V, TWIN_X + 24, TWIN_Z + 34);
  if (GameFlag_GetFar(FLAG_KEGARE_WALKS)) {
    Story_Place(M, TWIN_X, TWIN_Z + 34);
    Story_Walk(M, TWIN_X, TWIN_Z + 14);
  }
  Actor_SetAngleTowardFar(G, I, 0);
  Actor_SetAngleTowardFar(V, I, 0);
  if (GameFlag_GetFar(FLAG_KEGARE_WALKS)) {
    /* She is with them until now, and goes on ahead into the haze. */
    if (!GameFlag_GetFar(FLAG_LAMAKAN_OASIS_TALK)) Story_Play(sCampFoot);
    Story_Walk(M, TWIN_X, TWIN_Z - 6);
    Actor_ConfigureSpriteColorFar(M, SPRITE_COLOR_WHITE);
    Event_WaitFramesFar(16);
    Story_Place(M, 0, 0);
    Actor_ConfigureSpriteColorFar(M, SPRITE_COLOR_NORMAL);
    Event_WaitFramesFar(20);
  }
  Story_Play(sTwinIntro);
  Event_WaitFramesFar(30);
  /* Both at once, white out of the glare. */
  Actor_ConfigureSpriteColorFar(M, SPRITE_COLOR_WHITE);
  Actor_ConfigureSpriteColorFar(K, SPRITE_COLOR_WHITE);
  Story_Place(M, TWIN_X + side, TWIN_Z);
  Story_Place(K, TWIN_X - side, TWIN_Z);
  Event_WaitFramesFar(24);
  Actor_ConfigureSpriteColorFar(M, SPRITE_COLOR_NORMAL);
  Actor_ConfigureSpriteColorFar(K, SPRITE_COLOR_NORMAL);
  Actor_SetAngleTowardFar(M, I, 0);
  Actor_SetAngleTowardFar(K, I, 0);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_ArmCallbackFar(G, FACING_NORTH, 0);
  Actor_ArmCallbackFar(V, FACING_NORTH, 0);
  Story_Play(sTwinBoth);
  wrong = Story_Ask(G, MsgTwinLeft) != (side < 0);
  Story_Walk(I, TWIN_X + (wrong ? -side : side) / 2, TWIN_Z + 22);
  if (wrong) {
    GameFlag_SetFar(FLAG_KEGARE_TWIN_WRONG);
    Story_Speak(K, MsgTwinKnew, 0);
    Story_Play(sTwinWrong);
  }
  GameFlag_ClearFar(FLAG_KEGARE_AS_MIA);
  if (wrong) Story_Speak(K, MsgTwinChose, 0);
  else Story_Play(sTwinRight);
  Story_AshLeaves(K);
  Story_Place(K, -64, -64);
  Actor_SetAngleTowardFar(I, M, 20);
  Story_Play(wrong ? sTwinWrongAfter : sTwinRightAfter);
  if (GameFlag_GetFar(FLAG_KEGARE_WALKS)) Story_Play(sCampAfter);
  GameFlag_ClearFar(FLAG_KEGARE_WALKS);
  GameFlag_SetFar(FLAG_KEGARE_TWIN_SEEN);
  for (wrong = G; wrong <= M; wrong++) {
    struct Actor *leader = Actor_GetByIdFar(I);
    Story_Walk(wrong, leader->x.part.pixel, leader->z.part.pixel);
    Story_Place(wrong, 0, 0);
  }
  Event_EndFar();
}

/* At Lalivero they used to go through everything they had against each other, twenty windows of it. Now the desert, and the two that matter most. */
struct TwinRecall { s16 known, also, without; s32 mia, kegare; };
static const struct TwinRecall sTwinRecalls[] = {
  {FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES, FLAG_WEYARD_ALTIN_MEDICINE_REPLACED, 0, MSGNO(MsgWeyardKegareRestitutionMia), MSGNO(MsgWeyardKegareRestitutionAnswer)},
  {FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES, 0, FLAG_WEYARD_ALTIN_MEDICINE_REPLACED, MSGNO(MsgWeyardKegareMedicineMia), MSGNO(MsgWeyardKegareMedicineAnswer)},
  {FLAG_KEGARE_SUHALLA_MET, 0, 0, MSGNO(MsgKegareSuhallaMiaRecall), MSGNO(MsgKegareSuhallaAnswer)},
  {FLAG_WEYARD_KEGARE_XIAN_RELIEF, FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS, 0, MSGNO(MsgWeyardKegareManifestMia), MSGNO(MsgWeyardKegareManifestAnswer)},
  {FLAG_WEYARD_KEGARE_XIAN_RELIEF, FLAG_WEYARD_XIAN_MANIFEST_DECIDED, FLAG_WEYARD_XIAN_MANIFEST_ANONYMOUS, MSGNO(MsgWeyardKegareManifestNamed), MSGNO(MsgWeyardKegareManifestAnswer)},
  {FLAG_WEYARD_KEGARE_XIAN_RELIEF, 0, FLAG_WEYARD_XIAN_MANIFEST_DECIDED, MSGNO(MsgWeyardKegareManifestUnrecorded), MSGNO(MsgWeyardKegareManifestUnrecordedAnswer)},
  {FLAG_WEYARD_KEGARE_WARNING_DELIVERED, 0, 0, MSGNO(MsgWeyardKegareRouteMia), MSGNO(MsgWeyardKegareRouteAnswer)},
  {FLAG_WEYARD_KEGARE_ALTIN_WITNESSED, 0, 0, MSGNO(MsgWeyardKegareAltinMia), MSGNO(MsgWeyardKegareAltinAnswer)},
};
static void Twin_Say(s32 speaker, s32 message) {
  Event_SetMessageIdFar(message);
  Event_ShowMessageThenWaitFar(speaker, 0, 20);
}
void Twin_Recall(s32 kegare, s32 mia) {
  u32 i, told = 0;
  if (GameFlag_GetFar(FLAG_KEGARE_TWIN_SEEN)) {
    s32 wrong = GameFlag_GetFar(FLAG_KEGARE_TWIN_WRONG);
    Twin_Say(kegare, wrong ? MsgTwinLaterChose : MsgTwinLaterWord);
    Twin_Say(mia, wrong ? MsgTwinLaterBag : MsgTwinLaterKnew);
  }
  for (i = 0; i < sizeof(sTwinRecalls) / sizeof(*sTwinRecalls) && told < 2; i++) {
    const struct TwinRecall *r = &sTwinRecalls[i];
    if (!GameFlag_GetFar(r->known) || (r->also && !GameFlag_GetFar(r->also)) || (r->without && GameFlag_GetFar(r->without))) continue;
    Twin_Say(mia, r->mia);
    Twin_Say(kegare, r->kegare);
    told++;
  }
}

/* ---- Jenna's stones. She does not know who follows: she leaves them and hopes (the author, 24 December 2026: "she doesnt have" telepathy). As children in Vale they left a row of stones to show the way they had gone, one for each. She leaves four, then five. The two at
 * Alpine Crossing are Ash Jenna's: she was the same girl once, and counts only herself and Isaac. A man on the road believed her face. What comes
 * out of her crack is Nereth's, and nobody knows it yet. The captives are never met. ---- */
#undef A
#define A ACTOR_ALPINE_ASH
static const struct StoryLine sStonesFour[] = {{G, 10, MSGNO(MsgStonesLook)}, {I, 0, MSGNO(MsgStonesJenna)}, {M, 0, MSGNO(MsgStonesWhyFour)}, {I, 0, MSGNO(MsgStonesOneEach)},
                                              {M, 0, MSGNO(MsgStonesKnow)}, {I, 20, MSGNO(MsgStonesHope)}, LINES_END};
static const struct StoryLine sStonesMan[] = {{ACTOR_ALPINE_MAN, 0, MSGNO(MsgStonesMessage)}, {G, 0, MSGNO(MsgStonesGotAway)}, {ACTOR_ALPINE_MAN, 0, MSGNO(MsgStonesHurt)}, LINES_END};
static const struct StoryLine sStonesTrap[] = {{A, 20, MSGNO(MsgStonesYouCame)}, {G, 0, MSGNO(MsgStonesRealOne)}, {A, 0, MSGNO(MsgStonesStillWith)}, LINES_END};
static const struct StoryLine sStonesComing[] = {{V, 0, MSGNO(MsgStonesComing)}, {A, 0, MSGNO(MsgStonesInstead)}, LINES_END};
static const struct StoryLine sStonesWon[] = {{M, 30, MSGNO(MsgStonesWhatWere)}, {V, 0, MSGNO(MsgStonesCantRead)}, {I, 20, MSGNO(MsgStonesUnlessFour)}, LINES_END};
static const struct StoryLine sStonesRefused[] = {{I, 0, MSGNO(MsgStonesOnlyTwo)}, {G, 0, MSGNO(MsgStonesWhoWaits)}, {I, 20, MSGNO(MsgStonesNotJenna)}, LINES_END};
static const struct StoryLine sStonesFive[] = {{G, 10, MSGNO(MsgStonesFive)}, {I, 0, MSGNO(MsgStonesSheba)}, LINES_END};
static const struct StoryLine sStonesFiveAgain[] = {{G, 0, MSGNO(MsgStonesTrick)}, {I, 0, MSGNO(MsgStonesReally)}, LINES_END};
enum { HOLLOW_X = 408, HOLLOW_Z = 352 }; /* the green hollow south of the road */
static s32 Stones_FalseLie(void) {
  return GameFlag_GetFar(FLAG_JENNA_STONES) && GameFlag_GetFar(FLAG_WEYARD_ASH_EARLY) && !GameFlag_GetFar(FLAG_FALSE_STONES) &&
         !GameFlag_GetFar(FLAG_LAMAKAN_MANTICORE_BEATEN) && !GameFlag_GetFar(FLAG_DARK_FINALE_DONE) && !GameFlag_GetFar(FLAG_KALAY_REACHED);
}
void Stones_ArrangeFalse(struct ActorTemplate *stones) {
  s32 i;
  for (i = 0; i < 5; i++) stones[i].condition = Story_Presence(Stones_FalseLie());
}
void Stones_ArrangeFive(struct ActorTemplate *stones) {
  s32 i;
  for (i = 0; i < 5; i++) stones[i].condition = Story_Presence(GameFlag_GetFar(FLAG_JENNA_STONES) && GameFlag_GetFar(FLAG_SUHALLA_GATE_ATTACK_SEEN));
}
/* On the ground, and small enough to step over. */
void Stones_Settle(s32 first, s32 count, s32 x, s32 z) {
  for (; count > 0; count--, first++, x += 10) {
    if (!Actor_GetByIdFar(first)) continue;
    Story_Place(first, x, z);
    Actor_GetByIdFar(first)->collisionFlags &= ~ACTOR_SOLID;
    Actor_SetSpriteFlagsFar(Actor_GetByIdFar(first), 0); /* no shadow */
  }
}
static void Stones_Stand(s32 x, s32 z) {
  s32 who;
  Story_Walk(I, x, z);
  for (who = G; who <= M; who++) Story_Place(who, x, z);
  Story_Walk(G, x - 22, z + 2);
  Story_Walk(V, x + 22, z + 2);
  Story_Walk(M, x - 44, z + 2);
  for (who = I; who <= M; who++) Actor_ArmCallbackFar(who, FACING_NORTH, 0);
}
static void Stones_Gather(void) {
  s32 who;
  for (who = G; who <= M; who++) {
    struct Actor *leader = Actor_GetByIdFar(I);
    Story_Walk(who, leader->x.part.pixel, leader->z.part.pixel);
    Story_Place(who, 0, 0);
  }
}
/* By the last bridge out of the forest. */
void Stones_First(void) {
  GameFlag_SetFar(FLAG_JENNA_STONES);
  if (!Actor_GetByIdFar(M)) return;
  Event_StartFar();
  Stones_Stand(163, 411);
  Story_Play(sStonesFour);
  Stones_Gather();
  Event_EndFar();
}
void Stones_Five(void) {
  if (GameFlag_GetFar(FLAG_FIVE_STONES) || GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION) || !Actor_GetByIdFar(ACTOR_GATE_STONES) || !Actor_GetByIdFar(M)) return;
  GameFlag_SetFar(FLAG_FIVE_STONES);
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Stones_Stand(92, 334);
  Story_Play(sStonesFive);
  if (GameFlag_GetFar(FLAG_STONES_TRAPPED)) Story_Play(sStonesFiveAgain);
  Stones_Gather();
  Event_EndFar();
}
static void Stones_Dark(s32 dark) {
  PaletteFade_SetTargetFar(dark ? RGB(0, 0, 0) : PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolationFar(24);
  Event_WaitFramesFar(26);
}
/* In the hollow: the crack at its head, the four below it. */
static void Stones_InHollow(void) {
  s32 who;
  Story_Place(ACTOR_ALPINE_CRACK, HOLLOW_X, HOLLOW_Z - 20);
  Door_Animate(ACTOR_ALPINE_CRACK, CRACK_OPEN);
  Story_Place(I, HOLLOW_X + 6, HOLLOW_Z + 40);
  Story_Place(G, HOLLOW_X - 8, HOLLOW_Z + 52);
  Story_Place(V, HOLLOW_X + 24, HOLLOW_Z + 44);
  Story_Place(M, HOLLOW_X + 12, HOLLOW_Z + 58);
  for (who = I; who <= M; who++) Actor_ArmCallbackFar(who, FACING_NORTH, 0);
}
/* The false stones are gone; the party is on the road. */
static void Stones_BackOnTheRoad(void) {
  s32 who;
  for (who = ACTOR_ALPINE_STONES; who <= ACTOR_ALPINE_MAN; who++) Story_Place(who, -64, -64);
  for (who = G; who <= M; who++) Story_Place(who, 0, 0);
}
/* The room opens. The man waits on whichever road they came by. */
void Stones_Enter(void) {
  s32 i, west = gSaveBlock.entrance == ALPINE_CROSSING_FROM_WORLD_MAP_WEST, north = gSaveBlock.entrance == ALPINE_CROSSING_FROM_WORLD_MAP_NORTH;
  if (!Actor_GetByIdFar(ACTOR_ALPINE_STONES)) return;
  Stones_Settle(ACTOR_ALPINE_STONES, 2, 416, 200);
  if (gSaveBlock.entrance == ALPINE_AFTER_WOLVES && GameFlag_GetFar(FLAG_STONES_FIGHT)) {
    GameFlag_ClearFar(FLAG_STONES_FIGHT);
    Event_StartFar();
    GameFlag_SetFar(FLAG_FALSE_STONES);
    Stones_InHollow();
    Event_StartScreenTransitionFar();
    Event_WaitTransitionFramesFar();
    Story_Play(sStonesWon);
    Stones_Dark(1);
    Stones_BackOnTheRoad();
    Story_Place(I, 420, 222);
    Event_WaitFramesFar(4);
    Stones_Dark(0);
    Event_EndFar();
    return;
  }
  GameFlag_ClearFar(FLAG_STONES_FIGHT);
  if (west) Story_Place(ACTOR_ALPINE_MAN, 352, 268);
  else if (north) Story_Place(ACTOR_ALPINE_MAN, 372, 190);
  else Story_Place(ACTOR_ALPINE_MAN, 484, 196);
  if (GameFlag_GetFar(FLAG_STONES_TOLD)) return;
  for (i = 12; i <= 14; i++) Door_Behaviour(29, i, MB_STONES_MAN);
  for (i = 23; i <= 25; i++) Door_Behaviour(i, 10, MB_STONES_MAN);
  for (i = 20; i <= 23; i++) Door_Behaviour(i, 18, MB_STONES_MAN);
}
void Stones_ManTells(void) {
  if (!Actor_GetByIdFar(ACTOR_ALPINE_MAN)) return;
  Event_StartFar();
  Actor_SetAngleTowardFar(ACTOR_ALPINE_MAN, I, 0);
  Actor_SetAngleTowardFar(I, ACTOR_ALPINE_MAN, 8);
  if (GameFlag_GetFar(FLAG_STONES_TOLD)) Story_Speak(ACTOR_ALPINE_MAN, MsgStonesHurt, 0);
  else Story_Play(sStonesMan);
  GameFlag_SetFar(FLAG_STONES_TOLD);
  Event_EndFar();
}
void Stones_Examine(void) {
  Event_StartFar();
  if (!Story_Ask(ACTOR_ALPINE_STONES, MsgStonesTwo)) {
    Story_Play(sStonesRefused);
    GameFlag_SetFar(FLAG_FALSE_STONES);
    Event_EndFar();
    return;
  }
  Stones_Dark(1);
  Stones_InHollow();
  Story_Place(A, HOLLOW_X, HOLLOW_Z);
  Actor_ArmCallbackFar(A, FACING_NORTH, 0);
  Event_WaitFramesFar(4);
  Stones_Dark(0);
  Event_WaitFramesFar(30);
  Story_Speak(I, MsgStonesIsaacJenna, 0);
  Actor_SetAngleTowardFar(A, I, 20);
  Story_Play(sStonesTrap);
  Sound_PlaySongFar(SE_WARP);
  Actor_ConfigureSpriteColorFar(ACTOR_ALPINE_CRACK, SPRITE_COLOR_WHITE);
  Event_WaitFramesFar(24);
  Actor_ConfigureSpriteColorFar(ACTOR_ALPINE_CRACK, SPRITE_COLOR_NORMAL);
  Story_Play(sStonesComing);
  Story_AshLeaves(A);
  Event_WaitFramesFar(20);
  GameFlag_SetFar(FLAG_STONES_TRAPPED);
  Field_RequestBattleFromEncounterTableFar(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  gFieldWork->encounter = FORMATION_STRAY_WOLVES; /* a room's own fight: the table only opens the way */
  gSaveBlock.special = (u16)(s32)&ResourceId_GrasslandBackdrop;
  gSaveBlock.battleMusic = MUS_NERETH_BATTLE;
  gSaveBlock.sequenceResult = 0;
  GameFlag_SetFar(FLAG_STONES_FIGHT);
  Event_SetAfterBattleDestinationFar((s32)&SceneId_AlpineCrossing, ALPINE_AFTER_WOLVES);
  Event_SetDefeatDestinationFar(-1, -1);
  Battle_SetType(BATTLE_TYPE_SCRIPTED);
  Event_EndFar();
}

/* ---- Kalay. What shook Altin's mine is Archon Vaelen's drill, on the far side of the ground; they find it in the Sunken Lockworks. ---- */
static const struct StoryLine sPetraAlive[] = {{ACTOR_KALAY_PETRA, 0, MSGNO(MsgPetraVial)}, {I, 0, MSGNO(MsgPetraQuake)}, {ACTOR_KALAY_PETRA, 0, MSGNO(MsgPetraUnderneath)}, LINES_END};
static const struct StoryLine sPetraDead[] = {{ACTOR_KALAY_PETRA, 0, MSGNO(MsgPetraNoVial)}, {ACTOR_KALAY_PETRA, 20, MSGNO(MsgPetraDied)}, {M, 40, MSGNO(MsgPetraMia)}, {I, 20, MSGNO(MsgPetraIsaac)}, LINES_END};
void Petra_Talk(void) {
  s32 alive = GameFlag_GetFar(FLAG_WEYARD_ALTIN_MEDICINE_REPLACED);
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_PETRA_TOLD)) Story_Speak(ACTOR_KALAY_PETRA, alive ? MsgPetraUnderneath : MsgPetraDied, 0);
  else {
    Story_Speak(ACTOR_KALAY_PETRA, MsgPetraMine, 0);
    Story_Play(alive ? sPetraAlive : sPetraDead);
    GameFlag_SetFar(FLAG_PETRA_TOLD);
  }
  Event_EndFar();
}

/* ---- Lama Temple. Ivan would not press Hama for what she knows; if they go back to her she asks him instead. He heard a crime at Hammet's
 * table as a child and said nothing. She never says who she is to him. ---- */
#undef K
#define K ACTOR_FIRST_PLACED /* Hama */
static const struct StoryLine sFearOpen[] = {{K, 0, MSGNO(MsgFearCameBack)}, {V, 0, MSGNO(MsgFearWait)}, {K, 30, MSGNO(MsgFearWhat)}, {V, 60, MSGNO(MsgFearHearing)}, {V, 20, MSGNO(MsgFearGuest)}, {V, 40, MSGNO(MsgFearWine)}, {G, 50, MSGNO(MsgFearNever)}, {V, 0, MSGNO(MsgFearNoOne)}, {K, 20, MSGNO(MsgFearChild)}, {K, 30, MSGNO(MsgFearAgain)}, LINES_END};
static const struct StoryLine sFearYes[] = {{I, 0, MSGNO(MsgFearEvery)}, {V, 40, MSGNO(MsgFearLot)}, LINES_END};
static const struct StoryLine sFearNo[] = {{I, 20, MSGNO(MsgFearWords)}, {V, 40, MSGNO(MsgFearStay)}, LINES_END};

void Ivan_TellHama(void) {
  static const s16 at[4][2] = {{446, 500}, {500, 498}, {472, 492}, {522, 506}}; /* Isaac, Garet, Ivan, Mia */
  s32 who;
  Event_StartFar();
  if (!GameFlag_GetFar(FLAG_HSU_RESCUED) || !GameFlag_GetFar(FLAG_IN_PARTY(ACTOR_IVAN)) || !GameFlag_GetFar(FLAG_IN_PARTY(ACTOR_MIA))) {
    Story_Speak(K, MsgFuchinTempleTheFutureHoldsManyHardshipsBut, 0);
    Event_EndFar();
    return;
  }
  Actor_ArmCallbackFar(K, FACING_SOUTH, 0);
  for (who = I; who <= M; who++) {
    struct Actor *leader = Actor_GetByIdFar(I);
    if (who != I) Actor_SetHorizontalPositionWithTerrainFar(who, leader->x.fixed, leader->z.fixed);
    Story_Walk(who, at[who][0], at[who][1]);
    Actor_SetAngleTowardFar(who, K, 0);
  }
  Event_WaitFramesFar(20);
  Story_Play(sFearOpen);
  Actor_SetAngleTowardFar(K, I, 20);
  if (Story_Ask(K, MsgFearAsk)) {
    GameFlag_SetFar(FLAG_IVAN_FEAR_ASK);
    Story_Play(sFearYes);
  } else Story_Play(sFearNo);
  Actor_SetAnimationAndWaitFar(K, ANIM_NOD);
  Story_Speak(K, MsgFearGo, 0);
  GameFlag_SetFar(FLAG_IVAN_FEAR_TOLD);
  for (who = G; who <= M; who++) {
    struct Actor *leader = Actor_GetByIdFar(I);
    Story_Walk(who, leader->x.part.pixel, leader->z.part.pixel);
    Story_Place(who, 0, 0);
  }
  Actor_ArmCallbackFar(K, FACING_NORTH, 0);
  Event_EndFar();
}

/* ---- The lost boat. Port Veylan's grain boat broke up on Keel's End, and the one man pulled out is at Harbour Mercy, tying knots. Ivan hears
 * what he hears; a lamp in a window at Port Veylan says whose son he is. What Ivan tells her is the player's to say. ---- */
#undef K
#define K ACTOR_QUAY_MOTHER
#define W ACTOR_MERCY_WIL
#define N ACTOR_MERCY_MOTHER
static const struct StoryLine sLampAsked[] = {{I, 40, MSGNO(MsgLampAsk)}, {V, 50, MSGNO(MsgLampAsked)}, LINES_END};
static const struct StoryLine sLampStayed[] = {{G, 40, MSGNO(MsgLampWhite)}, {V, 20, MSGNO(MsgLampStay)}, LINES_END};
static const struct StoryLine sLampHeard[] = {{V, 0, MSGNO(MsgLampWater)}, {V, 40, MSGNO(MsgLampLook)}, {G, 20, MSGNO(MsgLampLighting)}, LINES_END};
static const struct StoryLine sLampTell[] = {{V, 0, MSGNO(MsgLampWho)}, {K, 20, MSGNO(MsgLampWil)}, {V, 30, MSGNO(MsgLampAlive)}, {K, 80, MSGNO(MsgLampSayAgain)}, {V, 0, MSGNO(MsgLampWhere)}, {K, 30, MSGNO(MsgLampJoss)}, LINES_END};
static const struct StoryLine sLampAll[] = {{V, 30, MSGNO(MsgLampHand)}, {K, 80, MSGNO(MsgLampMyBoy)}, LINES_END};
static const struct StoryLine sLampNotAll[] = {{V, 30, MSGNO(MsgLampHis)}, {K, 60, MSGNO(MsgLampBad)}, LINES_END};
static const struct StoryLine sLampTogetherAll[] = {{N, 0, MSGNO(MsgLampTold)}, {W, 20, MSGNO(MsgLampNod)}, LINES_END};
static const struct StoryLine sLampTogetherNot[] = {{W, 0, MSGNO(MsgLampLastNight)}, {N, 20, MSGNO(MsgLampFace)}, LINES_END};
static const struct StoryLine sLampThanks[] = {{W, 30, MSGNO(MsgLampHeardMe)}, {V, 20, MSGNO(MsgLampSorry)}, {W, 30, MSGNO(MsgLampListening)}, {N, 20, MSGNO(MsgLampSister)}, LINES_END};

/* The other three step out beside Isaac, or go back to him. */
static void Lamp_Friends(const s16 (*at)[2], s32 toward) {
  s32 i;
  for (i = 0; i < 3; i++) {
    struct Actor *leader = Actor_GetByIdFar(I);
    if (at) {
      Actor_SetHorizontalPositionWithTerrainFar(G + i, leader->x.fixed, leader->z.fixed);
      Story_Walk(G + i, at[i][0], at[i][1]);
      Actor_SetAngleTowardFar(G + i, toward, 0);
    } else {
      Story_Walk(G + i, leader->x.part.pixel, leader->z.part.pixel);
      Story_Place(G + i, 0, 0);
    }
  }
}
static const s16 sAtMercy[3][2] = {{224, 332}, {208, 300}, {232, 308}};
static const s16 sAtTheQuay[3][2] = {{90, 134}, {136, 122}, {128, 146}};
static void Lamp_Give(s32 who) {
  if (GameFlag_GetFar(FLAG_LAMP_REWARDED)) return;
  Story_Speak(who, MsgLampFist, 0);
  if (PartyInventory_GiveItemFar(ITEM_PSY_CRYSTAL, 0) == -1) Story_Speak(who, MsgLampFull, 0);
  else GameFlag_SetFar(FLAG_LAMP_REWARDED);
}
void Lamp_WilRead(void) {
  if (GameFlag_GetFar(FLAG_LAMP_SON_HEARD)) return;
  Story_EndMindRead();
  Event_StartFar();
  Lamp_Friends(sAtMercy, W);
  Actor_SetAngleTowardFar(I, V, 20);
  Story_Play(GameFlag_GetFar(FLAG_IVAN_FEAR_ASK) ? sLampAsked : sLampStayed);
  Event_WaitFramesFar(GameFlag_GetFar(FLAG_IVAN_FEAR_ASK) ? 20 : 120);
  Story_Play(sLampHeard);
  GameFlag_SetFar(FLAG_LAMP_SON_HEARD);
  Lamp_Friends(0, 0);
  Event_EndFar();
}
/* Talking to either of them at Harbour Mercy. */
void Lamp_TalkToWil(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_LAMP_SON_HOME)) {
    Story_Speak(W, MsgLampName, 0);
  } else if (GameFlag_GetFar(FLAG_LAMP_MOTHER_AWAY) && Actor_GetByIdFar(N)) {
    Lamp_Friends(sAtMercy, W);
    Actor_SetAngleTowardFar(W, N, 0);
    Actor_SetAngleTowardFar(N, W, 20);
    Story_Play(GameFlag_GetFar(FLAG_LAMP_MOTHER_ALL) ? sLampTogetherAll : sLampTogetherNot);
    Actor_SetAngleTowardFar(W, V, 20);
    Story_Play(sLampThanks);
    Lamp_Give(N);
    if (GameFlag_GetFar(FLAG_IVAN_FEAR_ASK)) Story_Speak(I, MsgLampStill, 0);
    Event_WaitFramesFar(40);
    Story_Speak(V, MsgLampQuieter, 0);
    GameFlag_SetFar(FLAG_LAMP_SON_HOME);
    GameFlag_ClearFar(FLAG_LAMP_MOTHER_AWAY);
    Lamp_Friends(0, 0);
  } else {
    FieldMessage_ShowFar(MsgLampKnots, 1);
    Story_Speak(M, MsgLampMia, 0);
  }
  Event_EndFar();
}
s32 Lamp_AtTheQuay(void) {
  if (!GameFlag_GetFar(FLAG_LAMP_SON_HEARD)) return 0;
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_LAMP_SON_HOME)) {
    Story_Speak(K, MsgLampOut, 0);
    Lamp_Give(K);
  } else if (GameFlag_GetFar(FLAG_LAMP_MOTHER_TOLD)) {
    Story_Speak(K, MsgLampBread, 0);
  } else {
    Story_Walk(I, 112, 126);
    Lamp_Friends(sAtTheQuay, K);
    Actor_SetAngleTowardFar(I, K, 0);
    Actor_SetAngleTowardFar(K, V, 20);
    Story_Play(sLampTell);
    Actor_SetAngleTowardFar(V, I, 20);
    if (Story_Ask(V, MsgLampRest)) {
      Actor_SetAngleTowardFar(V, K, 30);
      Story_Play(sLampAll);
      GameFlag_SetFar(FLAG_LAMP_MOTHER_ALL);
    } else {
      Actor_SetAngleTowardFar(V, K, 30);
      Story_Play(sLampNotAll);
    }
    Story_Speak(K, MsgLampBread, 0);
    GameFlag_SetFar(FLAG_LAMP_MOTHER_TOLD);
    GameFlag_SetFar(FLAG_LAMP_MOTHER_AWAY);
    Lamp_Friends(0, 0);
  }
  Event_EndFar();
  return 1;
}

/* ---- Forsaken Parish. The officers everyone is afraid of come once, as the party steps out of the open hall. Either the town stands in the
 * doorway with them, or the keeper, who turned a family away, answers for himself. No fight: they were beaten in the Gaol, not here. ---- */
#undef K
#undef W
#undef N
#define O ACTOR_PARISH_OFFICER
#define K ACTOR_PARISH_KEEPER
/* Mia, or Ivan for her while she has not joined. */
static s32 Parish_Mia(void) { return GameFlag_GetFar(FLAG_IN_PARTY(MIA)) ? M : V; }
static const struct StoryLine sParishShut[] = {{O, 20, MSGNO(MsgParishShut)}, LINES_END};
static const struct StoryLine sParishRule[] = {{K, 0, MSGNO(MsgParishCold)}, {O, 0, MSGNO(MsgParishRule)}, {K, 40, MSGNO(MsgParishMaybe)},
  {G, 0, MSGNO(MsgParishKids)}, LINES_END};
static const struct StoryLine sParishAfterStood[] = {{K, 30, MSGNO(MsgParishWould)}, {G, 20, MSGNO(MsgParishDidnt)}, LINES_END};
/* One of the townspeople comes out of the door behind them and stands in front. */
static void Parish_ComesOut(s32 who, s32 x, s32 z, s32 message) {
  Story_Place(who, 136, 236);
  Story_Walk(who, 136, 246);
  Story_Walk(who, x, z);
  Actor_SetAngleTowardFar(who, O, 0);
  if (message) Story_Speak(who, message, 0);
}
void Parish_OnArrival(void) {
  static const s16 off[] = {ACTOR_PARISH_WITNESS, ACTOR_PARISH_ORCHARD, ACTOR_PARISH_COURT, ACTOR_PARISH_PORTER, K, ACTOR_PARISH_WIDOW};
  static const s16 beside[3][2] = {{158, 262}, {200, 262}, {179, 262}};
  static const s16 before[3][2] = {{122, 250}, {186, 258}, {151, 250}};
  s32 i, stood;
  if (!GameFlag_GetFar(FLAG_PARISH_HEARING) || GameFlag_GetFar(FLAG_PARISH_DOORWAY) || GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION) || !Actor_GetByIdFar(O)) return;
  Event_StartFar();
  for (i = 0; i < 6; i++) Story_Place(off[i], -64, -64);
  Story_Place(O, 88, 256);
  Story_Place(O + 1, 66, 246);
  Story_Place(O + 2, 64, 264);
  for (i = 0; i < 3; i++) Actor_SetAngleTowardFar(O + i, I, 0);
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Story_Walk(I, 136, 258);
  Lamp_Friends(beside, O);
  Actor_SetAngleTowardFar(I, O, 10);
  Story_Play(sParishShut);
  Story_Place(K, 136, 236);
  Story_Walk(K, 118, 246);
  Actor_SetAngleTowardFar(K, O, 20);
  Story_Play(sParishRule);
  Event_WaitFramesFar(20);
  Story_Speak(Parish_Mia(), MsgParishShaking, 0);
  stood = Story_Ask(G, MsgParishAsk);
  if (stood) {
    GameFlag_SetFar(FLAG_PARISH_STOOD);
    Story_Walk(I, 136, 250);
    for (i = 0; i < 3; i++) {
      Story_Walk(G + i, before[i][0], before[i][1]);
      Actor_SetAngleTowardFar(G + i, O, 0);
    }
    Actor_SetAngleTowardFar(I, O, 10);
    Story_Speak(G, MsgParishMove, 0);
    Story_Speak(O, MsgParishNotYours, 0);
    Parish_ComesOut(ACTOR_PARISH_WITNESS, 112, 266, MsgParishMine);
    Parish_ComesOut(ACTOR_PARISH_WIDOW, 130, 268, MsgParishMineToo);
    Parish_ComesOut(ACTOR_PARISH_ORCHARD, 148, 268, MsgParishOld);
    Parish_ComesOut(ACTOR_PARISH_PORTER, 166, 268, 0);
    Story_Speak(G, MsgParishStill, 0);
  } else {
    Story_Walk(I, 150, 252);
    Actor_SetAngleTowardFar(I, K, 10);
    Story_Speak(G, MsgParishWait, 0);
    Story_Speak(Parish_Mia(), MsgParishSecond, 0);
    Event_WaitFramesFar(100);
    Story_Speak(K, MsgParishNo, 0);
    Story_Speak(O, MsgParishWhat, 0);
    Story_Walk(K, 114, 256);
    Actor_SetAngleTowardFar(K, O, 20);
    Story_Speak(K, MsgParishSaidNo, 0);
    Event_WaitFramesFar(30);
    Story_Speak(K, MsgParishStop, 0);
    Parish_ComesOut(ACTOR_PARISH_WITNESS, 116, 240, MsgParishRight);
    Parish_ComesOut(ACTOR_PARISH_WIDOW, 132, 264, MsgParishRightToo);
    Parish_ComesOut(ACTOR_PARISH_ORCHARD, 134, 248, 0);
  }
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(O + 1, O, 20);
  Story_Speak(O + 1, MsgParishMany, 0);
  Event_WaitFramesFar(50);
  Story_Speak(O, MsgParishReport, 0);
  /* Down the steps and away. */
  for (i = 2; i >= 0; i--) {
    Story_Walk(O + i, 88, 264);
    Story_Walk(O + i, 112, 290);
    Story_Place(O + i, -64, -64);
  }
  GameFlag_SetFar(FLAG_PARISH_DOORWAY);
  Actor_SetAngleTowardFar(K, I, 0);
  Actor_SetAngleTowardFar(I, K, 20);
  if (stood) Story_Play(sParishAfterStood);
  else {
    Event_WaitFramesFar(30);
    Story_Speak(K, MsgParishHands, 0);
    Story_Speak(Parish_Mia(), MsgParishStillSaid, 0);
    Event_WaitFramesFar(30);
    Story_Speak(G, MsgParishHit, 0);
  }
  Story_Speak(K, MsgParishInside, 0);
  /* They go back in to the warm. */
  for (i = 0; i < 6; i++) {
    struct Actor *a = Actor_GetByIdFar(off[i]);
    if (a == 0 || a->x.part.pixel < 0) continue;
    Story_Walk(off[i], 136, 246);
    Story_Walk(off[i], 136, 236);
    Story_Place(off[i], -64, -64);
  }
  Lamp_Friends(0, 0);
  Event_EndFar();
}

/* Veilrest's guesthouse, and the bed that was kept for her in the Parish. */
#undef K
#define D ACTOR_LODGING_DARA
static const struct StoryLine sDaraGo[] = {{D, 40, MSGNO(MsgParishDaraGo)}, LINES_END};
static const s16 sInLodging[3][2] = {{168, 232}, {152, 216}, {184, 248}};
void Parish_TalkToDara(void) {
  s32 told = GameFlag_GetFar(FLAG_PARISH_DARA_TOLD);
  Event_StartFar();
  Story_Speak(D, told ? MsgParishDaraPacking : MsgParishDaraAlone, 0);
  if (!told && GameFlag_GetFar(FLAG_PARISH_DOORWAY)) {
    Lamp_Friends(sInLodging, D);
    Story_Speak(Parish_Mia(), MsgParishDaraOpen, 0);
    Event_WaitFramesFar(30);
    Story_Speak(D, MsgParishDaraDoubt, 0);
    Story_Speak(G, GameFlag_GetFar(FLAG_PARISH_STOOD) ? MsgParishDaraStood : MsgParishDaraSpoke, 0);
    Event_WaitFramesFar(30);
    Story_Speak(D, MsgParishDaraAsk, 0);
    Story_Speak(Parish_Mia(), GameFlag_GetFar(FLAG_PARISH_SISTER_ASKED) ? MsgParishDaraBed : MsgParishDaraUnsure, 0);
    Story_Play(sDaraGo);
    Lamp_Friends(0, 0);
    GameFlag_SetFar(FLAG_PARISH_DARA_TOLD);
  }
  Event_EndFar();
}
#undef D
#define D ACTOR_SHELTER_DARA
#define S ACTOR_SHELTER_SISTER
static const struct StoryLine sSisters[] = {{S, 0, MSGNO(MsgParishSisterHome)}, {D, 10, MSGNO(MsgParishSisterBed)}, {S, 30, MSGNO(MsgParishSisterDaily)}, LINES_END};
void Parish_TalkToSister(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_PARISH_DARA_HOME)) {
    Story_Speak(S, MsgParishSisterAfter, 0);
  } else if (GameFlag_GetFar(FLAG_PARISH_DARA_TOLD) && Actor_GetByIdFar(D)) {
    Story_Play(sSisters);
    Actor_SetAngleTowardFar(D, I, 20);
    Story_Speak(D, MsgParishSisterThanks, 0);
    GameFlag_SetFar(FLAG_PARISH_DARA_HOME);
  } else {
    Story_Speak(S, MsgWeyardParishShelterTalk, 0);
    GameFlag_SetFar(FLAG_PARISH_SISTER_ASKED);
  }
  Event_EndFar();
}
#undef O
#undef D
#undef S

/* What people say in the Parish: before and after a thing has happened. */
static void Parish_Says(s32 who, s32 flag, s32 before, s32 after) {
  Event_StartFar();
  Story_Speak(who, GameFlag_GetFar(flag) ? after : before, 0);
  Event_EndFar();
}
static void Parish_Thinks(s32 flag, s32 before, s32 after) {
  Event_StartFar();
  Event_SetMessageIdFar(GameFlag_GetFar(flag) ? after : before);
  Event_ShowMessageThenWaitFar(ACTOR_FIRST_PLACED, 0, 12);
  Event_EndFar();
}
void Parish_Witness(void) {
  Parish_Says(ACTOR_PARISH_WITNESS, FLAG_PARISH_HEARING, MsgWeyardParishWitness, MsgWeyardParishWitnessAfter);
  GameFlag_SetFar(FLAG_PARISH_WITNESS);
}
void Parish_Widow(void) {
  Parish_Says(ACTOR_FIRST_PLACED + 1, FLAG_PARISH_HEARING, MsgWeyardParishPetitioner, MsgParishWidowAfter);
  GameFlag_SetFar(FLAG_PARISH_PETITION);
}
void Parish_Orchard(void) { Parish_Says(ACTOR_PARISH_ORCHARD, FLAG_PARISH_HEARING, MsgWeyardParishOrchardKeeper, MsgWeyardParishOrchardAfter); }
void Parish_Court(void) { Parish_Says(ACTOR_PARISH_COURT, FLAG_PARISH_HEARING, MsgWeyardParishCourtBefore, MsgWeyardParishCourtAfter); }
void Parish_Porter(void) { Parish_Says(ACTOR_PARISH_PORTER, FLAG_PARISH_HEARING, MsgWeyardParishAssemblyBefore, MsgWeyardParishAssemblyAfter); }
void Parish_Reader(void) { Parish_Says(ACTOR_FIRST_PLACED, FLAG_PARISH_HEARING, MsgWeyardParishReaderHomeTalk, MsgParishReaderAfter); }
void Parish_Mender(void) { Parish_Says(ACTOR_FIRST_PLACED, FLAG_PARISH_HEARING, MsgWeyardParishMenderHomeBefore, MsgWeyardParishMenderHomeAfter); }
void Parish_Pantry(void) { Parish_Says(ACTOR_FIRST_PLACED, FLAG_PARISH_HEARING, MsgWeyardParishPantryBefore, MsgWeyardParishPantryAfter); }
void Parish_KeeperMind(void) { Parish_Thinks(FLAG_PARISH_DOORWAY, MsgWeyardParishKeeperMind, MsgParishKeeperBold); }
void Parish_ReaderMind(void) { Parish_Thinks(FLAG_PARISH_DOORWAY, MsgWeyardParishReaderHomeMind, MsgParishReaderCalm); }
void Parish_SisterMind(void) { Parish_Thinks(FLAG_PARISH_DARA_TOLD, MsgWeyardParishShelterMind, MsgParishSisterMind); }
void Parish_Cellar(void) {
  Event_StartFar();
  FieldMessage_ShowFar(GameFlag_GetFar(FLAG_PARISH_CELLAR) ? MsgParishCellarOpen : MsgParishCellarShut, 1);
  Event_EndFar();
}
/* The keeper: the hearing, then what the cellar was, then a bed for the night that costs nothing. */
void Parish_Keeper(void) {
  static const struct StoryLine cellar[] = {{ACTOR_FIRST_PLACED, 0, MSGNO(MsgParishHid)}, {ACTOR_FIRST_PLACED, 0, MSGNO(MsgParishHidOwn)}, {ACTOR_FIRST_PLACED, 0, MSGNO(MsgParishOpenNow)}, LINES_END};
  static const struct StoryLine heard[] = {{ACTOR_PARTY_LEADER, 0, MSGNO(MsgWeyardParishIsaac)}, {ACTOR_FIRST_PLACED, 0, MSGNO(MsgWeyardParishKeeperChoiceIntro)}, LINES_END};
  s32 message;
  Event_StartFar();
  if (!GameFlag_GetFar(FLAG_PARISH_HEARING)) {
    if (!GameFlag_GetFar(FLAG_PARISH_WITNESS) || !GameFlag_GetFar(FLAG_PARISH_PETITION)) message = MsgWeyardParishNeedBoth;
    else {
      Story_Play(heard);
      message = MsgWeyardParishDecline;
      if (Story_Ask(ACTOR_FIRST_PLACED, MsgWeyardParishChoice)) {
        GameFlag_SetFar(FLAG_PARISH_HEARING);
        message = MsgWeyardParishDecision;
      }
    }
  } else if (!GameFlag_GetFar(FLAG_PARISH_DOORWAY)) {
    message = MsgWeyardParishRepeat; /* the officers are on their way */
  } else if (!GameFlag_GetFar(FLAG_PARISH_CELLAR)) {
    Story_Play(cellar);
    message = MsgParishBagFull;
    if (PartyInventory_AddFar(ITEM_PSY_CRYSTAL) != -1) {
      GameFlag_SetFar(FLAG_PARISH_CELLAR);
      FieldMessage_ShowFar(MsgWeyardParishReward, 1);
      message = 0;
    }
  } else if (Story_Ask(ACTOR_FIRST_PLACED, MsgParishBed)) {
    Inn_PlaySleepFar(0);
    message = MsgParishRested;
  } else message = MsgParishBedLater;
  if (message) Story_Speak(ACTOR_FIRST_PLACED, message, 0);
  Event_EndFar();
}

/* ---- The Northern Waystation, afterwards. One load of dry wool: whichever way it went, it saved some and not others. Tomas walked out of there
 * that winter and is in Xian, buying wool to carry back. He is there while Mia is, since it is she he talks to. ---- */
#define T ACTOR_XIAN_TOMAS
static const struct StoryLine sWayPacks[] = {{T, 0, MSGNO(MsgWayPacks)}, {G, 0, MSGNO(MsgWayGreat)}, {T, 40, MSGNO(MsgWayRenn)}, {M, 60, MSGNO(MsgWayStayed)}, {V, 20, MSGNO(MsgWayDidntKnow)}, LINES_END};
static const struct StoryLine sWayWool[] = {{T, 0, MSGNO(MsgWayWool)}, {G, 0, MSGNO(MsgWayGreat)}, {T, 40, MSGNO(MsgWayBrother)}, {M, 60, MSGNO(MsgWaySorry)}, LINES_END};
static const struct StoryLine sWayEnd[] = {{T, 20, MSGNO(MsgWayNotMad)}, {M, 20, MSGNO(MsgWayWhere)}, {T, 0, MSGNO(MsgWayBack)}, {M, 20, MSGNO(MsgWayMedicine)}, {T, 20, MSGNO(MsgWayName)}, {M, 0, MSGNO(MsgWayMia)}, {T, 0, MSGNO(MsgWayTomas)}, LINES_END};
static const s16 sInXian[3][2] = {{256, 340}, {304, 344}, {250, 318}};
s32 Way_TomasIsHere(void) {
  return GameFlag_GetFar(FLAG_WEYARD_NORTHROAD_DECIDED) && GameFlag_GetFar(FLAG_IN_PARTY(MIA)) && !GameFlag_GetFar(FLAG_LETTERS_READ);
}
void Way_TalkToTomas(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_WAY_MET)) Story_Speak(T, MsgWayAgain, 0);
  else {
    Story_Speak(T, MsgWayKnow, 0);
    Lamp_Friends(sInXian, T);
    Story_Play(GameFlag_GetFar(FLAG_WEYARD_NORTHROAD_ROAD_PACKS) ? sWayPacks : sWayWool);
    Event_WaitFramesFar(40);
    if (Story_Ask(T, MsgWayAsk)) {
      GameFlag_SetFar(FLAG_WAY_SAME);
      Story_Speak(T, MsgWaySame, 0);
    } else Story_Speak(T, MsgWayNot, 0);
    Story_Play(sWayEnd);
    Lamp_Friends(0, 0);
    GameFlag_SetFar(FLAG_WAY_MET);
  }
  Event_EndFar();
}
void Way_ReadTomas(void) {
  Event_StartFar();
  Event_SetMessageIdFar(GameFlag_GetFar(FLAG_WEYARD_NORTHROAD_ROAD_PACKS) ? MsgWayMindPacks : MsgWayMind);
  Event_ShowMessageThenWaitFar(T, 0, 12);
  Event_EndFar();
}
#undef T

/* ---- The letters. A runner from Kalay catches the party at Lalivero's gate, on their way to the ruins. What each of them gets is what was done
 * on the road; Mia hopes for one that is not in the bag, and Isaac's is from his mother (who is ill, and has told Vale not to say so). ---- */
#define R ACTOR_LALIVERO_RUNNER
#define HAS(flag) GameFlag_GetFar(FLAG_##flag)
static const struct StoryLine sLetCome[] = {{R, 0, MSGNO(MsgLetWait)}, {G, 0, MSGNO(MsgLetHurry)}, {R, 0, MSGNO(MsgLetPaid)}, LINES_END};
static const struct StoryLine sLetFed[] = {{G, 30, MSGNO(MsgLetFedGaret)}, {V, 0, MSGNO(MsgLetFedIvan)}, LINES_END};
static const struct StoryLine sLetHid[] = {{G, 40, MSGNO(MsgLetHidGaret)}, {M, 20, MSGNO(MsgLetHidMia)}, {G, 30, MSGNO(MsgLetHidWill)}, LINES_END};
static const struct StoryLine sLetHama[] = {{V, 30, MSGNO(MsgLetHamaIvan)}, {G, 0, MSGNO(MsgLetHamaGaret)}, {V, 0, MSGNO(MsgLetHamaFeet)}, LINES_END};
static const struct StoryLine sLetAlex[] = {{M, 40, MSGNO(MsgLetMiaAll)}, {R, 20, MSGNO(MsgLetMiaThatsAll)}, {V, 40, MSGNO(MsgLetMiaWho)}, {M, 20, MSGNO(MsgLetMiaAlex)}, {M, 30, MSGNO(MsgLetMiaCup)}, LINES_END};
static const struct StoryLine sLetYes[] = {{M, 30, MSGNO(MsgLetMiaYes)}, {G, 0, MSGNO(MsgLetMiaGaret)}, {M, 0, MSGNO(MsgLetMiaAsked)}, LINES_END};
static const struct StoryLine sLetAloud[] = {{G, 60, MSGNO(MsgLetMomDad)}, {I, 40, MSGNO(MsgLetMomForgot)}, LINES_END};
static const struct StoryLine sLetKept[] = {{G, 40, MSGNO(MsgLetMomNews)}, {I, 20, MSGNO(MsgLetMomLeak)}, {G, 0, MSGNO(MsgLetMomFix)}, LINES_END};
static const struct StoryLine sLetGo[] = {{R, 20, MSGNO(MsgLetAnswer)}, {G, 0, MSGNO(MsgLetAfter)}, {R, 0, MSGNO(MsgLetLuck)}, LINES_END};
static void Letters_Read(s32 message) { FieldMessage_ShowFar(message, 1); }
s32 Letters_Waiting(void) {
  return !HAS(LETTERS_READ) && !HAS(VENUS_LIGHTHOUSE_PARTY_RETURNED) && HAS(LALIVERO_WOUNDED_SOLDIERS_SEEN) && Actor_GetByIdFar(R) != 0;
}
void Letters_Arrive(void) {
  struct Actor *leader = Actor_GetByIdFar(I);
  s32 south = leader->z.part.pixel > 224; /* which gate they are leaving by */
  s32 x = south ? 248 : 208, z = south ? 404 : 316, i;
  s16 at[3][2];
  Event_StartFar();
  if (!south) { /* no room in the north lane, where a man stands crying: he calls them back into the square */
    Letters_Read(MsgLetShout);
    gFieldWork->transition = 0x209; /* the closing circle, as at an inn */
    gFieldWork->transitionFrames = 24;
    Event_FinishScreenTransitionFar();
    Event_WaitTransitionFramesFar();
    Story_Place(I, x, z);
    Event_WaitFramesFar(10);
    Event_StartScreenTransitionFar();
    Event_WaitTransitionFramesFar();
  } else Story_Walk(I, x, z);
  at[0][0] = x - 26; at[0][1] = z + 2;
  at[1][0] = x + 26; at[1][1] = z + 2;
  at[2][0] = x + 44; at[2][1] = z - 14;
  Lamp_Friends(at, R);
  Story_Place(R, south ? x : x + 90, south ? z - 88 : z - 32);
  Story_Walk(R, x, z - 32);
  for (i = 0; i < 4; i++) Actor_SetAngleTowardFar(i ? G + i - 1 : I, R, 0);
  Actor_SetAngleTowardFar(R, I, 20);
  Story_Play(sLetCome);
  Letters_Read(MsgLetBag);
  /* Garet: the drivers of Bilibin's cart. */
  Story_Speak(G, MsgLetMine, 0);
  if (HAS(GOMA_DRIVERS_FED)) {
    Letters_Read(MsgLetFed);
    Story_Play(sLetFed);
  } else if (HAS(GOMA_DRIVERS_FOUGHT) && HAS(GOMA_DRIVERS_OWNED)) {
    Letters_Read(MsgLetOwned);
    Event_WaitFramesFar(40);
    Story_Speak(G, MsgLetOwnedGaret, 0);
  } else if (HAS(GOMA_DRIVERS_FOUGHT)) {
    Letters_Read(MsgLetHid);
    Story_Play(sLetHid);
  } else {
    Letters_Read(MsgLetAaron);
    Story_Speak(G, MsgLetAaronGaret, 0);
  }
  /* Ivan: Hama. */
  Story_Speak(V, MsgLetIvan, 0);
  if (HAS(IVAN_FEAR_TOLD)) {
    Letters_Read(MsgLetHama);
    Story_Play(sLetHama);
  } else {
    Letters_Read(MsgLetHamaOther);
    Event_WaitFramesFar(30);
    Story_Speak(V, MsgLetHamaBye, 0);
  }
  /* Mia: whoever wrote, and the one who did not. */
  if (HAS(WAY_MET) || HAS(PARISH_DOORWAY)) {
    Story_Speak(R, MsgLetMiaOne, 0);
    Letters_Read(HAS(WAY_MET) ? (HAS(WEYARD_NORTHROAD_ROAD_PACKS) ? MsgLetMiaRenn : MsgLetMiaWalks) : HAS(PARISH_DARA_TOLD) ? MsgLetMiaDara : MsgLetMiaHall);
    Story_Speak(M, HAS(WAY_MET) ? MsgLetMiaWrote : MsgLetMiaGood, 0);
  } else Story_Speak(R, MsgLetMiaNone, 0);
  Story_Play(sLetAlex);
  Actor_SetAngleTowardFar(M, I, 20);
  if (Story_Ask(M, MsgLetMiaStupid)) Story_Play(sLetYes);
  else {
    GameFlag_SetFar(FLAG_MIA_CUP_KIND);
    Story_Speak(M, MsgLetMiaKind, 0);
  }
  /* Isaac: his mother. */
  Event_WaitFramesFar(30);
  Story_Speak(R, MsgLetFlour, 0);
  Letters_Read(MsgLetMom);
  i = Story_Ask(G, MsgLetMomAsk);
  if (i) GameFlag_SetFar(FLAG_MOTHER_LETTER_ALOUD);
  Letters_Read(MsgLetMomRoof);
  Letters_Read(MsgLetMomBread);
  Letters_Read(MsgLetMomEat);
  Story_Play(i ? sLetAloud : sLetKept);
  Letters_Read(MsgLetMomLoaf);
  if (PartyInventory_GiveItemFar(ITEM_POWER_BREAD, 0) == -1) Letters_Read(MsgLetMomFull);
  Story_Play(sLetGo);
  Story_Walk(R, south ? x : x + 90, south ? z - 88 : z - 32);
  Story_Place(R, -64, -64);
  GameFlag_SetFar(FLAG_LETTERS_READ);
  Lamp_Friends(0, 0);
  Event_EndFar();
}
#undef R
#undef HAS

/* ---- At the seal, before the first step into Nereth. The old driver of Goma Cave brings supper down: to the one who shared his with him, or to the
 * one who broke his head, and who has a letter from him in his pocket that he has not answered. He stays by the lamp, and there is always a meal. ---- */
#define O ACTOR_SEAL_DRIVER
static const struct StoryLine sSealCome[] = {{G, 0, MSGNO(MsgSealGaretHere)}, {O, 0, MSGNO(MsgSealFlour)}, LINES_END};
static const struct StoryLine sSealFed[] = {{O, 20, MSGNO(MsgSealFedSupper)}, {G, 20, MSGNO(MsgSealFedCarried)}, {O, 0, MSGNO(MsgSealFedStew)}, {I, 0, MSGNO(MsgSealFedWife)}, {O, 0, MSGNO(MsgSealFedLunch)}, LINES_END};
static const struct StoryLine sSealOwned[] = {{G, 0, MSGNO(MsgSealOwnComing)}, {O, 0, MSGNO(MsgSealOwnSlow)}, {G, 30, MSGNO(MsgSealOwnHead)}, {O, 0, MSGNO(MsgSealOwnRain)}, LINES_END};
static const struct StoryLine sSealTold[] = {{G, 40, MSGNO(MsgSealHidUs)}, {O, 60, MSGNO(MsgSealHidKnew)}, {G, 20, MSGNO(MsgSealHidWhy)}, {O, 20, MSGNO(MsgSealHidSure)}, {G, 30, MSGNO(MsgSealHidYeah)}, {O, 0, MSGNO(MsgSealHidSit)}, LINES_END};
static const struct StoryLine sSealLied[] = {{G, 40, MSGNO(MsgSealLieNo)}, {O, 60, MSGNO(MsgSealLieEat)}, LINES_END};
static const struct StoryLine sSealAfter[] = {{V, 40, MSGNO(MsgSealLieIvan)}, {G, 30, MSGNO(MsgSealLieKnow)}, LINES_END};
static const s16 sAtTheSeal[3][2] = {{228, 230}, {168, 210}, {234, 206}};
static void Seal_DriverArrives(void) {
  s32 lied = 0, i;
  Event_StartFar();
  Story_Speak(O, MsgSealHold, 0);
  Story_Walk(I, 200, 208);
  Lamp_Friends(sAtTheSeal, I);
  for (i = G; i <= M; i++) Actor_SetSpritePriorityFar(i, 1); /* above the circles on the floor */
  Story_Place(O, 124, 262);
  Story_Walk(O, 124, 280);
  Story_Walk(O, 156, 280);
  Story_Walk(O, 196, 240);
  for (i = 0; i < 4; i++) Actor_SetAngleTowardFar(i ? G + i - 1 : I, O, 0);
  Actor_SetAngleTowardFar(O, I, 20);
  Story_Play(sSealCome);
  if (GameFlag_GetFar(FLAG_GOMA_DRIVERS_FED)) Story_Play(sSealFed);
  else if (GameFlag_GetFar(FLAG_GOMA_DRIVERS_OWNED)) Story_Play(sSealOwned);
  else {
    Story_Speak(O, MsgSealHidLetter, 0);
    Actor_SetAngleTowardFar(G, I, 30);
    lied = !Story_Ask(G, MsgSealHidAsk);
    Actor_SetAngleTowardFar(G, O, 20);
    if (!lied) GameFlag_SetFar(FLAG_GOMA_DRIVERS_OWNED);
    Story_Play(lied ? sSealLied : sSealTold);
  }
  FieldMessage_ShowFar(MsgSealAte, 1);
  Inn_PlaySleepFar(0);
  Story_Speak(O, MsgSealStay, 0);
  Story_Walk(O, 156, 280);
  Story_Walk(O, 124, 280);
  Story_Walk(O, 124, 200);
  Story_Place(O, 86, 148);
  Actor_ArmCallbackFar(O, FACING_SOUTH, 0);
  if (lied) Story_Play(sSealAfter);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_SEAL_DRIVER);
  Event_EndFar();
}
void Seal_TalkToDriver(void) {
  Event_StartFar();
  if (Story_Ask(O, MsgSealMore)) {
    Inn_PlaySleepFar(0);
    Story_Speak(O, MsgSealSlept, 0);
  } else Story_Speak(O, MsgSealLater, 0);
  Event_EndFar();
}
void Seal_ReadDriver(void) {
  Event_StartFar();
  Event_SetMessageIdFar(GameFlag_GetFar(FLAG_GOMA_DRIVERS_FED) || GameFlag_GetFar(FLAG_GOMA_DRIVERS_OWNED) ? MsgSealMind : MsgSealMindLie);
  Event_ShowMessageThenWaitFar(O, 0, 12);
  Event_EndFar();
}
#undef O

/* ---- The Sepulcher of Kings. The stones say that no culprit is known. The man who opened the wall lives beside it, and lets the weight down every
 * night. He never learns here who gave the steward his orders. Whether he tells the court himself is Isaac's answer. ---- */
#define O ACTOR_ORRIN
static const struct StoryLine sOrrin[] = {
    {O, 40, MSGNO(MsgOrrinMe)}, {I, 20, MSGNO(MsgOrrinWho)}, {O, 0, MSGNO(MsgOrrinName)}, LINES_END};
static const struct StoryLine sOrrinNell[] = {{I, 20, MSGNO(MsgOrrinNell)}, {O, 40, MSGNO(MsgOrrinHome)}, LINES_END};
static const struct StoryLine sOrrinWhy[] = {
    {I, 0, MSGNO(MsgOrrinWhy)}, {O, 20, MSGNO(MsgOrrinOrder)},
    {M, 20, MSGNO(MsgOrrinStill)}, {O, 0, MSGNO(MsgOrrinKids)}, {O, 50, MSGNO(MsgOrrinWall)}, {V, 40, MSGNO(MsgOrrinKnown)}, {O, 40, MSGNO(MsgOrrinBowed)},
    {I, 40, MSGNO(MsgOrrinSteward)}, {O, 0, MSGNO(MsgOrrinWhite)}, LINES_END};
static const struct StoryLine sOrrinTell[] = {{I, 0, MSGNO(MsgOrrinYes)}, {O, 30, MSGNO(MsgOrrinGood)}, LINES_END};
static const struct StoryLine sOrrinGo[] = {{I, 0, MSGNO(MsgOrrinNo)}, {O, 50, MSGNO(MsgOrrinHang)}, {I, 30, MSGNO(MsgOrrinListen)}, {O, 50, MSGNO(MsgOrrinCoat)}, LINES_END};
static const s16 sAtTheFirstKing[3][2] = {{240, 192}, {192, 192}, {244, 172}};
void Orrin_Enter(void) {
  Door_Animate(ACTOR_ORRIN_CRACK, CRACK_SHUT);
  Door_IsScenery(ACTOR_ORRIN_CRACK);
}
void Orrin_Speaks(void) {
  s32 i;
  if (GameFlag_GetFar(FLAG_ORRIN_MET) || !GameFlag_GetFar(FLAG_SEPULCHER_PROOF) || Actor_GetByIdFar(O) == NULL) return;
  Event_StartFar();
  Story_Walk(I, 218, 182);
  Lamp_Friends(sAtTheFirstKing, O);
  for (i = 0; i < 4; i++) Actor_SetAngleTowardFar(i ? G + i - 1 : I, O, 0);
  Actor_SetAngleTowardFar(O, I, 20);
  Story_Play(sOrrin);
  if (GameFlag_GetFar(FLAG_NELL_ASKED)) Story_Play(sOrrinNell);
  Story_Play(sOrrinWhy);
  if (Story_Ask(O, MsgOrrinAsk)) Story_Play(sOrrinTell);
  else {
    Story_Play(sOrrinGo);
    Story_Walk(O, 176, 188);
    Story_Walk(O, 200, 200);
    Story_Walk(O, 224, 280);
    Story_Place(O, 8, 8);
    GameFlag_SetFar(FLAG_ORRIN_AT_COURT);
  }
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_ORRIN_MET);
  Event_EndFar();
}
void Orrin_Talk(void) {
  if (GameFlag_GetFar(FLAG_SEPULCHER_PROOF) && !GameFlag_GetFar(FLAG_ORRIN_MET)) {
    Orrin_Speaks();
    return;
  }
  Event_StartFar();
  Story_Speak(O, !GameFlag_GetFar(FLAG_ORRIN_MET) ? MsgOrrinWait : GameFlag_GetFar(FLAG_SEPULCHER_RECORD_FILED) ? MsgOrrinFiled : MsgOrrinStays, 0);
  Event_EndFar();
}
#undef O
/* His daughter, in Caer Vareth: why anyone would go down there. */
#define N ACTOR_CAER_NELL
static const struct StoryLine sNellAsks[] = {{N, 0, MSGNO(MsgNellDad)}, {I, 20, MSGNO(MsgNellLook)}, {N, 0, MSGNO(MsgNellName)}, LINES_END};
static const struct StoryLine sNellFound[] = {{N, 0, MSGNO(MsgNellFound)}, {I, 0, MSGNO(MsgNellTold)}, {N, 20, MSGNO(MsgNellCookie)}, LINES_END};
void Nell_Talk(void) {
  Event_StartFar();
  if (!GameFlag_GetFar(FLAG_ORRIN_MET)) {
    if (GameFlag_GetFar(FLAG_NELL_ASKED)) Story_Speak(N, MsgNellDoor, 0);
    else Story_Play(sNellAsks);
    GameFlag_SetFar(FLAG_NELL_ASKED);
  } else if (!GameFlag_GetFar(FLAG_NELL_THANKED)) {
    Story_Play(sNellFound);
    if (PartyInventory_GiveItemFar(ITEM_COOKIE, 0) == -1) Story_Speak(N, MsgNellFull, 0);
    else GameFlag_SetFar(FLAG_NELL_THANKED);
  } else Story_Speak(N, GameFlag_GetFar(FLAG_ORRIN_AT_COURT) ? MsgNellCourt : MsgNellSoup, 0);
  Event_EndFar();
}
#undef N

/* Veyra, the crown's own sword (docs/nereth-places-and-story.md): in the street once the petition is filed, before the
 * hearing house with the steward's order in the party's hands, and on guard there ever after. */
#define Y ACTOR_CAER_VEYRA
#define C ACTOR_CAER_SELLER
#define U ACTOR_CAER_GUARD
enum { HOUSE_X = 472, VEYRA_STOPS_Z = 560, VEYRA_GUARDS_X = 498 };
static const struct StoryLine sVeyraFine[] = {{U, 0, MSGNO(MsgVeyraFine)}, LINES_END};
static const struct StoryLine sVeyraFair[] = {{Y, 10, MSGNO(MsgVeyraFair)}, {U, 20, MSGNO(MsgVeyraYes)}, LINES_END};
static const struct StoryLine sVeyraWho[] = {{G, 0, MSGNO(MsgVeyraWho)}, {C, 0, MSGNO(MsgVeyraSeller)}, LINES_END};
static const struct StoryLine sVeyraKnow[] = {{I, 0, MSGNO(MsgVeyraKnow)}, {Y, 0, MSGNO(MsgVeyraWants)}, {V, 0, MSGNO(MsgVeyraRead)}, {Y, 0, MSGNO(MsgVeyraJob)},
    {M, 0, MSGNO(MsgVeyraCoffin)}, {Y, 30, MSGNO(MsgVeyraStairs)}, {G, 0, MSGNO(MsgVeyraNobody)}, {Y, 0, MSGNO(MsgVeyraWhom)}, {I, 20, MSGNO(MsgVeyraNo)},
    {Y, 20, MSGNO(MsgVeyraThought)}, LINES_END};
static const struct StoryLine sVeyraAfter[] = {{Y, 50, MSGNO(MsgVeyraAloud)}, {I, 10, MSGNO(MsgVeyraOrder)}, {Y, 40, MSGNO(MsgVeyraDay)}, {V, 0, MSGNO(MsgVeyraFuneral)},
    {Y, 40, MSGNO(MsgVeyraSwore)}, {G, 20, MSGNO(MsgVeyraArrest)}, LINES_END};
static const struct StoryLine sVeyraDoor[] = {{I, 0, MSGNO(MsgVeyraYou)}, {Y, 0, MSGNO(MsgVeyraDoor)}, LINES_END};

static s32 Veyra_Waits(void) { return GameFlag_GetFar(FLAG_SEPULCHER_RECORD_READ) && !GameFlag_GetFar(FLAG_VEYRA_WON); }
/* The two who stroll by the hearing house keep away while she is there. */
static void Veyra_ClearsTheStreet(void) { Story_Place(12, 8, 8); Story_Place(13, 8, 8); }
static void Veyra_InTheStreet(void) {
  struct Actor *seller = Actor_GetByIdFar(C);
  s32 x, z;
  if (seller == NULL) return;
  x = seller->x.fixed >> 16; z = seller->z.fixed >> 16;
  GameFlag_SetFar(FLAG_VEYRA_STREET);
  Veyra_ClearsTheStreet();
  /* Level with the leader, clear of the text below. */
  Story_Place(U, 526, 554); Story_Place(ACTOR_CAER_CART, 548, 552); Story_Place(C, 572, 554); Story_Place(Y, 370, 574);
  Actor_ArmCallbackFar(U, FACING_EAST, 0); Actor_ArmCallbackFar(C, FACING_WEST, 0);
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, U, 20);
  Story_Play(sVeyraFine);
  Sound_PlaySongFar(MUS_NERETH_VEYRA);
  Story_Walk(Y, 500, 574);
  Story_Walk(Y, 500, 556);
  Actor_SetAngleTowardFar(U, Y, 0);
  Story_Play(sVeyraFair);
  Story_Walk(U, 526, 574);
  Story_Walk(U, 640, 574);
  Story_Place(U, 8, 8);
  Actor_SetAngleTowardFar(Y, ACTOR_PARTY_LEADER, 0);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, Y, 10);
  Story_Speak(Y, MsgVeyraCareful, 0);
  Story_Walk(Y, 500, 574);
  Story_Walk(Y, 330, 574);
  Story_Place(Y, 8, 8);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, C, 20);
  Story_Play(sVeyraWho);
  Scene_PlayMusicFar();
  Event_EndFar();
  Story_Place(ACTOR_CAER_CART, 8, 8);
  Story_Place(C, x, z); Story_Place(12, 568, 568); Story_Place(13, 456, 584);
}
static void Veyra_Aftermath(void) {
  GameFlag_SetFar(FLAG_VEYRA_WON);
  Story_Place(Y, HOUSE_X, VEYRA_STOPS_Z);
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Sound_PlaySongFar(MUS_NERETH_VEYRA);
  Actor_SetAngleTowardFar(Y, ACTOR_PARTY_LEADER, 0);
  Story_Play(sVeyraAfter);
  Story_Speak(Y, GameFlag_GetFar(FLAG_SEPULCHER_RECORD_FILED) ? MsgVeyraInsideLate : MsgVeyraInside, 0);
  Story_Walk(Y, VEYRA_GUARDS_X, VEYRA_STOPS_Z);
  Actor_ArmCallbackFar(Y, FACING_SOUTH, 10);
  Story_Play(sVeyraDoor);
  Scene_PlayMusicFar();
  Event_EndFar();
}
void Veyra_Enter(void) {
  s32 back = GameFlag_GetFar(FLAG_VEYRA_PENDING) && !GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION) &&
             gSaveBlock.entrance == CAER_FROM_VEYRA && gSaveBlock.sequenceResult == 1;
  GameFlag_ClearFar(FLAG_VEYRA_PENDING);
  if (GameFlag_GetFar(FLAG_BERTH_VEYRA_MET)) ; /* she has left the door to look for Maelis */
  else if (GameFlag_GetFar(FLAG_VEYRA_WON)) Story_Place(Y, VEYRA_GUARDS_X, VEYRA_STOPS_Z);
  else if (back) {
    Veyra_ClearsTheStreet();
    Veyra_Aftermath();
  } else if (Veyra_Waits()) {
    Veyra_ClearsTheStreet();
    /* Before the door, or a step outside it for a party already within. */
    Story_Place(Y, HOUSE_X, gSaveBlock.entrance == 9 ? VEYRA_STOPS_Z + 28 : VEYRA_STOPS_Z);
  } else if (GameFlag_GetFar(FLAG_VARETHIA_HEARING_FILED) && !GameFlag_GetFar(FLAG_VEYRA_STREET) && gSaveBlock.entrance == 9)
    Veyra_InTheStreet();
}
void Veyra_Talk(void) {
  Event_StartFar();
  if (Veyra_Waits()) {
    if (gSaveBlock.entrance != 9) {
      Story_Walk(ACTOR_PARTY_LEADER, HOUSE_X, VEYRA_STOPS_Z + 27);
      Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, Y, 0);
    }
    Actor_SetAngleTowardFar(Y, ACTOR_PARTY_LEADER, 10);
    Sound_PlaySongFar(MUS_NERETH_VEYRA);
    Story_Speak(Y, MsgVeyraStop, 0);
    Story_Speak(I, MsgVeyraFollowed, 0);
    Story_Speak(Y, GameFlag_GetFar(FLAG_SEPULCHER_RECORD_FILED) ? MsgVeyraToldLate : MsgVeyraTold, 0);
    Story_Play(sVeyraKnow);
    GameFlag_SetFar(FLAG_VEYRA_PENDING);
  } else if (!GameFlag_GetFar(FLAG_VEYRA_RING) && GameFlag_GetFar(FLAG_SEPULCHER_RECORD_FILED)) {
    Story_Speak(Y, MsgVeyraRing, 0);
    if (PartyInventory_GiveItemFar(ITEM_KINGS_RING, 0) == -1) Story_Speak(Y, MsgVeyraFull, 0);
    else GameFlag_SetFar(FLAG_VEYRA_RING);
  } else if (GameFlag_GetFar(FLAG_OFFICE_LETTER)) Story_Speak(Y, MsgOfficeVeyra, 0);
  else Story_Speak(Y, GameFlag_GetFar(FLAG_VEYRA_RING) ? MsgVeyraAfter : GameFlag_GetFar(FLAG_ELDERMERE_LEVY_NAMED) ? MsgVeyraNamed : MsgVeyraSealed, 0);
  Event_EndFar();
}
#undef Y
#undef C
#undef U

/* Brenna's forge (docs/nereth-places-and-story.md): what a rare monster leaves, she makes a weapon of. It is done once a battle has been won. */
#define B ACTOR_FIRST_PLACED
static const struct {
  u8 made, who, heavy;
} sForge[] = {{ITEM_PLUME_RAPIER, G, 0}, {ITEM_BRIAR_STAFF, G, 1},   {ITEM_TUSK_MACE, V, 1},       {ITEM_LINEN_ANKH, M, 1}, {ITEM_MARROW_SWORD, V, 0}, {ITEM_RED_HORN_AXE, G, 0},
              {ITEM_CLASP_KNIFE, V, 0},  {ITEM_KINGSMANE_SWORD, M, 0}, {ITEM_HOB_HAMMER, M, 1},   {ITEM_DEEP_ROD, V, 1},   {ITEM_THORN_AXE, G, 0},    {ITEM_GOLDSCALE_SWORD, M, 0}};
#define FORGE_COUNT 12
static void Brenna_Say(s32 message) {
  Story_Speak(B, message, 0);
  Portrait_CloseWindowFar(B); /* what she hands over is shown in the same place */
}
void Brenna_Talk(void) {
  s32 i, had = 0, brought = -1;

  Event_StartFar();
  Actor_SetAngleTowardFar(B, ACTOR_PARTY_LEADER, 0);
  for (i = 0; i < FORGE_COUNT; i++) {
    if (GameFlag_GetFar(FLAG_FORGE_HAS(i))) had++;
    else if (brought < 0 && PartyInventory_FindMemberFar(ITEM_LONG_PLUME + i) >= 0) brought = i;
  }
  if (had && GameFlag_GetFar(FLAG_FORGE_COOLED)) {
    for (i = 0; i < FORGE_COUNT; i++) {
      if (!GameFlag_GetFar(FLAG_FORGE_HAS(i))) continue;
      Brenna_Say(sForge[i].heavy ? MsgBrennaHeavy : MsgBrennaReady);
      if (PartyInventory_GiveItemFar(sForge[i].made, 0) == -1) {
        Brenna_Say(MsgBrennaFull);
        brought = -1;
        break;
      }
      GameFlag_ClearFar(FLAG_FORGE_HAS(i));
    }
    had = -1;
  }
  if (brought >= 0) {
    Brenna_Say(GameFlag_GetFar(FLAG_BRENNA_MET) ? MsgBrennaWhat : MsgBrennaSmell);
    Story_Speak(sForge[brought].who, MsgBrennaThing00 + brought, 0);
    Brenna_Say(MsgBrennaGive);
    for (i = 0; i < FORGE_COUNT; i++)
      if (PartyInventory_FindMemberFar(ITEM_LONG_PLUME + i) >= 0 && !GameFlag_GetFar(FLAG_FORGE_HAS(i))) { /* one of a kind at a time */
        PartyInventory_RemoveFar(ITEM_LONG_PLUME + i);
        GameFlag_SetFar(FLAG_FORGE_HAS(i));
      }
    GameFlag_ClearFar(FLAG_FORGE_COOLED);
    Brenna_Say(MsgBrennaLater);
  } else if (had > 0) Brenna_Say(MsgBrennaLater);
  else if (had == 0) {
    if (!GameFlag_GetFar(FLAG_BRENNA_MET)) Brenna_Say(MsgBrennaHello);
    Brenna_Say(MsgBrennaNothing);
  }
  GameFlag_SetFar(FLAG_BRENNA_MET);
  Event_EndFar();
}
#undef B

/* The steward's office (docs/nereth-places-and-story.md): she is gone, and what she left says why. */
#define R ACTOR_FIRST_PLACED
static const struct StoryLine sOfficeSent[] = {{R, 0, MSGNO(MsgOfficeSent)}, {I, 0, MSGNO(MsgOfficeWhere)}, {R, 0, MSGNO(MsgOfficeDoor)}, LINES_END};
static const struct StoryLine sOfficeReport[] = {{I, 0, MSGNO(MsgOfficeReport)}, {R, 40, MSGNO(MsgOfficeLunch)}, LINES_END};
static const struct StoryLine sOfficeHook[] = {{G, 10, MSGNO(MsgOfficeHookGaret)}, LINES_END};
static const struct StoryLine sOfficeCup[] = {{M, 10, MSGNO(MsgOfficeCupMia)}, LINES_END};
static const struct StoryLine sOfficeLedger[] = {{I, 10, MSGNO(MsgOfficeLedgerIsaac)}, {G, 0, MSGNO(MsgOfficeLedgerGaret)}, LINES_END};
static const struct StoryLine sOfficeLetter[] = {{V, 20, MSGNO(MsgOfficeLetterIvan)}, {M, 20, MSGNO(MsgOfficeLetterMia)}, {I, 20, MSGNO(MsgOfficeLetterIsaac)},
    {G, 10, MSGNO(MsgOfficeLetterGaret)}, {I, 10, MSGNO(MsgOfficeLetterEnd)}, LINES_END};
void Office_Registrar(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(R, ACTOR_PARTY_LEADER, 0);
  if (GameFlag_GetFar(FLAG_OFFICE_REPORTED)) Story_Speak(R, MsgOfficeLooking, 0);
  else if (GameFlag_GetFar(FLAG_OFFICE_LETTER)) {
    Story_Play(sOfficeReport);
    GameFlag_SetFar(FLAG_OFFICE_REPORTED);
  } else if (GameFlag_GetFar(FLAG_OFFICE_OPEN)) Story_Speak(R, MsgOfficeDoor, 0);
  else {
    Story_Play(sOfficeSent);
    GameFlag_SetFar(FLAG_OFFICE_OPEN);
  }
  Event_EndFar();
}
#undef R
/* What is written or seen, then what the party makes of it, the first time. */
static void Office_Look(s32 message, s32 flag, const struct StoryLine *lines) {
  Event_StartFar();
  FieldMessage_ShowFar(message, 1);
  if (!GameFlag_GetFar(flag)) Story_Play(lines);
  GameFlag_SetFar(flag);
  Event_EndFar();
}
void Office_Hook(void) { Office_Look(MsgOfficeHook, FLAG_OFFICE_HOOK, sOfficeHook); }
void Office_Cup(void) { Office_Look(MsgOfficeCup, FLAG_OFFICE_CUP, sOfficeCup); }
void Office_Ledger(void) { Office_Look(MsgOfficeLedger, FLAG_OFFICE_LEDGER, sOfficeLedger); }
void Office_Letter(void) { Office_Look(MsgOfficeLetter, FLAG_OFFICE_LETTER, sOfficeLetter); }
#include "story_mournhollow.inc"
#include "story_reach.inc"
#include "story_hunts.inc"
#include "story_namaris.inc"
#include "story_violet.inc"
#include "story_solace.inc"
#include "story_canyon.inc"
#include "story_cathedral.inc"
#include "story_foundry.inc"
#include "story_fire.inc"
#include "story_vaelen.inc"
#include "story_obsidian.inc"
#include "story_later.inc"
