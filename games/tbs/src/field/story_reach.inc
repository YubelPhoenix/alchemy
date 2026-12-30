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

/* High-Roost, the highest dry ground in the Reach, where Aja sells places for food (lines approved 24 December 2026; the buying back, 29 December). The hut
 * can be bought back until the drains are open; after that nobody wants one, and he has it again. */
#define A ACTOR_ROOST_AJA
#define O ACTOR_ROOST_MAN
#define ROOST_PRICE 1000
static void Roost_Offer(void) {
  if (!Story_Ask(A, MsgRoostAjaPrice)) {
    Story_Speak(A, MsgRoostAjaMine, 0);
    return;
  }
  if (gSaveBlock.coins < ROOST_PRICE) {
    Story_Speak(A, MsgRoostAjaShort, 0);
    return;
  }
  Party_AdjustCoinsFar(-ROOST_PRICE);
  GameFlag_SetFar(FLAG_ROOST_PAID);
  Actor_SetAngleTowardFar(O, I, 0);
  Actor_SetAngleTowardFar(I, O, 20);
  Story_Speak(O, MsgRoostCantPay, 0);
  Story_Speak(I, MsgRoostIsaacKnow, 0);
  Story_Speak(A, MsgRoostAjaHis, 0);
  Story_Walk(O, 376, 184);
  Story_Walk(O, 376, 216);
  Story_Walk(O, 376, 264);
  Story_Place(O, -64, -64); /* home, to tell his girl */
}
void Roost_AjaAndTheMan(void) {
  static const s16 atTheStairs[3][2] = {{340, 188}, {332, 160}, {356, 208}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 368, 180);
  Lamp_Friends(atTheStairs, A);
  Actor_SetAngleTowardFar(I, A, 0);
  Actor_SetAngleTowardFar(A, O, 20);
  Story_Speak(A, MsgRoostCount, 0);
  Story_Speak(O, MsgRoostDid, 0);
  Story_Speak(G, MsgRoostGaretWhat, 0);
  Actor_SetAngleTowardFar(A, G, 20);
  Story_Speak(A, MsgRoostAjaGave, 0);
  Story_Speak(G, MsgRoostGaretHungry, 0);
  Story_Speak(A, MsgRoostAjaYes, 0);
  Event_WaitFramesFar(30);
  Actor_SetAngleTowardFar(I, O, 40);
  Actor_SetAngleTowardFar(I, A, 10);
  Story_Speak(I, MsgRoostIsaacBack, 0);
  Actor_SetAngleTowardFar(A, I, 20);
  Roost_Offer();
  if (!GameFlag_GetFar(FLAG_ROOST_PAID)) {
    Event_WaitFramesFar(20);
    Story_Speak(M, MsgRoostMiaWhere, 0);
    Story_Speak(A, MsgRoostAjaDown, 0);
  }
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_ROOST_MET);
  Event_EndFar();
}
void Roost_TalkToAja(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(A, I, 6);
  if (GameFlag_GetFar(FLAG_REACH_DRAINED)) {
    Story_Speak(A, MsgRoostAjaDry, 0);
    Story_Speak(G, MsgRoostGaretGood, 0);
  } else if (GameFlag_GetFar(FLAG_ROOST_PAID)) Story_Speak(A, MsgRoostAjaNext, 0);
  else Roost_Offer();
  Event_EndFar();
}
#undef A
#undef O

/* Reedhaven, on the western beach: Bram and the families who would not draw lots, and the boat they are building out of their houses (lines approved 25
 * and 29 December 2026). The woman they speak of is Vaelen, and M is Makaria (docs/namaris-story.md); nobody here can say either. */
#define B ACTOR_HAVEN_BRAM
#define K ACTOR_HAVEN_CHILD
static const s16 sByTheBoat[3][2] = {{300, 284}, {308, 262}, {328, 256}}; /* Garet, Ivan, Mia */
void Haven_TalkToBram(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(B, I, 6);
  if (GameFlag_GetFar(FLAG_HAVEN_STEWARD_GONE)) { /* the tar is dry: over to Namaris, with their own ship behind */
    if (Story_Ask(B, MsgHavenBramReady)) {
      s32 berth = NerethBeach_Encode(NAMARIS_BERTH_X, NAMARIS_BERTH_Z, 3);
      Story_Speak(B, MsgHavenBramOver, 0);
      GameFlag_SetByteFar(FLAG_LOWER_WORLD_SHIP_BEACH_DATA0, berth & 255);
      GameFlag_SetByteFar(FLAG_LOWER_WORLD_SHIP_BEACH_DATA1, berth >> 8 & 255);
      GameFlag_SetByteFar(FLAG_LOWER_WORLD_SHIP_BEACH_DATA2, berth >> 16 & 255);
      GameFlag_ClearFar(FLAG_LOWER_WORLD_SHIP_EAST_DOCK);
      GameFlag_SetFar(FLAG_LOWER_WORLD_SHIP_BEACH);
      GameFlag_SetFar(FLAG_HAVEN_SAILED);
      Event_SetExitRequestFar(5);
    } else Story_Speak(B, MsgHavenBramWait, 0);
  } else if (GameFlag_GetFar(FLAG_HAVEN_DONE)) Story_Speak(B, MsgHavenBramTar, 0);
  else if (GameFlag_GetFar(FLAG_HAVEN_NAILS)) {
    Story_Speak(B, MsgHavenBramAll, 0);
    Story_Speak(I, MsgHavenIsaacLeave, 0);
    Event_WaitFramesFar(20);
    Actor_ArmCallbackFar(B, FACING_SOUTHWEST, 40); /* the camp */
    Actor_SetAngleTowardFar(B, I, 10);
    Story_Speak(B, MsgHavenBramTake, 0);
    GameFlag_SetFar(FLAG_HAVEN_DONE);
  } else if (GameFlag_GetFar(FLAG_HAVEN_MET)) Story_Speak(B, GameFlag_GetFar(FLAG_REACH_DRAINED) ? MsgHavenBramNailsDry : MsgHavenBramNails, 0);
  else {
    Story_Walk(I, 324, 282);
    Lamp_Friends(sByTheBoat, B);
    Actor_SetAngleTowardFar(I, B, 0);
    Actor_SetAngleTowardFar(B, I, 20);
    Story_Speak(B, MsgHavenBramNames, 0);
    Story_Speak(I, MsgHavenIsaacWhere, 0);
    Actor_ArmCallbackFar(B, FACING_NORTH, 40); /* out over the water */
    Story_Speak(B, MsgHavenBramNamaris, 0);
    Story_Say(V, B, MsgHavenIvanWho);
    Story_Speak(B, MsgHavenBramWoman, 0);
    Event_WaitFramesFar(30);
    Actor_SetAngleTowardFar(G, I, 10);
    Story_Speak(G, MsgHavenGaretBet, 0);
    Event_WaitFramesFar(30);
    Actor_SetAngleTowardFar(B, I, 20);
    Story_Speak(B, GameFlag_GetFar(FLAG_REACH_DRAINED) ? MsgHavenBramNailsDry : MsgHavenBramNails, 0);
    Lamp_Friends(0, 0);
    GameFlag_SetFar(FLAG_HAVEN_MET);
  }
  Event_EndFar();
}
static const s16 sByTheChild[3][2] = {{256, 208}, {272, 224}, {296, 196}};
void Haven_TalkToChild(void) {
  Event_StartFar();
  Story_Walk(I, 274, 194);
  Lamp_Friends(sByTheChild, K);
  Actor_SetAngleTowardFar(I, K, 0);
  Actor_SetAngleTowardFar(K, I, 10);
  Story_Speak(K, MsgHavenChildSun, 0);
  Story_Say(M, K, MsgHavenMiaSun);
  Event_WaitFramesFar(20);
  Story_Speak(K, MsgHavenChildHurt, 0);
  Story_Speak(M, MsgHavenMiaLong, 0);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  Event_EndFar();
}
static const s16 sAtTheLetter[3][2] = {{216, 344}, {252, 344}, {200, 332}};
void Haven_ReadLetter(void) {
  Event_StartFar();
  Event_SetMessageIdFar(MsgHavenLetter);
  Event_ShowMessageAndWaitFar(-1, 0);
  Lamp_Friends(sAtTheLetter, I);
  Story_Say(G, V, MsgHavenGaretM);
  Event_WaitFramesFar(20);
  Story_Speak(V, MsgHavenIvanM, 0);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  Event_EndFar();
}
#undef B
#undef K

/* Melinoe of Namaris on the Last Quays' hill, with the book she writes the true numbers in. She is not named (docs/namaris-story.md). */
#define N ACTOR_QUAY_MELINOE
#define Q ACTOR_FIRST_PLACED /* the man at the top of the stairs */
void Reach_Melinoe(void) {
  static const s16 onTheRoad[3][2] = {{332, 156}, {400, 156}, {340, 176}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 364, 156);
  Lamp_Friends(onTheRoad, N);
  Actor_SetAngleTowardFar(I, N, 0);
  Actor_SetAngleTowardFar(N, Q, 0);
  Actor_SetAngleTowardFar(Q, N, 20);
  Story_Speak(N, MsgMelinoeDown, 0);
  Story_Speak(Q, MsgMelinoeMan, 0);
  Story_Walk(Q, 540, 184);
  Actor_ArmCallbackFar(Q, FACING_SOUTH, 0);
  Event_WaitFramesFar(30);
  Actor_ArmCallbackFar(N, FACING_SOUTH, 40); /* out at the water, and down at her book */
  Story_Speak(V, MsgMelinoeBook, 0);
  Actor_SetAngleTowardFar(N, V, 40);
  Story_Speak(N, MsgMelinoePlease, 0);
  Story_Speak(V, MsgMelinoeWhy, 0);
  Story_Speak(N, MsgMelinoeScared, 0);
  Actor_SetAngleTowardFar(N, I, 0);
  Story_Speak(I, MsgMelinoeHow, 0);
  Event_WaitFramesFar(40);
  Story_Speak(N, MsgMelinoeNine, 0);
  Event_WaitFramesFar(50);
  Actor_ArmCallbackFar(N, FACING_SOUTH, 20);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_MELINOE_MET);
  Event_EndFar();
}
#undef N
#undef Q

/* Linna, who guards the Undertow's door for people who lied to her, and lets the party in (docs/namaris-story.md; the author, 29 December 2026: "I'll let you decide"). */
#define L ACTOR_UNDER_LINNA
#define A ACTOR_UNDER_ACHLYS
void Reach_LinnaAtTheDoor(void) {
  static const s16 behind[3][2] = {{92, 100}, {92, 124}, {116, 136}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 116, 112);
  Lamp_Friends(behind, L);
  Actor_SetAngleTowardFar(I, L, 0);
  Actor_SetAngleTowardFar(L, I, 20);
  Story_Speak(L, MsgLinnaStop, 0);
  Story_Speak(I, MsgLinnaPeople, 0);
  Actor_ArmCallbackFar(L, FACING_EAST, 50); /* out over the water */
  Actor_SetAngleTowardFar(L, I, 10);
  Story_Speak(L, MsgLinnaEmpty, 0);
  Event_WaitFramesFar(30);
  Story_Speak(I, MsgLinnaName, 0);
  Story_Speak(L, MsgLinnaLinna, 0);
  Story_Walk(L, 152, 100); /* out of the way */
  Actor_ArmCallbackFar(L, FACING_SOUTHWEST, 10);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_LINNA_MET);
  Event_EndFar();
}
/* The drains are open. Her captain has come back, and stands between her and the door. Nobody can get there in time, and nothing brings her back. */
void Reach_LinnaDies(void) {
  static const s16 inTheDrain[3][2] = {{190, 156}, {236, 136}, {240, 160}}; /* Garet, Ivan, Mia */
  s32 i;
  Event_StartFar();
  Story_Place(A, 120, 104);
  Story_Place(L, 144, 112);
  Actor_SetAngleTowardFar(L, A, 0);
  Actor_SetAngleTowardFar(A, L, 0);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(168), -1, PIXELS(140), 1);
  Lamp_Friends(inTheDrain, A);
  Story_Walk(I, 204, 136);
  Actor_SetAngleTowardFar(I, A, 30);
  Actor_SetAngleTowardFar(A, I, 30);
  Actor_SetAngleTowardFar(L, I, 0);
  Story_Speak(A, MsgLinnaDrains, 0);
  Story_Speak(I, MsgLinnaIsaacDid, 0);
  Event_WaitFramesFar(20);
  Story_Speak(A, MsgLinnaLetIn, 0);
  Event_WaitFramesFar(30);
  Story_Speak(I, MsgLinnaNobody, 0);
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(L, A, 30);
  Story_Speak(L, MsgLinnaTold, 0);
  Actor_SetAngleTowardFar(A, L, 40);
  Story_Speak(A, MsgLinnaThank, 0);
  Event_WaitFramesFar(30);
  Story_Walk(A, 130, 107);
  Sound_PlaySongFar(SE_HEAVY_IMPACT);
  for (i = 0; i < 2; i++) {
    Actor_ConfigureSpriteColorFar(L, SPRITE_COLOR_WHITE);
    Event_WaitFramesFar(3);
    Actor_ConfigureSpriteColorFar(L, SPRITE_COLOR_NORMAL);
    Event_WaitFramesFar(3);
  }
  Story_Place(L, 520, -64);
  Story_Place(ACTOR_UNDER_FALLEN, 148, 118);
  Sound_PlaySongFar(SE_THUMP);
  Event_WaitFramesFar(80);
  Actor_SetSpeedParametersFar(G, Q16_ONE * 3, Q16_ONE);
  Story_Walk(G, 180, 138);
  Actor_SetAngleTowardFar(G, A, 0);
  Story_Speak(G, MsgLinnaKid, 0);
  Actor_SetAngleTowardFar(A, G, 30);
  Story_Speak(A, MsgLinnaOrders, 0);
  Story_Walk(A, 120, 96);
  Story_Walk(A, 120, 76);
  Story_Place(A, 520, -64);
  Sound_PlaySongFar(SE_GATE_MOVE);
  Event_WaitFramesFar(30);
  Story_Walk(G, 170, 104);
  Story_Walk(G, 124, 92);
  Actor_ArmCallbackFar(G, FACING_NORTH, 20);
  Sound_PlaySongFar(SE_THUMP);
  Event_WaitFramesFar(30);
  Story_Speak(G, MsgLinnaShut, 0);
  Story_Walk(I, 172, 122);
  Actor_SetAngleTowardFar(I, ACTOR_UNDER_FALLEN, 10);
  Story_Speak(I, MsgLinnaHelp, 0);
  Story_Walk(M, 172, 146);
  Story_Walk(M, 148, 146);
  Actor_SetAngleTowardFar(M, ACTOR_UNDER_FALLEN, 90);
  Story_Speak(M, MsgLinnaGone, 0);
  Actor_SetAngleTowardFar(G, ACTOR_UNDER_FALLEN, 0);
  Event_WaitFramesFar(120);
  GameFlag_SetFar(FLAG_LINNA_DEAD);
  Event_EndFar();
}
#undef L
#undef A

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
  if (GameFlag_GetFar(FLAG_LINNA_DEAD) && GameFlag_GetFar(FLAG_LINNA_ASKED_FOR)) {
    Story_Speak(B, MsgLinnaBoy, 0);
    Actor_ArmCallbackFar(I, FACING_SOUTH, 90); /* nobody answers him */
    Event_EndFar();
    return;
  }
  Story_Speak(B, MsgDryBoy, 0);
  Story_Speak(M, MsgDryMiaGood, 0);
  GameFlag_SetFar(FLAG_LINNA_ASKED_FOR); /* the next time, he asks */
  Event_EndFar();
}
#undef B

/* The Sealed Infirmary: the sick of the hill were barred in and left. Kegare wears Mia's face still, and stayed when nobody else did (lines approved 24
 * December 2026; the stove's, 29 December). */
#define K ACTOR_INFIRM_KEGARE
#define O ACTOR_INFIRM_OLD_WOMAN
static const s16 sAtTheDoor[3][2] = {{208, 168}, {256, 168}, {232, 188}}; /* Garet, Ivan, Mia */
static const s16 sInTheWard[3][2] = {{104, 92}, {124, 88}, {56, 86}};
/* The Wraith stands under the window of the front ward from the time Kegare has said her name until Ivan has answered. */
static s32 Infirm_WraithRow(void) { return GameFlag_GetFar(FLAG_DARK_RIFT_KARIS_BEATEN) ? ACTOR_INFIRM_WRAITH : ACTOR_INFIRM_HOODED; }
void Infirm_Enter(void) {
  if (GameFlag_GetFar(FLAG_INFIRM_KEGARE) && !GameFlag_GetFar(FLAG_INFIRM_WRAITH)) Story_Place(Infirm_WraithRow(), 216, 72);
}
void Infirm_DoorOpened(void) {
  Event_StartFar();
  Story_Walk(I, 232, 168);
  Lamp_Friends(sAtTheDoor, I);
  Actor_ArmCallbackFar(G, FACING_SOUTH, 30); /* back at the door */
  Story_Speak(G, MsgInfirmGaretBar, 0);
  Actor_ArmCallbackFar(I, FACING_NORTH, 30);
  Story_Speak(I, MsgInfirmIsaacOpen, 0);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_INFIRM_OPENED);
  Event_EndFar();
}
void Infirm_TalkToKegare(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_INFIRM_KEGARE)) {
    Actor_SetAngleTowardFar(K, I, 6);
    Story_Speak(K, GameFlag_GetFar(FLAG_REACH_DRAINED) ? MsgInfirmKegareAfter : MsgInfirmKegare, 0);
    Event_EndFar();
    return;
  }
  if (Actor_GetByIdFar(I)->z.part.pixel > 96) Story_Walk(I, 56, 88);
  Story_Walk(I, 80, 88);
  Story_Walk(K, 56, 108); /* up between the beds */
  Lamp_Friends(sInTheWard, K);
  Actor_SetAngleTowardFar(I, K, 0);
  Actor_SetAngleTowardFar(K, M, 30);
  Story_Speak(M, MsgInfirmMiaStayed, 0);
  Event_WaitFramesFar(20);
  Story_Speak(K, MsgInfirmKegareNobody, 0);
  Event_WaitFramesFar(30);
  Story_Speak(M, MsgInfirmMiaWorst, 0);
  Actor_SetAngleTowardFar(K, O, 20);
  Actor_SetAngleTowardFar(M, O, 40);
  Story_Speak(O, MsgInfirmWomanTwo, 0);
  Event_WaitFramesFar(30);
  Story_Speak(K, MsgInfirmKegareMe, 0);
  Story_Speak(O, MsgInfirmWomanName, 0);
  Actor_SetAngleTowardFar(K, M, 60);
  Actor_SetAngleTowardFar(K, O, 40);
  Story_Speak(K, MsgInfirmKegareName, 0);
  Event_WaitFramesFar(40);
  Story_Speak(O, MsgInfirmWomanThanks, 0);
  Event_WaitFramesFar(60);
  Actor_ArmCallbackFar(G, FACING_NORTH, 40); /* the stove */
  Story_Speak(G, MsgInfirmGaretCold, 0);
  Actor_SetAngleTowardFar(K, G, 20);
  Story_Speak(K, MsgInfirmKegareSword, 0);
  Actor_SetAngleTowardFar(M, K, 20);
  Story_Speak(M, MsgInfirmMiaSorry, 0);
  Actor_SetAngleTowardFar(K, M, 30);
  Story_Speak(K, MsgInfirmKegareTook, 0);
  Event_WaitFramesFar(40);
  Story_Walk(K, 56, 136);
  Actor_ArmCallbackFar(K, FACING_WEST, 10);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_INFIRM_KEGARE);
  Infirm_Enter();
  Event_EndFar();
}
/* She asks Ivan one thing, and is gone before he can answer what she says to it. */
void Infirm_TalkToWraith(void) {
  static const s16 byTheWindow[3][2] = {{232, 138}, {204, 96}, {232, 120}};
  s32 w = Infirm_WraithRow();
  Event_StartFar();
  Story_Walk(I, 232, 104);
  Lamp_Friends(byTheWindow, w);
  Actor_SetAngleTowardFar(I, w, 30);
  Actor_SetAngleTowardFar(w, V, 40); /* only at him */
  Story_Speak(w, MsgInfirmWraithAsk, 0);
  Event_WaitFramesFar(30);
  Story_Speak(V, MsgInfirmIvanCourse, 0);
  Event_WaitFramesFar(50);
  Story_Speak(w, MsgInfirmWraithDidnt, 0);
  Event_WaitFramesFar(20);
  Actor_ConfigureSpriteColorFar(w, SPRITE_COLOR_HIDDEN);
  Event_WaitFramesFar(5);
  Actor_ConfigureSpriteColorFar(w, SPRITE_COLOR_NORMAL);
  Event_WaitFramesFar(3);
  Actor_ConfigureSpriteColorFar(w, SPRITE_COLOR_HIDDEN);
  Story_Place(w, 520, 400);
  Story_Walk(V, 212, 84);
  Actor_ArmCallbackFar(V, FACING_EAST, 30);
  Actor_ArmCallbackFar(V, FACING_WEST, 50);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_INFIRM_WRAITH);
  Event_EndFar();
}
#undef K
#undef O

/* The Cascade Grotto (docs/namaris-story.md; the lines shown to the author, 29 December 2026). ??? and Heart stand across the water, where nobody can reach them.
 * ??? says nothing. */
#define E ACTOR_GROTTO_EMPYROR
#define H ACTOR_GROTTO_HEART
void Grotto_AcrossTheWater(void) {
  static const s16 onTheShore[3][2] = {{484, 916}, {548, 912}, {568, 896}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Place(E, 520, 668);
  Story_Place(H, 548, 660);
  Actor_ArmCallbackFar(E, FACING_NORTH, 0);
  Actor_ArmCallbackFar(H, FACING_SOUTH, 0);
  Story_Walk(I, 516, 896);
  Lamp_Friends(onTheShore, E);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(520), -1, PIXELS(700), 1);
  Event_WaitFramesFar(50);
  Actor_ArmCallbackFar(E, FACING_SOUTH, 90); /* she turns, and sees them */
  Actor_SetAngleTowardFar(H, E, 40);
  Actor_ArmCallbackFar(E, FACING_NORTHEAST, 10);
  Story_Walk(E, 536, 652);
  Story_Walk(E, 536, 632);
  Story_Place(E, -64, -64);
  Actor_ArmCallbackFar(H, FACING_SOUTH, 40);
  Story_Walk(H, 536, 652);
  Story_Walk(H, 536, 632);
  Story_Place(H, -64, -64);
  Event_WaitFramesFar(30);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(520), -1, PIXELS(890), 1);
  Event_WaitFramesFar(30);
  Story_Speak(G, MsgGrottoGaretHer, 0);
  Story_Speak(V, MsgGrottoIvanLooked, 0);
  Event_WaitFramesFar(30);
  Actor_SetAngleTowardFar(I, G, 20);
  Story_Speak(I, MsgGrottoIsaacMove, 0);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_GROTTO_SEEN);
  Event_EndFar();
}
#undef H
#undef E
void Grotto_IvanTooHeavy(void) {
  struct Actor *leader = Actor_GetByIdFar(I);
  s32 x = leader->x.part.pixel, z = leader->z.part.pixel;
  Actor_SetHorizontalPositionWithTerrainFar(V, leader->x.fixed, leader->z.fixed);
  Story_Walk(V, x + 20, z + 12);
  Actor_ArmCallbackFar(V, FACING_NORTH, 20);
  Story_Speak(V, MsgGrottoIvanHeavy, 0);
  Story_Walk(V, x, z);
  Story_Place(V, 0, 0);
}

/* The rope bridge. The far side is hers; the man is still on ours. The room starts and ends the event, and the fight. */
#define K ACTOR_BRIDGE_KERES
#define W ACTOR_BRIDGE_MOTHER
#define C ACTOR_BRIDGE_GIRL
#define N ACTOR_BRIDGE_MAN
void Grotto_AtTheBridge(void) {
  static const s16 onTheRope[3][2] = {{264, 300}, {280, 320}, {264, 344}}; /* Garet, Ivan, Mia, one behind the other */
  static const s16 atItsFoot[3][2] = {{240, 500}, {304, 500}, {304, 524}};
  Story_Walk(I, 272, 484);
  Lamp_Friends(atItsFoot, K);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(256), -1, PIXELS(216), 1);
  Event_WaitFramesFar(40);
  Actor_SetAngleTowardFar(K, W, 0);
  Story_Speak(W, MsgBridgeMother, 0);
  Story_Speak(K, MsgBridgeRope, 0);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(272), -1, PIXELS(520), 1);
  Story_Place(N, 272, 640);
  Actor_SetSpeedParametersFar(N, Q16_ONE * 3, Q16_ONE);
  Story_Walk(N, 272, 548);
  Story_Speak(N, MsgBridgeWait, 0);
  Actor_SetAngleTowardFar(G, N, 0);
  Actor_SetAngleTowardFar(I, N, 20);
  Actor_ArmCallbackFar(G, FACING_NORTH, 10);
  Story_Speak(G, MsgBridgeGaret, 0);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(272), -1, PIXELS(240), 1);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 20);
  Story_Speak(K, MsgBridgeAlways, 0);
  Event_WaitFramesFar(20);
  Actor_SetSpeedParametersFar(I, Q16_ONE * 3, Q16_ONE);
  Story_Walk(I, 272, 228);
  Lamp_Friends(onTheRope, K);
  Story_Speak(I, MsgBridgeSpear, 0);
  Story_Speak(K, MsgBridgeSnaps, 0);
  Event_WaitFramesFar(30);
  Story_Speak(I, MsgBridgeHold, 0);
  Event_WaitFramesFar(50);
  Story_Speak(K, MsgBridgeMoving, 0);
  Story_Speak(I, MsgBridgeNo, 0);
  Event_WaitFramesFar(20);
}
void Grotto_LeaveItUp(void) {
  static const s16 onHerSide[3][2] = {{324, 206}, {346, 204}, {318, 186}}; /* Garet, Ivan, Mia, clear of the bridge */
  s32 i;
  Event_StartFar();
  GameFlag_ClearFar(FLAG_GROTTO_PENDING);
  Story_Place(K, 256, 172);
  Story_Place(W, 228, 184);
  Story_Place(C, 208, 176);
  Story_Place(N, 272, 548);
  Actor_ArmCallbackFar(N, FACING_NORTH, 0);
  Story_Walk(I, 304, 196);
  Lamp_Friends(onHerSide, K);
  Actor_SetAngleTowardFar(I, K, 0);
  Actor_SetAngleTowardFar(K, I, 30);
  Story_Speak(K, MsgBridgeOw, 0);
  Actor_SetSpeedParametersFar(N, Q16_ONE * 3, Q16_ONE);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(272), -1, PIXELS(300), 1);
  Story_Walk(N, 272, 420);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(272), -1, PIXELS(200), 1);
  Story_Walk(N, 272, 204);
  Story_Walk(N, 252, 194);
  Actor_SetAngleTowardFar(W, N, 0);
  Actor_SetAngleTowardFar(C, N, 0);
  Actor_SetAngleTowardFar(N, W, 20);
  Story_Speak(W, MsgBridgeLate, 0);
  Story_Speak(N, MsgBridgeShoe, 0);
  Event_WaitFramesFar(40);
  Story_Speak(M, MsgBridgeWhere, 0);
  Actor_SetAngleTowardFar(K, M, 20);
  Story_Speak(K, MsgBridgeNamaris, 0);
  Event_WaitFramesFar(20);
  Story_Speak(M, MsgBridgeBeds, 0);
  Event_WaitFramesFar(70);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 30);
  Story_Speak(K, MsgBridgeGoing, 0);
  Story_Walk(K, 268, 156);
  Story_Walk(K, 344, 150);
  Story_Walk(K, 344, 128);
  Story_Place(K, -64, -64);
  Actor_SetSpeedParametersFar(N, Q16_ONE * 3 / 2, Q16_ONE);
  Actor_ResetAndSetPositionInMode2Far(N, 280, 158); /* the three of them together, and out by the way she went */
  Actor_ResetAndSetPositionInMode2Far(W, 256, 158);
  Actor_ResetAndSetPositionInMode2Far(C, 236, 160);
  for (i = W; i <= N; i++) Actor_WaitForMoveByIdFar(i);
  for (i = N; i >= W; i--) {
    s32 n;
    for (n = W; n <= i; n++) Actor_ResetAndSetPositionInMode2Far(n, 344 - (i - n) * 22, 150);
    for (n = W; n <= i; n++) Actor_WaitForMoveByIdFar(n);
    Story_Walk(i, 344, 128);
    Story_Place(i, -64, -64);
  }
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_GROTTO_DONE);
  Event_EndFar();
}
#undef N
#undef C
#undef W
#undef K

/* The end of the Drowned Reach: Maelis, the king's steward, at Bram's boat (docs/namaris-story.md; the author's yes, 29 December 2026). She was told to let them
 * come. There are six places, and she is afraid for hers. The room begins and ends the event, and the fight. */
#define S ACTOR_HAVEN_STEWARD
#define D ACTOR_HAVEN_SOLDIER
void Haven_StewardAtTheBoat(void) {
  static const s16 beforeHer[3][2] = {{312, 364}, {376, 358}, {408, 350}}; /* Garet, Ivan, Mia */
  Story_Walk(I, 344, 356);
  Lamp_Friends(beforeHer, S);
  Actor_SetAngleTowardFar(I, S, 0);
  Actor_SetAngleTowardFar(S, I, 20);
  Story_Speak(S, MsgStewardBoat, 0);
  Story_Speak(G, MsgStewardWho, 0);
  Event_WaitFramesFar(20);
  Story_Speak(S, MsgStewardMaelis, 0);
  if (GameFlag_GetFar(FLAG_OFFICE_LETTER)) {
    Story_Speak(M, MsgStewardLetter, 0);
    Story_Speak(I, MsgStewardFinish, 0);
  }
  Actor_ArmCallbackFar(S, FACING_EAST, 60); /* she can't look at them */
  Actor_SetAngleTowardFar(S, I, 10);
  Story_Speak(S, MsgStewardTold, 0);
  Story_Speak(V, MsgStewardWhy, 0);
  Story_Speak(S, MsgStewardSix, 0);
  Story_Speak(G, MsgStewardWhere, 0);
  Actor_SetAngleTowardFar(S, D, 30);
  Story_Speak(S, MsgStewardBurn, 0);
  Actor_ArmCallbackFar(D, FACING_NORTHEAST, 0);
  Actor_ArmCallbackFar(D + 1, FACING_NORTH, 20);
  Story_Speak(I, MsgStewardLeave, 0);
  Actor_SetAngleTowardFar(D, I, 0);
  Actor_SetAngleTowardFar(D + 1, I, 0);
  Actor_SetAngleTowardFar(S, I, 30);
}
void Haven_StewardGoes(void) {
  static const s16 beforeHer[3][2] = {{312, 364}, {376, 358}, {408, 350}};
  s32 i;
  Event_StartFar();
  GameFlag_ClearFar(FLAG_HAVEN_STEWARD_PENDING);
  Lamp_Friends(beforeHer, S);
  Sound_PlaySongFar(MUS_NERETH_MAELIS);
  for (i = 0; i < 2; i++) { /* the soldiers don't wait for her */
    Actor_SetSpeedParametersFar(D + i, Q16_ONE * 3, Q16_ONE);
    Actor_ResetAndSetPositionInMode2Far(D + i, 280, 336 + i * 14);
  }
  for (i = 0; i < 2; i++) Actor_WaitForMoveByIdFar(D + i);
  for (i = 0; i < 2; i++) Actor_ResetAndSetPositionInMode2Far(D + i, 296, 540 + i * 14);
  for (i = 0; i < 2; i++) Actor_WaitForMoveByIdFar(D + i);
  for (i = 0; i < 2; i++) Story_Place(D + i, -64, -64);
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(I, S, 0);
  Actor_SetAngleTowardFar(S, I, 20);
  Story_Speak(S, MsgStewardTake, 0);
  if (GameFlag_GetFar(FLAG_OFFICE_LETTER)) {
    Story_Speak(I, MsgStewardLooking, 0);
    Event_WaitFramesFar(60);
    Actor_ArmCallbackFar(S, FACING_WEST, 20);
    Story_Speak(S, MsgStewardStop, 0);
    Story_Speak(I, MsgStewardYou, 0);
  }
  Event_WaitFramesFar(30);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(300), -1, PIXELS(240), 1);
  Story_Walk(S, 324, 300);
  Story_Walk(S, 300, 210);
  Story_Walk(S, 300, 150);
  Story_Walk(S, 190, 142); /* away along the water */
  Story_Place(S, -64, -64);
  Event_WaitFramesFar(40);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(344), -1, PIXELS(344), 1);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_HAVEN_STEWARD_GONE);
  Event_EndFar();
}
#undef D
#undef S
