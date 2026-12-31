/* The Obsidian Expanse (docs/obsidian-story.md; lines approved by the author, 30 December 2026). Cinderpost: the woman who cooks, and Kaelen with her little
 * sister at the mouth of the mine. */
#define C ACTOR_CINDER_COOK
#define E ACTOR_CINDER_KAELEN
#define B ACTOR_CINDER_EBBA
void Cinder_EatFirst(void) {
  static const s16 byTheFire[3][2] = {{324, 432}, {350, 422}, {346, 392}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 330, 408);
  Lamp_Friends(byTheFire, C);
  Actor_SetAngleTowardFar(I, C, 0);
  Actor_SetAngleTowardFar(C, I, 20);
  Story_Speak(C, MsgCinderCookEat, 0);
  Story_Speak(G, MsgCinderGaretDig, 0);
  Actor_SetAngleTowardFar(C, G, 10);
  Story_Speak(C, MsgCinderCookAnyway, 0);
  Event_WaitFramesFar(60);
  Sound_PlaySongFar(SE_RECOVERY);
  Party_RestoreHpPpFar(1);
  Event_WaitFramesFar(60);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_CINDER_COOK);
  Event_EndFar();
}
void Cinder_TalkToCook(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(C, I, 6);
  if (Story_Ask(C, GameFlag_GetFar(FLAG_CINDER_MINE) ? MsgCinderCookBelow : MsgCinderCookMore)) {
    Event_WaitFramesFar(20);
    Sound_PlaySongFar(SE_RECOVERY);
    Party_RestoreHpPpFar(1);
    Event_WaitFramesFar(40);
  }
  Event_EndFar();
}
void Cinder_GetOut(void) {
  static const s16 beforeThem[3][2] = {{324, 226}, {376, 230}, {350, 248}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 350, 222);
  Lamp_Friends(beforeThem, E);
  Actor_ArmCallbackFar(I, FACING_NORTH, 20);
  Story_Speak(B, MsgCinderEbbaDown, 0);
  Story_Speak(E, MsgCinderKaelenFour, 0);
  Actor_SetAngleTowardFar(E, M, 0);
  Actor_SetAngleTowardFar(B, M, 0);
  Story_Speak(M, MsgCinderMiaAsleep, 0);
  Event_WaitFramesFar(20);
  Story_Speak(E, MsgCinderKaelenCarried, 0);
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(E, I, 0);
  Actor_SetAngleTowardFar(B, I, 0);
  Story_Speak(I, MsgCinderIsaacSix, 0);
  Event_WaitFramesFar(30);
  Story_Speak(E, MsgCinderKaelenNotTrue, 0);
  Actor_SetAngleTowardFar(E, V, 10);
  Story_Speak(V, MsgCinderIvanTold, 0);
  Actor_SetAngleTowardFar(B, E, 50); /* Ebba looks at her */
  Actor_SetAngleTowardFar(E, B, 40);
  Actor_SetAngleTowardFar(E, I, 20);
  Story_Speak(E, MsgCinderKaelenOut, 0);
  Actor_ResetAndSetPositionInMode2Far(E, 352, 172);
  Actor_WaitForMoveByIdFar(E);
  Story_Walk(E, 352, 150);
  Story_Place(E, -64, -64);
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(B, I, 50); /* and then goes after her */
  Story_Walk(B, 352, 172);
  Story_Walk(B, 352, 150);
  Story_Place(B, -64, -64);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_CINDER_MINE);
  Event_EndFar();
}
#undef C
#undef E
#undef B
