/* Detached native sanctuary event fragment. Include in the future dedicated
 * overlay after allocator reconciliation. No scene/flag/resource IDs assigned
 * here. The overlay supplies the two disjoint trigger and actor tables. */
struct SurveyGolemConfig {
  s32 scene;
  s32 victoryEntrance;
  s32 pendingFlag;
  s32 beatenFlag;
};

/* Called before scene actor/treasure placement AND during initialization.
 * Save loading sets KEEP_PARTY_POSITION; explicit battle return does not.
 * A pending flag alone or a stale successful sequence result is insufficient. */
static s32 SurveyGolem_IsVictoryReturn(const struct SurveyGolemConfig *cfg) {
  return gSaveBlock.sceneId == cfg->scene &&
         gSaveBlock.entrance == cfg->victoryEntrance &&
         gSaveBlock.sequenceResult == 1 &&
         !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
         GameFlag_Get(cfg->pendingFlag) && !GameFlag_Get(cfg->beatenFlag);
}

/* Select the post-victory trigger AND actor tables with this predicate.
 * Pre-victory triggers MUST omit the chest subject entirely: hiding only the
 * sprite would still leave a native examine event at the map cell. */
static s32 SurveyGolem_RewardAvailable(const struct SurveyGolemConfig *cfg) {
  return gSaveBlock.sceneId == cfg->scene &&
         (GameFlag_Get(cfg->beatenFlag) || SurveyGolem_IsVictoryReturn(cfg));
}

/* Call from the sanctuary's initialization, after native marker placement.
 * Its post-victory table contains the ordinary native chest trigger using a
 * THIRD, independently allocated persistent collected flag. Do not give the
 * item here. Native chest collection handles inventory and repeat protection.
 * Any ordinary reentry (including retry after defeat) consumes stale pending. */
static s32 SurveyGolem_Initialize(const struct SurveyGolemConfig *cfg) {
  s32 victory;
  if (gSaveBlock.sceneId != cfg->scene)
    return 0;
  victory = SurveyGolem_IsVictoryReturn(cfg);
  if (victory)
    GameFlag_Set(cfg->beatenFlag);
  GameFlag_Clear(cfg->pendingFlag);
  return victory;
}

/* Call from the pre-victory talk/step event wrapper only. The actual overlay
 * must supply valid allocator-issued IDs and a native backdrop scene rule. */
static s32 SurveyGolem_RequestBattle(const struct SurveyGolemConfig *cfg) {
  s16 oldSpecial, oldMusic;
  if (gFieldWork->encounter != 0 || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
      GameFlag_Get(FLAG_LINK_BATTLE)) return 0;
  oldSpecial = gSaveBlock.special;
  oldMusic = gSaveBlock.battleMusic;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SURVEY_GOLEM, 0);
  if (gFieldWork->encounter != FORMATION_SURVEY_GOLEM) {
    gFieldWork->encounter = 0;
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
    return 0;
  }
  gSaveBlock.special = (u16)(s32)&ResourceId_SurveyCavernBackdrop;
  /* A newly requested battle cannot inherit an earlier victory. */
  gSaveBlock.sequenceResult = 0;
  Battle_SetType(BATTLE_TYPE_SCRIPTED);
  Event_SetAfterBattleDestination(cfg->scene, cfg->victoryEntrance);
  Event_SetDefeatDestination(-1, -1);
  GameFlag_Set(cfg->pendingFlag);
  return 1;
}

static void SurveyGolem_Start(const struct SurveyGolemConfig *cfg) {
  if (gSaveBlock.sceneId != cfg->scene || GameFlag_Get(cfg->beatenFlag) ||
      GameFlag_Get(cfg->pendingFlag) || gFieldWork->encounter != 0 ||
      gFieldWork->mode != ACTOR_SYSTEM_MAP || GameFlag_Get(FLAG_LINK_BATTLE))
    return;
  Event_Start();
  Event_SetMessageId(MsgWeyardSurveyGolemWarning);
  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  Event_SetMessageId(MsgWeyardSurveyGolemChoice);
  FieldMessage_ShowAtActor(ACTOR_PARTY_LEADER, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
    if (!SurveyGolem_RequestBattle(cfg)) {
      Event_SetMessageId(MsgWeyardSurveyGolemDormant);
      Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
    }
  } else {
    Event_SetMessageId(MsgWeyardSurveyGolemDecline);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);
  }
  Event_End();
}
