/* The fire comes back (docs/namaris-story.md, part seven; the lines approved by the author, 30 December 2026, 01:33). Jezera breaks what Ash Jenna left running, because she
 * wants the fire herself. Duskwatch opens its streets, and is a little colder. */
#define J ACTOR_SUN_JEZERA
static void Fire_AllLook(s32 who) {
  s32 i;
  for (i = 0; i < 3; i++) Actor_SetAngleTowardFar(G + i, who, 0);
  Actor_SetAngleTowardFar(I, who, 10);
}
void Sun_StandBack(void) {
  static const s16 before[3][2] = {{122, 208}, {214, 208}, {142, 222}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 168, 208);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(154), 1);
  FieldCamera_WaitForArrivalFar();
  Lamp_Friends(before, J);
  Actor_ArmCallbackFar(I, FACING_NORTH, 30);
  Actor_ArmCallbackFar(J, FACING_SOUTH, 30);
  Story_Speak(J, GameFlag_GetFar(FLAG_NYTHERA_CONTAINED) ? MsgFireThereYouAre : MsgFireStandBack, 0);
  Actor_ArmCallbackFar(J, FACING_NORTH, 50);
}
/* The room has put the broken ring down. */
void Sun_GoodFire(void) {
  Event_WaitFramesFar(70);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(188), 1);
  FieldCamera_WaitForArrivalFar();
  Story_Speak(G, MsgFireBroke, 0);
  Actor_ArmCallbackFar(J, FACING_SOUTH, 20);
  Story_Speak(J, MsgFireWasting, 0);
  Story_Speak(M, MsgFireTown, 0);
  Story_Speak(I, MsgFireThanks, 0);
  Actor_SetAngleTowardFar(J, I, 10);
  Story_Speak(J, MsgFireDont, 0);
  Story_Speak(V, MsgFireTake, 0);
  Actor_ArmCallbackFar(J, FACING_NORTH, 0); /* up at it */
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(154), 1);
  Event_WaitFramesFar(110);
  Story_Speak(J, MsgFireBigger, 0);
  Event_WaitFramesFar(30);
  Story_Walk(J, 244, 176);
  Fire_AllLook(J);
  Story_Walk(J, 244, 250);
  Fire_AllLook(J);
  Story_Walk(J, 168, 262);
  Fire_AllLook(J);
  Story_Walk(J, 168, 312);
  Story_Place(J, -64, -64);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_FIRE_BACK);
  Event_EndFar();
}
#undef J
#define W ACTOR_DUSK_GUARD
#define P ACTOR_DUSK_MAN
static void Fire_StreetOpen(void) {
  Actor_SetAngleTowardFar(P, W, 0);
  Actor_SetAngleTowardFar(W, P, 20);
  Story_Speak(P, MsgFireColder, 0);
  Story_Speak(W, MsgFireStreet, 0);
  Actor_ArmCallbackFar(P, FACING_SOUTH, 70); /* down the street */
  Actor_SetAngleTowardFar(P, W, 10);
  Story_Speak(P, MsgFireGirls, 0);
  GameFlag_SetFar(FLAG_FIRE_STREET);
}
void Dusk_TalkToGuard(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_FIRE_BACK) && !GameFlag_GetFar(FLAG_FIRE_STREET)) Fire_StreetOpen();
  else {
    Actor_SetAngleTowardFar(W, I, 10);
    Story_Speak(W, GameFlag_GetFar(FLAG_FIRE_BACK) ? MsgFireStreet : GameFlag_GetFar(FLAG_DUSK_WON) ? MsgDuskGuardAfter : MsgDuskGuardIdle, 0);
  }
  Event_EndFar();
}
#undef W
#undef P
/* Makaria reads out who they were. Melinoe has the count. */
#define K ACTOR_DUSK_MAKARIA
#define N ACTOR_DUSK_MELINOE
void Dusk_TheNames(void) {
  static const s16 listening[3][2] = {{320, 340}, {384, 336}, {328, 360}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  if (!GameFlag_GetFar(FLAG_FIRE_NAMES)) {
    Story_Walk(I, 352, 340);
    Lamp_Friends(listening, K);
    Actor_SetAngleTowardFar(I, K, 30);
    Story_Speak(K, MsgFireNames, 0); /* to nobody of theirs */
    Event_WaitFramesFar(40);
    Actor_SetAngleTowardFar(G, N, 0);
    Story_Speak(G, MsgFireHowLong, 0);
    Actor_SetAngleTowardFar(N, G, 20);
    Story_Speak(N, MsgFireSixtyTwo, 0);
    Actor_ArmCallbackFar(N, FACING_NORTH, 30);
    Actor_SetAngleTowardFar(G, K, 20);
    Story_Speak(I, MsgFireStay, 0);
    Event_WaitFramesFar(150);
    Lamp_Friends(0, 0);
    GameFlag_SetFar(FLAG_FIRE_NAMES);
  } else Story_Speak(K, MsgFireNames, 0);
  Event_EndFar();
}
#undef K
#undef N
#define A ACTOR_DUSK_ALECTO
void Dusk_TalkToAlecto(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(A, I, 10);
  if (!GameFlag_GetFar(FLAG_FIRE_ALECTO)) {
    Story_Speak(A, MsgFireInfirmary, 0);
    Story_Speak(M, MsgFireLetIn, 0);
    Event_WaitFramesFar(30);
  }
  Story_Speak(A, MsgFireDoor, 0);
  GameFlag_SetFar(FLAG_FIRE_ALECTO);
  Event_EndFar();
}
#undef A
/* The warm room: her son's coat, and Pim. */
#define W ACTOR_WARM_WOMAN
#define P ACTOR_WARM_PIM
#define C ACTOR_WARM_COATS
static void Dusk_TheCoatFits(void) {
  static const s16 inTheRoom[3][2] = {{84, 140}, {140, 142}, {100, 130}};
  Story_Walk(I, 112, 146);
  Lamp_Friends(inTheRoom, W);
  Actor_SetAngleTowardFar(I, W, 0);
  Actor_SetAngleTowardFar(W, M, 20);
  Story_Speak(M, MsgFireBlanket, 0);
  Actor_SetAngleTowardFar(W, P, 30);
  Story_Speak(W, MsgFireGiveIt, 0);
  Actor_ArmCallbackFar(W, FACING_NORTHEAST, 60);
  Story_Walk(W, 128, 114);
  Actor_ArmCallbackFar(W, FACING_NORTH, 50);
  Sound_PlaySongFar(SE_MENU_CONFIRM);
  Actor_SelectAnimationFar(Actor_GetByIdFar(C), COATS_ONE);
  Event_WaitFramesFar(40);
  Actor_SetAngleTowardFar(W, P, 0);
  Actor_SetAngleTowardFar(P, W, 20);
  Story_Speak(W, MsgFireDry, 0);
  Actor_ArmCallbackFar(P, FACING_SOUTH, 60);
  Story_Speak(P, MsgFireTooBig, 0);
  Event_WaitFramesFar(50);
  Story_Speak(W, MsgFireHimToo, 0);
  Event_WaitFramesFar(70);
  Story_Walk(W, 88, 116);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 0);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_FIRE_COAT);
}
void Dusk_TalkToPimInside(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_FIRE_BACK) && GameFlag_GetFar(FLAG_SOLACE_TOLD) && !GameFlag_GetFar(FLAG_FIRE_COAT)) Dusk_TheCoatFits();
  else {
    Actor_SetAngleTowardFar(P, I, 10);
    Story_Speak(P, GameFlag_GetFar(FLAG_FIRE_COAT) ? MsgFireTooBig : MsgDuskPimAfter, 0);
  }
  Event_EndFar();
}
#undef W
#undef P
#undef C
