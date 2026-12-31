/* Vaelen at Duskwatch, the first time she is seen (docs/namaris-story.md, part eight; lines approved by the author, 30 December 2026). Kaelen is sent on
 * before the number is said: she thinks that everybody will be taken up. */
#define L ACTOR_DUSK_VAELEN
#define E ACTOR_DUSK_KAELEN
#define S ACTOR_DUSK_MAELIS
#define Y ACTOR_DUSK_VEYRA
#define K ACTOR_DUSK_MAKARIA
static const s16 sBesideMakaria[3][2] = {{384, 340}, {372, 364}, {400, 356}}; /* Garet, Ivan, Mia */
static void Dusk_AllLookAt(s32 who) {
  Actor_SetAngleTowardFar(G, who, 0);
  Actor_SetAngleTowardFar(V, who, 0);
  Actor_SetAngleTowardFar(M, who, 0);
  Actor_SetAngleTowardFar(K, who, 0);
  Actor_SetAngleTowardFar(I, who, 10);
}
/* The room begins and ends the event, and the fight. */
void Dusk_VaelenComes(void) {
  GameFlag_SetFar(FLAG_VAELEN_CAME);
  Story_Walk(I, 356, 350);
  Lamp_Friends(sBesideMakaria, K);
  Actor_ArmCallbackFar(I, FACING_SOUTH, 0);
  /* Whoever stands by the gate gets out of her way. */
  Actor_ResetAndSetPositionInMode2Far(ACTOR_DUSK_GUARD, 216, 350);
  Actor_ResetAndSetPositionInMode2Far(ACTOR_DUSK_MAN, 200, 336);
  Story_Place(L, 352, 452);
  Story_Place(E, 336, 464);
  Story_Place(S, 368, 472);
  Actor_ResetAndSetPositionInMode2Far(E, 340, 396);
  Actor_ResetAndSetPositionInMode2Far(S, 344, 404);
  Story_Walk(L, 344, 384);
  Actor_ResetAndSetPositionInMode2Far(E, 280, 332);
  Actor_ResetAndSetPositionInMode2Far(S, 262, 350);
  Story_Walk(L, 308, 346);
  Actor_WaitForMoveByIdFar(E);
  Actor_WaitForMoveByIdFar(S);
  Actor_ArmCallbackFar(ACTOR_DUSK_GUARD, FACING_EAST, 0);
  Actor_ArmCallbackFar(ACTOR_DUSK_MAN, FACING_EAST, 0);
  Dusk_AllLookAt(L);
  Actor_SetAngleTowardFar(S, I, 0);
  Actor_SetAngleTowardFar(L, E, 0);
  Actor_SetAngleTowardFar(E, L, 30);
  Story_Speak(E, MsgVaelenKaelenNine, 0);
  Story_Speak(L, MsgVaelenFive, 0);
  Event_WaitFramesFar(20);
  Story_Speak(E, MsgVaelenKaelenInFive, 0);
  Story_Speak(M, MsgVaelenMiaWhat, 0);
  Actor_SetAngleTowardFar(E, M, 20);
  Story_Speak(E, MsgVaelenKaelenUp, 0);
  Actor_SetAngleTowardFar(E, L, 0);
  Story_Speak(L, MsgVaelenGoOn, 0);
  Actor_SetAngleTowardFar(E, I, 40); /* she takes her leave of them too */
  Story_Walk(E, 326, 368);
  Story_Walk(E, 348, 400);
  Story_Walk(E, 352, 456);
  Story_Place(E, -64, -64);
  Event_WaitFramesFar(30);
  Actor_SetAngleTowardFar(L, K, 0);
  Actor_SetAngleTowardFar(K, L, 20);
  Story_Speak(K, MsgVaelenMakariaTold, 0);
  Story_Speak(L, MsgVaelenCareOfThem, 0);
  Event_WaitFramesFar(80);
  /* Veyra, who has followed Maelis here. */
  Story_Place(Y, 352, 456);
  Story_Walk(Y, 348, 400);
  Story_Walk(Y, 328, 368);
  Actor_SetAngleTowardFar(Y, L, 0);
  Dusk_AllLookAt(Y);
  Actor_SetAngleTowardFar(S, Y, 0);
  Actor_SetAngleTowardFar(L, Y, 20);
  Story_Speak(Y, MsgVaelenVeyraName, 0);
  Story_Speak(L, MsgVaelenNeverKing, 0);
  Event_WaitFramesFar(40);
  Story_Speak(Y, MsgVaelenVeyraBowed, 0);
  Event_WaitFramesFar(40);
  Actor_SetAngleTowardFar(L, I, 0);
  Dusk_AllLookAt(L);
  Event_WaitFramesFar(10);
  Story_Speak(L, MsgVaelenSixPlaces, 0);
  Story_Speak(G, MsgVaelenGaretSix, 0);
  Actor_SetAngleTowardFar(L, G, 20);
  Story_Speak(L, MsgVaelenHarder, 0);
  Actor_ArmCallbackFar(I, FACING_NORTH, 40); /* at the names */
  Actor_SetAngleTowardFar(I, L, 20);
  Story_Speak(I, MsgVaelenIsaacGive, 0);
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(L, S, 0);
  Actor_SetAngleTowardFar(S, L, 30);
  Story_Walk(L, 298, 350);
  Actor_SetAngleTowardFar(L, S, 0);
  Sound_PlaySongFar(SE_MENU_CONFIRM); /* she takes her card */
  Event_WaitFramesFar(50);
  Story_Speak(S, MsgVaelenMaelisMine, 0);
  Story_Speak(L, MsgVaelenStopThem, 0);
  Story_Walk(L, 330, 372);
  Story_Walk(L, 352, 404);
  Story_Walk(L, 352, 456);
  Story_Place(L, -64, -64);
  Event_WaitFramesFar(40);
  Story_Walk(S, 308, 344);
  Actor_SetAngleTowardFar(S, I, 0);
  Dusk_AllLookAt(S);
  Story_Speak(I, MsgVaelenIsaacDont, 0);
  Story_Speak(S, MsgVaelenMaelisNothing, 0);
  Story_Walk(Y, 288, 350);
  Actor_SetAngleTowardFar(Y, I, 10);
  Actor_SetAngleTowardFar(G, Y, 10);
  Story_Speak(G, MsgVaelenGaretYou, 0);
  Actor_SetAngleTowardFar(Y, G, 20);
  Story_Speak(Y, MsgVaelenVeyraAlone, 0);
  Event_WaitFramesFar(20);
}
void Dusk_TheyGoHome(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_MAELIS_PENDING);
  Lamp_Friends(sBesideMakaria, S);
  Actor_SetAngleTowardFar(I, S, 0);
  Actor_ArmCallbackFar(S, FACING_SOUTH, 0);
  Actor_SetAngleTowardFar(Y, S, 50);
  Story_Speak(S, MsgVaelenMaelisKnew, 0);
  Story_Speak(Y, MsgVaelenVeyraWhy, 0);
  Actor_SetAngleTowardFar(S, Y, 30);
  Story_Speak(S, MsgVaelenMaelisBuried, 0);
  Event_WaitFramesFar(60);
  Story_Speak(Y, MsgVaelenVeyraHome, 0);
  Story_Speak(S, MsgVaelenMaelisWith, 0);
  Story_Speak(Y, MsgVaelenVeyraYes, 0);
  Event_WaitFramesFar(30);
  Story_Walk(Y, 336, 380);
  Actor_SetAngleTowardFar(Y, S, 20);
  Actor_ResetAndSetPositionInMode2Far(S, 324, 364);
  Actor_WaitForMoveByIdFar(S);
  Actor_ResetAndSetPositionInMode2Far(Y, 352, 404);
  Actor_WaitForMoveByIdFar(Y);
  Actor_ResetAndSetPositionInMode2Far(S, 344, 400);
  Story_Walk(Y, 352, 464);
  Story_Walk(S, 352, 464);
  Story_Place(Y, -64, -64);
  Story_Place(S, -64, -64);
  Event_WaitFramesFar(40);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_MAELIS_WON);
  Event_EndFar();
}
#undef L
#undef E
#undef S
#undef Y
#undef K
