/* The violet forest (docs/namaris-story.md; the lines approved by the author, 29 December 2026). Lethe says she will count to twenty, looks for the party
 * between the trees, and is waiting where they come out. */
#define L ACTOR_VIOLET_LETHE
void Violet_ItsMe(void) {
  static const s16 behind[3][2] = {{516, 902}, {572, 902}, {544, 920}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 544, 886);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Lamp_Friends(behind, L);
  Story_Place(L, 552, 776);
  Story_Walk(L, 544, 848);
  Actor_ArmCallbackFar(L, FACING_SOUTH, 10);
  Story_Speak(L, MsgVioletTess, 0);
  Story_Speak(G, MsgVioletGaretStay, 0);
  Story_Speak(V, MsgVioletIvanAte, 0);
  Actor_SetAngleTowardFar(L, V, 20);
  Story_Speak(L, MsgVioletBlanket, 0);
  Event_WaitFramesFar(50);
  Story_Speak(L, MsgVioletNo, 0);
  Event_WaitFramesFar(20);
  Story_Speak(M, MsgVioletMiaPim, 0);
  Actor_SetAngleTowardFar(L, M, 20);
  Story_Speak(L, MsgVioletFind, 0);
  Story_Speak(I, MsgVioletIsaacWay, 0);
  Actor_SetAngleTowardFar(L, I, 30);
  Story_Speak(L, MsgVioletCount, 0);
  Story_Walk(L, 552, 776); /* back in among the trees */
  Story_Place(L, -64, -64);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_VIOLET_COUNTING);
  Event_EndFar();
}
/* She has seen them: they run back to where they last stood in the open. */
void Violet_Found(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(L, I, 0);
  Sound_PlaySongFar(SE_MENU_CANCEL);
  FieldEffect_SpawnAttachedFar(L, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  FieldEffect_SpawnAttachedFar(I, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0); /* leaves may be hiding hers */
  Actor_SetAngleTowardFar(I, L, 0);
  Event_WaitFramesFar(46);
}
static const s16 sWhereSheWaits[3][2] = {{484, 140}, {548, 140}, {532, 114}};
void Violet_NotRunning(void) {
  Event_StartFar();
  Story_Walk(I, 512, 152);
  Lamp_Friends(sWhereSheWaits, L);
  Story_Place(L, 512, 280);
  Actor_ArmCallbackFar(I, FACING_SOUTH, 0);
  Story_Walk(L, 512, 192);
  Actor_ArmCallbackFar(L, FACING_NORTH, 30);
  Story_Speak(I, MsgVioletIsaacNot, 0);
  Event_WaitFramesFar(20);
}
void Violet_Won(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_VIOLET_PENDING);
  Lamp_Friends(sWhereSheWaits, L);
  Actor_ArmCallbackFar(I, FACING_SOUTH, 0);
  Actor_ArmCallbackFar(L, FACING_NORTH, 30);
  Story_Speak(L, MsgVioletOw, 0);
  Story_Walk(L, 512, 290);
  Story_Place(L, -64, -64);
  Story_Speak(G, MsgVioletGaretAway, 0);
  Actor_SetAngleTowardFar(G, I, 0);
  Actor_SetAngleTowardFar(I, G, 10);
  Story_Speak(I, MsgVioletIsaacLet, 0);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_VIOLET_WON);
  Event_EndFar();
}
#undef L
