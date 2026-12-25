/* The gate to Nereth, before the Great Statue (the author's scene, 24 December 2026). */
/* Written by Eventforge from nereth-gate.json: change the plan and write it again (eventforge.py story PLAN --write). */
static void Gate_Scene(void) {
  FieldEffect_SpawnAttachedFar(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Event_WaitFramesFar(46);
  if (GameFlag_GetFar(FLAG_DARK_MYSTERY_DONE)) {
    Story_Say(ACTOR_PARTY_LEADER, -1, MsgGateMeetIsaac);
  } else {
    Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateMeetNew);
  }
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, 20);
  if (GameFlag_GetFar(FLAG_DARK_MYSTERY_DONE)) {
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateMeetHer);
  } else {
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateMeetHerNew);
  }
  Story_Walk(ACTOR_GARET, 204, 232);
  Story_Say(ACTOR_GARET, ACTOR_NERETH_EMPYROR, MsgGateMeetGaret);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_GARET, MsgGateEmpyror);
  Story_Say(ACTOR_MIA, ACTOR_NERETH_EMPYROR, MsgGateMiaWorld);
  Actor_ArmCallbackFar(ACTOR_NERETH_EMPYROR, FACING_NORTH, 50);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_MIA, MsgGateDied);
  if (GameFlag_GetFar(FLAG_GATE_KNOWS_HEART)) {
    Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateIsaacHeart);
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateHeart);
    FieldEffect_SpawnAttachedFar(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
    Event_WaitFramesFar(46);
    Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateIsaacMatthew);
    Event_WaitFramesFar(20);
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateSon);
  } else {
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateHeartNew);
    Event_WaitFramesFar(20);
    Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateWhoMatthew);
    Event_WaitFramesFar(20);
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateSonNew);
  }
  FieldEffect_SpawnAttachedFar(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_JumpFar(ACTOR_PARTY_LEADER, 4, 0);
  Event_WaitFramesFar(30);
  Story_Walk(ACTOR_PARTY_LEADER, 176, 212);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, 0);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_PARTY_LEADER, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_PARTY_LEADER, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_PARTY_LEADER, 50);
  Story_Say(ACTOR_GARET, ACTOR_PARTY_LEADER, MsgGateGaretSon);
  Actor_SetAnimationAndWaitFar(ACTOR_PARTY_LEADER, ANIM_SHAKE_HEAD);
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_GARET, MsgGateIsaacNoSon);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateNotBorn);
  FieldEffect_SpawnAttachedFar(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
  Event_WaitFramesFar(56);
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateIsaacThere);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateRaised);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_QUESTION, 0);
  Event_WaitFramesFar(46);
  Story_Say(ACTOR_GARET, ACTOR_NERETH_EMPYROR, MsgGateGaretUsed);
  Sound_PlaySongFar(SONG_FADE_OUT_BGM);
  Event_WaitFramesFar(70);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_GARET, MsgGateVale);
  FieldEffect_SpawnAttachedFar(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  FieldEffect_SpawnAttachedFar(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  FieldEffect_SpawnAttachedFar(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_JumpFar(ACTOR_GARET, 4, 0);
  Event_WaitFramesFar(50);
  Actor_SetAnimationAndWaitFar(ACTOR_GARET, ANIM_SHAKE_HEAD);
  Story_Say(ACTOR_GARET, ACTOR_NERETH_EMPYROR, MsgGateGaretNo);
  Story_Walk(ACTOR_GARET, 204, 216);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_NERETH_EMPYROR, 0);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_GARET, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_GARET, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_GARET, 0);
  Story_Say(ACTOR_GARET, ACTOR_NERETH_EMPYROR, MsgGateGaretFamily);
  Event_WaitFramesFar(30);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_GARET, MsgGateGotOut);
  Event_WaitFramesFar(40);
  Story_Walk(ACTOR_GARET, 210, 244);
  Actor_ArmCallbackFar(ACTOR_GARET, FACING_SOUTH, 40);
  Story_Walk(ACTOR_PARTY_LEADER, 190, 224);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_GARET, 20);
  Story_Say(ACTOR_PARTY_LEADER, -1, MsgGateIsaacGaret);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
  Event_WaitFramesFar(56);
  Story_Say(ACTOR_GARET, -1, MsgGateGaretMinute);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateIsaacWhen);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateNotTell);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_ANGER_VEIN, 0);
  Event_WaitFramesFar(40);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_NERETH_EMPYROR, 0);
  Actor_JumpFar(ACTOR_GARET, 3, 0);
  Story_Say(ACTOR_GARET, ACTOR_NERETH_EMPYROR, MsgGateGaretHome);
  Actor_ArmCallbackFar(ACTOR_NERETH_EMPYROR, FACING_NORTH, 60);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_GARET, MsgGateLostMine);
  Event_WaitFramesFar(30);
  Actor_ArmCallbackFar(ACTOR_GARET, FACING_SOUTH, 60);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_IVAN, 60);
  FieldEffect_SpawnAttachedFar(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_QUESTION, 0);
  Event_WaitFramesFar(46);
  Story_Say(ACTOR_IVAN, ACTOR_NERETH_EMPYROR, MsgGateIvanLooking);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_IVAN, MsgGateDaughter);
  FieldEffect_SpawnAttachedFar(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_JumpFar(ACTOR_IVAN, 4, 0);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_IVAN, 0);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_IVAN, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_IVAN, 50);
  Story_Say(ACTOR_IVAN, ACTOR_NERETH_EMPYROR, MsgGateIvanHave);
  if (GameFlag_GetFar(FLAG_DARK_RIFT_KARIS_BEATEN)) {
    Actor_ArmCallbackFar(ACTOR_IVAN, FACING_SOUTH, 30);
    FieldEffect_SpawnAttachedFar(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
    Event_WaitFramesFar(50);
    Story_Say(ACTOR_IVAN, -1, MsgGateIvanDad);
    Event_WaitFramesFar(20);
    Story_Say(ACTOR_MIA, ACTOR_IVAN, MsgGateMiaKnown);
  } else {
    Actor_ArmCallbackFar(ACTOR_IVAN, FACING_SOUTH, 30);
    FieldEffect_SpawnAttachedFar(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
    Event_WaitFramesFar(50);
    Story_Say(ACTOR_IVAN, -1, MsgGateIvanParents);
    Event_WaitFramesFar(20);
  }
  Story_Say(ACTOR_IVAN, ACTOR_NERETH_EMPYROR, MsgGateIvanDid);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_IVAN, MsgGateNotDone);
  Story_Say(ACTOR_IVAN, ACTOR_NERETH_EMPYROR, MsgGateIvanAlone);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_IVAN, MsgGateAlone);
  if (GameFlag_GetFar(FLAG_DARK_RIFT_KARIS_BEATEN)) {
  } else {
    Story_Say(ACTOR_IVAN, ACTOR_NERETH_EMPYROR, MsgGateTowerWhere);
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_IVAN, MsgGateTower);
    FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
    Event_WaitFramesFar(40);
    Story_Say(ACTOR_GARET, ACTOR_NERETH_EMPYROR, MsgGateTowerGaret);
    if (GameFlag_GetFar(FLAG_RIFT_TOWER_SHUT)) {
      Story_Say(ACTOR_IVAN, ACTOR_PARTY_LEADER, MsgGateTowerSeen);
    } else {
    }
  }
  FieldEffect_SpawnAttachedFar(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_WINCE, 0);
  Actor_ArmCallbackFar(ACTOR_IVAN, FACING_SOUTH, 50);
  Story_Walk(ACTOR_MIA, 160, 232);
  Story_Say(ACTOR_MIA, ACTOR_IVAN, MsgGateMiaFind);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_IVAN, ACTOR_MIA, MsgGateIvanHates);
  Actor_SetAnimationAndWaitFar(ACTOR_MIA, ANIM_NOD);
  Story_Say(ACTOR_MIA, ACTOR_IVAN, MsgGateMiaYes);
  Actor_SetAnimationAndWaitFar(ACTOR_PARTY_LEADER, ANIM_NOD);
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_MIA, 50);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_MIA, MsgGateHealer);
  FieldEffect_SpawnAttachedFar(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_QUESTION, 0);
  Event_WaitFramesFar(46);
  Story_Say(ACTOR_MIA, ACTOR_NERETH_EMPYROR, MsgGateMiaKnew);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_MIA, MsgGatePlace);
  FieldEffect_SpawnAttachedFar(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_JumpFar(ACTOR_MIA, 4, 0);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_MIA, 0);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_MIA, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_MIA, 50);
  Actor_ArmCallbackFar(ACTOR_MIA, FACING_SOUTH, 40);
  Story_Say(ACTOR_MIA, -1, MsgGateMiaOh);
  Event_WaitFramesFar(30);
  Story_Say(ACTOR_MIA, ACTOR_NERETH_EMPYROR, MsgGateMiaSurvive);
  Actor_ArmCallbackFar(ACTOR_NERETH_EMPYROR, FACING_NORTH, 50);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_MIA, MsgGateNeverSaw);
  Story_Walk(ACTOR_PARTY_LEADER, 186, 212);
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateIsaacAnd);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateNorHim);
  FieldEffect_SpawnAttachedFar(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
  FieldEffect_SpawnAttachedFar(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
  Event_WaitFramesFar(70);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_MIA, MsgGateCared);
  FieldEffect_SpawnAttachedFar(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_QUESTION, 0);
  Event_WaitFramesFar(46);
  Story_Say(ACTOR_MIA, ACTOR_NERETH_EMPYROR, MsgGateMiaMet);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_MIA, MsgGateKnowYou);
  Event_WaitFramesFar(50);
  Actor_SetAnimationAndWaitFar(ACTOR_MIA, ANIM_NOD);
  Story_Say(ACTOR_MIA, ACTOR_NERETH_EMPYROR, MsgGateMiaThanks);
  Event_WaitFramesFar(40);
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateIsaacMust);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_NERETH_CRACK, 40);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateFound);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_NERETH_EMPYROR, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_NERETH_EMPYROR, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_NERETH_EMPYROR, 0);
  Story_Walk(ACTOR_NERETH_EMPYROR, 232, 204);
  Actor_SetAngleTowardFar(ACTOR_NERETH_EMPYROR, ACTOR_NERETH_CRACK, 0);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(178), 1);
  FieldCamera_WaitForArrivalFar();
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_CRACK, 0);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_NERETH_CRACK, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_NERETH_CRACK, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_NERETH_CRACK, 0);
  Door_Splits();
  FieldEffect_SpawnAttachedFar(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  FieldEffect_SpawnAttachedFar(ACTOR_IVAN, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  FieldEffect_SpawnAttachedFar(ACTOR_MIA, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
  Actor_JumpFar(ACTOR_PARTY_LEADER, 4, 0);
  Actor_ResetAndSetPositionInMode2Far(ACTOR_PARTY_LEADER, 182, 216);
  Actor_ResetAndSetPositionInMode2Far(ACTOR_GARET, 214, 248);
  Actor_WaitForMoveByIdFar(ACTOR_PARTY_LEADER);
  Actor_WaitForMoveByIdFar(ACTOR_GARET);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_CRACK, 0);
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_NERETH_CRACK, 60);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(234), 1);
  FieldCamera_WaitForArrivalFar();
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateIsaacWhat);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateNereth);
  Story_Say(ACTOR_MIA, ACTOR_NERETH_EMPYROR, MsgGateMiaHelping);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_MIA, MsgGateWait);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_ANGER_VEIN, 0);
  Story_Walk(ACTOR_GARET, 216, 226);
  Story_Say(ACTOR_GARET, ACTOR_NERETH_EMPYROR, MsgGateGaretStop);
  Event_WaitFramesFar(30);
  if (GameFlag_GetFar(FLAG_DARK_MYSTERY_DONE)) {
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_GARET, MsgGateHeldBack);
  } else {
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_GARET, MsgGateNeverFought);
  }
  Event_WaitFramesFar(20);
  Story_Walk(ACTOR_PARTY_LEADER, 196, 222);
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_GARET, MsgGateIsaacLeave);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_SCOWL, 0);
  Event_WaitFramesFar(40);
  Story_Walk(ACTOR_GARET, 210, 242);
  Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateHours);
  if (GameFlag_GetFar(FLAG_DARK_RIFT_KARIS_BEATEN)) {
  } else {
    Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateTowerAsk);
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateTowerOpened);
  }
  Actor_SetAngleTowardFar(ACTOR_GARET, ACTOR_NERETH_EMPYROR, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_NERETH_EMPYROR, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_NERETH_EMPYROR, 0);
  Story_Turn(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER);
  if (Story_Ask(ACTOR_NERETH_EMPYROR, MsgGateQuestion)) {
    GameFlag_SetFar(FLAG_NERETH_WOULD_CHANGE);
    Actor_SetAnimationAndWaitFar(ACTOR_PARTY_LEADER, ANIM_NOD);
    Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateYes);
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateYesHer);
  } else {
    Actor_SetAnimationAndWaitFar(ACTOR_PARTY_LEADER, ANIM_SHAKE_HEAD);
    Story_Say(ACTOR_PARTY_LEADER, ACTOR_NERETH_EMPYROR, MsgGateNo);
    Story_Say(ACTOR_NERETH_EMPYROR, ACTOR_PARTY_LEADER, MsgGateNoHer);
  }
  Door_SheLeaves();
  Event_WaitFramesFar(60);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_NERETH_CRACK, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_NERETH_CRACK, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_NERETH_CRACK, 40);
  Actor_ArmCallbackFar(ACTOR_GARET, FACING_SOUTH, 30);
  FieldEffect_SpawnAttachedFar(ACTOR_GARET, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(ACTOR_PARTY_LEADER, ACTOR_GARET, 0);
  Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_GARET, 0);
  Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_GARET, 0);
  Story_Say(ACTOR_GARET, -1, MsgGateGaretBrother);
  Story_Walk(ACTOR_PARTY_LEADER, 197, 222);
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_GARET, MsgGateIsaacWill);
  Actor_SetAnimationAndWaitFar(ACTOR_GARET, ANIM_SHAKE_HEAD);
  Story_Say(ACTOR_GARET, ACTOR_PARTY_LEADER, MsgGateGaretDont);
  Event_WaitFramesFar(20);
  Story_Say(ACTOR_PARTY_LEADER, ACTOR_GARET, MsgGateIsaacMaybe);
  Story_Say(ACTOR_IVAN, ACTOR_PARTY_LEADER, MsgGateIvanDaughter);
  Actor_SetAnimationAndWaitFar(ACTOR_MIA, ANIM_NOD);
  Event_WaitFramesFar(30);
  Actor_SetAnimationAndWaitFar(ACTOR_GARET, ANIM_NOD);
  Story_Say(ACTOR_GARET, ACTOR_PARTY_LEADER, MsgGateGaretComing);
  if (GameFlag_GetFar(FLAG_DARK_RIFT_KARIS_BEATEN)) {
  } else {
    Actor_SetAngleTowardFar(ACTOR_IVAN, ACTOR_PARTY_LEADER, 0);
    Actor_SetAngleTowardFar(ACTOR_MIA, ACTOR_PARTY_LEADER, 20);
    Story_Say(ACTOR_PARTY_LEADER, ACTOR_GARET, MsgGateEither);
  }
}
