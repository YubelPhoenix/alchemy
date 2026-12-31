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
  if (GameFlag_Get(FLAG_BERTH_VEYRA_PENDING)) return 0;
  /* and once more when every monster is in the book */
  return GameFlag_Get(FLAG_PERSEPHONE_MET) ? GameFlag_Get(FLAG_BOOK_PRIZE + 3) && GameFlag_Get(FLAG_SUN_SEEN) && !GameFlag_Get(FLAG_PERSEPHONE_BEATEN) : GameFlag_Get(FLAG_TRENCH_MOTH_WON);
}
static void Berth_PersephoneTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_PERSEPHONE_PENDING)) {
    gFieldWork->raisedTrigger = BERTH_PERSEPHONE_COMES;
    Task_Remove(Berth_PersephoneTask);
  } else if (leader->x.fixed >= PIXELS(728) && leader->x.fixed < PIXELS(784) && leader->z.fixed >= PIXELS(312) && leader->z.fixed < PIXELS(372)) {
    gFieldWork->raisedTrigger = BERTH_PERSEPHONE_COMES;
    Task_Remove(Berth_PersephoneTask);
  }
}
static void Berth_PersephoneRises(void) {
  s32 y;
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
}
#define BERTH_FROM_PERSEPHONE 12
/* The secret boss (docs/obsidian-story.md; lines approved 30 December 2026): one of everything she made is dead. */
static void Berth_PersephoneFights(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  Sound_PlaySong(MUS_SILENCE);
  Berth_PersephoneRises();
  Event_WaitFrames(60);
  Say(BERTH_PERSEPHONE, MsgPersephoneLast);
  PartySay(ACTOR_GARET, MsgPersephoneGaretCount);
  Event_WaitFrames(40);
  Say(BERTH_PERSEPHONE, MsgPersephoneByHand);
  PartySay(ACTOR_PARTY_LEADER, MsgPersephoneIsaacMany);
  Say(BERTH_PERSEPHONE, MsgPersephoneDontCount);
  Event_WaitFrames(30);
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_PERSEPHONE;
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethTrenchBackdrop;
    gSaveBlock.battleMusic = MUS_NERETH_BOSS;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_PERSEPHONE_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_DeepBerth, BERTH_FROM_PERSEPHONE);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
}
static void Berth_PersephoneFalls(void) {
  s32 y;
  GameFlag_Clear(FLAG_PERSEPHONE_PENDING);
  GameFlag_Set(FLAG_PERSEPHONE_BEATEN);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_EAST, 0);
  Event_WaitFrames(50);
  Say(BERTH_PERSEPHONE, MsgPersephoneMore);
  Event_WaitFrames(30);
  PartySay(ACTOR_PARTY_LEADER, MsgPersephoneIsaacNo);
  Event_WaitFrames(40);
  /* she lets herself back over the edge, and doesn't stay up */
  for (y = 0; y <= 40; y++) {
    Berth_PersephoneAt(772 + y, 12 + y / 4);
    Event_WaitFrames(1);
  }
  Event_WaitFrames(20);
  for (y = 22; y > -56; y -= 3) {
    Berth_PersephoneAt(812, y);
    Event_WaitFrames(1);
  }
  PutAway(BERTH_PERSEPHONE);
  Event_WaitFrames(90);
}
static void Berth_PersephoneInitialize(void) {
  if (gSaveBlock.entrance != BERTH_FROM_PERSEPHONE || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_PERSEPHONE_PENDING);
  if (!Berth_PersephoneWaits()) return;
  if (GameFlag_Get(FLAG_PERSEPHONE_PENDING)) {
    Actor_GetById(BERTH_PERSEPHONE)->motionFlags = 0;
    Berth_PersephoneAt(772, 12);
  }
  Task_Add(Berth_PersephoneTask, TASK_PASS_FRAME - 12);
}
static void Berth_PersephoneComes(void) {
  s32 y;
  Event_Start();
  if (GameFlag_Get(FLAG_PERSEPHONE_MET)) {
    if (GameFlag_Get(FLAG_PERSEPHONE_PENDING)) Berth_PersephoneFalls();
    else Berth_PersephoneFights();
    Event_End();
    return;
  }
  Berth_PersephoneRises();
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
