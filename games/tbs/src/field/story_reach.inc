/* The Drowned Reach (docs/nereth-places-and-story.md, "Drowned Reach, story and lines"): Cassian, who drew the lots, beside the bowl he drew them from. */
#define C ACTOR_QUAY_CASSIAN
static const s16 sAtTheBowl[3][2] = {{104, 140}, {168, 140}, {120, 156}}; /* Garet, Ivan, Mia */
void Reach_TalkToCassian(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_REACH_CASSIAN_TOLD)) {
    Actor_SetAngleTowardFar(C, I, 6);
    Story_Speak(C, MsgQuayCassianRoom, 0);
    Event_EndFar();
    return;
  }
  if (Actor_GetByIdFar(I)->z.part.pixel < 128) Story_Walk(I, 176, 120); /* round the bowl, not over it */
  Story_Walk(I, 136, 140);
  Lamp_Friends(sAtTheBowl, C);
  Actor_SetAngleTowardFar(I, C, 0);
  Actor_SetAngleTowardFar(C, I, 20);
  Story_Speak(C, MsgQuayCassianRoom, 0);
  Story_Speak(I, MsgQuayIsaacChoose, 0);
  Actor_ArmCallbackFar(C, FACING_SOUTHWEST, 30); /* the bowl */
  Story_Speak(C, MsgQuayCassianBowl, 0);
  Event_WaitFramesFar(50);
  Story_Say(M, C, MsgQuayMiaBack);
  Event_WaitFramesFar(30);
  Story_Speak(C, MsgQuayCassianAsked, 0);
  Actor_ArmCallbackFar(C, FACING_NORTH, 50);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_REACH_CASSIAN_TOLD);
  Event_EndFar();
}
#undef C
