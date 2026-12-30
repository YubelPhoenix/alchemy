/* Under the false sun (docs/namaris-story.md; the lines approved by the author, 29 December 2026, 23:40). Ash Jenna calls home once more. Nemesis leaves Lethe where
 * she fell, and Lethe can't say the name she promised to remember. */
#define A ACTOR_SUN_ASH
#define L ACTOR_SUN_LETHE
#define N ACTOR_SUN_NEMESIS
#define D ACTOR_SUN_SITTING
static const s16 sBeforeTheSun[3][2] = {{126, 188}, {210, 188}, {142, 200}}; /* Garet, Ivan, Mia */
void Sun_OnceMore(void) {
  Event_StartFar();
  Story_Walk(I, 168, 190);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(166), 1);
  FieldCamera_WaitForArrivalFar();
  Lamp_Friends(sBeforeTheSun, A);
  Actor_ArmCallbackFar(I, FACING_NORTH, 20);
  Story_Speak(I, MsgSunStop, 0);
  Event_WaitFramesFar(30);
  Story_Speak(A, MsgSunIKnow, 0); /* she does not turn round */
  Story_Speak(M, MsgSunWhy, 0);
  Story_Speak(A, MsgSunWayHome, 0);
  Story_Speak(G, MsgSunLastTime, 0);
  Actor_ArmCallbackFar(A, FACING_SOUTH, 50);
  Story_Speak(A, MsgSunOnceMore, 0);
  Actor_ArmCallbackFar(A, FACING_NORTH, 20);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(226), 1);
  Story_Place(L, 168, 312);
  Story_Walk(L, 176, 250);
  Actor_ArmCallbackFar(L, FACING_NORTH, 0);
  Story_Speak(L, MsgSunFound, 0);
  Actor_SetAngleTowardFar(I, L, 0);
  Actor_SetAngleTowardFar(G, L, 0);
  Actor_SetAngleTowardFar(V, L, 0);
  Actor_SetAngleTowardFar(M, L, 10);
  Story_Place(N, 168, 312);
  Story_Walk(N, 208, 252);
  Actor_ArmCallbackFar(N, FACING_NORTH, 20);
  Story_Speak(N, MsgSunLeaveHer, 0);
  Event_WaitFramesFar(20);
}
void Sun_HisName(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_SUN_PENDING);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(240), 1);
  Lamp_Friends(sBeforeTheSun, D);
  Actor_SetAngleTowardFar(I, D, 20);
  Story_Walk(N, 168, 300); /* without a word */
  Story_Place(N, -64, -64);
  Event_WaitFramesFar(40);
  Story_Speak(D, MsgSunComeBack, 0);
  Story_Speak(V, MsgSunSheWont, 0);
  Story_Walk(I, 172, 224);
  Actor_SetAngleTowardFar(I, D, 20);
  Story_Speak(I, MsgSunTheBoy, 0);
  Story_Speak(D, MsgSunWhatBoy, 0);
  Story_Speak(I, MsgSunRemember, 0);
  Event_WaitFramesFar(70);
  Story_Speak(D, MsgSunDontKnow, 0);
  Story_Speak(G, MsgSunPim, 0);
  Event_WaitFramesFar(40);
  Story_Walk(I, 168, 190);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(166), 1);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_SetAngleTowardFar(G, A, 0);
  Actor_SetAngleTowardFar(V, A, 0);
  Actor_SetAngleTowardFar(M, A, 20);
  Story_Speak(I, MsgSunAnswer, 0);
  Event_WaitFramesFar(60);
  Actor_ArmCallbackFar(A, FACING_SOUTH, 40);
  Story_Speak(A, MsgSunNobody, 0);
  Event_WaitFramesFar(30);
  Story_AshLeaves(A);
  Event_WaitFramesFar(50);
  Story_Speak(M, MsgSunColder, 0);
  Actor_SetAngleTowardFar(I, M, 30);
  Story_Speak(I, MsgSunPulling, 0);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_SUN_WON);
  Event_EndFar();
}
#undef A
#undef L
#undef N
#undef D
