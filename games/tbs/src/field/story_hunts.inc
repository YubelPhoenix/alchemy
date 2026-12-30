/* The hunts (docs/battle-rules.md; the author's yes, 29 December 2026). Odda pays for them. Her husband used to do the work, and did not come back from the last.
 * Wheelback: a crab that took a grain cart off the Eldermere road and wears it. The notice and the carter are in Caer Vareth; it lies by the road at Eldermere. */
#define O ACTOR_CAER_ODDA
#define C ACTOR_CAER_CARTER
void Hunt_Notice(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON)) FieldMessage_ShowFar(MsgHuntNoticeDone, 1);
  else {
    FieldMessage_ShowFar(MsgHuntNotice, 1);
    GameFlag_SetFar(FLAG_HUNT_WHEELBACK_TAKEN);
  }
  Event_EndFar();
}
void Hunt_Odda(void) {
  Event_StartFar();
  Story_Turn(I, O);
  if (!GameFlag_GetFar(FLAG_HUNT_ODDA_MET)) {
    Story_Speak(O, MsgHuntOddaFight, 0);
    Story_Speak(I, MsgHuntIsaacYes, 0);
    Story_Speak(O, MsgHuntOddaPay, 0);
    Story_Speak(G, MsgHuntGaretWhy, 0);
    Event_WaitFramesFar(30);
    Story_Speak(O, MsgHuntOddaHusband, 0);
    Event_WaitFramesFar(30);
    Story_Speak(G, MsgHuntGaretSorry, 0);
    GameFlag_SetFar(FLAG_HUNT_ODDA_MET);
  }
  if (!GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON))
    Story_Speak(O, GameFlag_GetFar(FLAG_HUNT_WHEELBACK_TAKEN) ? MsgHuntOddaCarter : MsgHuntOddaBoard, 0);
  else if (!GameFlag_GetFar(FLAG_HUNT_WHEELBACK_PAID)) {
    Story_Speak(O, MsgHuntOddaDead, 0);
    Story_Speak(G, MsgHuntGaretDead, 0);
    Story_Speak(O, MsgHuntOddaAll, 0);
    Story_Speak(M, MsgHuntMiaAll, 0);
    Event_WaitFramesFar(30);
    Story_Speak(O, MsgHuntOddaGood, 0);
    if (PartyInventory_GiveItemFar(ITEM_CRABSHELL_SHIELD, 0) == -1) Story_Speak(O, MsgVeyraFull, 0);
    else {
      Party_AdjustCoinsFar(3000);
      Story_Speak(O, MsgHuntOddaShield, 0);
      GameFlag_SetFar(FLAG_HUNT_WHEELBACK_PAID);
    }
  } else Story_Speak(O, MsgHuntOddaAfter, 0);
  Event_EndFar();
}
void Hunt_Carter(void) {
  Event_StartFar();
  Story_Turn(I, C);
  if (GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON)) Story_Speak(C, MsgHuntCarterAfter, 0);
  else {
    if (!GameFlag_GetFar(FLAG_HUNT_WHEELBACK_CARTER)) {
      Story_Speak(C, MsgHuntCarterCart, 0);
      Story_Speak(G, MsgHuntGaretWearing, 0);
      Event_WaitFramesFar(40);
      Story_Speak(C, MsgHuntCarterBack, 0);
      GameFlag_SetFar(FLAG_HUNT_WHEELBACK_CARTER);
      GameFlag_SetFar(FLAG_HUNT_WHEELBACK_TAKEN);
    }
    Story_Speak(C, MsgHuntCarterWhere, 0);
  }
  Event_EndFar();
}
#undef C
#undef O
/* The room begins and ends the event, and asks for the fight. */
void Hunt_CartOnTheRoad(void) {
  s32 i;
  Actor_SetAngleTowardFar(I, ACTOR_ELDERMERE_CART, 0);
  Story_Speak(V, MsgHuntIvanCart, 0);
  Event_WaitFramesFar(30);
  for (i = 0; i < 3; i++) { /* it is not empty */
    Sound_PlaySongFar(SE_IMPACT);
    Story_Place(ACTOR_ELDERMERE_CART, HUNT_CART_X + 2, HUNT_CART_Z);
    Event_WaitFramesFar(4);
    Story_Place(ACTOR_ELDERMERE_CART, HUNT_CART_X - 2, HUNT_CART_Z);
    Event_WaitFramesFar(4);
    Story_Place(ACTOR_ELDERMERE_CART, HUNT_CART_X, HUNT_CART_Z);
    Event_WaitFramesFar(24);
  }
  Story_Speak(G, MsgHuntGaretMoved, 0);
}
/* On arrival: whether it still lies there, and what is said once it is dead. */
void Hunt_EnterEldermere(void) {
  s32 back = GameFlag_GetFar(FLAG_HUNT_WHEELBACK_PENDING) && !GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION) &&
             gSaveBlock.entrance == ELDERMERE_FROM_HUNT && gSaveBlock.sequenceResult == 1;
  GameFlag_ClearFar(FLAG_HUNT_WHEELBACK_PENDING);
  if (back) {
    GameFlag_SetFar(FLAG_HUNT_WHEELBACK_WON);
    Event_StartFar();
    Event_StartScreenTransitionFar();
    Event_WaitTransitionFramesFar();
    Event_WaitFramesFar(20);
    Story_Speak(G, MsgHuntGaretCart, 0);
    Story_Speak(M, MsgHuntMiaWheel, 0);
    Event_EndFar();
  } else if (GameFlag_GetFar(FLAG_HUNT_WHEELBACK_TAKEN) && !GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON))
    Story_Place(ACTOR_ELDERMERE_CART, HUNT_CART_X, HUNT_CART_Z);
}
