/* The Price of Freedom: symbolic native interior candidate.
 * Do not enable until flags and message contexts are allocated on synchronized
 * main and the west guard stage has been integrated. No numeric IDs here. */
static s32 RockRooms_ReliefState(void) {
  s32 a, b, d;
  if (!GameFlag_Get(FLAG_DODONPA_LOCKED_UP) ||
      !GameFlag_Get(FLAG_HAMMET_BACK_HOME_SEEN)) return -1;
  a = GameFlag_Get(FLAG_WEYARD_LUNPA_RELIEF_REQUEST) != 0;
  b = GameFlag_Get(FLAG_WEYARD_LUNPA_RELIEF_READ) != 0;
  d = GameFlag_Get(FLAG_WEYARD_LUNPA_RELIEF_RELEASED) != 0;
  if ((b && !a) || (d && !b)) return -1;
  return a + b + d;
}
static void RockRooms_ReliefSay(s32 actor, s32 msg) {
  Event_SetMessageId(msg);
  Event_ShowMessageAndWait(actor, 0);
}
static void RockRooms_ReliefChef(void) {
  s32 state = RockRooms_ReliefState();
  Event_Start();
  if (state < 0)
    RockRooms_ReliefSay(ACTOR_CHEF, MsgLunpaInteriorsChefReopened);
  else if (state == 3)
    RockRooms_ReliefSay(ACTOR_CHEF, MsgWeyardLunpaReliefChefAfter);
  else if (state > 0)
    RockRooms_ReliefSay(ACTOR_CHEF, MsgWeyardLunpaReliefChefReminder);
  else {
    RockRooms_ReliefSay(ACTOR_CHEF, MsgWeyardLunpaReliefChefOffer);
    Event_SetMessageId(MsgWeyardLunpaReliefChefChoice);
    Event_OpenMessage(ACTOR_CHEF, 0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
      RockRooms_ReliefSay(ACTOR_CHEF, MsgWeyardLunpaReliefChefAccept);
      GameFlag_Set(FLAG_WEYARD_LUNPA_RELIEF_REQUEST);
    } else
      RockRooms_ReliefSay(ACTOR_CHEF, MsgWeyardLunpaReliefChefDecline);
  }
  Event_End();
}
static void RockRooms_ReliefLedger(void) {
  s32 state = RockRooms_ReliefState();
  if (gSaveBlock.entrance != ROOM_CRATE_ROOM || state < 1) return;
  Event_Start();
  FieldMessage_Show(state == 1 ? MsgWeyardLunpaReliefRecordFound :
      MsgWeyardLunpaReliefRecordAgain, 1);
  if (state == 1) GameFlag_Set(FLAG_WEYARD_LUNPA_RELIEF_READ);
  Event_End();
}
