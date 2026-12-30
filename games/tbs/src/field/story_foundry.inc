/* By the works of the Mirror-Foundry (docs/namaris-story.md; the lines approved by the author, 30 December 2026, 00:43). Alecto is closing the outer line for good, Makaria
 * stands in the way, and then she is told what became of the people she counted. */
#define K ACTOR_FOUNDRY_MAKARIA
#define A ACTOR_FOUNDRY_ALECTO
#define H ACTOR_FOUNDRY_HEART
static const s16 sByTheWorks[3][2] = {{128, 204}, {208, 204}, {144, 216}}; /* Garet, Ivan, Mia */
static void Foundry_Look(s32 x, s32 z) {
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(x), -1, PIXELS(z), 1);
  FieldCamera_WaitForArrivalFar();
}
void Foundry_NotEnough(void) {
  Event_StartFar();
  Story_Walk(I, 168, 200);
  Lamp_Friends(sByTheWorks, K);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Foundry_Look(168, 188);
  Story_Speak(A, MsgFoundryCloser, 0); /* over her shoulder */
  Story_Speak(I, MsgFoundryTaking, 0);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 30);
  Story_Speak(K, MsgFoundryNotEnough, 0);
  Story_Speak(M, MsgFoundryPicked, 0);
  Event_WaitFramesFar(30);
  Story_Speak(K, MsgFoundrySomebody, 0);
  Actor_SetAngleTowardFar(V, A, 10);
  Story_Speak(V, MsgFoundryDoing, 0);
  Story_Speak(A, MsgFoundryClosing, 0);
  Story_Speak(G, MsgFoundryPeople, 0);
  Story_Speak(K, MsgFoundrySouth, 0);
  Story_Speak(I, MsgFoundryDont, 0);
  Actor_SetAngleTowardFar(K, A, 20);
  Story_Speak(K, MsgFoundryHold, 0);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 20);
  Story_Walk(K, 168, 162);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 20);
}
void Foundry_TheBeds(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_FOUNDRY_PENDING);
  Lamp_Friends(sByTheWorks, K);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 20);
  Foundry_Look(168, 188);
  Story_Speak(K, MsgFoundryWarm, 0);
  Story_Speak(I, MsgFoundryArent, 0);
  Story_Speak(K, MsgFoundryCounted, 0);
  Story_Speak(G, MsgFoundryThere, 0);
  Story_Speak(K, MsgFoundrySaw, 0);
  Event_WaitFramesFar(110); /* nobody answers */
  Story_Speak(K, MsgFoundrySawAgain, 0);
  Event_WaitFramesFar(50);
  Story_Speak(M, MsgFoundryBeds, 0);
  Actor_ArmCallbackFar(K, FACING_NORTH, 90);
  Story_Speak(V, MsgFoundryWho, 0);
  Event_WaitFramesFar(40);
  Story_Speak(K, MsgFoundryVaelen, 0);
  Event_WaitFramesFar(40);
  Story_Walk(A, 216, 160);
  Actor_ArmCallbackFar(A, FACING_SOUTH, 20);
  Sound_PlaySongFar(SE_SETTLE);
  Story_Place(H, 216, 176);
  Actor_SelectAnimationFar(Actor_GetByIdFar(H), 1); /* its flame moves */
  Event_WaitFramesFar(50);
  Story_Speak(A, MsgFoundryOpen, 0);
  Story_Walk(A, 240, 124);
  Actor_ArmCallbackFar(A, FACING_WEST, 60);
  Story_Speak(V, MsgFireCold, 0);
  Actor_ArmCallbackFar(A, FACING_SOUTHWEST, 20);
  Story_Speak(A, MsgFireRunning, 0);
  Actor_ArmCallbackFar(A, FACING_WEST, 0);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_FOUNDRY_WON);
  Event_EndFar();
}
#undef K
#undef A
#undef H
