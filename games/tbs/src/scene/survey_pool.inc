/* The Survey Cavern's pool. A winch on the south bank and one on the western
 * shelf let the water down or bring it back. With it down, the bottom joins the
 * bank, the shelf and the ledge with the crew's supplies; with it up, the pads
 * float level with the northern ledge, the way on. Whoever stands in the north
 * has come over the pads, so the water is up, and nobody can be shut in. The
 * map and both states of the pool are map_factory/survey.py's. */
enum { SURVEY_MAP_WIDTH = 62, SURVEY_MAP_HEIGHT = 38, SURVEY_POOL_X = 2, SURVEY_POOL_Z = 9, SURVEY_POOL_WIDTH = 28, SURVEY_POOL_HEIGHT = 19 };
static void SurveyPool_Show(void) {
  s32 from = SURVEY_MAP_WIDTH + SURVEY_POOL_X + (GameFlag_Get(FLAG_SURVEY_POOL_LOW) ? 0 : 30);
  MapGrid_CopyMetatileCellsRect(from, SURVEY_MAP_HEIGHT + SURVEY_POOL_Z, SURVEY_POOL_WIDTH, SURVEY_POOL_HEIGHT, SURVEY_POOL_X, SURVEY_MAP_HEIGHT + SURVEY_POOL_Z);
  MapGrid_CopyCellAttributeRect(from, SURVEY_MAP_HEIGHT + SURVEY_POOL_Z, SURVEY_POOL_WIDTH, SURVEY_POOL_HEIGHT, SURVEY_POOL_X, SURVEY_POOL_Z);
}
static void SurveyPool_Turn(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_SURVEY_POOL_LOW)) GameFlag_Clear(FLAG_SURVEY_POOL_LOW);
  else GameFlag_Set(FLAG_SURVEY_POOL_LOW);
  Sound_PlaySong(GameFlag_Get(FLAG_SURVEY_POOL_LOW) ? SE_WATER_DRAIN : SE_WATER_LEVEL);
  WaitFrames(40);
  SurveyPool_Show();
  WaitFrames(30);
  FieldMessage_Show(GameFlag_Get(FLAG_SURVEY_POOL_LOW) ? MsgSurveyPoolDown : MsgSurveyPoolUp, 1);
  Event_End();
}
static void SurveyPool_LookUp(void) {
  Event_Start();
  FieldMessage_Show(MsgSurveyPoolLedge, 1);
  Event_End();
}
/* Saves made in the first two caves before they were rebuilt come in from the south. */
static void SurveyPool_Arrive(void) {
  s32 pool = gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernFlooded, seen = pool ? FLAG_SURVEY_POOL_SEEN : FLAG_SURVEY_CAMP_SEEN;
  if (!GameFlag_Get(seen)) {
    GameFlag_Set(seen);
    if (GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
      Actor_SetPosition(ACTOR_PARTY_LEADER, pool ? PIXELS(264) : PIXELS(760), PIXELS(552));
      Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
      MapGrid_CenterOnFollowedPoint();
    }
  }
  if (!pool) return;
  /* The way back from the excavation leads over the pads. */
  if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION) && gSaveBlock.entrance == 2) GameFlag_Clear(FLAG_SURVEY_POOL_LOW);
  SurveyPool_Show();
}
