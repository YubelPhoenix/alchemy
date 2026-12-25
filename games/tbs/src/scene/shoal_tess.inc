/* The lamp woman's hut (docs/nereth-places-and-story.md, "Azuki" there, now
 * Lethe). A girl who calls herself Tess is hidden by a family; she is one of
 * Vaelen's own and has them taken. Nobody says who she is before Namaris. */
#define LAMP_HUT_ROW 504

static void PutAway(s32 actor) { Actor_SetPosition(actor, PIXELS(-64), PIXELS(-64)); }
static void Shoal_Fade(s32 dark) {
  PaletteFade_SetTarget(dark ? RGB(0, 0, 0) : PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolation(30);
  Event_WaitFrames(34);
}
static void Shoal_TessHides(void) {
  s32 yes;
  Event_Start();
  Actor_SetPosition(SHOAL_TESS, PIXELS(680), PIXELS(552));
  Actor_SetSpeed(SHOAL_TESS, PIXELS(1), PIXELS(1) / 2);
  Actor_SetSpeed(SHOAL_BOY, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkTo(ACTOR_PARTY_LEADER, 616, LAMP_HUT_ROW);
  Actor_WalkToAndWait(SHOAL_TESS, 672, 528);
  Actor_FaceActor(SHOAL_WOMAN, SHOAL_TESS, 0);
  Actor_FaceActor(ACTOR_PARTY_LEADER, SHOAL_TESS, 0);
  Actor_FaceActor(SHOAL_TESS, ACTOR_PARTY_LEADER, 20);
  Say(SHOAL_TESS, MsgTessPlease);
  PartySay(ACTOR_GARET, MsgTessGaret);
  Say(SHOAL_TESS, MsgTessSoldiers);
  PartySay(ACTOR_MIA, MsgTessMia);
  Event_WaitFrames(20);
  Event_SetMessageId(MsgTessAsk);
  Event_OpenMessage(SHOAL_TESS, 0);
  yes = Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0;
  if (yes) {
    GameFlag_Set(FLAG_SHOAL_TESS_ASKED);
    Actor_FaceActor(ACTOR_PARTY_LEADER, SHOAL_WOMAN, 10);
    Actor_FaceActor(SHOAL_WOMAN, ACTOR_PARTY_LEADER, 10);
    PartySay(ACTOR_PARTY_LEADER, MsgTessIsaac);
  } else {
    Actor_FaceActor(SHOAL_WOMAN, ACTOR_PARTY_LEADER, 10);
    Say(SHOAL_WOMAN, MsgTessWomanNo);
  }
  Event_WaitFrames(20);
  Say(SHOAL_WOMAN, MsgTessWomanRoom);
  Actor_FaceActor(SHOAL_WOMAN, SHOAL_TESS, 10);
  Event_WaitFrames(50);
  Say(SHOAL_WOMAN, MsgTessWomanRug);
  /* Pim has come up to see who it is. */
  Actor_SetPosition(SHOAL_BOY, PIXELS(552), PIXELS(568));
  Actor_WalkToAndWait(SHOAL_BOY, 568, 536);
  Actor_WalkToAndWait(SHOAL_BOY, 584, 520);
  Actor_FaceActor(ACTOR_PARTY_LEADER, SHOAL_BOY, 0);
  Actor_FaceActor(SHOAL_TESS, SHOAL_BOY, 20);
  Say(SHOAL_BOY, MsgTessPimAsks);
  Say(SHOAL_TESS, MsgTessName);
  Say(SHOAL_BOY, MsgTessPim);
  Event_WaitFrames(40);
  Say(SHOAL_TESS, MsgTessRemember);
  Event_WaitFrames(20);
  Shoal_Fade(1);
  GameFlag_Set(FLAG_SHOAL_TESS_MET);
  PutAway(SHOAL_TESS);
  Actor_SetPosition(SHOAL_BOY, PIXELS(392), PIXELS(600));
  Actor_FaceDirection(SHOAL_BOY, FACING_SOUTH, 0);
  Actor_FaceDirection(SHOAL_WOMAN, FACING_EAST, 0);
  Shoal_Fade(0);
  Event_End();
}
/* Back from the Trench. */
static void Shoal_Notice(void) {
  Event_Start();
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 616, LAMP_HUT_ROW);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 30);
  FieldMessage_Show(MsgTakenNotice, 1);
  Event_WaitFrames(40);
  Actor_SetSpeed(SHOAL_CART_MAN, PIXELS(1), PIXELS(1) / 2);
  Actor_WalkToAndWait(SHOAL_CART_MAN, 568, 536);
  Actor_WalkToAndWait(SHOAL_CART_MAN, 584, 520);
  Actor_FaceActor(ACTOR_PARTY_LEADER, SHOAL_CART_MAN, 10);
  Say(SHOAL_CART_MAN, MsgTakenCart);
  PartySay(ACTOR_GARET, MsgTakenGaret);
  Event_WaitFrames(30);
  Actor_FaceDirection(SHOAL_CART_MAN, FACING_SOUTH, 20);
  Say(SHOAL_CART_MAN, MsgTakenEating);
  Event_WaitFrames(60);
  PartySay(ACTOR_IVAN, GameFlag_Get(FLAG_SHOAL_TESS_READ) ? MsgTakenIvanHeard : MsgTakenIvanNot);
  Event_WaitFrames(30);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 20);
  PartySay(ACTOR_PARTY_LEADER, GameFlag_Get(FLAG_SHOAL_TESS_ASKED) ? MsgTakenIsaac : MsgTakenIsaacNot);
  Event_WaitFrames(40);
  GameFlag_Set(FLAG_SHOAL_TAKEN_SEEN);
  Actor_WalkToAndWait(SHOAL_CART_MAN, 568, 536);
  Actor_WalkToAndWait(SHOAL_CART_MAN, 536, 552);
  Actor_FaceDirection(SHOAL_CART_MAN, FACING_WEST, 0);
  Event_End();
}
static void Hut_TalkTess(void) {
  Event_Start();
  Actor_FaceActor(HUT_TESS, ACTOR_PARTY_LEADER, 4);
  Say(HUT_TESS, MsgTessAsked);
  PartySay(ACTOR_PARTY_LEADER, MsgTessIsaacNo);
  Event_WaitFrames(20);
  Say(HUT_TESS, MsgTessGood);
  Event_End();
}
static void Hut_ReadTess(void) {
  Event_Start();
  GameFlag_Set(FLAG_SHOAL_TESS_READ);
  Say(HUT_TESS, MsgTessMind);
  Event_End();
}
static void Hut_TableLaid(void) {
  Event_Start();
  Event_WaitFrames(20);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 392, 392);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_EAST, 30);
  FieldMessage_Show(MsgTakenTable, 1);
  Event_WaitFrames(50);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 376, 408);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 344, 408);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 30);
  FieldMessage_Show(MsgTakenDoll, 1);
  Event_WaitFrames(40);
  PartySay(ACTOR_MIA, MsgTakenMia);
  Event_WaitFrames(30);
  PartySay(ACTOR_PARTY_LEADER, MsgTakenIsaacDoll);
  GameFlag_Set(FLAG_SHOAL_DOLL);
  Event_End();
}
static void Shoal_TessTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (SCENE_IS(ShoalMarketRooms)) {
    if (leader->x.fixed > PIXELS(300) && leader->z.fixed > PIXELS(368) && GameFlag_Get(FLAG_SHOAL_TAKEN) && !GameFlag_Get(FLAG_SHOAL_DOLL)) gFieldWork->raisedTrigger = HUT_TABLE_LAID;
    return;
  }
  if (leader->x.fixed < PIXELS(552) || leader->x.fixed > PIXELS(688) || leader->z.fixed < PIXELS(496) || leader->z.fixed > PIXELS(528)) return;
  if (!GameFlag_Get(FLAG_SHOAL_TESS_MET)) gFieldWork->raisedTrigger = SHOAL_TESS_HIDES;
  else if (GameFlag_Get(FLAG_SHOAL_TAKEN) && !GameFlag_Get(FLAG_SHOAL_TAKEN_SEEN)) gFieldWork->raisedTrigger = SHOAL_NOTICE;
}
/* The soldiers come while the party is down in the Trench, and never while Sarah is at the market: she would have stopped them. */
static void Shoal_TessInitialize(s32 sarahIsHere) {
  if (gSaveBlock.entrance == 1 && GameFlag_Get(FLAG_SHOAL_TESS_MET) && GameFlag_Get(FLAG_TRENCH_MOTH_WON) && !sarahIsHere) GameFlag_Set(FLAG_SHOAL_TAKEN);
  if (GameFlag_Get(FLAG_SHOAL_TAKEN)) {
    PutAway(SHOAL_WOMAN);
    PutAway(SHOAL_BOY);
  }
  if (!GameFlag_Get(FLAG_SHOAL_TAKEN_SEEN)) Task_Add(Shoal_TessTask, TASK_PASS_FRAME - 11);
}
static void Hut_TessInitialize(void) {
  if (!GameFlag_Get(FLAG_SHOAL_TESS_MET) || GameFlag_Get(FLAG_SHOAL_TAKEN)) PutAway(HUT_TESS);
  if (GameFlag_Get(FLAG_SHOAL_TAKEN) && !GameFlag_Get(FLAG_SHOAL_DOLL)) Task_Add(Shoal_TessTask, TASK_PASS_FRAME - 11);
}
