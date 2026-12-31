/* The Obsidian Expanse (docs/obsidian-story.md; lines approved by the author, 30 December 2026). Cinderpost: the woman who cooks, and Kaelen with her little
 * sister at the mouth of the mine. */
#define C ACTOR_CINDER_COOK
#define E ACTOR_CINDER_KAELEN
#define B ACTOR_CINDER_EBBA
void Cinder_EatFirst(void) {
  static const s16 byTheFire[3][2] = {{324, 432}, {350, 422}, {346, 392}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 330, 408);
  Lamp_Friends(byTheFire, C);
  Actor_SetAngleTowardFar(I, C, 0);
  Actor_SetAngleTowardFar(C, I, 20);
  Story_Speak(C, MsgCinderCookEat, 0);
  Story_Speak(G, MsgCinderGaretDig, 0);
  Actor_SetAngleTowardFar(C, G, 10);
  Story_Speak(C, MsgCinderCookAnyway, 0);
  Event_WaitFramesFar(60);
  Sound_PlaySongFar(SE_RECOVERY);
  Party_RestoreHpPpFar(1);
  Event_WaitFramesFar(60);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_CINDER_COOK);
  Event_EndFar();
}
void Cinder_TalkToCook(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(C, I, 6);
  if (GameFlag_GetFar(FLAG_VAELEN_WON)) {
    Story_Speak(C, GameFlag_GetFar(FLAG_KAELEN_SAVED) ? MsgCinderCookAfter : MsgCinderCookLeft, 0);
    Sound_PlaySongFar(SE_RECOVERY);
    Party_RestoreHpPpFar(1);
    Event_WaitFramesFar(40);
  } else if (Story_Ask(C, GameFlag_GetFar(FLAG_CINDER_MINE) ? MsgCinderCookBelow : MsgCinderCookMore)) {
    Event_WaitFramesFar(20);
    Sound_PlaySongFar(SE_RECOVERY);
    Party_RestoreHpPpFar(1);
    Event_WaitFramesFar(40);
  }
  Event_EndFar();
}
void Cinder_GetOut(void) {
  static const s16 beforeThem[3][2] = {{324, 226}, {376, 230}, {350, 248}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 350, 222);
  Lamp_Friends(beforeThem, E);
  Actor_ArmCallbackFar(I, FACING_NORTH, 20);
  Story_Speak(B, MsgCinderEbbaDown, 0);
  Story_Speak(E, MsgCinderKaelenFour, 0);
  Actor_SetAngleTowardFar(E, M, 0);
  Actor_SetAngleTowardFar(B, M, 0);
  Story_Speak(M, MsgCinderMiaAsleep, 0);
  Event_WaitFramesFar(20);
  Story_Speak(E, MsgCinderKaelenCarried, 0);
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(E, I, 0);
  Actor_SetAngleTowardFar(B, I, 0);
  Story_Speak(I, MsgCinderIsaacSix, 0);
  Event_WaitFramesFar(30);
  Story_Speak(E, MsgCinderKaelenNotTrue, 0);
  Actor_SetAngleTowardFar(E, V, 10);
  Story_Speak(V, MsgCinderIvanTold, 0);
  Actor_SetAngleTowardFar(B, E, 50); /* Ebba looks at her */
  Actor_SetAngleTowardFar(E, B, 40);
  Actor_SetAngleTowardFar(E, I, 20);
  Story_Speak(E, MsgCinderKaelenOut, 0);
  Actor_ResetAndSetPositionInMode2Far(E, 352, 172);
  Actor_WaitForMoveByIdFar(E);
  Story_Walk(E, 352, 150);
  Story_Place(E, -64, -64);
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(B, I, 50); /* and then goes after her */
  Story_Walk(B, 352, 172);
  Story_Walk(B, 352, 150);
  Story_Place(B, -64, -64);
  Event_WaitFramesFar(30);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_CINDER_MINE);
  Event_EndFar();
}
#undef C
#undef E
#undef B

static void Obs_Look(s32 x, s32 z) {
  FieldCamera_SetSpeedParametersFar(Q16_ONE * 3, Q16_ONE / 4);
  FieldCamera_MoveWithinMapBoundsFar(PIXELS(x), -1, PIXELS(z), 1);
  FieldCamera_WaitForArrivalFar();
}
static void Obs_Shake(s32 sound, s32 frames) {
  Sound_PlaySongFar(sound);
  MapGrid_SetScreenShakeFar(PIXELS(1), PIXELS(1), Q16_ONE);
  Event_WaitFramesFar(frames);
  MapGrid_SetScreenShakeFar(0, 0, 0);
}
static void Obs_AllLookAt(s32 who) {
  Actor_SetAngleTowardFar(G, who, 0);
  Actor_SetAngleTowardFar(V, who, 0);
  Actor_SetAngleTowardFar(M, who, 0);
  Actor_SetAngleTowardFar(I, who, 10);
}
/* Somebody above the ground: no shadow, for it would lie far below them. */
static void Obs_InTheAir(s32 who, s32 x, s32 z, s32 height) {
  struct Actor *actor = Actor_GetByIdFar(who);
  actor->motionFlags = 0;
  Actor_SetSpritePriorityFar(who, 1);
  Actor_SetSpriteFlagsFar(actor, 0);
  actor->x.fixed = PIXELS(x);
  actor->z.fixed = PIXELS(z);
  actor->y.fixed = PIXELS(height);
}
/* Out of the fire, where nobody can walk. */
static void Obs_Rises(s32 who, s32 x, s32 z, s32 toX, s32 toZ) {
  struct Actor *actor = Actor_GetByIdFar(who);
  s32 i;
  Story_Place(who, x, z);
  for (i = 1; i <= 40; i++) {
    actor->x.fixed = PIXELS(x) + (toX - x) * i * (PIXELS(1) / 40);
    actor->z.fixed = PIXELS(z) + (toZ - z) * i * (PIXELS(1) / 40);
    Event_WaitFramesFar(1);
  }
}
static void Obs_FliesOff(s32 who, s32 x, s32 z, s32 height) {
  s32 y;
  for (y = height; y < height + 220; y += 4) {
    Obs_InTheAir(who, x + (y - height) / 8, z, y);
    Event_WaitFramesFar(1);
  }
  Story_Place(who, -64, -64);
}

/* ---- the Broken Pillar ---- */
#define K ACTOR_PILLAR_KAELEN
#define E ACTOR_PILLAR_EBBA
#define L ACTOR_PILLAR_VAELEN
static const s16 sBeforeKaelen[3][2] = {{300, 262}, {356, 264}, {330, 284}}; /* Garet, Ivan, Mia */
void Pillar_CrustTold(void) {
  GameFlag_SetFar(FLAG_PILLAR_CRUST_TOLD);
  Story_Speak(G, MsgPillarCrust, 0);
}
void Pillar_LastWarning(void) {
  Event_StartFar();
  Story_Walk(I, 328, 240);
  Lamp_Friends(sBeforeKaelen, K);
  Actor_ArmCallbackFar(I, FACING_NORTH, 20);
  Story_Speak(K, MsgPillarKaelenLeave, 0);
  Story_Speak(G, MsgPillarGaretCome, 0);
  Actor_SetAngleTowardFar(K, G, 10);
  Story_Speak(K, MsgPillarKaelenTwo, 0);
  Story_Speak(M, MsgPillarMiaLied, 0);
  Actor_SetAngleTowardFar(K, M, 30);
  Story_Speak(K, MsgPillarKaelenTook, 0);
  Story_Walk(E, 268, 200);
  Actor_SetAngleTowardFar(E, K, 0);
  Story_Speak(E, MsgPillarEbbaKaelen, 0);
  Actor_SetAngleTowardFar(K, E, 20);
  Story_Speak(K, MsgPillarKaelenBehind, 0);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 30);
}
/* The gate and what can be walked on under it; the copies are kept where nobody goes. */
static void Obs_Gate(s32 down) {
  MapGrid_CopyMetatileCellsRectFar(PILLAR_GATE_KEPT_X + (down ? 2 : 0), PILLAR_GATE_KEPT_Z, 2, 3, PILLAR_GATE_LEFT, PILLAR_GATE_TOP);
  MapGrid_CopyMetatileCellsRectFar(PILLAR_WIDE + PILLAR_GATE_KEPT_X + (down ? 2 : 0), PILLAR_GATE_KEPT_Z, 2, 3, PILLAR_WIDE + PILLAR_GATE_LEFT, PILLAR_GATE_TOP);
  MapGrid_CopyCellAttributeRectFar(PILLAR_GATE_KEPT_X + (down ? 2 : 0), PILLAR_GATE_KEPT_Z, 2, 3, PILLAR_GATE_LEFT, PILLAR_GATE_TOP);
}
void Pillar_GateFalls(void) {
  s32 i;
  Event_StartFar();
  GameFlag_ClearFar(FLAG_KAELEN_PENDING);
  Lamp_Friends(sBeforeKaelen, K);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Story_Place(E, 268, 200);
  Actor_SetAngleTowardFar(E, K, 0);
  Event_WaitFramesFar(30);
  Story_Speak(I, MsgPillarIsaacFight, 0);
  Event_WaitFramesFar(40);
  Actor_SetAngleTowardFar(K, E, 10);
  Story_Speak(K, MsgPillarKaelenBelow, 0);
  /* the miners first, then Ebba, then she */
  Actor_ResetAndSetPositionInMode2Far(E, 184, 178);
  Obs_Look(200, 190);
  for (i = ACTOR_PILLAR_MINER; i <= ACTOR_PILLAR_MINER_THREE; i++) {
    Story_Walk(i, 160, 164);
    Story_Walk(i, 160, 136);
    Story_Place(i, -64, -64);
  }
  Actor_WaitForMoveByIdFar(E);
  Story_Walk(E, 160, 164);
  Actor_ResetAndSetPositionInMode2Far(K, 196, 186);
  Story_Walk(E, 152, 134);
  Actor_WaitForMoveByIdFar(K);
  /* and somebody has come in on the other side */
  Story_Place(L, 496, 164);
  Actor_ArmCallbackFar(L, FACING_SOUTH, 0);
  Obs_Look(440, 190);
  Story_Walk(L, 480, 184);
  Actor_ArmCallbackFar(L, FACING_WEST, 60);
  Obs_AllLookAt(L);
  Story_Walk(K, 166, 164);
  Story_Walk(K, 168, 140);
  Obs_Look(200, 190);
  Event_WaitFramesFar(10);
  Obs_Gate(1);
  Obs_Shake(SE_GATE_MOVE, 8);
  Obs_Shake(SE_CRASH, 24);
  Actor_ArmCallbackFar(E, FACING_SOUTH, 0);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 50);
  Actor_ArmCallbackFar(K, FACING_SOUTHEAST, 20);
  Story_Speak(K, MsgPillarMaam, 0);
  Obs_Look(440, 190);
  Event_WaitFramesFar(50); /* she looks, and goes */
  Actor_ArmCallbackFar(L, FACING_NORTH, 20);
  Story_Walk(L, 496, 170);
  Story_Walk(L, 496, 138);
  Story_Place(L, -64, -64);
  Obs_Look(200, 190);
  Actor_SetAngleTowardFar(E, K, 20);
  Story_Speak(E, MsgPillarEbbaBack, 0);
  Event_WaitFramesFar(50);
  Story_Speak(K, MsgPillarKaelenKnows, 0);
  Actor_ArmCallbackFar(K, FACING_SOUTH, 30);
  Obs_Look(328, 230);
  Actor_SetAngleTowardFar(G, I, 0);
  Story_Speak(G, MsgPillarGaretAway, 0);
  Actor_SetAngleTowardFar(I, G, 30);
  FieldCamera_FollowActorFar(I, 1);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_KAELEN_WON);
  Event_EndFar();
}
s32 Pillar_LiftIt(void) {
  static const s16 atTheBars[3][2] = {{144, 168}, {184, 176}, {164, 194}}; /* Garet, Ivan, Mia */
  if (GameFlag_GetFar(FLAG_PILLAR_LEFT)) {
    Event_SetMessageIdFar(MsgPillarEmpty);
    Event_ShowMessageAndWaitFar(-1, 0);
  }
  Story_Walk(I, 164, 168);
  Lamp_Friends(atTheBars, I);
  Actor_ArmCallbackFar(G, FACING_NORTH, 0);
  Actor_ArmCallbackFar(I, FACING_NORTH, 10);
  if (!Story_Ask(G, MsgPillarLift)) {
    Lamp_Friends(0, 0);
    return 0;
  }
  Obs_Shake(SE_STONE_GRIND, 50);
  Obs_Shake(SE_GATE_MOVE, 20);
  Obs_Gate(0);
  Event_WaitFramesFar(20);
  if (!GameFlag_GetFar(FLAG_PILLAR_LEFT)) {
    Actor_ArmCallbackFar(K, FACING_SOUTH, 20);
    Story_Speak(K, MsgPillarKaelenThem, 0);
    Actor_ArmCallbackFar(K, FACING_NORTH, 10);
    Story_Place(K, -64, -64);
    Event_WaitFramesFar(10);
    Actor_ArmCallbackFar(E, FACING_NORTH, 10);
    Story_Place(E, -64, -64);
    Event_WaitFramesFar(20);
  }
  Lamp_Friends(0, 0);
  return 1;
}
s32 Pillar_LeaveThem(void) {
  s32 gone;
  if (GameFlag_GetFar(FLAG_PILLAR_BACK)) {
    Story_Speak(G, MsgPillarGaretCant, 0);
    Story_Walk(I, 484, 204);
    return 0;
  }
  gone = Story_Ask(M, MsgPillarLeave);
  if (!gone) Story_Walk(I, 470, 204);
  return gone;
}
#undef K
#undef E
#undef L
#define P ACTOR_PILLAR_PERSEPHONE
#define B ACTOR_PILLAR_BEAST
/* They have left the others, and the thing that was put in with them comes up on this side instead. */
void Pillar_BeastComes(void) {
  static const s16 beforeIt[3][2] = {{424, 214}, {424, 260}, {408, 238}}; /* Garet, Ivan, Mia */
  Story_Walk(I, 440, 238);
  Lamp_Friends(beforeIt, I);
  Obs_InTheAir(P, 404, 168, 46);
  Obs_Shake(SE_RUMBLE, 40);
  Sound_PlaySongFar(SE_FLAME_FLARE);
  Actor_ArmCallbackFar(I, FACING_EAST, 0);
  Obs_Rises(B, 542, 284, 502, 240);
  Obs_AllLookAt(B);
  Obs_Shake(SE_BOSS_ROAR, 30);
  Story_Speak(P, MsgCinderPerseYear, 0);
  Actor_SetAngleTowardFar(G, P, 30);
  Obs_FliesOff(P, 404, 168, 46);
  Obs_AllLookAt(B);
}
void Pillar_AfterBeast(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_CINDERBACK_PENDING);
  GameFlag_SetFar(FLAG_CINDERBACK_WON);
  Event_WaitFramesFar(30);
  Actor_ArmCallbackFar(I, FACING_WEST, 60); /* toward the gate */
  Event_EndFar();
}
#undef P
#undef B

/* ---- the Lava Altar ---- */
#define K ACTOR_ALTAR_KAELEN
#define E ACTOR_ALTAR_EBBA
#define P ACTOR_ALTAR_PERSEPHONE
#define B ACTOR_ALTAR_BEAST
#define A ACTOR_ALTAR_ATROPOS
static const s16 sOnTheShore[3][2] = {{256, 464}, {316, 466}, {288, 484}}; /* Garet, Ivan, Mia */
void Altar_BeastComes(void) {
  Event_StartFar();
  Story_Walk(I, 288, 460);
  Lamp_Friends(sOnTheShore, I);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Obs_Look(272, 230); /* the altar in the fire, and the way out to it gone down */
  Event_WaitFramesFar(80);
  Obs_InTheAir(P, 336, 372, 20);
  Actor_SetAngleTowardFar(G, P, 0);
  Actor_SetAngleTowardFar(V, P, 0);
  Actor_SetAngleTowardFar(M, P, 0);
  Obs_Look(288, 424);
  Event_WaitFramesFar(20);
  Story_Speak(P, MsgCinderPerseYear, 0);
  Obs_FliesOff(P, 336, 372, 20);
  Obs_Shake(SE_RUMBLE, 40);
  Sound_PlaySongFar(SE_FLAME_FLARE);
  Obs_Rises(B, 256, 350, 272, 410);
  Obs_Shake(SE_BOSS_ROAR, 30);
  Story_Walk(K, 340, 430);
  Actor_SetAngleTowardFar(K, B, 10);
  Story_Speak(K, MsgAltarKaelenEbba, 0);
  Obs_AllLookAt(B);
}
void Altar_InAMinute(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_CINDERBACK_PENDING);
  Lamp_Friends(sOnTheShore, I);
  Story_Place(K, 340, 430);
  Actor_ArmCallbackFar(K, FACING_WEST, 60);
  Story_Walk(E, 366, 436);
  Actor_SetAngleTowardFar(E, K, 30);
  Story_Speak(E, MsgAltarEbbaSword, 0);
  Event_WaitFramesFar(40);
  Story_Speak(K, MsgAltarKaelenMinute, 0);
  Event_WaitFramesFar(50);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_CINDERBACK_WON);
  Event_EndFar();
}
void Altar_TalkToEbba(void) {
  Event_StartFar();
  Actor_SetAngleTowardFar(E, I, 6);
  Story_Speak(E, MsgAltarEbbaBread, 0);
  Sound_PlaySongFar(SE_RECOVERY);
  Party_RestoreHpPpFar(1);
  Event_WaitFramesFar(40);
  Event_EndFar();
}
static void Altar_SheComes(s32 x, s32 z) {
  Sound_PlaySongFar(SE_WARP);
  Story_Place(A, x, z);
  Actor_ConfigureSpriteColorFar(A, SPRITE_COLOR_WHITE);
  Event_WaitFramesFar(8);
  Actor_ConfigureSpriteColorFar(A, SPRITE_COLOR_NORMAL);
}
void Altar_SheCounts(void) {
  s32 left = GameFlag_GetFar(FLAG_PILLAR_LEFT);
  Event_StartFar();
  Story_Walk(I, 288, 460);
  Lamp_Friends(sOnTheShore, I);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Obs_Look(288, 436);
  Altar_SheComes(272, 396);
  Actor_ArmCallbackFar(A, FACING_SOUTH, 0);
  Obs_AllLookAt(A);
  if (!left) {
    Actor_SetAngleTowardFar(K, A, 0);
    Actor_SetAngleTowardFar(E, A, 0);
  }
  Event_WaitFramesFar(30);
  if (GameFlag_GetFar(FLAG_DARK_ATROPOS_BEATEN)) Story_Speak(A, MsgAtroposAgain, 0);
  Story_Speak(A, MsgAtroposTwenty, 0);
  if (left) {
    Story_Speak(A, MsgAtroposGone, 0);
    Story_Speak(G, MsgAtroposGaretKaelen, 0);
    Actor_SetAngleTowardFar(A, I, 20);
    Story_Speak(A, MsgAtroposOnlyYou, 0);
    return;
  }
  Story_Speak(K, MsgAtroposKaelenWho, 0);
  Actor_SetAngleTowardFar(A, K, 20);
  Story_Speak(A, MsgAtroposLady, 0);
  Event_WaitFramesFar(20);
  Story_Speak(K, MsgAtroposKaelenWouldnt, 0);
  Actor_SetAngleTowardFar(I, K, 10);
  Story_Speak(I, MsgAtroposIsaacShut, 0);
  Event_WaitFramesFar(50);
  Story_Speak(A, MsgAtroposTake, 0);
  Story_Speak(G, MsgAtroposGaretWont, 0);
  Actor_SetAngleTowardFar(A, G, 0);
  Actor_SetAngleTowardFar(I, A, 20);
}
void Altar_AFireToKeep(void) {
  s32 i;
  Event_StartFar();
  GameFlag_ClearFar(FLAG_ALTAR_PENDING);
  Lamp_Friends(sOnTheShore, I);
  Story_Place(A, 272, 396);
  Actor_ArmCallbackFar(A, FACING_SOUTH, 0);
  Obs_AllLookAt(A);
  Event_WaitFramesFar(30);
  Story_Speak(A, MsgAtroposEnough, 0);
  Story_Speak(M, MsgAtroposMiaFor, 0);
  Actor_ArmCallbackFar(A, FACING_NORTH, 50);
  Story_Speak(A, MsgAtroposFire, 0);
  Event_WaitFramesFar(40);
  Story_AshLeaves(A);
  Event_WaitFramesFar(50);
  if (!GameFlag_GetFar(FLAG_PILLAR_LEFT)) {
    Actor_SetAngleTowardFar(K, E, 20);
    Story_Speak(K, MsgAltarKaelenUp, 0);
    for (i = ACTOR_ALTAR_MINER; i <= ACTOR_ALTAR_MINER_THREE; i++) Actor_ResetAndSetPositionInMode2Far(i, 326 + (i - ACTOR_ALTAR_MINER) * 14, 498);
    for (i = ACTOR_ALTAR_MINER; i <= ACTOR_ALTAR_MINER_THREE; i++) {
      Actor_WaitForMoveByIdFar(i);
      Story_Walk(i, 288, 530);
      Actor_ResetAndSetPositionInMode2Far(i, 264 + (i - ACTOR_ALTAR_MINER) * 16, 624);
    }
    Story_Walk(E, 330, 512);
    Actor_SetAngleTowardFar(I, K, 0);
    Story_Speak(I, MsgAltarIsaacYou, 0);
    Actor_SetAngleTowardFar(K, I, 20);
    Story_Speak(K, MsgAltarKaelenAsk, 0);
    Story_Walk(E, 288, 530);
    Actor_ResetAndSetPositionInMode2Far(E, 280, 632);
    Story_Walk(K, 340, 500);
    Story_Walk(K, 288, 540);
    Story_Walk(K, 280, 632);
    for (i = K; i <= ACTOR_ALTAR_MINER_THREE; i++) Story_Place(i, -64, -64);
    GameFlag_SetFar(FLAG_KAELEN_SAVED);
  }
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_ALTAR_WON);
  Event_EndFar();
}
#undef K
#undef E
#undef P
#undef B
#undef A

/* ---- the Warning Galleries ---- */
#define W ACTOR_GALLERY_WRAITH
#define A ACTOR_GALLERY_ACHLYS
#define N ACTOR_GALLERY_NEMESIS
void Gallery_Picture(s32 picture) {
  static const s16 behind[3][2] = {{-30, 22}, {28, 20}, {4, 36}}; /* Garet, Ivan, Mia, from where he stands */
  s16 at[3][2];
  s32 i, x, z, all = 1;
  Event_StartFar();
  Obs_Look(112 + picture * 128, 156); /* all of it on the screen */
  Event_SetMessageIdFar(MsgGalleryOne + picture);
  Event_ShowMessageAndWaitFar(-1, 0);
  GameFlag_SetFar(FLAG_GALLERY_SEEN + picture);
  for (i = 0; i < 5; i++) all &= GameFlag_GetFar(FLAG_GALLERY_SEEN + i) != 0;
  if (all && !GameFlag_GetFar(FLAG_GALLERY_TOLD)) {
    x = Actor_GetByIdFar(I)->x.part.pixel;
    z = Actor_GetByIdFar(I)->z.part.pixel;
    for (i = 0; i < 3; i++) {
      at[i][0] = x + behind[i][0];
      at[i][1] = z + behind[i][1];
    }
    Obs_Look(x, 188);
    Lamp_Friends(at, I);
    Actor_ArmCallbackFar(G, FACING_NORTH, 0);
    Actor_ArmCallbackFar(V, FACING_NORTH, 0);
    Actor_ArmCallbackFar(M, FACING_NORTH, 20);
    Story_Speak(G, MsgGalleryGaretSun, 0);
    Story_Speak(V, MsgGalleryIvanSide, 0);
    Story_Speak(M, MsgGalleryMiaShut, 0);
    Event_WaitFramesFar(20);
    Story_Speak(V, MsgGalleryIvanDust, 0);
    Actor_SetAngleTowardFar(G, I, 10);
    Story_Speak(G, GameFlag_GetFar(FLAG_GARET_WREN_MET) ? MsgGalleryGaretWren : MsgGalleryGaretSomebody, 0);
    Actor_SetAngleTowardFar(I, G, 30);
    Story_Speak(I, MsgGalleryIsaacTold, 0);
    Lamp_Friends(0, 0);
    GameFlag_SetFar(FLAG_GALLERY_TOLD);
  }
  FieldCamera_FollowActorFar(I, 1);
  Event_EndFar();
}
/* Approved by the author, 25 December 2026 (docs/ashfall-returning-rift-figures.md). */
void Gallery_AWorldEnd(void) {
  static const s16 near[3][2] = {{568, 244}, {592, 218}, {592, 252}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Story_Walk(I, 566, 222);
  Lamp_Friends(near, W);
  Actor_SetAngleTowardFar(I, W, 40);
  Story_Speak(W, MsgWraithEnd, 0);
  Story_Speak(I, MsgWraithIsaacHelp, 0);
  Actor_SetAngleTowardFar(W, I, 30);
  Story_Speak(V, MsgWraithIvanTell, 0);
  Actor_SetAngleTowardFar(W, V, 50);
  Story_Speak(W, MsgWraithOneWay, 0);
  Story_Speak(W, MsgWraithKnew, 0);
  Event_WaitFramesFar(20);
  Story_Speak(V, MsgWraithIvanScared, 0);
  Event_WaitFramesFar(30);
  Story_Speak(V, MsgWraithIvanSaved, 0);
  Story_Speak(W, MsgWraithDidntAsk, 0);
  Actor_ArmCallbackFar(W, FACING_NORTH, 30);
  Story_Speak(W, MsgWraithEveryone, 0);
  Event_WaitFramesFar(40);
  Story_Walk(V, 602, 214);
  Actor_SetAngleTowardFar(V, W, 10);
  Story_Speak(V, MsgWraithIvanSorry, 0);
  Event_WaitFramesFar(30);
  Story_Speak(W, MsgWraithAgain, 0);
  Event_WaitFramesFar(50);
  Story_Speak(V, MsgWraithIvanYes, 0);
  Actor_SetAngleTowardFar(W, V, 40);
  Story_Speak(W, MsgWraithAngry, 0);
  Event_WaitFramesFar(20);
  Story_Speak(I, MsgWraithIsaacForgive, 0);
  Actor_SetAngleTowardFar(W, I, 50);
  Story_Speak(W, MsgWraithAllRight, 0);
  Event_WaitFramesFar(20);
  Lamp_Friends(0, 0);
  Story_Walk(W, 736, 206); /* on ahead */
  Story_Walk(W, 736, 168);
  Story_Place(W, -64, -64);
  GameFlag_SetFar(FLAG_WRAITH_JOINS);
  Event_EndFar();
}
static const s16 sBeforeTheTwo[3][2] = {{660, 246}, {656, 204}, {640, 230}}; /* Garet, Ivan, Mia */
void Gallery_TheTwo(void) {
  Event_StartFar();
  Story_Walk(I, 684, 220);
  Lamp_Friends(sBeforeTheTwo, I);
  Story_Place(A, 736, 170);
  Story_Walk(A, 738, 210);
  Actor_ArmCallbackFar(A, FACING_WEST, 0);
  Story_Place(N, 736, 170);
  Story_Walk(N, 742, 192);
  Story_Walk(N, 734, 236);
  Actor_ArmCallbackFar(N, FACING_WEST, 0);
  Obs_AllLookAt(A);
  Event_WaitFramesFar(20);
  Story_Speak(A, MsgGuardsStop, 0);
  Story_Speak(I, MsgGuardsIsaacNames, 0);
  Story_Speak(A, MsgGuardsWhat, 0);
  Actor_SetAngleTowardFar(A, M, 0);
  Story_Speak(M, MsgGuardsMiaNotices, 0);
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(A, N, 30);
  Story_Speak(A, MsgGuardsYouKnew, 0);
  Actor_SetAngleTowardFar(N, A, 20);
  Story_Speak(N, MsgGuardsDidntAsk, 0);
  Event_WaitFramesFar(70);
  Actor_ArmCallbackFar(A, FACING_WEST, 10);
  Story_Speak(A, MsgGuardsSomething, 0);
  Story_Speak(G, MsgGuardsGaretBlanket, 0);
  Story_Speak(A, MsgGuardsAchlysDraw, 0);
  Actor_ArmCallbackFar(N, FACING_WEST, 20);
}
void Gallery_GetUp(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_SEAL_GUARDS_PENDING);
  Lamp_Friends(sBeforeTheTwo, I);
  Story_Place(A, 738, 210);
  Story_Place(N, 742, 232);
  Actor_ArmCallbackFar(N, FACING_WEST, 0);
  Actor_SetAngleTowardFar(A, N, 40);
  Obs_AllLookAt(A);
  Story_Speak(A, MsgGuardsUp, 0);
  Event_WaitFramesFar(40);
  Story_Speak(N, MsgGuardsNo, 0);
  Event_WaitFramesFar(60);
  Story_Walk(A, 736, 196);
  Story_Walk(A, 736, 168);
  Story_Place(A, -64, -64);
  Story_Walk(N, 764, 214); /* out of the way, by the wall */
  Actor_ArmCallbackFar(N, FACING_WEST, 20);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_SEAL_GUARDS_WON);
  Event_EndFar();
}
#undef W
#undef A
#undef N

/* ---- the seal ---- */
#define L ACTOR_SEAL_VAELEN
#define A ACTOR_SEAL_ACHLYS
#define K ACTOR_SEAL_KAELEN
#define Y ACTOR_SEAL_VEYRA
#define W ACTOR_SEAL_WRAITH
#define Q ACTOR_SEAL_MYSTERY
#define H ACTOR_SEAL_HEART
static const s16 sBeforeTheSeal[3][2] = {{256, 288}, {320, 288}, {284, 304}}; /* Garet, Ivan, Mia */
/* Those who come after them. */
static void Seal_Others(void) {
  if (GameFlag_GetFar(FLAG_WRAITH_JOINS)) {
    Story_Place(W, 342, 300);
    Actor_ArmCallbackFar(W, FACING_NORTH, 0);
  }
}
void Seal_SixPlaces(void) {
  Event_StartFar();
  Story_Walk(I, 288, 296);
  Obs_Look(288, 130); /* the door */
  Event_WaitFramesFar(100);
  Obs_Look(288, 256);
  Story_Walk(I, 288, 276);
  Lamp_Friends(sBeforeTheSeal, L);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  if (GameFlag_GetFar(FLAG_WRAITH_JOINS)) {
    Story_Place(W, 330, 400);
    Story_Walk(W, 342, 300);
    Actor_ArmCallbackFar(W, FACING_NORTH, 0);
  }
  Event_WaitFramesFar(30);
  Actor_ArmCallbackFar(L, FACING_SOUTH, 40);
  Story_Speak(L, MsgSealVaelenTime, 0);
  Story_Speak(I, MsgSealIsaacOurs, 0);
  Story_Speak(L, MsgSealVaelenSome, 0);
  Story_Speak(M, MsgSealMiaPeople, 0);
  Actor_SetAngleTowardFar(L, M, 20);
  Story_Speak(L, MsgSealVaelenHere, 0);
  Event_WaitFramesFar(20);
  Actor_SetAngleTowardFar(L, I, 20);
  Story_Speak(L, MsgSealVaelenYours, 0);
  Event_WaitFramesFar(70);
  Story_Speak(I, MsgSealIsaacElse, 0);
  Story_Speak(L, MsgSealVaelenRoom, 0);
  Event_WaitFramesFar(30);
  Story_Speak(I, MsgSealIsaacNo, 0);
  if (GameFlag_GetFar(FLAG_KAELEN_SAVED)) {
    Story_Place(K, 270, 420);
    Story_Walk(K, 236, 300);
    Story_Walk(K, 236, 262);
    Actor_SetAngleTowardFar(K, L, 0);
    Actor_SetAngleTowardFar(L, K, 30);
    Story_Speak(K, MsgSealKaelenShut, 0);
    Story_Speak(L, MsgSealVaelenYes, 0);
    Event_WaitFramesFar(20);
    Story_Speak(K, MsgSealKaelenSix, 0);
    Story_Speak(L, MsgSealVaelenDigging, 0);
    Event_WaitFramesFar(50);
    Actor_ArmCallbackFar(L, FACING_SOUTH, 0);
  }
  Story_Walk(A, 272, 236);
  Actor_ArmCallbackFar(A, FACING_SOUTH, 0);
  Story_Speak(A, MsgSealAchlysReady, 0);
}
/* Her end, and ???'s doubt: approved by the author, 25 December 2026 (docs/nereth-places-and-story.md, "The ending"). */
void Seal_TheSunIsThere(void) {
  Event_StartFar();
  GameFlag_ClearFar(FLAG_VAELEN_PENDING);
  Lamp_Friends(sBeforeTheSeal, L);
  Seal_Others();
  if (GameFlag_GetFar(FLAG_KAELEN_SAVED)) {
    Story_Place(K, 236, 262);
    Actor_SetAngleTowardFar(K, L, 0);
  }
  Story_Place(A, 236, 212);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_ArmCallbackFar(L, FACING_SOUTH, 40);
  Story_Speak(I, MsgSealIsaacSun, 0);
  Event_WaitFramesFar(30);
  Story_Speak(L, MsgSealVaelenBeen, 0);
  Story_Speak(M, MsgSealMiaTell, 0);
  Actor_ArmCallbackFar(L, FACING_NORTH, 50); /* the light in the crack */
  Story_Speak(L, MsgSealVaelenNeeded, 0);
  Story_Speak(G, GameFlag_GetFar(FLAG_GARET_WREN_MET) ? MsgSealGaretWren : MsgSealGaretMan, 0);
  Actor_SetAngleTowardFar(L, G, 40);
  Story_Speak(L, MsgSealVaelenStopped, 0);
  Event_WaitFramesFar(40);
  Story_Place(Y, 300, 420);
  Story_Walk(Y, 310, 260);
  Story_Walk(Y, 306, 232);
  Actor_SetAngleTowardFar(Y, L, 0);
  Actor_SetAngleTowardFar(L, Y, 30);
  Story_Speak(Y, MsgSealVeyraCourt, 0);
  Event_WaitFramesFar(30);
  Actor_ResetAndSetPositionInMode2Far(L, 330, 330);
  Story_Walk(A, 250, 330);
  Actor_WaitForMoveByIdFar(L);
  Actor_ResetAndSetPositionInMode2Far(L, 296, 420);
  Story_Walk(Y, 326, 330);
  Actor_ResetAndSetPositionInMode2Far(Y, 300, 420);
  Story_Walk(A, 284, 420);
  Actor_WaitForMoveByIdFar(Y);
  Story_Place(L, -64, -64);
  Story_Place(Y, -64, -64);
  Story_Place(A, -64, -64);
  Event_WaitFramesFar(50);
  /* she has been here all along */
  Story_Place(Q, 382, 236);
  Story_Place(H, 380, 280);
  Actor_ArmCallbackFar(Q, FACING_WEST, 0);
  Actor_ArmCallbackFar(H, FACING_WEST, 0);
  Story_Walk(Q, 372, 252);
  Actor_ArmCallbackFar(Q, FACING_WEST, 0);
  Obs_AllLookAt(Q);
  Event_WaitFramesFar(30);
  Story_Speak(Q, GameFlag_GetFar(FLAG_PILLAR_LEFT) ? MsgSealMysteryLeft : MsgSealMysteryBack, 0);
  Event_WaitFramesFar(30);
  Story_Speak(Q, MsgSealMysterySee, 0);
  Story_Speak(I, MsgSealIsaacVale, 0);
  Event_WaitFramesFar(40);
  Story_Speak(Q, MsgSealMysteryKnow, 0);
  Story_Speak(G, MsgSealGaretTake, 0);
  Actor_ArmCallbackFar(Q, FACING_EAST, 20);
  Story_Walk(Q, 382, 244);
  Story_AshLeaves(Q);
  Story_AshLeaves(H);
  Event_WaitFramesFar(40);
  if (GameFlag_GetFar(FLAG_KAELEN_SAVED)) {
    Story_Walk(K, 260, 420);
    Story_Place(K, -64, -64);
  }
  if (GameFlag_GetFar(FLAG_WRAITH_JOINS)) {
    Story_Walk(W, 306, 420);
    Story_Place(W, -64, -64);
  }
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_VAELEN_WON);
  Event_EndFar();
}
#undef L
#undef A
#undef K
#undef Y
#undef W
#undef Q
#undef H

/* The door: the first time they push the rest of it in. */
void Seal_Through(void) {
  static const s16 atTheDoor[3][2] = {{264, 206}, {312, 208}, {332, 220}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  if (!GameFlag_GetFar(FLAG_SUN_SEEN)) {
    Story_Walk(I, 288, 204);
    Lamp_Friends(atTheDoor, I);
    Actor_ArmCallbackFar(G, FACING_NORTH, 0);
    Actor_ArmCallbackFar(V, FACING_NORTHWEST, 0);
    Actor_ArmCallbackFar(I, FACING_NORTH, 20);
    Obs_Shake(SE_STONE_GRIND, 60);
    Obs_Shake(SE_CRASH, 20);
    MapGrid_CopyMetatileCellsRectFar(SEAL_DOOR_KEPT_X, SEAL_DOOR_KEPT_Z, SEAL_DOOR_WIDE, SEAL_DOOR_WIDE, SEAL_DOOR_LEFT, SEAL_DOOR_TOP);
    Obs_Look(288, 180);
    Event_WaitFramesFar(90);
  }
  Event_SetExitRequestFar(2);
  Event_EndFar();
}

/* ---- the side with the sun: "The ending", approved by the author, 25 December 2026. Who comes is who was helped. ---- */
#define W ACTOR_SUN_SIDE_WREN
#define K ACTOR_SUN_SIDE_KAELEN
#define E ACTOR_SUN_SIDE_EBBA
static const struct { s16 flag, x, z, facing; } sWhoCame[] = { /* from ACTOR_SUN_SIDE_CALE on */
    {FLAG_CALE_HOME, 384, 292, FACING_SOUTHEAST}, {FLAG_MIRE_DELIVERED, 272, 348, FACING_SOUTHWEST}, {FLAG_BERTH_BERIT_TOLD, 424, 256, FACING_SOUTH}, {FLAG_LOCK_DROWNED, 392, 372, FACING_WEST},
    {FLAG_REACH_DRAINED, 246, 280, FACING_SOUTH}, {FLAG_HAVEN_DONE, 440, 332, FACING_SOUTHEAST}, {FLAG_FIRE_NAMES, 304, 412, FACING_SOUTH}, {FLAG_CINDER_COOK, 212, 318, FACING_EAST},
    {FLAG_KAELEN_SAVED, 356, 338, FACING_SOUTH}, {FLAG_KAELEN_SAVED, 378, 344, FACING_SOUTH},
};
void SunSide_Stand(void) {
  s32 i;
  if (!GameFlag_GetFar(FLAG_SUN_SEEN)) return;
  Story_Place(W, 184, 402);
  for (i = 0; i < 10; i++)
    if (GameFlag_GetFar(sWhoCame[i].flag)) {
      Story_Place(ACTOR_SUN_SIDE_CALE + i, sWhoCame[i].x, sWhoCame[i].z);
      Actor_ArmCallbackFar(ACTOR_SUN_SIDE_CALE + i, sWhoCame[i].facing, 0);
    }
}
void SunSide_WrenFirst(void) {
  static const s16 outside[3][2] = {{292, 244}, {352, 250}, {344, 272}}, atTheCamp[3][2] = {{212, 428}, {240, 422}, {240, 396}}; /* Garet, Ivan, Mia */
  s32 i;
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Story_Walk(I, 320, 262);
  Lamp_Friends(outside, I);
  Actor_ArmCallbackFar(G, FACING_SOUTH, 0);
  Actor_ArmCallbackFar(V, FACING_SOUTH, 0);
  Actor_ArmCallbackFar(M, FACING_SOUTH, 0);
  Actor_ArmCallbackFar(I, FACING_SOUTH, 0);
  Event_WaitFramesFar(60);
  Actor_ArmCallbackFar(I, FACING_EAST, 0);
  Actor_ArmCallbackFar(G, FACING_EAST, 0);
  Actor_ArmCallbackFar(V, FACING_EAST, 0);
  Actor_ArmCallbackFar(M, FACING_EAST, 30);
  Obs_Look(664, 120); /* the sun, over the sea */
  Event_WaitFramesFar(200); /* nobody says anything */
  Obs_Look(320, 262);
  Event_SetMessageIdFar(MsgFarTwoDays);
  Event_ShowMessageAndWaitFar(-1, 0);
  Event_WaitFramesFar(20);
  Actor_ArmCallbackFar(G, FACING_NORTHEAST, 0);
  Actor_ArmCallbackFar(I, FACING_NORTH, 0);
  Actor_ArmCallbackFar(V, FACING_NORTHWEST, 0);
  Actor_ArmCallbackFar(M, FACING_NORTH, 20);
  Story_Speak(G, MsgFarGaretOut, 0);
  Event_WaitFramesFar(80); /* nobody wants to be first */
  Story_Place(W, 320, 212);
  Story_Walk(W, 312, 240);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 50);
  Story_Speak(W, MsgFarWrenBright, 0);
  Actor_SetAngleTowardFar(G, W, 0);
  Story_Speak(G, MsgFarGaretLook, 0);
  Actor_SetAngleTowardFar(W, G, 40);
  Story_Speak(W, MsgFarWrenPapa, 0);
  Story_Speak(G, MsgFarGaretHeDidnt, 0);
  /* and then the others */
  Actor_ResetAndSetPositionInMode2Far(I, 300, 300);
  for (i = 0; i < 10; i++)
    if (GameFlag_GetFar(sWhoCame[i].flag)) {
      Story_Place(ACTOR_SUN_SIDE_CALE + i, 324, 214);
      Actor_ResetAndSetPositionInMode2Far(ACTOR_SUN_SIDE_CALE + i, sWhoCame[i].x, sWhoCame[i].z);
      Event_WaitFramesFar(34);
    }
  Event_WaitFramesFar(80);
  SunSide_Stand();
  if (GameFlag_GetFar(FLAG_KAELEN_SAVED)) {
    Obs_Look(340, 320);
    Actor_SetAngleTowardFar(K, I, 0);
    Actor_SetAngleTowardFar(I, K, 20);
    Story_Speak(K, MsgFarKaelenHome, 0);
    Actor_ArmCallbackFar(K, FACING_SOUTH, 20);
  } else if (GameFlag_GetFar(FLAG_CINDER_MINE)) { /* they got out without help */
    Story_Place(K, 320, 212);
    Story_Walk(K, 322, 236);
    Story_Place(E, 320, 212);
    Actor_ResetAndSetPositionInMode2Far(E, 336, 250);
    Story_Walk(K, 338, 296);
    Actor_WaitForMoveByIdFar(E);
    Actor_SetAngleTowardFar(E, I, 40);
    Story_Speak(E, MsgFarEbbaYou, 0);
    Actor_ResetAndSetPositionInMode2Far(E, 342, 400);
    Story_Walk(K, 336, 420);
    Actor_ResetAndSetPositionInMode2Far(E, 336, 560);
    Story_Walk(K, 336, 580);
    Story_Place(E, -64, -64);
    Story_Place(K, -64, -64);
  }
  /* his camp */
  Story_Place(W, 260, 372);
  Obs_Look(212, 396);
  Story_Walk(W, 236, 420);
  Story_Walk(W, 184, 424);
  Story_Walk(W, 184, 402);
  Actor_ArmCallbackFar(W, FACING_SOUTHWEST, 40);
  Story_Walk(I, 250, 372);
  Lamp_Friends(atTheCamp, W);
  Actor_SetAngleTowardFar(I, W, 0);
  Story_Speak(W, MsgFarWrenJar, 0);
  Event_WaitFramesFar(50);
  Actor_SetAngleTowardFar(W, G, 30);
  Story_Speak(W, MsgFarWrenBack, 0);
  Event_WaitFramesFar(50);
  Story_Speak(G, MsgFarGaretSorry, 0);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 70);
  Story_Speak(W, MsgFarWrenSome, 0);
  Actor_ArmCallbackFar(W, FACING_SOUTH, 40); /* she holds it up */
  Story_Walk(G, 202, 424);
  Actor_ArmCallbackFar(G, FACING_SOUTH, 150);
  FieldCamera_FollowActorFar(I, 1);
  Lamp_Friends(0, 0);
  GameFlag_SetFar(FLAG_SUN_SEEN);
  if (!GameFlag_GetFar(FLAG_COURT_SEEN)) Event_SetExitRequestFar(4);
  Event_EndFar();
}
#undef W
#undef K
#undef E

/* ---- Before they sail: "Into The Lost Age" and Kalay, approved by the author, 25 December 2026. ---- */
#define S ACTOR_SHORE_SARAH
#define W ACTOR_KALAY_WRAITH
/* The wharf is open, and those who have stood in Nereth's sun have something left to do. */
void After_OneMoreLook(void) {
  if (!GameFlag_GetFar(FLAG_SUN_SEEN) || GameFlag_GetFar(FLAG_AFTER_GATE)) return;
  Event_StartFar();
  Event_WaitFramesFar(20);
  Story_Speak(G, MsgAfterGaretWren, 0);
  Event_SetDestinationFar((s32)&SceneId_GateDay, 1);
  Event_EndFar();
}
void After_TheGateIsShut(void) {
  static const s16 round[3][2] = {{184, 174}, {152, 190}, {216, 190}}; /* Garet, Ivan, Mia */
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Obs_Look(200, 176);
  Lamp_Friends(round, I);
  Actor_ArmCallbackFar(G, FACING_NORTH, 0);
  Actor_ArmCallbackFar(V, FACING_NORTH, 0);
  Actor_ArmCallbackFar(M, FACING_NORTH, 70);
  Story_Speak(G, MsgAfterGateGaret, 0);
  Event_WaitFramesFar(30);
  Actor_SetAngleTowardFar(M, G, 10);
  Story_Speak(M, MsgAfterGateMia, 0);
  Actor_SetAngleTowardFar(G, M, 40);
  Actor_SetAngleTowardFar(V, I, 0);
  Actor_SetAngleTowardFar(I, V, 10);
  Story_Speak(V, MsgAfterGateIvan, 0);
  Story_Speak(I, MsgAfterGateIsaac, 0);
  Actor_ArmCallbackFar(G, FACING_NORTH, 80);
  GameFlag_SetFar(FLAG_AFTER_GATE);
  Event_SetExitRequestFar(1);
  Event_EndFar();
}
void After_SarahGoesToLook(void) {
  static const s16 round[3][2] = {{88, 206}, {84, 230}, {104, 240}};
  s32 i;
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Lamp_Friends(round, I);
  Actor_ArmCallbackFar(I, FACING_EAST, 0);
  Story_Walk(S, 180, 212);
  Story_Walk(S, 130, 216);
  for (i = 0; i < 3; i++) Actor_SetAngleTowardFar(G + i, S, 0);
  Event_WaitFramesFar(20);
  Story_Speak(S, MsgAfterSarahLand, 0);
  Story_Speak(I, MsgAfterSarahIsaac, 0);
  Event_WaitFramesFar(50);
  Story_Speak(S, MsgAfterSarahLook, 0);
  Story_Walk(S, 180, 212);
  Story_Walk(S, 250, 200);
  Story_Place(S, -64, -64);
  Event_WaitFramesFar(30);
  GameFlag_SetFar(FLAG_AFTER_SARAH);
  if (GameFlag_GetFar(FLAG_WRAITH_JOINS)) {
    Actor_SetAngleTowardFar(V, I, 10);
    Actor_SetAngleTowardFar(I, V, 0);
    Story_Speak(V, MsgAfterIvanKalay, 0);
  }
  Event_SetExitRequestFar(GameFlag_GetFar(FLAG_WRAITH_JOINS) ? 1 : 2);
  Event_EndFar();
}
void After_ItLooksTheSame(void) {
  static const s16 back[3][2] = {{206, 170}, {256, 148}, {244, 178}}; /* Ivan goes up to her; the others wait */
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Obs_Look(232, 156);
  Lamp_Friends(back, W);
  Actor_SetAngleTowardFar(I, W, 0);
  Actor_ArmCallbackFar(V, FACING_NORTH, 60);
  Story_Speak(W, MsgAfterWraithSame, 0);
  Actor_SetAngleTowardFar(V, W, 10);
  Story_Speak(V, MsgAfterIvanStay, 0);
  Event_WaitFramesFar(50);
  Story_Speak(W, MsgAfterWraithNotYet, 0);
  Event_WaitFramesFar(30);
  Story_Speak(V, MsgAfterIvanName, 0);
  Actor_SetAngleTowardFar(W, V, 30);
  Story_Speak(W, MsgAfterWraithKnow, 0);
  Event_WaitFramesFar(40);
  Story_Speak(V, MsgAfterIvanAgain, 0);
  Story_Speak(W, MsgAfterWraithMaybe, 0);
  Story_Walk(W, 208, 152);
  Actor_SetAngleTowardFar(V, W, 0);
  Story_Walk(W, 150, 152);
  Actor_ArmCallbackFar(V, FACING_WEST, 0);
  Story_Walk(W, 100, 152);
  Story_Place(W, -64, -64);
  Event_WaitFramesFar(90);
  GameFlag_SetFar(FLAG_AFTER_KALAY);
  Event_SetExitRequestFar(1);
  Event_EndFar();
}
#undef S
#undef W

/* The court (approved with the ending). What it decides is not told. */
void Court_SheStays(void) {
  Event_StartFar();
  Obs_Look(144, 200);
  Event_WaitFramesFar(80);
  Story_Walk(ACTOR_COURT_VEYRA, 166, 236);
  Story_Walk(ACTOR_COURT_VEYRA, 166, 200);
  Actor_ArmCallbackFar(ACTOR_COURT_VEYRA, FACING_NORTH, 20);
  Actor_SetAngleTowardFar(ACTOR_COURT_MAELIS, ACTOR_COURT_VEYRA, 30);
  Story_Speak(ACTOR_COURT_MAELIS, MsgCourtMaelis, 0);
  Actor_SetAngleTowardFar(ACTOR_COURT_VEYRA, ACTOR_COURT_MAELIS, 20);
  Story_Speak(ACTOR_COURT_VEYRA, MsgCourtVeyra, 0);
  Actor_ArmCallbackFar(ACTOR_COURT_VEYRA, FACING_NORTH, 30);
  Actor_ArmCallbackFar(ACTOR_COURT_MAELIS, FACING_NORTH, 140);
  GameFlag_SetFar(FLAG_COURT_SEEN);
  Event_SetExitRequestFar(4);
  Event_EndFar();
}

/* The last scene of the game: they came through before the gate shut. Venus Lighthouse is behind them. */
void Cliff_WhoLitIt(void) {
  Event_StartFar();
  Event_StartScreenTransitionFar();
  Event_WaitTransitionFramesFar();
  Obs_Look(205, 118);
  Event_WaitFramesFar(100);
  Obs_Look(205, 156);
  Event_WaitFramesFar(30);
  Story_Speak(ACTOR_CLIFF_ACHLYS, MsgCliffAchlysHere, 0);
  Actor_SetAngleTowardFar(ACTOR_CLIFF_VAELEN, ACTOR_CLIFF_ACHLYS, 40);
  Actor_SetAngleTowardFar(ACTOR_CLIFF_LETHE, ACTOR_CLIFF_VAELEN, 0);
  Story_Speak(ACTOR_CLIFF_LETHE, MsgCliffLethePeople, 0);
  Actor_SetAngleTowardFar(ACTOR_CLIFF_VAELEN, ACTOR_CLIFF_LETHE, 30);
  Story_Speak(ACTOR_CLIFF_VAELEN, MsgCliffVaelenCount, 0);
  Actor_ArmCallbackFar(ACTOR_CLIFF_NEMESIS, FACING_NORTHWEST, 40);
  Story_Speak(ACTOR_CLIFF_NEMESIS, MsgCliffNemesisLight, 0);
  Actor_ArmCallbackFar(ACTOR_CLIFF_ACHLYS, FACING_NORTHWEST, 0);
  Actor_ArmCallbackFar(ACTOR_CLIFF_LETHE, FACING_WEST, 0);
  Actor_ArmCallbackFar(ACTOR_CLIFF_VAELEN, FACING_WEST, 90);
  Story_Speak(ACTOR_CLIFF_VAELEN, MsgCliffVaelenWho, 0);
  Actor_ArmCallbackFar(ACTOR_CLIFF_VAELEN, FACING_NORTHWEST, 150);
  Event_SetDestinationFar((s32)&SceneId_Title, TITLE_FROM_WORLD_MAP);
  Event_EndFar();
}
