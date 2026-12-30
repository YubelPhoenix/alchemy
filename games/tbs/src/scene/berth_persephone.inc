/* Persephone, first seen (docs/nereth-places-and-story.md, "Persephone"; lines approved 30 December 2026). The party has come up out of the
 * Trench and starts down the path; she rises out of the hole beside them. She breeds the monsters. She doesn't fight, and she says no name. */
/* Over the hole she is behind its edge, so she is seen only as she comes up over it; then she drifts in to the path. */
#define PERSEPHONE_Z 344
static void Berth_PersephoneAt(s32 x, s32 height) {
  struct Actor *she = Actor_GetById(BERTH_PERSEPHONE);
  she->x.fixed = PIXELS(x);
  she->z.fixed = PIXELS(PERSEPHONE_Z);
  she->y.fixed = PIXELS(height);
}
static s32 Berth_PersephoneWaits(void) {
  return GameFlag_Get(FLAG_TRENCH_MOTH_WON) && !GameFlag_Get(FLAG_PERSEPHONE_MET) && !GameFlag_Get(FLAG_BERTH_VEYRA_PENDING);
}
static void Berth_PersephoneTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (leader->x.fixed >= PIXELS(728) && leader->x.fixed < PIXELS(784) && leader->z.fixed >= PIXELS(312) && leader->z.fixed < PIXELS(372)) {
    gFieldWork->raisedTrigger = BERTH_PERSEPHONE_COMES;
    Task_Remove(Berth_PersephoneTask);
  }
}
static void Berth_PersephoneComes(void) {
  s32 y;
  Event_Start();
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 740, 344);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_EAST, 10);
  Actor_GetById(BERTH_PERSEPHONE)->motionFlags = 0; /* she hangs in the air */
  Actor_FaceDirection(BERTH_PERSEPHONE, FACING_WEST, 0);
  for (y = 0; y <= 64; y += 2) {
    Berth_PersephoneAt(812, y);
    Event_WaitFrames(1);
  }
  for (y = 0; y <= 40; y++) {
    Berth_PersephoneAt(812 - y, 64 - y * 13 / 10);
    Event_WaitFrames(1);
  }
  Event_WaitFrames(30);
  Say(BERTH_PERSEPHONE, MsgPersephoneOneOfMine);
  PartySay(ACTOR_GARET, MsgPersephoneGaretEating);
  Say(BERTH_PERSEPHONE, MsgPersephoneFeed);
  Event_WaitFrames(30);
  PartySay(ACTOR_MIA, MsgPersephoneMiaWhere);
  Say(BERTH_PERSEPHONE, MsgPersephoneWoman);
  PartySay(ACTOR_PARTY_LEADER, MsgPersephoneIsaacWho);
  Say(BERTH_PERSEPHONE, MsgPersephoneAskHer);
  PartySay(ACTOR_IVAN, MsgPersephoneIvanCount);
  Event_WaitFrames(20);
  Say(BERTH_PERSEPHONE, MsgPersephoneKeepCount);
  for (y = 12; y <= 176; y += 4) {
    Berth_PersephoneAt(772 + y / 8, y);
    Event_WaitFrames(1);
  }
  PutAway(BERTH_PERSEPHONE);
  GameFlag_Set(FLAG_PERSEPHONE_MET);
  Event_WaitFrames(40);
  Event_End();
}
