/* The first step onto the summit's terrace. A hooded woman in grey stands with
 * her back to the party and is gone; then, for Ivan alone, a black figure
 * beside the star record. Neither has a face, a name or a word: the woman first
 * speaks to them in Harmel's chapel, and nothing here may say who she is.
 * No battle and no gate. */
#define OBS_FIGURES_STEP 21
#define OBS_HOODED_WOMAN ACTOR_FIRST_PLACED
#define OBS_BLACK_FIGURE (ACTOR_FIRST_PLACED + 1)
static void Observatory_FigureFlicker(s32 actor, s32 color) {
  s32 i;
  for (i = 0; i < 6; i++) {
    Actor_ConfigureSpriteColor(actor, SPRITE_COLOR_HIDDEN);
    Event_WaitFrames(3 + i);
    Actor_ConfigureSpriteColor(actor, color);
    Event_WaitFrames(6 - i);
  }
  Actor_ReleaseById(actor);
}
static void Observatory_FigureSay(s32 actor, s32 message) {
  Event_SetMessageId(message);
  Event_ShowMessageThenWait(actor | SPEAKER_WINDOW_BOTTOM_BAND, 0, 10);
}
static void Observatory_PrepareFigures(void) {
  if (Actor_GetById(OBS_HOODED_WOMAN))
    Actor_ConfigureSpriteColor(OBS_HOODED_WOMAN, SPRITE_COLOR_GREY);
}
static void Observatory_SeeFigures(void) {
  if (GameFlag_Get(FLAG_OBSERVATORY_FIGURES_SEEN) ||
      !Actor_GetById(OBS_HOODED_WOMAN) || !Actor_GetById(OBS_BLACK_FIGURE)) return;
  Event_Start();
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
  FieldCamera_MoveWithinMapBounds(PIXELS(248), -1, PIXELS(208), 1);
  FieldCamera_WaitForArrival();
  Event_WaitFrames(70);
  Observatory_FigureFlicker(OBS_HOODED_WOMAN, SPRITE_COLOR_GREY);
  GameFlag_Set(FLAG_OBSERVATORY_FIGURES_SEEN);
  Event_WaitFrames(30);
  Observatory_FigureSay(ACTOR_GARET, MsgObservatoryFigureGaret);
  Observatory_FigureSay(ACTOR_MIA, MsgObservatoryFigureMia);
  /* She is not seen again once her own story in the Rift has ended. */
  if (!GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN)) {
    Observatory_FigureSay(ACTOR_IVAN, GameFlag_Get(FLAG_BLACKMERE_WRAITH_SEEN) ?
        MsgObservatoryFigureIvanLake : MsgObservatoryFigureIvan);
    Actor_ConfigureSpriteColor(OBS_BLACK_FIGURE, SPRITE_COLOR_BLACK);
    Actor_SetPosition(OBS_BLACK_FIGURE, PIXELS(200), PIXELS(216));
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_WEST, 0);
    Event_WaitFrames(50);
    Observatory_FigureFlicker(OBS_BLACK_FIGURE, SPRITE_COLOR_BLACK);
    Event_WaitFrames(20);
    Observatory_FigureSay(ACTOR_GARET, MsgObservatoryFigureNobody);
    Observatory_FigureSay(ACTOR_IVAN, MsgObservatoryFigureSad);
  } else Actor_ReleaseById(OBS_BLACK_FIGURE);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  FieldCamera_WaitForArrival();
  Event_End();
}
