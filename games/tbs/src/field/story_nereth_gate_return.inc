/* ??? when they first come back up from Nereth (lines approved by the author, 25 December 2026). */
/* Written by Eventforge from nereth-gate-return.json: change the plan and write it again (eventforge.py story PLAN --write). */
static void Gate_Return(void) {
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgNerethBackWent);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Event_WaitFramesFar(46);
  Story_Say(ACTOR_GARET, ACTOR_NERETH_EMPYROR, MsgNerethBackGaret);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_NERETH_CRACK, 50);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgNerethBackBlank);
  FieldEffect_SpawnAttachedFar(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_QUESTION, 0);
  Event_WaitFramesFar(46);
  Story_Say(ACTOR_IVAN, ACTOR_NERETH_EMPYROR, MsgNerethBackIvan);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_IVAN, MsgNerethBackQuiet);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_PARTY_LEADER, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_PARTY_LEADER, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_PARTY_LEADER, 0);
  Event_WaitFramesFar(40);
  if (GameFlag_GetFar(FLAG_NERETH_WOULD_CHANGE)) {
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgNerethBackYes);
  } else {
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgNerethBackNo);
  }
  Event_WaitFramesFar(20);
  Actor_SetAnimationAndWaitFar(ACTOR_PARTY_LEADER, ANIM_NOD);
  Event_WaitFramesFar(40);
  Story_Walk(ACTOR_MIA, 172, 206);
  Story_Say(ACTOR_MIA, ACTOR_NERETH_EMPYROR, MsgNerethBackMia);
  FieldEffect_SpawnAttachedFar(ACTOR_NERETH_EMPYROR, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
  Event_WaitFramesFar(60);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_MIA, MsgNerethBackCurious);
  Event_WaitFramesFar(20);
  Door_SheLeaves();
  Event_WaitFramesFar(40);
}
