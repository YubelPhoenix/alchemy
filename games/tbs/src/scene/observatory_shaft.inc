/* Atmosphereforge depth: earned east aperture intensity transition. */
#define OBS_SHAFT_STAGE_FRAMES 12
static void Observatory_LightShaft(void) {
  MapGrid_CopyCells(96,3,3,1,39,5);
  MapGrid_CopyCells(99,3,3,1,39,6);
  MapGrid_CopyCells(102,3,3,1,39,7);
}
static void Observatory_AnimateLightShaft(void) {
  MapGrid_CopyCells(96,4,3,1,39,5);
  MapGrid_CopyCells(99,4,3,1,39,6);
  MapGrid_CopyCells(102,4,3,1,39,7);
  Event_WaitFrames(OBS_SHAFT_STAGE_FRAMES);
  MapGrid_CopyCells(96,5,3,1,39,5);
  MapGrid_CopyCells(99,5,3,1,39,6);
  MapGrid_CopyCells(102,5,3,1,39,7);
  Event_WaitFrames(OBS_SHAFT_STAGE_FRAMES);
  Observatory_LightShaft();
}
