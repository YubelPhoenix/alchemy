/* The summit's sky (observatory_night.py): two rows of stars with four phases,
 * on the BG1 backdrop with its existing 12/16 parallax. */
static s32 sObservatoryHeatPhase;
static s32 sObservatoryHeatCue;
/* Eventforge owns this scope only during the existing summit record. */
static void Observatory_SetHeatCue(s32 enabled) {
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatorySummit) return;
  sObservatoryHeatCue=enabled;
  if (enabled && sObservatoryHeatPhase!=0) {
    MapGrid_CopyCells(0,100,32,2,0,33);
    sObservatoryHeatPhase=0;
  }
}
static void Observatory_UpdateHeat(void) {
  s32 phase;
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatorySummit || !gFieldWork ||
      sObservatoryHeatCue || gFieldWork->busy || !gFieldWork->transitionActive ||
      gFieldWork->mode!=ACTOR_SYSTEM_MAP || gLagFramesShown>1 ||
      gFieldWork->messageWindow || gFieldWork->encounter ||
      gFieldWork->pauseMenu || gFieldWork->fieldMenu || gFieldWork->psynergyActing) return;
  /* It is always night up here: the stars do not wait for the day clock.
   * No change to palette, actor or DMA ownership. */
  phase=(gFrameCount>>5)&3;
  if (phase==sObservatoryHeatPhase) return;
  MapGrid_CopyCells(0,100+phase*2,32,2,0,33);
  sObservatoryHeatPhase=phase;
}
