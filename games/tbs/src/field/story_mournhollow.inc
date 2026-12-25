/* The Wraith after the Rift (docs/ashfall-returning-rift-figures.md; lines approved by the author, 25 December 2026): she did not die. She stands before the
 * stone in Mournhollow, where nobody lives, until Ivan speaks to her once. For those who beat her and have been told whose daughter she is. */
#define W ACTOR_MOURN_WRAITH
static const s16 sAtTheStone[3][2] = {{396, 422}, {346, 408}, {334, 428}}; /* Garet, Ivan, Mia */
/* Her shoulders: a pixel each way, for as long as nobody says anything. */
static void Mourn_Shakes(s32 times) {
  while (times--) {
    Story_Place(W, 369, 380);
    Event_WaitFramesFar(3);
    Story_Place(W, 368, 380);
    Event_WaitFramesFar(3);
  }
}
void Mourn_Enter(void) {
  if (GameFlag_GetFar(FLAG_DARK_RIFT_KARIS_BEATEN) && GameFlag_GetFar(FLAG_NERETH_GATE_TOLD)) return;
  Story_Place(W, 8, 8);
}
void Mourn_TalkToWraith(void) {
  Event_StartFar();
  if (Actor_GetByIdFar(I)->z.part.pixel < 376) Story_Walk(I, 398, 392); /* spoken to from beside the stone: round her, not through her */
  Story_Walk(I, 368, 416);
  FieldCamera_SetSpeedParametersFar(Q16_ONE * 2, Q16_ONE / 4);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(368), -1, PIXELS(410), 1); /* clear of the boxes */
  FieldCamera_WaitForArrivalFar();
  Lamp_Friends(sAtTheStone, W);
  Actor_SetAngleTowardFar(I, W, 30);
  Story_Speak(V, MsgMournIvanAlive, 0);
  Event_WaitFramesFar(30);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 30); /* only now does she turn round */
  Story_Speak(W, MsgMournWraithToo, 0);
  Story_Walk(V, 350, 398);
  Actor_SetAngleTowardFar(V, W, 0);
  Actor_SetAngleTowardFar(W, V, 10);
  Story_Speak(V, MsgMournIvanHurt, 0);
  Actor_ArmCallbackFar(W, FACING_EAST, 10);
  Story_Speak(W, MsgMournWraithDont, 0);
  Story_Walk(V, 346, 408);
  Actor_SetAngleTowardFar(V, W, 20);
  Story_Speak(I, MsgMournIsaacGo, 0);
  Actor_SetAngleTowardFar(W, I, 30);
  Story_Speak(W, MsgMournWraithNo, 0);
  Story_Say(M, W, MsgMournMiaCome);
  Actor_SetAngleTowardFar(W, V, 30);
  Story_Speak(W, MsgMournWraithHim, 0);
  Event_WaitFramesFar(30);
  Story_Speak(V, MsgMournIvanDaughter, 0);
  Actor_ArmCallbackFar(W, FACING_NORTH, 40);
  Mourn_Shakes(12);
  Story_Speak(W, MsgMournWraithTalk, 0);
  Event_WaitFramesFar(20);
  /* Past them all and up the steps, without looking back; out of sight, she is gone. */
  Actor_SetSpeedParametersFar(W, Q16_ONE, Q16_ONE / 4);
  Story_Walk(W, 402, 380);
  Actor_SetAngleTowardFar(V, W, 0);
  Story_Walk(W, 416, 358);
  /* She stops, and does not turn round: she never gives him her name, here or anywhere (the author). */
  Story_Speak(V, MsgMournIvanName, 0);
  Event_WaitFramesFar(70);
  Story_Walk(W, 430, 322);
  Story_Walk(W, 432, 296);
  Story_Place(W, 8, 8);
  Event_WaitFramesFar(50);
  Story_Say(G, V, MsgMournGaretTalked);
  Actor_ArmCallbackFar(V, FACING_NORTHEAST, 40);
  Story_Speak(V, MsgMournIvanHands, 0);
  Event_WaitFramesFar(40);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_MOURN_WRAITH_MET);
  Event_EndFar();
}
#undef W
