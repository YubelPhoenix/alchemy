/* Atmosphereforge: Nexus-local state strips. */
static s32 sNexusRefractionTick;
static void UmbralRift_UpdateRefraction(void) {
  s32 phase, j;
  if (!UMBRAL_SCENE_IS(UmbralNexus) || !gFieldWork ||
      gFieldWork->busy || !gFieldWork->transitionActive ||
      gFieldWork->mode!=ACTOR_SYSTEM_MAP || gLagFramesShown>1 ||
      gFieldWork->messageWindow || gFieldWork->encounter ||
      gFieldWork->pauseMenu || gFieldWork->fieldMenu || gFieldWork->psynergyActing) return;
  if ((sNexusRefractionTick++ & 15)!=0) return;
  phase=((sNexusRefractionTick-1)>>4)&7;
  for (j=0;j<4;j++)
    MapGrid_CopyCells(80+phase*2,104+j,2,1,19,33+j);
}
