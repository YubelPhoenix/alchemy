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

/* The Lower Quays, under water: Cassian's daughter at her upstairs door, and the boy at Mrs. Hale's. The scenes lend the companions. */
#define T ACTOR_LOWER_TAMSIN
static const s16 sAtTamsins[3][2] = {{334, 157}, {353, 151}, {385, 157}}; /* Garet, Ivan, Mia */
void Reach_TalkToTamsin(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_REACH_TAMSIN_MET)) {
    Actor_SetAngleTowardFar(T, I, 6);
    Story_Speak(T, MsgTamsinLots, 0);
    Event_EndFar();
    return;
  }
  if (Actor_GetByIdFar(I)->x.part.pixel > 380) { /* round her, not through her */
    if (Actor_GetByIdFar(I)->z.part.pixel < 146) Story_Walk(I, 412, 154);
    Story_Walk(I, 372, 154);
  }
  Story_Walk(I, 370, 138);
  Lamp_Friends(sAtTamsins, T);
  Actor_SetAngleTowardFar(I, T, 0);
  Actor_SetAngleTowardFar(T, I, 20);
  Story_Speak(T, MsgTamsinStep, 0);
  Story_Speak(I, MsgTamsinIsaac, 0);
  Actor_ArmCallbackFar(T, FACING_NORTH, 40); /* up at the hill */
  Story_Speak(T, MsgTamsinYes, 0);
  Actor_SetAngleTowardFar(T, G, 6);
  Story_Say(G, T, MsgTamsinGaret);
  Event_WaitFramesFar(30);
  Story_Speak(T, MsgTamsinLots, 0);
  Event_WaitFramesFar(40);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_REACH_TAMSIN_MET);
  Event_EndFar();
}
#undef T

#define B ACTOR_LOWER_BOY
static const s16 sAtHales[3][2] = {{440, 100}, {488, 104}, {442, 78}};
void Reach_TalkToBoy(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(B, I, 6);
  Story_Speak(B, MsgLowerBoy, 0);
  if (Actor_GetByIdFar(I)->x.part.pixel < 450) Story_Walk(I, 462, Actor_GetByIdFar(I)->z.part.pixel); /* out of his way */
  Story_Walk(B, 440, 128);
  Story_Place(B, 0, 0);
  GameFlag_SetFar(FLAG_REACH_BOY_LEFT);
  Story_Walk(I, 462, 72);
  Lamp_Friends(sAtHales, I);
  Actor_ArmCallbackFar(I, FACING_SOUTH, 40);
  Story_Say(M, I, MsgLowerMia);
  Event_WaitFramesFar(50);
  Lamp_Friends(0, 0);
  Event_EndFar();
}
#undef B
