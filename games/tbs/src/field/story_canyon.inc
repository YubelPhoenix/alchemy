/* Isaac keeps his word to the woman in the warm room, and Ropewalk Canyon, where Keres has cut the bridges (docs/namaris-story.md; the lines approved by the author,
 * 29 December 2026, 22:50). */
#define W ACTOR_WARM_WOMAN
static void Dusk_TheCoatFits(void);
void Dusk_TalkToWoman(void) {
  static const s16 inTheRoom[3][2] = {{136, 124}, {144, 144}, {80, 142}};
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_FIRE_BACK) && GameFlag_GetFar(FLAG_SOLACE_TOLD) && GameFlag_GetFar(FLAG_DUSK_PIM) && !GameFlag_GetFar(FLAG_FIRE_COAT)) {
    Dusk_TheCoatFits();
    Event_EndFar();
    return;
  }
  if (!GameFlag_GetFar(FLAG_SOLACE_WON) || GameFlag_GetFar(FLAG_SOLACE_TOLD)) {
    Actor_SetAngleTowardFar(W, I, 10);
    Story_Speak(W, GameFlag_GetFar(FLAG_FIRE_COAT) ? MsgFireHimToo : GameFlag_GetFar(FLAG_SOLACE_TOLD) ? MsgTellGave : MsgDuskWomanAfter, 0);
    Event_EndFar();
    return;
  }
  Story_Walk(I, 112, 136);
  Lamp_Friends(inTheRoom, W);
  Actor_SetAngleTowardFar(I, W, 0);
  Actor_SetAngleTowardFar(W, I, 30);
  Story_Speak(I, MsgTellFound, 0);
  Story_Speak(W, MsgTellEating, 0);
  Event_WaitFramesFar(50);
  Story_Speak(I, MsgTellNobody, 0);
  Event_WaitFramesFar(30);
  Actor_ArmCallbackFar(W, FACING_NORTHEAST, 80); /* at his coat */
  Actor_SetAngleTowardFar(W, M, 20);
  Story_Speak(W, MsgTellColor, 0);
  Story_Speak(M, MsgTellRed, 0);
  Event_WaitFramesFar(40);
  Story_Speak(W, MsgTellGave, 0);
  Event_WaitFramesFar(60);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_SOLACE_TOLD);
  Event_EndFar();
}
#undef W
#define K ACTOR_CANYON_KERES
#define N ACTOR_CANYON_MELINOE
static const s16 sAcrossFromHer[3][2] = {{330, 112}, {430, 112}, {356, 124}}; /* Garet, Ivan, Mia */
void Canyon_BridgeClosed(void) {
  Event_StartFar();
  Story_Walk(I, 384, 116);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Lamp_Friends(sAcrossFromHer, K);
  Actor_SetAngleTowardFar(K, I, 0);
  Actor_SetAngleTowardFar(N, I, 10);
  Story_Speak(K, MsgCanyonClosed, 0);
  Story_Speak(I, MsgCanyonWhen, 0);
  Story_Speak(K, MsgCanyonBusy, 0);
  Event_WaitFramesFar(30);
  Actor_SetAngleTowardFar(N, K, 20);
  Story_Speak(N, MsgCanyonEleven, 0);
  Actor_SetAngleTowardFar(K, N, 30);
  Story_Speak(K, MsgCanyonNotTold, 0);
  Story_Speak(V, MsgCanyonEmpty, 0);
  Actor_SetAngleTowardFar(K, V, 20);
  Story_Speak(K, MsgCanyonFriend, 0);
  Story_Speak(G, MsgCanyonRedHair, 0);
  Actor_SetAngleTowardFar(K, G, 50);
  Story_Speak(K, MsgCanyonHow, 0);
  Story_Speak(M, MsgCanyonKilled, 0);
  Actor_SetAngleTowardFar(N, M, 0);
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(K, I, 0);
  Story_Speak(K, MsgCanyonShutUp, 0);
  Event_WaitFramesFar(10);
}
void Canyon_Counted(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_CANYON_PENDING);
  Lamp_Friends(sAcrossFromHer, K);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_ArmCallbackFar(K, FACING_WEST, 0); /* not at them */
  Actor_SetAngleTowardFar(N, K, 40);
  Story_Speak(K, MsgCanyonCounted, 0);
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(N, I, 20);
  Story_Speak(N, MsgCanyonMakaria, 0);
  Story_Speak(I, MsgCanyonTell, 0);
  Actor_SetAngleTowardFar(K, I, 30);
  Story_Speak(K, MsgCanyonGoOn, 0);
  Story_Walk(N, 456, 84); /* out of the way */
  Story_Walk(K, 432, 92);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 0);
  Actor_SetAngleTowardFar(N, K, 0);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_CANYON_WON);
  Event_EndFar();
}
#undef K
#undef N
