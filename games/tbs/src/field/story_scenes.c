/* Ashfall's longer story scenes, in the main ROM: the rooms' overlays have no space for them. See include/story_scenes.h.
 * Every scene plays once and is remembered (docs/ashfall-plot-audit.md). */
#include "types.h"
#include "actor.h"
#include "scene_tables.h"
#include "event_layer.h"
#include "save_block.h"
#include "flags.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "songs.h"
#include "item_ids.h"
#include "fixed_math.h"
#include "text/msg_ids.h"
#include "ashfall_lower_world.h"
#include "farcall/game.h"
#include "farcall/overworld.h"
#include "farcall/field.h"
#include "farcall/sound.h"
#include "farcall/window.h"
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
  if (who == ACTOR_TOWER_ASH && gSaveBlock.sceneId == (s32)&SceneId_VenusLighthouseFourthFloor) return FLAG_DARK_ASH_JENNA_SPEAKING;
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
  if (voice) GameFlag_ClearFar(voice);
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
static void Tower_MeetSarah(void) {
  Event_StartFar();
  Story_Open(120, 168, ACTOR_TOWER_SARAH);
  Story_Play(GameFlag_GetFar(FLAG_DARK_SARAH_VAULT_FOUGHT) ? sSarahKnown : sSarahStranger);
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
 * she cannot see. Aldo falls out of it with a month's beard and a lamp still burning: an hour above is days below, so nobody abandons Sheba. ---- */
#define E ACTOR_NERETH_EMPYROR
#define D ACTOR_NERETH_ALDO
#define T ACTOR_NERETH_TOBIN
#define I ACTOR_PARTY_LEADER
#define G ACTOR_GARET
#define V ACTOR_IVAN
#define M ACTOR_MIA
enum { CRACK_SHUT = 1, CRACK_SPLITS, CRACK_OPEN, CRACK_LAMP, CRACK_X = 102, CRACK_Z = 256, ACTOR_VEYLAN_TOBIN = 13 };
static const struct StoryLine sDoorMeet[] = {{G, 0, MSGNO(MsgNerethDoorGaret)}, {E, 20, MSGNO(MsgNerethDoorThirty)}, {I, 0, MSGNO(MsgNerethDoorIsaacBehind)}, LINES_END};
static const struct StoryLine sDoorFutures[] = {
    {E, 0, MSGNO(MsgNerethDoorNereth)}, {E, 0, MSGNO(MsgNerethDoorHours)}, {M, 0, MSGNO(MsgNerethDoorMiaWhy)}, {E, 20, MSGNO(MsgNerethDoorFutures)},
    {G, 0, MSGNO(MsgNerethDoorGaretAsks)}, {E, 0, MSGNO(MsgNerethDoorGaretFate)}, {G, 0, MSGNO(MsgNerethDoorGaretReply)},
    {V, 0, MSGNO(MsgNerethDoorIvanAsks)}, {E, 0, MSGNO(MsgNerethDoorIvanFate)}, {E, 0, MSGNO(MsgNerethDoorMiaFate)}, {M, 0, MSGNO(MsgNerethDoorMiaReply)},
    {I, 20, MSGNO(MsgNerethDoorIsaacAsks)}, LINES_END};
static const struct StoryLine sDoorGift[] = {{E, 30, MSGNO(MsgNerethDoorNever)}, {E, 0, MSGNO(MsgNerethDoorGift)}, LINES_END};
static const struct StoryLine sDoorYes[] = {{I, 0, MSGNO(MsgNerethDoorYes)}, {E, 0, MSGNO(MsgNerethDoorYesReply)}, LINES_END};
static const struct StoryLine sDoorNo[] = {{I, 0, MSGNO(MsgNerethDoorNo)}, {E, 0, MSGNO(MsgNerethDoorNoReply)}, LINES_END};
static const struct StoryLine sDoorAfter[] = {{G, 0, MSGNO(MsgNerethDoorGaretTrap)}, {M, 0, MSGNO(MsgNerethDoorMiaReason)}, LINES_END};
static const struct StoryLine sAldoFalls[] = {{D, 0, MSGNO(MsgNerethAldoLamps)}, {G, 0, MSGNO(MsgNerethAldoGaret)}, {D, 0, MSGNO(MsgNerethAldoMorning)}, {M, 0, MSGNO(MsgNerethAldoMia)}, {D, 0, MSGNO(MsgNerethAldoTobin)}, LINES_END};
static const struct StoryLine sAldoNo[] = {{I, 0, MSGNO(MsgNerethAldoNo)}, {D, 0, MSGNO(MsgNerethAldoNoReply)}, LINES_END};
static const struct StoryLine sTobinFound[] = {
    {ACTOR_VEYLAN_TOBIN, 0, MSGNO(MsgNerethTobinHum)}, {I, 0, MSGNO(MsgNerethTobinIsaac)}, {ACTOR_VEYLAN_TOBIN, 0, MSGNO(MsgNerethTobinAlive)},
    {ACTOR_VEYLAN_TOBIN, 0, MSGNO(MsgNerethTobinHowLong)}, {M, 0, MSGNO(MsgNerethTobinMia)}, {ACTOR_VEYLAN_TOBIN, 30, MSGNO(MsgNerethTobinDay)}, LINES_END};
static const struct StoryLine sTobinGo[] = {{I, 0, MSGNO(MsgNerethTobinGo)}, {ACTOR_VEYLAN_TOBIN, 0, MSGNO(MsgNerethTobinGoReply)}, LINES_END};
static const struct StoryLine sTobinStay[] = {{I, 0, MSGNO(MsgNerethTobinStay)}, {ACTOR_VEYLAN_TOBIN, 20, MSGNO(MsgNerethTobinStayReply)}, LINES_END};
static const struct StoryLine sBackMeet[] = {{E, 0, MSGNO(MsgNerethBackWent)}, {G, 0, MSGNO(MsgNerethBackGaret)}, {E, 0, MSGNO(MsgNerethBackBlank)}, {V, 0, MSGNO(MsgNerethBackIvan)}, {E, 0, MSGNO(MsgNerethBackQuiet)}, LINES_END};
static const struct StoryLine sBackEnd[] = {{M, 0, MSGNO(MsgNerethBackMia)}, {E, 0, MSGNO(MsgNerethBackCurious)}, LINES_END};

static s32 Door_Open(void) { return GameFlag_GetFar(FLAG_LOWER_WORLD_DOOR_OPEN); }
static s32 Door_SheWaits(void) {
  return GameFlag_GetFar(FLAG_DARK_MYSTERY_DONE) && !GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN) &&
         !GameFlag_GetFar(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED);
}
/* The first climb back, once the party has been into a place below. */
static s32 Door_SheReturns(void) {
  s32 i;
  if (gSaveBlock.entrance != TUNNEL_RUINS_GREAT_STATUE_FROM_LOWER_WORLD || !GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN) ||
      GameFlag_GetFar(FLAG_NERETH_RETURN_SEEN)) return 0;
  for (i = 1; i < LOWER_PLACE_COUNT; i++)
    if (GameFlag_GetFar(FLAG_LOWER_WORLD_FOUND_FIRST + i)) return 1;
  return 0;
}
static s32 Door_TobinIsHome(void) { return GameFlag_GetFar(FLAG_TOBIN_HOME); }
void NerethDoor_Arrange(struct ActorTemplate *crack) {
  s32 waits = Door_SheWaits(), aldo = waits || GameFlag_GetFar(FLAG_NERETH_DOOR_SEEN);
  crack[ACTOR_NERETH_EMPYROR - ACTOR_NERETH_CRACK].condition = Story_Presence(waits || Door_SheReturns());
  crack[ACTOR_NERETH_ALDO - ACTOR_NERETH_CRACK].condition = Story_Presence(aldo);
  crack[ACTOR_NERETH_LAMP - ACTOR_NERETH_CRACK].condition = Story_Presence(aldo);
  crack[ACTOR_NERETH_TOBIN - ACTOR_NERETH_CRACK].condition = Story_Presence(aldo && Door_TobinIsHome());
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
void NerethDoor_Enter(void) {
  s32 i;
  /* Coming back up is leaving the world below. */
  GameFlag_ClearFar(FLAG_LOWER_WORLD_PARTY_BELOW);
  if (Door_TobinIsHome()) GameFlag_ClearFar(FLAG_TOBIN_IN_VEYLAN);
  if (Door_Open()) {
    Door_Animate(ACTOR_NERETH_CRACK, CRACK_OPEN);
    Door_Behaviour(6, 16, MB_NERETH_CRACK);
  }
  Door_Animate(ACTOR_NERETH_LAMP, CRACK_LAMP);
  Door_IsScenery(ACTOR_NERETH_CRACK);
  Door_IsScenery(ACTOR_NERETH_LAMP);
  if (Actor_GetByIdFar(ACTOR_NERETH_LAMP) != NULL) Actor_GetByIdFar(ACTOR_NERETH_LAMP)->collisionFlags |= ACTOR_NOT_TARGETED; /* A talks to Aldo */
  if (Actor_GetByIdFar(ACTOR_NERETH_EMPYROR) != NULL) Actor_ConfigureSpriteColorFar(ACTOR_NERETH_EMPYROR, SPRITE_COLOR_BLACK);
  if (Door_SheWaits()) {
    Story_Place(ACTOR_NERETH_ALDO, 8, 8);
    for (i = 7; i <= 8; i++) Door_Behaviour(i, 14, MB_NERETH_APPROACH);
    Door_Behaviour(5, 17, MB_NERETH_APPROACH);
  }
}
static void Door_SheLeaves(void) {
  Actor_ConfigureSpriteColorFar(ACTOR_NERETH_EMPYROR, SPRITE_COLOR_BLACK | SPRITE_COLOR_BLINK);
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
static void Door_AldoFalls(void) {
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_CRACK, 0);
  Sound_PlaySongFar(SE_HEAVY_IMPACT);
  MapGrid_SetScreenShakeFar(PIXELS(1), 0, Q16_ONE);
  Event_WaitFramesFar(12);
  MapGrid_SetScreenShakeFar(0, 0, 0);
  Story_Place(ACTOR_NERETH_ALDO, 104, 264);
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(ACTOR_NERETH_ALDO, ACTOR_PARTY_LEADER, 0);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_ALDO, 0);
  Story_Play(sAldoFalls);
  if (Story_Ask(ACTOR_NERETH_ALDO, MsgNerethAldoAsks)) Story_Speak(ACTOR_PARTY_LEADER, MsgNerethAldoYes, 0);
  else Story_Play(sAldoNo);
  Story_Speak(ACTOR_NERETH_ALDO, MsgNerethAldoHums, 0);
  /* Up to his lamp, out of the way of the stair. */
  Story_Walk(ACTOR_NERETH_ALDO, 136, 262);
  Story_Walk(ACTOR_NERETH_ALDO, 136, 180);
  Story_Walk(ACTOR_NERETH_ALDO, 88, 166);
  Actor_ArmCallbackFar(ACTOR_NERETH_ALDO, FACING_SOUTH, 0);
}
/* Walking down to the landing: she is there, facing the wall. */
void NerethDoor_Approach(void) {
  s32 i;
  if (!Door_SheWaits()) return;
  Event_StartFar();
  Story_Walk(ACTOR_PARTY_LEADER, 124, 256);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, 20);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, 0);
  Story_Play(sDoorMeet);
  Door_Splits();
  Story_Play(sDoorFutures);
  Story_Play(sDoorGift);
  if (Story_Ask(ACTOR_NERETH_EMPYROR, MsgNerethDoorQuestion)) {
    GameFlag_SetFar(FLAG_NERETH_WOULD_CHANGE);
    Story_Play(sDoorYes);
  } else Story_Play(sDoorNo);
  Story_Speak(ACTOR_NERETH_EMPYROR, MsgNerethDoorLeaves, 0);
  Door_SheLeaves();
  Story_Speak(ACTOR_IVAN, GameFlag_GetFar(FLAG_CRYSTAL_IMIL) || GameFlag_GetFar(FLAG_CRYSTAL_ALTIN) || GameFlag_GetFar(FLAG_CRYSTAL_TOLBI) ?
      MsgNerethDoorIvanStone : MsgNerethDoorIvanHum, 0);
  Story_Play(sDoorAfter);
  Door_AldoFalls();
  GameFlag_SetFar(FLAG_NERETH_DOOR_SEEN);
  GameFlag_SetFar(FLAG_TOBIN_IN_VEYLAN);
  GameFlag_SetFar(FLAG_LOWER_WORLD_DOOR_OPEN);
  Door_Behaviour(6, 16, MB_NERETH_CRACK);
  for (i = 7; i <= 8; i++) Door_Behaviour(i, 14, 0);
  Door_Behaviour(5, 17, 0);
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
void NerethDoor_GoDown(void) {
  Event_StartFar();
  Sound_PlaySongFar(SE_WARP);
  Event_SetExitRequestFar(TUNNEL_RUINS_GREAT_STATUE_TO_LOWER_WORLD);
  Event_EndFar();
}
void NerethDoor_OnArrival(void) {
  if (!Door_SheReturns()) return;
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Event_WaitFramesFar(30);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, 0);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, 10);
  Story_Play(sBackMeet);
  Story_Speak(ACTOR_NERETH_EMPYROR, GameFlag_GetFar(FLAG_NERETH_WOULD_CHANGE) ? MsgNerethBackYes : MsgNerethBackNo, 0);
  Story_Play(sBackEnd);
  Door_SheLeaves();
  GameFlag_SetFar(FLAG_NERETH_RETURN_SEEN);
  Event_EndFar();
}
void NerethDoor_TalkAldo(void) {
  s32 home = Door_TobinIsHome();
  Event_StartFar();
  if (!GameFlag_GetFar(FLAG_TOBIN_FOUND)) {
    Story_Speak(ACTOR_NERETH_ALDO, MsgNerethAldoWaits, 0);
  } else if (GameFlag_GetFar(FLAG_STONECUTTER_DONE)) {
    Story_Speak(ACTOR_NERETH_ALDO, home ? MsgNerethAldoHomeAfter : MsgNerethAldoAfter, 0);
  } else {
    Story_Speak(ACTOR_NERETH_ALDO, home ? MsgNerethAldoHome : MsgNerethAldoStayed, 0);
    if (home) Story_Speak(ACTOR_NERETH_TOBIN, MsgNerethTobinHome, 0);
    Story_Speak(ACTOR_NERETH_ALDO, MsgNerethAldoGift, 0);
    if (PartyInventory_AddFar(ITEM_PSY_CRYSTAL) == -1) {
      Story_Speak(ACTOR_NERETH_ALDO, MsgNerethAldoFull, 0);
    } else {
      GameFlag_SetFar(FLAG_STONECUTTER_DONE);
      FieldMessage_ShowFar(MsgNerethAldoReceived, 1);
    }
  }
  Event_EndFar();
}
void NerethDoor_TalkTobin(void) {
  Event_StartFar();
  Story_Speak(ACTOR_NERETH_TOBIN, MsgNerethTobinHomeAfter, 0);
  Event_EndFar();
}
/* In Port Veylan, where the people followed the humming. */
void NerethDoor_TalkTobinBelow(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_TOBIN_FOUND)) {
    Story_Speak(ACTOR_VEYLAN_TOBIN, Door_TobinIsHome() ? MsgNerethTobinGoAfter : MsgNerethTobinStayAfter, 0);
  } else {
    Story_Play(sTobinFound);
    if (Story_Ask(ACTOR_VEYLAN_TOBIN, MsgNerethTobinAsks)) {
      GameFlag_SetFar(FLAG_TOBIN_HOME);
      Story_Play(sTobinGo);
    } else Story_Play(sTobinStay);
    GameFlag_SetFar(FLAG_TOBIN_FOUND);
  }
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
  GameFlag_SetFar(FLAG_GARET_LETTER_WRITTEN);
  Event_EndFar();
}
