/* The Price of Freedom: symbolic candidate, not native-verified.
 * ACTOR_IVAN is a party slot, never a generic duplicate. Spawn it only
 * during the conversation and release it before the event ends.
 */
static s32 Lunpa_ReliefState(void) {
  s32 a, b, d;
  if (!GameFlag_Get(FLAG_DODONPA_LOCKED_UP) ||
      !GameFlag_Get(FLAG_HAMMET_BACK_HOME_SEEN)) return -1;
  a = GameFlag_Get(FLAG_WEYARD_LUNPA_RELIEF_REQUEST) != 0;
  b = GameFlag_Get(FLAG_WEYARD_LUNPA_RELIEF_READ) != 0;
  d = GameFlag_Get(FLAG_WEYARD_LUNPA_RELIEF_RELEASED) != 0;
  if ((b && !a) || (d && !b)) return -1;
  return a + b + d;
}
static void Lunpa_ReliefSay(s32 actor, s32 msg) {
  Event_SetMessageId(msg);
  Event_ShowMessageAndWait(actor, 0);
}
static struct ActorTemplate gLunpaReliefIvanTemplates[] = {
    { ACTOR_IVAN, IF_FLAG_SET(FLAG_IN_PARTY(IVAN)), MOVEMENT_TYPE_STAND,
      0, 0, 0, FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END },
};
/* Two flat, non-wall native map cells beside the west guard. The party
 * leader's x selects the opposite side. Actual sprite clearance and camera
 * framing still require mGBA acceptance. Fail closed for a missing party
 * member, a nonstandard leader, or an already active Ivan actor. */
static s32 Lunpa_ReliefStageIvan(void) {
  struct Actor *leader, *guard, *ivan;
  s32 x;
  if (!GameFlag_Get(FLAG_IN_PARTY(IVAN)) ||
      gSaveBlock.leaderActorId != ACTOR_PARTY_LEADER) return 0;
  leader = Actor_GetById(ACTOR_PARTY_LEADER);
  guard = Actor_GetById(ACTOR_WEST_GUARD);
  ivan = Actor_GetById(ACTOR_IVAN);
  if (!leader || !guard || ivan || leader->layer != 0 || guard->layer != 0) return 0;
  if (guard->x.part.pixel != 192 || guard->z.part.pixel != 448 ||
      leader->x.part.pixel < 144 || leader->x.part.pixel > 240 ||
      leader->z.part.pixel < 400 || leader->z.part.pixel > 496) return 0;
  x = leader->x.part.pixel < 192 ? 224 : 160;
  Event_CallWithLastActiveActorId(gLunpaReliefIvanTemplates);
  ivan = Actor_GetById(ACTOR_IVAN);
  if (!ivan || !ivan->sprite) {
    if (ivan) Actor_ReleaseById(ACTOR_IVAN);
    return 0;
  }
  Actor_SetPosition(ACTOR_IVAN, PIXELS(x), PIXELS(456));
  Actor_FaceActor(ACTOR_IVAN, ACTOR_WEST_GUARD, 0);
  Actor_FaceActor(ACTOR_WEST_GUARD, ACTOR_IVAN, 0);
  Event_WaitFrames(8);
  return 1;
}
static void Lunpa_ReliefGuard(void) {
  s32 state = Lunpa_ReliefState();
  Event_Start();
  if (state < 1)
    Lunpa_ReliefSay(ACTOR_WEST_GUARD, MsgLunpaVillageWestGuardReopened);
  else if (state == 1)
    Lunpa_ReliefSay(ACTOR_WEST_GUARD, MsgWeyardLunpaReliefGuardBeforeEvidence);
  else if (state == 3)
    Lunpa_ReliefSay(ACTOR_WEST_GUARD, MsgWeyardLunpaReliefGuardAfter);
  else if (!Lunpa_ReliefStageIvan())
    Lunpa_ReliefSay(ACTOR_WEST_GUARD, MsgLunpaVillageWestGuardReopened);
  else {
    Lunpa_ReliefSay(ACTOR_WEST_GUARD, MsgWeyardLunpaReliefGuardEvidence);
    Lunpa_ReliefSay(ACTOR_IVAN, MsgWeyardLunpaReliefIvanAnswer);
    Lunpa_ReliefSay(ACTOR_WEST_GUARD, MsgWeyardLunpaReliefGuardConcern);
    Lunpa_ReliefSay(ACTOR_IVAN, MsgWeyardLunpaReliefIvanProtectWitness);
    Lunpa_ReliefSay(ACTOR_WEST_GUARD, MsgWeyardLunpaReliefGuardRestitution);
    Actor_ReleaseById(ACTOR_IVAN);
    Actor_FaceActor(ACTOR_WEST_GUARD, ACTOR_PARTY_LEADER, 0);
    GameFlag_Set(FLAG_WEYARD_LUNPA_RELIEF_RELEASED);
  }
  Event_End();
}
