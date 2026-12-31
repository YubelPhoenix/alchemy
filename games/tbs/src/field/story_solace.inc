/* Solace-Terrace (docs/namaris-story.md; lines shown to the author 29 December 2026, 21:26, and gone on with at his word, 22:24). Makaria sent the people of the
 * outer streets here. Nemesis came for them. */
void Solace_NobodyHere(void) {
  static const s16 byTheFire[3][2] = {{290, 322}, {350, 322}, {346, 344}}; /* Garet, Ivan, Mia */
  static const s16 atTheDoor[3][2] = {{430, 404}, {478, 412}, {458, 424}};
  Event_StartFar();
  Story_Walk(I, 320, 324);
  Lamp_Friends(byTheFire, 0);
  Actor_ArmCallbackFar(G, FACING_WEST, 0);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_ArmCallbackFar(V, FACING_NORTHWEST, 20);
  Story_Speak(G, MsgSolaceHello, 0);
  Actor_ArmCallbackFar(G, FACING_NORTH, 40);
  Actor_ArmCallbackFar(G, FACING_EAST, 40); /* nobody answers */
  Story_Speak(V, MsgSolaceFires, 0);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  Story_Walk(I, 360, 340);
  Story_Walk(I, 372, 398);
  Story_Walk(I, 456, 396);
  Actor_ArmCallbackFar(I, FACING_NORTH, 20);
  Lamp_Friends(atTheDoor, I);
  Event_WaitFramesFar(20);
  Story_Speak(I, MsgSolaceStreet, 0);
  Story_Speak(G, MsgSolaceSon, 0);
  Event_WaitFramesFar(40);
  Story_Speak(M, MsgSolaceMakaria, 0);
  Actor_SetAngleTowardFar(I, M, 40);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_SOLACE_READ);
  Event_EndFar();
}
void Solace_Blankets(void) {
  static const s16 inside[3][2] = {{212, 186}, {184, 164}, {184, 144}};
  Event_StartFar();
  Story_Walk(I, 222, 164);
  Lamp_Friends(inside, 0);
  Actor_ArmCallbackFar(I, FACING_WEST, 0);
  Actor_ArmCallbackFar(G, FACING_NORTHEAST, 0);
  Actor_ArmCallbackFar(V, FACING_WEST, 0);
  Actor_ArmCallbackFar(M, FACING_NORTHWEST, 60);
  Story_Speak(M, MsgSolaceBlankets, 0);
  Event_WaitFramesFar(50);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_SOLACE_BLANKETS);
  Event_EndFar();
}
#define N ACTOR_SOLACE_NEMESIS
static const s16 sBeforeHer[3][2] = {{290, 214}, {350, 214}, {332, 234}};
void Solace_HerQuestion(void) {
  Event_StartFar();
  Story_Place(N, 320, 40);
  Story_Walk(I, 320, 200);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Story_Walk(N, 320, 156);
  Actor_ArmCallbackFar(N, FACING_SOUTH, 0);
  Lamp_Friends(sBeforeHer, N);
  Event_WaitFramesFar(30);
  Story_Speak(N, MsgSolaceBoy, 0);
  Story_Speak(G, MsgSolacePim, 0);
  Actor_SetAngleTowardFar(N, G, 20);
  Story_Speak(N, MsgSolaceTell, 0);
  Story_Speak(V, MsgSolaceTwoDays, 0);
  Actor_SetAngleTowardFar(N, V, 20);
  Story_Speak(N, MsgSolaceGood, 0);
  Story_Speak(M, MsgSolaceMiaPeople, 0);
  Actor_SetAngleTowardFar(N, M, 40);
  Story_Speak(N, MsgSolaceOwnTown, 0);
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(N, I, 0);
  Story_Speak(I, MsgSolaceNext, 0);
  Event_WaitFramesFar(20);
}
void Solace_Won(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_SOLACE_PENDING);
  Lamp_Friends(sBeforeHer, N);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_ArmCallbackFar(N, FACING_SOUTH, 40);
  Story_Speak(N, MsgSolaceEnough, 0);
  Story_Walk(N, 320, 40);
  Story_Place(N, -64, -64);
  Event_WaitFramesFar(40);
  Actor_ArmCallbackFar(G, FACING_SOUTH, 30); /* at the huts */
  Story_Speak(G, MsgSolaceWho, 0);
  Actor_ArmCallbackFar(I, FACING_SOUTH, 40);
  Story_Speak(I, MsgSolaceIWill, 0);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_SOLACE_WON);
  Event_EndFar();
}
#undef N
/* Persephone on the roof of the open hut, looking for whoever was left behind; when the party comes back through (lines approved 30 December 2026). */
#define P ACTOR_SOLACE_PERSEPHONE
static void Solace_PersephoneAt(s32 x, s32 z, s32 height) {
  struct Actor *she = Actor_GetByIdFar(P);
  she->x.fixed = PIXELS(x);
  she->z.fixed = PIXELS(z);
  she->y.fixed = PIXELS(height);
}
void Solace_TheRoof(void) {
  static const s16 below[3][2] = {{348, 392}, {372, 404}, {344, 412}}; /* Garet, Ivan, Mia */
  s32 y;
  Event_StartFar();
  Actor_GetByIdFar(P)->motionFlags = 0; /* she stands above the ground */
  Actor_SetSpritePriorityFar(P, 1);
  Actor_SetSpriteFlagsFar(Actor_GetByIdFar(P), 0); /* no shadow: it would lie on the ground before the hut */
  Solace_PersephoneAt(420, 388, 50);
  Actor_ArmCallbackFar(P, FACING_SOUTH, 0);
  Story_Walk(I, 372, 384);
  Lamp_Friends(below, P);
  Actor_ArmCallbackFar(I, FACING_NORTHEAST, 40);
  Story_Speak(P, MsgRoofMissed, 0);
  Story_Speak(G, MsgRoofGaretWhere, 0);
  Actor_ArmCallbackFar(P, FACING_SOUTHWEST, 20);
  Story_Speak(P, MsgRoofYoungOne, 0);
  Event_WaitFramesFar(40);
  Story_Speak(M, MsgRoofMiaPerson, 0);
  Story_Speak(P, MsgRoofHowMany, 0);
  Event_WaitFramesFar(20);
  Story_Speak(I, MsgRoofIsaacDown, 0);
  Event_WaitFramesFar(30);
  Story_Speak(P, MsgRoofNotEnough, 0);
  for (y = 50; y <= 300; y += 4) {
    Solace_PersephoneAt(420 + y / 8, 388, y);
    Event_WaitFramesFar(1);
  }
  Story_Place(P, -64, -64);
  Event_WaitFramesFar(40);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_PERSEPHONE_ROOF);
  Event_EndFar();
}
#undef P
