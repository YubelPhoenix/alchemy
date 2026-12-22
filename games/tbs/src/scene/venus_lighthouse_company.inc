/* The two people who are inside Venus Lighthouse when the party climbs it. Each scene plays once, before the original summit, which it does not touch.
 * Sarah: the front hall, beside the wounded scholar. No Psynergy, no way up: she heard the girl through the door and cannot follow.
 * Ash Jenna: the carved tree, the last room before the summit. She does not fight here. Rules: docs/ashfall-plot-audit.md. */
#include "ash_warp.h"
/* Garet's row stands before the ground floor's own actors: her row is one further on than her number. */
enum { ACTOR_TOWER_SARAH = ACTOR_FIRST_PLACED + 16, TOWER_SARAH_ROW = 17, ACTOR_TOWER_ASH = ACTOR_RISING_PLATFORM + 1 };

static s32 Tower_AtFrontHall(void) {
  return gSaveBlock.sceneId == (s32)&SceneId_VenusLighthouseGroundFloor &&
         gSaveBlock.entrance == VENUS_LIGHTHOUSE_GROUND_FLOOR_FROM_VENUS_LIGHTHOUSE_ENTRY;
}
static s32 Tower_SarahWaits(void) {
  return Tower_AtFrontHall() && !GameFlag_Get(FLAG_TOWER_SARAH_MET) &&
         !GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED) && !GameFlag_Get(FLAG_DARK_SARAH_LALIVERO_FOUGHT);
}
/* She is known from Tolbi; whoever never met her there does not meet her here. */
static s32 Tower_AshWaits(void) {
  return gSaveBlock.sceneId == (s32)&SceneId_VenusLighthouseFourthFloor &&
         gSaveBlock.entrance == VENUS_LIGHTHOUSE_FOURTH_FLOOR_PSYNERGY_STONE_FROM_WALL_SWITCHES &&
         GameFlag_Get(FLAG_DARK_ASH_JENNA_TOLBI) && !GameFlag_Get(FLAG_DARK_ASH_JENNA_LALIVERO) &&
         !GameFlag_Get(FLAG_TOWER_ASH_MET) && !GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED);
}
/* A row that is placed for its scene alone: present, or absent whatever the flag says. */
static s32 Tower_Presence(s32 here, s32 met) {
  if (here) return CONDITION_ALWAYS;
  return GameFlag_Get(met) ? met : IF_FLAG_SET(met);
}
/* A conversation is a short table of who says what: this overlay has little room left. */
struct TowerLine { s16 who, wait; s32 message; };
#define LINES_END {0, 0, 0}
static void Tower_Speak(s32 who, s32 message, s32 question) {
  s32 speaker = who | SPEAKER_WINDOW_BOTTOM_BAND;
  s32 sarah = who == ACTOR_TOWER_SARAH && gSaveBlock.sceneId == (s32)&SceneId_VenusLighthouseGroundFloor;
  if (who == ACTOR_PARTY_LEADER) speaker |= SPEAKER_PORTRAIT_LEFT;
  if (sarah) {
    speaker |= SPEAKER_PORTRAIT_RIGHT;
    GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);
  }
  Event_SetMessageId(message);
  if (question) Event_OpenMessage(speaker, 0);
  else Event_ShowMessageThenWait(speaker, 0, 12);
  if (sarah) GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);
}
static void Tower_Play(const struct TowerLine *line) {
  for (; line->message; line++) {
    if (line->wait) Event_WaitFrames(line->wait);
    Tower_Speak(line->who, line->message, 0);
  }
}
/* Whether the answer is yes. */
static s32 Tower_Ask(s32 who, s32 message) {
  Tower_Speak(who, message, 1);
  return Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0;
}
static void Tower_Open(s32 x, s32 z, s32 who) {
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  Event_WaitFrames(20);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, x, z);
  Actor_FaceActor(ACTOR_PARTY_LEADER, who, 0);
}
#define S ACTOR_TOWER_SARAH
#define A ACTOR_TOWER_ASH
#define I ACTOR_PARTY_LEADER
#define G ACTOR_GARET
#define V ACTOR_IVAN
#define M ACTOR_MIA
static const struct TowerLine sSarahKnown[] = {{S, 0, MSGNO(MsgTowerSarahHoldStill)}, {G, 0, MSGNO(MsgTowerGaretSarah)}, LINES_END};
static const struct TowerLine sSarahStranger[] = {{S, 0, MSGNO(MsgTowerSarahHoldStill)}, {G, 0, MSGNO(MsgTowerGaretStranger)}, LINES_END};
static const struct TowerLine sSarahHeard[] = {{S, 0, MSGNO(MsgTowerSarahLyingDown)}, {S, 0, MSGNO(MsgTowerSarahHeard)}, {I, 0, MSGNO(MsgTowerIsaacSheba)}, LINES_END};
static const struct TowerLine sSarahDoor[] = {{S, 24, MSGNO(MsgTowerSarahDoor)}, {V, 0, MSGNO(MsgTowerIvanDoor)}, LINES_END};
static const struct TowerLine sSarahTold[] = {{I, 0, MSGNO(MsgTowerIsaacTakeHim)}, {S, 0, MSGNO(MsgTowerSarahTold)}, LINES_END};
static const struct TowerLine sSarahDecides[] = {{I, 0, MSGNO(MsgTowerIsaacYours)}, {S, 40, MSGNO(MsgTowerSarahDecides)}, LINES_END};
static const struct TowerLine sSarahLast[] = {{S, 0, MSGNO(MsgTowerSarahFirstTime)}, {S, 0, MSGNO(MsgTowerSarahDontTell)}, {M, 0, MSGNO(MsgTowerMiaPromise)}, LINES_END};
static const struct TowerLine sAshStairs[] = {{A, 30, MSGNO(MsgTowerAshStairs)}, {A, 40, MSGNO(MsgTowerAshLate)}, {M, 0, MSGNO(MsgTowerMiaWho)}, {A, 0, MSGNO(MsgTowerAshEveryone)}, {I, 0, MSGNO(MsgTowerIsaacSorry)}, LINES_END};
static const struct TowerLine sAshAnswer[] = {{I, 0, MSGNO(MsgTowerIsaacNobody)}, {A, 0, MSGNO(MsgTowerAshSaidThat)}, {G, 0, MSGNO(MsgTowerGaretNotAlone)}, LINES_END};
#undef S
#undef A
#undef I
#undef G
#undef V
#undef M
static void Tower_MeetSarah(void) {
  Event_Start();
  Tower_Open(120, 168, ACTOR_TOWER_SARAH);
  Tower_Play(GameFlag_Get(FLAG_DARK_SARAH_VAULT_FOUGHT) ? sSarahKnown : sSarahStranger);
  Actor_FaceActor(ACTOR_TOWER_SARAH, ACTOR_PARTY_LEADER, 0);
  Tower_Play(sSarahHeard);
  Actor_FaceDirection(ACTOR_TOWER_SARAH, FACING_NORTH, 0);
  Tower_Play(sSarahDoor);
  Actor_FaceActor(ACTOR_TOWER_SARAH, ACTOR_PARTY_LEADER, 0);
  Tower_Speak(ACTOR_TOWER_SARAH, MsgTowerSarahTorn, 0);
  if (Tower_Ask(ACTOR_TOWER_SARAH, MsgTowerSarahAsks)) {
    GameFlag_Set(FLAG_TOWER_SARAH_TOLD);
    Tower_Play(sSarahTold);
  } else {
    Tower_Play(sSarahDecides);
  }
  Tower_Play(sSarahLast);
  Actor_FaceDirection(ACTOR_TOWER_SARAH, FACING_SOUTH, 0);
  GameFlag_Set(FLAG_TOWER_SARAH_MET);
  Event_End();
}
static void Tower_TalkToSarah(void) {
  Event_Start();
  Tower_Speak(ACTOR_TOWER_SARAH, MsgTowerSarahGo, 0);
  Event_End();
}
static void Tower_MeetAsh(void) {
  Event_Start();
  Actor_ConfigureSpriteColor(ACTOR_TOWER_ASH, SPRITE_COLOR_ASH);
  Tower_Open(584, 776, ACTOR_TOWER_ASH);
  Tower_Speak(ACTOR_GARET, MsgTowerGaretNotHer, 0);
  Actor_FaceActor(ACTOR_TOWER_ASH, ACTOR_PARTY_LEADER, 0);
  Tower_Speak(ACTOR_TOWER_ASH, MsgTowerAshOneMore, 0);
  Tower_Speak(ACTOR_PARTY_LEADER, MsgTowerIsaacMove, 0);
  Actor_FaceDirection(ACTOR_TOWER_ASH, FACING_SOUTH, 0);
  Tower_Play(sAshStairs);
  Actor_FaceActor(ACTOR_TOWER_ASH, ACTOR_PARTY_LEADER, 0);
  Tower_Speak(ACTOR_TOWER_ASH, MsgTowerAshChose, 0);
  if (Tower_Ask(ACTOR_TOWER_ASH, MsgTowerAshAsks)) {
    GameFlag_Set(FLAG_TOWER_ASH_JENNA_FIRST);
    Tower_Speak(ACTOR_TOWER_ASH, MsgTowerAshHonest, 0);
  } else {
    Tower_Speak(ACTOR_TOWER_ASH, MsgTowerAshLiar, 0);
  }
  Tower_Play(sAshAnswer);
  /* The only line in the tower she has no answer to. */
  Actor_FaceDirection(ACTOR_TOWER_ASH, FACING_WEST, 0);
  Event_WaitFrames(70);
  Tower_Speak(ACTOR_TOWER_ASH, MsgTowerAshClimb, 0);
  AshWarp_Out(ACTOR_TOWER_ASH);
  Actor_SetPosition(ACTOR_TOWER_ASH, PIXELS(-32), PIXELS(-32));
  Event_WaitFrames(30);
  Tower_Speak(ACTOR_GARET, MsgTowerGaretCome, 0);
  GameFlag_Set(FLAG_TOWER_ASH_MET);
  Event_End();
}
static void Tower_OnArrival(void) {
  if (Tower_SarahWaits()) Tower_MeetSarah();
  else if (Tower_AshWaits()) Tower_MeetAsh();
}
