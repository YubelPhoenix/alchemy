/* The summit's telescope, left aimed at the fog that hides Lemuria. The view is
 * ten rows of the middle layer laid over the sky at the top of the map, clear
 * of the leader and the chest; what was there is kept beside it
 * (observatory_night.py). No flag, no reward, no palette change. */
#define OBS_SCOPE_BREATH_FRAMES 28
static void Observatory_LookThroughTelescope(void) {
  s32 i;
  Event_Start();
  Event_SetMessageId(MsgObservatoryTelescope);
  Event_OpenMessage(ACTOR_PARTY_LEADER, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
    Observatory_SetHeatCue(1);
    FieldCamera_MoveWithinMapBounds(PIXELS(248), -1, PIXELS(80), 1);
    FieldCamera_WaitForArrival();
    Event_WaitFrames(20);
    MapGrid_CopyCells(0, 50, 15, 10, 40, 0);
    for (i = 0; i < 3; i++) {          /* the fog drifts and settles back */
      Event_WaitFrames(OBS_SCOPE_BREATH_FRAMES);
      MapGrid_CopyCells(32, 50, 9, 3, 43, 4);
      Event_WaitFrames(OBS_SCOPE_BREATH_FRAMES);
      MapGrid_CopyCells(3, 54, 9, 3, 43, 4);
    }
    FieldMessage_Show(MsgObservatoryTelescopeFog,
                      FIELD_MESSAGE_ZOOM | FIELD_MESSAGE_LOWEST);
    Event_WaitFrames(20);
    MapGrid_CopyCells(16, 50, 15, 10, 40, 0);
    FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
    FieldCamera_WaitForArrival();
    Observatory_SetHeatCue(0);
  }
  Event_End();
}
