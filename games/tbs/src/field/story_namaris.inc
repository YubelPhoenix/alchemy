/* Namaris, part one: Duskwatch (docs/namaris-story.md; the lines approved by the author, 29 December 2026, evening). The four who shut the outer streets
 * did it so that somebody would live. Nobody here knows yet where the people of those streets went. */
#define W ACTOR_DUSK_GUARD
void Dusk_TheGate(void) {
  static const s16 behind[3][2] = {{328, 424}, {376, 424}, {352, 436}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(W, 352, 360);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 0);
  Story_Walk(I, 352, 402);
  Lamp_Friends(behind, W);
  Actor_SetAngleTowardFar(I, W, 20);
  Story_Speak(W, MsgDuskGuardOutside, 0);
  Story_Speak(I, MsgDuskIsaacBoat, 0);
  Actor_ArmCallbackFar(W, FACING_SOUTHWEST, 30); /* counting them */
  Actor_ArmCallbackFar(W, FACING_SOUTHEAST, 30);
  Actor_SetAngleTowardFar(W, I, 10);
  Story_Speak(W, MsgDuskGuardMany, 0);
  Story_Speak(G, MsgDuskGaretFour, 0);
  Event_WaitFramesFar(20);
  Story_Speak(W, MsgDuskGuardIn, 0);
  Story_Walk(W, 328, 352);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 0);
  Lamp_Friends(0, 0);
  Story_Walk(I, 352, 340);
  GameFlag_SetFar(FLAG_DUSK_GATE);
  Event_EndFar();
}
void Dusk_NotTonight(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(W, I, 10);
  Story_Speak(W, MsgDuskGuardNot, 0);
  Story_Walk(I, 352, 452);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 0);
  Event_EndFar();
}
#undef W
/* The warm room. The room is two coats, and only one of them has dried. */
#define W ACTOR_WARM_WOMAN
void Dusk_TheCoat(void) {
  static const s16 inTheRoom[3][2] = {{136, 124}, {144, 144}, {80, 142}};
  Event_StartFar();
  Story_Walk(I, 112, 136);
  Lamp_Friends(inTheRoom, W);
  Actor_SetAngleTowardFar(I, W, 0);
  Actor_SetAngleTowardFar(W, M, 20);
  Story_Speak(W, MsgDuskWomanSit, 0);
  Story_Speak(M, MsgDuskMiaThanks, 0);
  Actor_ArmCallbackFar(G, FACING_NORTH, 50); /* at the coats */
  Story_Speak(G, MsgDuskGaretCoat, 0);
  Actor_SetAngleTowardFar(W, G, 20);
  Actor_SetAngleTowardFar(G, W, 0);
  Story_Speak(W, MsgDuskWomanSon, 0);
  Story_Speak(G, MsgDuskGaretBring, 0);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 60);
  Story_Speak(W, MsgDuskWomanClosed, 0);
  Story_Speak(I, MsgDuskIsaacWho, 0);
  Actor_SetAngleTowardFar(W, I, 20);
  Story_Speak(W, MsgDuskWomanMakaria, 0);
  Story_Speak(V, MsgDuskIvanWhere, 0);
  Actor_SetAngleTowardFar(W, V, 30);
  Story_Speak(W, MsgDuskWomanWarm, 0);
  Event_WaitFramesFar(50);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_DUSK_COAT);
  Event_EndFar();
}
#undef W
/* The honest reason: his girls slept. */
static void Fire_StreetOpen(void);
void Dusk_TalkToMan(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(ACTOR_DUSK_MAN, I, 6);
  if (GameFlag_GetFar(FLAG_FIRE_BACK)) {
    if (!GameFlag_GetFar(FLAG_FIRE_STREET)) Fire_StreetOpen();
    else Story_Speak(ACTOR_DUSK_MAN, MsgFireGirls, 0);
    Event_EndFar();
    return;
  }
  if (GameFlag_GetFar(FLAG_DUSK_WON)) Story_Speak(ACTOR_DUSK_MAN, MsgDuskManAfter, 0);
  else {
    Story_Speak(ACTOR_DUSK_MAN, MsgDuskManGirls, 0);
    if (!GameFlag_GetFar(FLAG_DUSK_MAN)) {
      Story_Speak(M, MsgDuskMiaPeople, 0);
      Event_WaitFramesFar(30);
      Story_Speak(ACTOR_DUSK_MAN, MsgDuskManTry, 0);
      GameFlag_SetFar(FLAG_DUSK_MAN);
    }
  }
  Event_EndFar();
}
#define N ACTOR_DUSK_MELINOE
#define W ACTOR_DUSK_WOMAN
#define P ACTOR_DUSK_MAN
static const s16 sAtTheGauge[3][2] = {{368, 332}, {424, 336}, {376, 352}}; /* Garet, Ivan, Mia */
static void Dusk_Crowd(void) {
  Story_Place(W, 464, 336);
  Actor_SetAngleTowardFar(W, N, 0);
  Actor_SetAngleTowardFar(P, N, 0);
}
/* The room begins and ends the event, and the fight. */
void Dusk_AtTheGauge(void) {
  Dusk_Crowd();
  Story_Walk(I, 400, 344);
  Lamp_Friends(sAtTheGauge, N);
  Actor_SetAngleTowardFar(I, N, 0);
  Actor_ArmCallbackFar(N, FACING_SOUTHEAST, 30); /* to the people who came to hear it */
  Story_Speak(N, MsgDuskMelWarmer, 0);
  Event_WaitFramesFar(20);
  Actor_ArmCallbackFar(V, FACING_NORTH, 20);
  Story_Speak(V, MsgDuskIvanIce, 0);
  Actor_SetAngleTowardFar(N, V, 40);
  Story_Speak(N, MsgDuskMelHill, 0);
  Story_Speak(M, MsgDuskMiaKnow, 0);
  Actor_SetAngleTowardFar(N, P, 40);
  Actor_SetAngleTowardFar(N, M, 10);
  Story_Speak(N, MsgDuskMelVoice, 0);
  Event_WaitFramesFar(30);
  Actor_SetAngleTowardFar(N, I, 0);
  Story_Speak(I, MsgDuskIsaacTell, 0);
  Event_WaitFramesFar(50);
  Story_Speak(N, MsgDuskMelCant, 0);
  Event_WaitFramesFar(10);
}
void Dusk_FourDays(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_DUSK_PENDING);
  Dusk_Crowd();
  Lamp_Friends(sAtTheGauge, N);
  Actor_SetAngleTowardFar(N, I, 0);
  Story_Walk(V, 420, 322); /* it lies where she dropped it */
  Actor_ArmCallbackFar(V, FACING_SOUTH, 60);
  Actor_SetAngleTowardFar(V, I, 10);
  Story_Speak(V, MsgDuskIvanDays, 0);
  Story_Speak(P, MsgDuskManUntil, 0);
  Actor_SetAngleTowardFar(N, P, 40); /* she has the chance to say it */
  Actor_ArmCallbackFar(N, FACING_SOUTH, 40);
  Actor_SetAngleTowardFar(I, P, 20);
  Story_Speak(I, MsgDuskIsaacHeat, 0);
  Story_Walk(W, 444, 326);
  Actor_SetAngleTowardFar(W, N, 10);
  Story_Speak(W, MsgDuskWomanSaid, 0);
  Actor_SetAngleTowardFar(N, W, 40);
  Story_Speak(N, MsgDuskMelSorry, 0);
  Event_WaitFramesFar(40);
  Actor_SetAngleTowardFar(I, N, 0);
  Story_Speak(G, MsgDuskGaretFrom, 0);
  Actor_SetAngleTowardFar(N, G, 20);
  Story_Speak(N, MsgDuskMelCathedral, 0);
  Actor_SetAngleTowardFar(N, I, 10);
  Story_Speak(I, MsgDuskIsaacGo, 0);
  Event_WaitFramesFar(30);
  Story_Walk(N, 436, 300);
  Story_Walk(N, 436, 200);
  Story_Place(N, -64, -64);
  Story_Walk(W, 464, 336);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_DUSK_WON);
  Event_EndFar();
}
#undef P
#undef N
/* Pim, whom Nemesis let go so that somebody would tell it. Lethe had promised to remember his name (scene/shoal_tess.inc). */
#define P ACTOR_DUSK_PIM
#define D ACTOR_DUSK_GUARD
void Dusk_TalkToPim(void) {
  static const s16 byTheGate[3][2] = {{252, 318}, {304, 326}, {256, 340}};
  Event_StartFar();
  if (!GameFlag_GetFar(FLAG_SHOAL_DOLL) || !GameFlag_GetFar(FLAG_DUSK_COAT)) {
    Actor_SetAngleTowardFar(D, I, 10);
    Story_Speak(D, MsgDuskGuardBoy, 0);
    Actor_ArmCallbackFar(D, FACING_SOUTH, 0);
    Event_EndFar();
    return;
  }
  Story_Walk(I, 280, 336);
  Lamp_Friends(byTheGate, P);
  Actor_SetAngleTowardFar(I, P, 0);
  Actor_SetAngleTowardFar(D, I, 10);
  Story_Speak(D, MsgDuskGuardBoy, 0);
  Event_WaitFramesFar(30);
  Sound_PlaySongFar(SE_MENU_CONFIRM); /* he gives him the doll */
  Actor_SetAngleTowardFar(P, I, 0);
  Event_WaitFramesFar(80);
  Story_Speak(P, MsgDuskPimRemember, 0);
  Actor_ArmCallbackFar(V, FACING_SOUTH, 30);
  Story_Speak(V, MsgDuskIvanTess, 0);
  Event_WaitFramesFar(20);
  Story_Speak(I, MsgDuskIsaacPim, 0);
  Event_WaitFramesFar(40);
  Actor_SetAngleTowardFar(G, D, 0);
  Story_Speak(G, MsgDuskGaretOwn, 0);
  Story_Place(W, 136, 334); /* she has come out of her house */
  Story_Walk(W, 200, 336);
  Story_Walk(W, 228, 312);
  Actor_SetAngleTowardFar(W, P, 0);
  Actor_SetAngleTowardFar(G, W, 0);
  Actor_SetAngleTowardFar(I, W, 0);
  Story_Speak(W, MsgDuskWomanBed, 0);
  Actor_SetAngleTowardFar(P, W, 50);
  Actor_ResetAndSetPositionInMode2Far(W, 184, 336);
  Story_Walk(P, 212, 314);
  Actor_WaitForMoveByIdFar(W);
  Actor_ResetAndSetPositionInMode2Far(W, 136, 334);
  Story_Walk(P, 160, 340);
  Actor_WaitForMoveByIdFar(W);
  Sound_PlaySongFar(SE_DOOR_OPEN);
  Story_Place(W, -64, -64);
  Story_Place(P, -64, -64);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_DUSK_PIM);
  Event_EndFar();
}
#undef D
#undef P
#undef W
