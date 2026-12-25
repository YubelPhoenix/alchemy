/* Veyra at Deep Berth (docs/nereth-places-and-story.md, "Maelis and Veyra"). The steward has run, the false king wants her dead, and three
 * of his soldiers have her friend at the dead end of the long quay. Afterwards she waits by the ship. */
#define BERTH_FROM_SOLDIERS 11
#define BERTH_SOLDIERS_BEATEN 3 /* sequenceResult counts the fallen */
static const s16 sBerthSoldierPlaces[3][2] = {{424, 392}, {408, 408}, {440, 408}};
/* On their way off, down the pier. */
static const s16 sBerthSoldiersRun[3][2] = {{488, 456}, {504, 472}, {488, 488}};

static s32 Berth_VeyraIsCornered(void) {
  return GameFlag_Get(FLAG_LOCK_DROWNED) && GameFlag_Get(FLAG_VEYRA_WON) && GameFlag_Get(FLAG_OFFICE_LETTER) && !GameFlag_Get(FLAG_BERTH_VEYRA_MET);
}
static void Berth_VeyraByTheShip(void) {
  Actor_SetPosition(BERTH_VEYRA, PIXELS(264), PIXELS(376));
  Actor_FaceDirection(BERTH_VEYRA, FACING_WEST, 0);
}
static void Berth_VeyraTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 x, z;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_BERTH_VEYRA_PENDING)) {
    gFieldWork->raisedTrigger = BERTH_VEYRA_AFTER;
    Task_Remove(Berth_VeyraTask);
    return;
  }
  x = leader->x.fixed >> 16;
  z = leader->z.fixed >> 16;
  if (x >= 448 && x < 544 && z >= 376 && z < 434) {
    gFieldWork->raisedTrigger = BERTH_VEYRA_MEETS;
    Task_Remove(Berth_VeyraTask);
  }
}
static void Berth_VeyraMeets(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  s32 who;
  Event_Start();
  Sound_PlaySong(MUS_NERETH_VEYRA);
  Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 480, 392);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_WEST, 10);
  Say(BERTH_SOLDIER, MsgBerthSoldierWhere);
  Say(BERTH_VEYRA, MsgBerthVeyraNo);
  Event_WaitFrames(20);
  Actor_WalkTo(BERTH_SOLDIER, 412, 392);
  Event_WaitFrames(20);
  PartySay(ACTOR_PARTY_LEADER, MsgBerthIsaacLeave);
  for (who = BERTH_SOLDIER; who < BERTH_SOLDIER + 3; who++) Actor_FaceActor(who, ACTOR_PARTY_LEADER, 6);
  Event_WaitFrames(30);
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_KINGS_SOLDIERS; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethDeckBackdrop;
    gSaveBlock.battleMusic = MUS_NERETH_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_BERTH_VEYRA_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_DeepBerth, BERTH_FROM_SOLDIERS);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static void Berth_GiveRing(void) {
  if (GameFlag_Get(FLAG_VEYRA_RING)) return;
  Say(BERTH_VEYRA, MsgVeyraRing);
  if (PartyInventory_GiveItem(ITEM_KINGS_RING, 0) == -1) Say(BERTH_VEYRA, MsgVeyraFull);
  else GameFlag_Set(FLAG_VEYRA_RING);
}
static void Berth_VeyraAfter(void) {
  s32 i;
  Event_Start();
  GameFlag_Clear(FLAG_BERTH_VEYRA_PENDING);
  GameFlag_Set(FLAG_BERTH_VEYRA_MET);
  Sound_PlaySong(MUS_NERETH_VEYRA);
  Event_WaitFrames(50); /* so that they are seen to go */
  for (i = 0; i < 3; i++) {
    Actor_SetSpeed(BERTH_SOLDIER + i, PIXELS(2), PIXELS(1));
    Actor_WalkTo(BERTH_SOLDIER + i, sBerthSoldiersRun[i][0], 680);
  }
  Event_WaitFrames(70);
  for (i = 0; i < 3; i++) PutAway(BERTH_SOLDIER + i);
  Actor_WalkToAndWait(BERTH_VEYRA, 424, 392);
  Actor_FaceActor(ACTOR_PARTY_LEADER, BERTH_VEYRA, 10);
  PartySay(ACTOR_GARET, MsgBerthGaretDoor);
  Event_WaitFrames(20);
  Say(BERTH_VEYRA, MsgBerthVeyraDoor);
  PartySay(ACTOR_MIA, MsgBerthMiaFriend);
  Actor_FaceDirection(BERTH_VEYRA, FACING_SOUTH, 10);
  Event_WaitFrames(50);
  Say(BERTH_VEYRA, MsgBerthVeyraWhy);
  Actor_FaceActor(BERTH_VEYRA, ACTOR_PARTY_LEADER, 10);
  Berth_GiveRing();
  Event_WaitFrames(20);
  Shoal_Fade(1);
  Berth_VeyraByTheShip();
  Scene_PlayMusic();
  Shoal_Fade(0);
  Event_End();
}
static void Berth_TalkVeyra(void) {
  Event_Start();
  Actor_FaceActor(BERTH_VEYRA, ACTOR_PARTY_LEADER, 4);
  if (!GameFlag_Get(FLAG_VEYRA_RING)) Berth_GiveRing();
  else Say(BERTH_VEYRA, MsgBerthVeyraWhy);
  Event_End();
}
static void Berth_VeyraInitialize(void) {
  s32 i;
  if (gSaveBlock.entrance != BERTH_FROM_SOLDIERS || gSaveBlock.sequenceResult != BERTH_SOLDIERS_BEATEN || GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) GameFlag_Clear(FLAG_BERTH_VEYRA_PENDING);
  if (GameFlag_Get(FLAG_BERTH_VEYRA_MET)) {
    Berth_VeyraByTheShip();
    return;
  }
  if (!Berth_VeyraIsCornered() || gSaveBlock.entrance == 4) return; /* 4 is the house at that dead end: whoever steps out of it is not to be shut in */
  Actor_SetPosition(BERTH_VEYRA, PIXELS(392), PIXELS(392));
  for (i = 0; i < 3; i++) {
    const s16 *at = GameFlag_Get(FLAG_BERTH_VEYRA_PENDING) ? sBerthSoldiersRun[i] : sBerthSoldierPlaces[i];
    Actor_SetPosition(BERTH_SOLDIER + i, PIXELS(at[0]), PIXELS(at[1]));
  }
  Task_Add(Berth_VeyraTask, TASK_PASS_FRAME - 10);
}
