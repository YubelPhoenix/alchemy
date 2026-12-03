/* Detached excavation event module. No live IDs, resource allocation, or
 * map registration. Native wrapper must supply allocator-verified staging
 * cells and persistent flags, plus examine triggers for both controls and
 * the reachable supply crate. Preserve original packed map layer locations. */
struct SurveyWinchStrip {
  s32 sourceX, sourceY, destX, destY, width;
};
struct SurveyWinchConfig {
  s32 scene, releasedFlag, openedFlag;
  s32 instructionsMsg, releaseMsg, alreadyReleasedMsg;
  s32 blockedMsg, openedMsg, alreadyOpenMsg;
  struct SurveyWinchStrip strips[3];
};

/* Runtime guard against invalid configuration, not a substitute for allocator
 * validation of free staging ownership and exact open-state cell contents. */
static s32 SurveyWinch_ConfigValid(const struct SurveyWinchConfig *c) {
  s32 i, j;
  if (!c || gSaveBlock.sceneId != c->scene || c->releasedFlag < 0x800 ||
      c->releasedFlag > 4095 || c->openedFlag < 0x800 ||
      c->openedFlag > 4095 || c->releasedFlag == c->openedFlag) return 0;
  for (i = 0; i < 3; i++) {
    const struct SurveyWinchStrip *s = &c->strips[i];
    if (s->width != (i == 2 ? 1 : 4) || s->sourceX < 0 ||
        s->sourceX > 128 - s->width || s->sourceY < 0 || s->sourceY >= 128 ||
        s->destX != (i == 1 ? 57 : 19) || s->destY != (i == 2 ? 53 : 17)) return 0;
    /* Detached layout: layers occupy x 0..75, y 0..35 and x 0..37,
     * y 36..71. Staging must not overwrite any visible layer cell. */
    if ((s->sourceY < 36 && s->sourceX < 76) ||
        (s->sourceY >= 36 && s->sourceY < 72 && s->sourceX < 38)) return 0;
    for (j = 0; j < i; j++) {
      const struct SurveyWinchStrip *p = &c->strips[j];
      if (s->sourceY == p->sourceY && s->sourceX < p->sourceX + p->width &&
          p->sourceX < s->sourceX + s->width) return 0;
    }
  }
  return 1;
}

/* The nine changed cells include foreground art AND collision. Copy complete
 * words, not just metatile images or only the four wall behaviors. */
static void SurveyWinch_ApplyOpen(const struct SurveyWinchConfig *c) {
  s32 i;
  for (i = 0; i < 3; i++) {
    const struct SurveyWinchStrip *s = &c->strips[i];
    MapGrid_CopyMetatileCellsRect(s->sourceX, s->sourceY, s->width, 1,
                                 s->destX, s->destY);
  }
}

static void SurveyWinch_Initialize(const struct SurveyWinchConfig *c) {
  if (SurveyWinch_ConfigValid(c) && GameFlag_Get(c->openedFlag))
    SurveyWinch_ApplyOpen(c);
}

static void SurveyWinch_ReadSupplies(const struct SurveyWinchConfig *c) {
  if (!SurveyWinch_ConfigValid(c)) return;
  Event_Start();
  FieldMessage_Show(c->instructionsMsg, 1);
  Event_End();
}

static void SurveyWinch_Release(const struct SurveyWinchConfig *c) {
  if (!SurveyWinch_ConfigValid(c)) return;
  Event_Start();
  if (GameFlag_Get(c->openedFlag) || GameFlag_Get(c->releasedFlag)) {
    FieldMessage_Show(c->alreadyReleasedMsg, 1);
  } else {
    Event_PlaySong(SE_SWITCH);
    GameFlag_Set(c->releasedFlag);
    FieldMessage_Show(c->releaseMsg, 1);
  }
  Event_End();
}

static void SurveyWinch_Operate(const struct SurveyWinchConfig *c) {
  if (!SurveyWinch_ConfigValid(c)) return;
  Event_Start();
  if (GameFlag_Get(c->openedFlag)) {
    FieldMessage_Show(c->alreadyOpenMsg, 1);
  } else if (!GameFlag_Get(c->releasedFlag)) {
    FieldMessage_Show(c->blockedMsg, 1);
  } else {
    Event_PlaySong(SE_SWITCH_MECHANISM);
    Event_WaitFrames(24);
    SurveyWinch_ApplyOpen(c);
    GameFlag_Set(c->openedFlag);
    FieldMessage_Show(c->openedMsg, 1);
  }
  Event_End();
}
