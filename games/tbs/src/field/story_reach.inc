/* The Drowned Reach (docs/nereth-places-and-story.md, "Drowned Reach, story and lines"): Cassian, who drew the lots, beside the bowl he drew them from. */
#define C ACTOR_QUAY_CASSIAN
static const s16 sAtTheBowl[3][2] = {{104, 140}, {156, 143}, {120, 156}}; /* Garet, Ivan, Mia */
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

/* The Undertow Cisterns, at the great wheel (the lines approved 24 December 2026). The room starts and ends the event. */
#define H ACTOR_UNDER_HEART
static const s16 sAtTheWheel[3][2] = {{376, 904}, {472, 892}, {456, 908}}; /* Garet, Ivan, Mia */
void Reach_DrainFound(void) {
  Story_Walk(I, 424, 904);
  Lamp_Friends(sAtTheWheel, I);
  Actor_ArmCallbackFar(V, FACING_NORTHWEST, 40); /* the three mouths, and the bars across them */
  Story_Speak(V, MsgUnderIvanLocked, 0);
  Actor_ArmCallbackFar(I, FACING_NORTHWEST, 50);
  Story_Speak(I, MsgUnderIsaacLeft, 0);
  Actor_ArmCallbackFar(I, FACING_NORTH, 20);
}
/* She has come in on the ledge across the water, where nobody can reach her, and there is a wheel there too. */
void Reach_DrainShuts(void) {
  static const s16 atTheEdge[3][2] = {{536, 856}, {560, 832}, {556, 872}}; /* so that all of them are seen, with her across from them */
  s32 i;
  Story_Place(H, 696, 824);
  Story_Walk(H, 672, 840);
  Story_Walk(H, 672, 860);
  Actor_ResetAndSetPositionInMode2Far(I, 584, 852);
  for (i = 0; i < 3; i++) Actor_ResetAndSetPositionInMode2Far(G + i, atTheEdge[i][0], atTheEdge[i][1]);
  Actor_WaitForMoveByIdFar(I);
  for (i = 0; i < 3; i++) Actor_WaitForMoveByIdFar(G + i);
  Actor_SetAngleTowardFar(I, H, 0);
  for (i = 0; i < 3; i++) Actor_SetAngleTowardFar(G + i, H, 0);
  Actor_ArmCallbackFar(H, FACING_NORTHEAST, 30);
}
void Reach_DrainChoice(void) {
  Actor_SetAngleTowardFar(H, I, 20);
  Story_Speak(H, MsgUnderHeartSlow, 0);
  Event_WaitFramesFar(20);
  Story_Speak(M, MsgUnderMiaPeople, 0);
  Event_WaitFramesFar(40);
  Story_Speak(H, MsgUnderHeartKnow, 0);
  Event_WaitFramesFar(30);
  Story_Walk(H, 672, 840);
  Story_Walk(H, 696, 820);
  Story_Place(H, 0, 0);
  Event_WaitFramesFar(60);
  Actor_SetAngleTowardFar(I, M, 20);
  Story_Speak(I, MsgUnderIsaacGo, 0);
}
/* Back at the wheel, the four of them where they stood. */
void Reach_DrainAgain(void) {
  s32 i;
  Actor_ResetAndSetPositionInMode2Far(I, 424, 904);
  if (Actor_GetByIdFar(G)->x.part.pixel > 0)
    for (i = 0; i < 3; i++) Actor_ResetAndSetPositionInMode2Far(G + i, sAtTheWheel[i][0], sAtTheWheel[i][1]);
  Actor_WaitForMoveByIdFar(I);
  if (Actor_GetByIdFar(G)->x.part.pixel > 0)
    for (i = 0; i < 3; i++) Actor_WaitForMoveByIdFar(G + i);
  Actor_ArmCallbackFar(I, FACING_NORTH, 20);
}
#undef H

/* The Lower Quays, the water gone: Tamsin comes out by the door at the foot of her house, and her father has come down the hill. */
#define T ACTOR_LOWER_TAMSIN
#define C ACTOR_DRY_CASSIAN
static const s16 sOnTheStreet[3][2] = {{388, 214}, {336, 204}, {368, 236}}; /* Garet, Ivan, Mia */
void Reach_TownDries(void) {
  Event_StartFar();
  Lamp_Friends(sOnTheStreet, T);
  Actor_SetAngleTowardFar(I, T, 30);
  Story_Place(C, 336, 72);
  Actor_ArmCallbackFar(T, FACING_SOUTH, 40);
  Story_Walk(C, 336, 152);
  Story_Walk(C, 376, 168);
  Actor_SetAngleTowardFar(C, T, 20);
  Actor_SetAngleTowardFar(T, C, 20);
  Story_Speak(T, MsgDryTamsinDad, 0);
  Event_WaitFramesFar(40);
  Story_Speak(C, MsgDryCassianName, 0);
  Story_Speak(T, MsgDryTamsinThere, 0);
  Event_WaitFramesFar(50);
  Story_Speak(C, MsgDryCassianDrains, 0);
  Event_WaitFramesFar(50);
  Story_Speak(T, MsgDryTamsinBed, 0);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_REACH_TOWN_DRY_SEEN);
  Event_EndFar();
}
#undef C
#undef T

#define B ACTOR_LOWER_BOY
void Reach_TalkToDryBoy(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(B, I, 6);
  Story_Speak(B, MsgDryBoy, 0);
  Story_Speak(M, MsgDryMiaGood, 0);
  Event_EndFar();
}
#undef B
