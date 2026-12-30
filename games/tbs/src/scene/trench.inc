/* The Rift-Scar Trench (docs/nereth-places-and-story.md; map_factory/trench.py): the hole beside Deep Berth, where Alderwatch stood. Ledges down one sheer wall,
 * a ladder between each two. The map is flat, so a ladder is climbed here from one end to the other. */
struct TrenchLadder { s16 x, top, foot; };
static const struct TrenchLadder sTrenchLadders[] = {{34, 9, 17}, {12, 19, 28}, {36, 29, 41}, {12, 44, 53}, {5, 24, 28}};
#define TRENCH_LADDER_TOP 10
#define TRENCH_LADDER_FOOT 20
#define TRENCH_CLIMB_SPEED (PIXELS(3) / 2)

static void Trench_Climb(s32 index, s32 down) {
  const struct TrenchLadder *ladder = &sTrenchLadders[index];
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 z = SQUARE(down ? ladder->top : ladder->foot), end = SQUARE(down ? ladder->foot : ladder->top);
  u8 shadow = leader->sprite->flags;
  Event_Start();
  leader->sprite->flags = 0; /* no shadow on the wall */
  Actor_SetPosition(gSaveBlock.leaderActorId, SQUARE(ladder->x), z);
  leader->facing = FACING_NORTH;
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_LEADER_CLIMB);
  while (z != end) {
    if (down) z = z + TRENCH_CLIMB_SPEED > end ? end : z + TRENCH_CLIMB_SPEED;
    else z = z - TRENCH_CLIMB_SPEED < end ? end : z - TRENCH_CLIMB_SPEED;
    Actor_SetPosition(gSaveBlock.leaderActorId, leader->x.fixed, z);
    leader->facing = FACING_NORTH;
    Event_WaitFrames(1);
  }
  leader->sprite->flags = shadow;
  leader->facing = down ? FACING_SOUTH : FACING_NORTH; /* with his back to the ladder, or it would take him again */
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_STAND);
  Event_WaitFrames(4);
  Event_End();
}
#define CLIMBS(n) \
  static void Trench_Down##n(void) { Trench_Climb(n, 1); } \
  static void Trench_Up##n(void) { Trench_Climb(n, 0); }
CLIMBS(0) CLIMBS(1) CLIMBS(2) CLIMBS(3) CLIMBS(4)

/* ---- The moth. It rests on the bridge of whatever ledge the party is on and lets nobody over. Any lamp that burns draws it off: it beats at the glass until
 * the light is out, and then goes back. The boards beside two of the lamps break with them; the lamp in the iron cage does not break. */
struct TrenchLamp { s16 x, z, ledge; };
static const struct TrenchLamp sTrenchLamps[] = {{9, 18, 0}, {38, 17, 0}, {8, 29, 1}, {17, 28, 1}, {39, 40, 2}, {15, 42, 2}};
#define TRENCH_LAMPS 6
#define TRENCH_LAMP_SHELF 2
#define TRENCH_LAMP_CAGED 3
#define TRENCH_LAMP_WAY 5
#define TRENCH_SPARE_X 44
#define TRENCH_COLD_Z 12
static const s16 sTrenchRoosts[] = {18, 29, 42}; /* rows, by ledge; all of them on the river */
#define TRENCH_ROOST_X 376
static const s16 sTrenchBoards[][2] = {{5, 28}, {12, 44}};
enum { TRENCH_MOTH = ACTOR_FIRST_PLACED, TRENCH_OSK, TRENCH_TIDE };
enum { TRENCH_STRUCK = 90, TRENCH_READS_ORDERS, TRENCH_GOES_UP, TRENCH_MEETS_MOTH, TRENCH_MOTH_FALLS };
#define TRENCH_FROM_FIGHT 2
#define MOTH_AT_RIVER_Z (55 * 16)
#define TRENCH_LEAVES 70
#define TRENCH_TO_WELL 71
#define TRENCH_FROM_WELL 3
#define ALDERWATCH_AT_WELL 90
#define TRENCH_LAMP_FIRST 1 /* the lamp Osk stands by */
enum { MOTH_RESTS, MOTH_FLIES, MOTH_BEATS, MOTH_LEAVES, MOTH_GONE };
#define MOTH_SPEED 2
#define MOTH_SPEED_HOME 3 /* it overtakes somebody who walks, and not somebody who runs */
#define MOTH_BEATS_FOR 28
#define MOTH_HEIGHT 6
#define MOTH_MERCY 70 /* frames after a blow in which it only guards the bridge */
static struct { s16 x, z, state, timer, lamp, ledge, lit, mercy; } sMoth;

static void Trench_BreakBoards(s32 which) {
  s32 x = sTrenchBoards[which][0], z = sTrenchBoards[which][1];
  MapGrid_CopyMetatileCellsRect(TRENCH_SPARE_X + which * 4, 10, 3, 2, x - 1, z - 1);
  Lock_CopyWalls(TRENCH_SPARE_X + which * 4 + 1, 11, 1, 1, x, z);
}
static void Trench_DrawLamp(s32 lamp, s32 lit) {
  s32 row = lamp >= 3;
  MapGrid_CopyMetatileCellsRect(TRENCH_SPARE_X + (row ? lamp - 3 : lamp) * 5, (lit ? 0 : TRENCH_COLD_Z) + row * 5, 5, 5, sTrenchLamps[lamp].x - 2, sTrenchLamps[lamp].z - 2);
  /* The picture was drawn with the boards still up. */
  if (lamp == TRENCH_LAMP_SHELF && GameFlag_Get(FLAG_TRENCH_SHELF_OPEN)) Trench_BreakBoards(0);
  if (lamp == TRENCH_LAMP_WAY && GameFlag_Get(FLAG_TRENCH_WAY_OPEN)) Trench_BreakBoards(1);
}
static void Moth_Sit(s32 ledge) {
  sMoth.ledge = ledge;
  sMoth.x = TRENCH_ROOST_X;
  sMoth.z = sTrenchRoosts[ledge] * 16;
  sMoth.state = MOTH_RESTS;
  if (ledge == 1 && GameFlag_Get(FLAG_TRENCH_CAGE_LIT)) {
    sMoth.x = sTrenchLamps[TRENCH_LAMP_CAGED].x * 16 + 8;
    sMoth.z = sTrenchLamps[TRENCH_LAMP_CAGED].z * 16 + 8;
    sMoth.lamp = TRENCH_LAMP_CAGED;
    sMoth.state = MOTH_BEATS;
  }
}
/* The ledge somebody at this spot is on, or -1 between two. The shelf belongs to the one below it. */
static s32 Trench_Ledge(s32 x, s32 z) {
  if (z >= 15 && z < 21) return 0;
  if (z >= 21 && z < 33 && (x < 11 || z >= 26)) return 1;
  if (z >= 38 && z < 47) return 2;
  return -1;
}
/* What it does next: the last lamp lit first, then any other that burns, then back to the bridge. */
static void Moth_Choose(void) {
  s32 lamp;
  for (lamp = 0; lamp < TRENCH_LAMPS; lamp++)
    if (sMoth.lit & 1 << lamp && sTrenchLamps[lamp].ledge == sMoth.ledge) {
      sMoth.lamp = lamp;
      sMoth.state = MOTH_FLIES;
      return;
    }
  sMoth.lamp = -1;
  sMoth.state = MOTH_FLIES;
}
static s32 Moth_Near(struct Actor *leader, s32 reach) {
  s32 dx = (leader->x.fixed >> 16) - sMoth.x, dz = (leader->z.fixed >> 16) - sMoth.z;
  return dx * dx + dz * dz < reach * reach;
}
static void Moth_PutOut(void) {
  s32 lamp = sMoth.lamp;
  sMoth.lit &= ~(1 << lamp);
  Trench_DrawLamp(lamp, 0);
  Sound_PlaySong(SE_ITEM_BREAK);
  if (lamp == TRENCH_LAMP_SHELF && !GameFlag_Get(FLAG_TRENCH_SHELF_OPEN)) {
    GameFlag_Set(FLAG_TRENCH_SHELF_OPEN);
    Trench_BreakBoards(0);
    Sound_PlaySong(SE_CRASH);
  }
  if (lamp == TRENCH_LAMP_WAY && !GameFlag_Get(FLAG_TRENCH_WAY_OPEN)) {
    GameFlag_Set(FLAG_TRENCH_WAY_OPEN);
    Trench_BreakBoards(1);
    Sound_PlaySong(SE_CRASH);
    sMoth.state = MOTH_LEAVES; /* through the hole it has made, to the river */
    return;
  }
  Moth_Choose();
}
static void Moth_Fly(s32 x, s32 z, s32 speed) {
  sMoth.x += sMoth.x + speed <= x ? speed : sMoth.x - speed >= x ? -speed : x - sMoth.x;
  sMoth.z += sMoth.z < z ? 1 : sMoth.z > z ? -1 : 0;
}
static void Moth_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId), *moth = Actor_GetById(TRENCH_MOTH);
  s32 ledge, wave = gFrameCount & 15;
  if (leader == NULL || moth == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (leader->x.fixed >> 20 == 29 && leader->z.fixed >> 20 == 5 && ((leader->facing + 0x2000) & 0xc000) == FACING_NORTH) {
    gFieldWork->raisedTrigger = TRENCH_GOES_UP;
    return;
  }
  if (GameFlag_Get(FLAG_TRENCH_MOTH_PENDING)) {
    gFieldWork->raisedTrigger = TRENCH_MOTH_FALLS;
    return;
  }
  wave = wave < 8 ? wave - 4 : 12 - wave;
  /* It has come down to the river, and stays. */
  if (sMoth.state == MOTH_GONE && GameFlag_Get(FLAG_TRENCH_WAY_OPEN) && !GameFlag_Get(FLAG_TRENCH_MOTH_WON)) {
    sMoth.x = TRENCH_ROOST_X;
    sMoth.z = MOTH_AT_RIVER_Z;
    Actor_SetPosition(TRENCH_MOTH, PIXELS(sMoth.x), PIXELS(sMoth.z));
    moth->y.fixed = PIXELS(MOTH_HEIGHT + wave / 2);
    if (Moth_Near(leader, 52)) gFieldWork->raisedTrigger = TRENCH_MEETS_MOTH;
    return;
  }
  if (sMoth.state != MOTH_GONE && sMoth.state != MOTH_LEAVES) {
    ledge = Trench_Ledge(leader->x.fixed >> 20, leader->z.fixed >> 20);
    if (ledge >= 0 && ledge != sMoth.ledge) Moth_Sit(ledge);
  }
  if (sMoth.ledge == 2 && leader->z.fixed >> 20 >= 41 && leader->z.fixed >> 20 < 47 && !GameFlag_Get(FLAG_TRENCH_ORDERS)) {
    gFieldWork->raisedTrigger = TRENCH_READS_ORDERS;
    return;
  }
  switch (sMoth.state) {
  case MOTH_FLIES: {
    s32 x = sMoth.lamp < 0 ? TRENCH_ROOST_X : sTrenchLamps[sMoth.lamp].x * 16 + 8, z = sMoth.lamp < 0 ? sTrenchRoosts[sMoth.ledge] * 16 : sTrenchLamps[sMoth.lamp].z * 16 + 8;
    Moth_Fly(x, z, sMoth.lamp < 0 ? MOTH_SPEED_HOME : MOTH_SPEED);
    if (sMoth.x == x && sMoth.z == z) {
      sMoth.state = sMoth.lamp < 0 ? MOTH_RESTS : MOTH_BEATS;
      sMoth.timer = MOTH_BEATS_FOR;
    }
    break;
  }
  case MOTH_BEATS:
    if (wave == 3) Sound_PlaySong(SE_CLATTER);
    if (sMoth.lamp != TRENCH_LAMP_CAGED && --sMoth.timer <= 0) {
      if (sMoth.mercy == 0 && Moth_Near(leader, 40)) gFieldWork->raisedTrigger = TRENCH_STRUCK;
      Moth_PutOut();
    }
    break;
  case MOTH_LEAVES:
    sMoth.z += MOTH_SPEED;
    if (sMoth.z > 60 * 16) {
      sMoth.state = MOTH_GONE;
      sMoth.x = sMoth.z = -64;
    }
    break;
  }
  Actor_SetPosition(TRENCH_MOTH, PIXELS(sMoth.x + (sMoth.state == MOTH_BEATS ? wave : 0)), PIXELS(sMoth.z));
  moth->y.fixed = PIXELS(MOTH_HEIGHT + (sMoth.state == MOTH_BEATS ? 0 : wave / 2));
  if (sMoth.mercy > 0) sMoth.mercy--;
  /* Nothing else troubles them while it is on the wing, or the lamp would be wasted. */
  if (sMoth.state == MOTH_RESTS || sMoth.state == MOTH_GONE || sMoth.lamp == TRENCH_LAMP_CAGED) GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA);
  else GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (sMoth.state < MOTH_LEAVES && (sMoth.mercy == 0 || sMoth.state == MOTH_RESTS) && !(sMoth.state == MOTH_BEATS && sMoth.lamp == TRENCH_LAMP_CAGED) && Moth_Near(leader, sMoth.state == MOTH_RESTS ? 36 : 17))
    gFieldWork->raisedTrigger = TRENCH_STRUCK;
}
static void Trench_HurtAll(void) {
  s16 members[8], *member = members;
  s32 left = Party_ListMembers(members);
  while (left-- > 0) {
    s32 id = *member++;
    struct Unit *unit = Unit_Get(id);
    s32 loss = unit->hpMax >> 3;
    if (loss >= unit->hp) loss = unit->hp - 1;
    if (loss > 0) Unit_AddHp(id, -loss);
  }
}
/* It strikes: everybody loses an eighth, never the last of it, and the one in front is thrown back the way he came. */
static void Trench_Struck(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 i, way = leader->x.fixed >> 16 >= sMoth.x ? 1 : -1, x = leader->x.fixed, z = leader->z.fixed;
  Event_Start();
  Sound_PlaySong(SE_HEAVY_IMPACT);
  MapGrid_SetShake(PIXELS(2), 0, Q16_ONE);
  Trench_HurtAll();
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_LEADER_LEAN_BACK);
  for (i = 0; i < 28; i++) {
    if (MapGrid_GetMetatileBehaviorAt(leader->layer, x + PIXELS(way * 10), z) == 0) x += PIXELS(way * 2);
    Actor_SetPosition(gSaveBlock.leaderActorId, x, z);
    Event_WaitFrames(1);
  }
  MapGrid_SetShake(0, 0, 0);
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_STAND);
  Event_WaitFrames(10);
  sMoth.mercy = MOTH_MERCY;
  Event_End();
}
static void Trench_Light(s32 lamp) {
  Sound_PlaySong(SE_FLAME_FLARE);
  Trench_DrawLamp(lamp, 1);
  sMoth.lit |= 1 << lamp;
  if (sMoth.state >= MOTH_LEAVES || (sMoth.ledge == 1 && GameFlag_Get(FLAG_TRENCH_CAGE_LIT))) return;
  sMoth.lamp = lamp;
  sMoth.state = MOTH_FLIES;
}
static void Trench_LightCaged(void) {
  if (GameFlag_Get(FLAG_TRENCH_CAGE_LIT)) return;
  Event_Start();
  if (GameFlag_Get(FLAG_TRENCH_OIL)) {
    FieldMessage_Show(MsgTrenchOilUsed, 1);
    Trench_Light(TRENCH_LAMP_CAGED);
    GameFlag_Set(FLAG_TRENCH_CAGE_LIT);
  } else FieldMessage_Show(MsgTrenchNoOil, 1);
  Event_End();
}
static void Trench_TakeOil(void) {
  Event_Start();
  FieldMessage_Show(GameFlag_Get(FLAG_TRENCH_OIL) ? MsgTrenchOilHave : MsgTrenchOil, 1);
  GameFlag_Set(FLAG_TRENCH_OIL);
  Event_End();
}
static void Trench_MeetOsk(void) {
  Event_Start();
  Actor_FaceActor(TRENCH_OSK, ACTOR_PARTY_LEADER, 0);
  if (GameFlag_Get(FLAG_TRENCH_OSK_TOLD)) Say(TRENCH_OSK, MsgOskHome);
  else if (GameFlag_Get(FLAG_TRENCH_OSK_MET) && KnowAlderwatch()) {
    Say(TRENCH_OSK, MsgTrenchOskWife);
    Actor_FaceActor(ACTOR_PARTY_LEADER, TRENCH_OSK, 10);
    PartySay(ACTOR_PARTY_LEADER, MsgOskIsaac);
    Event_WaitFrames(40);
    Say(TRENCH_OSK, MsgOskAlive);
    PartySay(ACTOR_PARTY_LEADER, MsgOskIsaacAll);
    Event_WaitFrames(50);
    Say(TRENCH_OSK, MsgOskDown);
    GameFlag_Set(FLAG_TRENCH_OSK_TOLD);
  } else if (GameFlag_Get(FLAG_TRENCH_OSK_MET)) Say(TRENCH_OSK, MsgTrenchOskWife);
  else {
    Say(TRENCH_OSK, MsgTrenchOsk);
    Actor_FaceActor(ACTOR_PARTY_LEADER, TRENCH_OSK, 10);
    PartySay(ACTOR_GARET, MsgTrenchOskGaret);
    Say(TRENCH_OSK, MsgTrenchOskLamps);
    PartySay(ACTOR_PARTY_LEADER, MsgTrenchOskIsaac);
    Event_WaitFrames(20);
    Actor_FaceDirection(TRENCH_OSK, FACING_WEST, 20);
    Say(TRENCH_OSK, MsgTrenchOskWife);
    GameFlag_Set(FLAG_TRENCH_OSK_MET);
  }
  Event_End();
}
static void Trench_TideJoins(void) { Djinn_JoinParty(TRENCH_TIDE, ELEMENT_MERCURY, DJINNI_INDEX(DJINNI_TIDE)); }
static void Trench_ReadOrders(void) {
  Event_Start();
  GameFlag_Set(FLAG_TRENCH_ORDERS);
  Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_WEST, 30);
  PartySay(ACTOR_IVAN, MsgTrenchOrder);
  Event_WaitFrames(30);
  if (GameFlag_Get(FLAG_LAMAKAN_CAMP) && GameFlag_Get(FLAG_KEGARE_TWIN_SEEN)) PartySay(ACTOR_MIA, MsgTrenchOrderMia);
  PartySay(ACTOR_GARET, MsgTrenchOrderGaret);
  PartySay(ACTOR_IVAN, MsgTrenchOrderTalia);
  Event_WaitFrames(20);
  PartySay(ACTOR_PARTY_LEADER, MsgTrenchOrderIsaac);
  Event_End();
}
/* Up the ladder to Deep Berth: a few rungs, and out. */
static void Trench_GoUp(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 z = SQUARE(5), i;
  Event_Start();
  leader->sprite->flags = 0;
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_LEADER_CLIMB);
  for (i = 0; i < 24; i++) {
    z -= TRENCH_CLIMB_SPEED;
    Actor_SetPosition(gSaveBlock.leaderActorId, SQUARE(29), z);
    leader->facing = FACING_NORTH;
    Event_WaitFrames(1);
  }
  Event_End();
  gFieldWork->stepTrigger = TRENCH_LEAVES;
}
static void Trench_MeetMoth(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  Event_Start();
  Actor_FaceActor(ACTOR_PARTY_LEADER, TRENCH_MOTH, 10);
  Sound_PlaySong(SE_VOICE_ANIMAL_3);
  Event_WaitFrames(40);
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_LAMP_MOTH; /* a room's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethTrenchBackdrop;
    gSaveBlock.battleMusic = MUS_NERETH_BOSS;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_TRENCH_MOTH_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_RiftScarTrench, TRENCH_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
/* It drops past the edge into the light, and then there is only the river. */
static void Trench_MothFalls(void) {
  struct Actor *moth = Actor_GetById(TRENCH_MOTH);
  s32 step, z = MOTH_AT_RIVER_Z, fall = 0;
  Event_Start();
  GameFlag_Clear(FLAG_TRENCH_MOTH_PENDING);
  GameFlag_Set(FLAG_TRENCH_MOTH_WON);
  Actor_SetPosition(TRENCH_MOTH, PIXELS(TRENCH_ROOST_X), PIXELS(z));
  Actor_FaceActor(ACTOR_PARTY_LEADER, TRENCH_MOTH, 4);
  Event_WaitFrames(50);
  Sound_PlaySong(SE_VOICE_ANIMAL_3);
  moth->sprite->flags = 0;
  for (step = 0; step < 60; step++) {
    if (z < 60 * 16) z += 2;
    else fall += step / 8;
    Actor_SetPosition(TRENCH_MOTH, PIXELS(TRENCH_ROOST_X), PIXELS(z));
    moth->y.fixed = PIXELS(MOTH_HEIGHT - fall);
    Event_WaitFrames(1);
  }
  Actor_SetPosition(TRENCH_MOTH, PIXELS(-64), PIXELS(-64));
  moth->y.fixed = 0;
  sMoth.x = sMoth.z = -64;
  Event_WaitFrames(50);
  if (GameFlag_Get(FLAG_TRENCH_LETTER) && !GameFlag_Get(FLAG_TRENCH_LETTER_SENT)) {
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_EAST, 20);
    Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_NOD);
    Event_WaitFrames(30);
    Sound_PlaySong(SE_SPLASH_SMALL);
    FieldMessage_Show(MsgTrenchLetterGoes, 1);
    GameFlag_Set(FLAG_TRENCH_LETTER_SENT);
    Event_WaitFrames(50);
    Event_End();
    gSaveBlock.ashfallDayClock = 0; /* it is day there */
    gFieldWork->stepTrigger = TRENCH_TO_WELL;
    return;
  }
  Event_End();
}
#define LIGHTS(n) \
  static void Trench_Light##n(void) { \
    Event_Start(); \
    if (n == TRENCH_LAMP_FIRST && !GameFlag_Get(FLAG_TRENCH_OSK_MET)) Trench_MeetOsk(); \
    else if (!(sMoth.lit & 1 << n)) Trench_Light(n); \
    Event_End(); \
  }
LIGHTS(0) LIGHTS(1) LIGHTS(2) LIGHTS(4) LIGHTS(5)

static void Trench_Initialize(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 ledge = leader == NULL ? -1 : Trench_Ledge(leader->x.fixed >> 20, leader->z.fixed >> 20);
  sMoth.lit = 0;
  if (gSaveBlock.entrance != TRENCH_FROM_FIGHT || (gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99)) GameFlag_Clear(FLAG_TRENCH_MOTH_PENDING); /* the result counts the beaten, called helpers too */
  if (GameFlag_Get(FLAG_TRENCH_SHELF_OPEN)) Trench_BreakBoards(0);
  if (GameFlag_Get(FLAG_TRENCH_CAGE_LIT)) Trench_DrawLamp(TRENCH_LAMP_CAGED, 1);
  Moth_Sit(ledge < 0 ? 0 : ledge);
  if (GameFlag_Get(FLAG_TRENCH_WAY_OPEN)) {
    Trench_BreakBoards(1);
    sMoth.state = MOTH_GONE;
    sMoth.x = sMoth.z = -64;
  }
  GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA);
  Actor_GetById(TRENCH_MOTH)->collisionFlags &= ~ACTOR_SOLID;
  Actor_GetById(TRENCH_MOTH)->motionFlags = 0; /* it hangs in the air */
  Task_Add(Moth_Task, TASK_PASS_FRAME - 10);
}

/* The view stops at the wall's end: the lamps' light stands beyond. */
static const struct SceneEntrance sTrenchEntrances[] = {
    {1, CONDITION_ALWAYS, SQUARE(29) >> 16, 0, SQUARE(6) >> 16, FACING_SOUTH, 0, 0, 0, 704, 1024, 0},
    {TRENCH_FROM_FIGHT, CONDITION_ALWAYS, SQUARE(20) >> 16, 0, SQUARE(54) >> 16, FACING_EAST, 0, 0, 0, 704, 1024, 0},
    {TRENCH_FROM_WELL, CONDITION_ALWAYS, SQUARE(20) >> 16, 0, SQUARE(54) >> 16, FACING_EAST, 0, 0, 0, 704, 1024, 0}, {SCENE_TABLE_END},
};
static const u32 sTrenchExits[] = {SCENE_EXITS(RiftScarTrench), SCENE_EXIT(1, DeepBerth, 10), SCENE_EXIT(2, Alderwatch, ALDERWATCH_AT_WELL), SCENE_EXITS_END};
static const struct ActorTemplate sTrenchActors[] = {
    {SPRITE_TRENCH_MOTH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(TRENCH_ROOST_X), 0, PIXELS(18 * 16), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_OSK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, SQUARE(37), 0, SQUARE(16), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {MERCURY_DJINNI, FLAG_DJINNI(DJINNI_TIDE), MOVEMENT_TYPE_STAND, SQUARE(7), 0, SQUARE(23), FACING_SOUTH, TALK_FACING_PARTY, 0}, {SCENE_TABLE_END},
};
#define LADDER(n) \
  {STEP_TRIGGER_FACING(FACING_SOUTH), TRENCH_LADDER_TOP + n, CONDITION_ALWAYS, EVENT(Trench_Down##n)}, \
  {STEP_TRIGGER_FACING(FACING_NORTH), TRENCH_LADDER_FOOT + n, CONDITION_ALWAYS, EVENT(Trench_Up##n)}
static const struct Trigger sTrenchTriggers[] = {LADDER(0), LADDER(1), LADDER(2), LADDER(3), LADDER(4),
    WHEEL(40, Trench_Light0), WHEEL(41, Trench_Light1), WHEEL(42, Trench_Light2), WHEEL(43, Trench_LightCaged), WHEEL(44, Trench_Light4), WHEEL(45, Trench_Light5),
    LOOK(46, MSGNO(MsgTrenchBoards)), {EXAMINE_TRIGGER(EXAMINE_SILENT), 47, CONDITION_ALWAYS, EVENT(Trench_TakeOil)},
    TALK(TRENCH_OSK, CONDITION_ALWAYS, EVENT(Trench_MeetOsk)), TALK(TRENCH_TIDE, CONDITION_ALWAYS, EVENT(Trench_TideJoins)),
    {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_TRENCH_TIARA, FIND_ITEM(ITEM_GLITTERING_TIARA)}, {TRIGGER_RAISED, TRENCH_READS_ORDERS, CONDITION_ALWAYS, EVENT(Trench_ReadOrders)},
    {TRIGGER_RAISED, TRENCH_GOES_UP, CONDITION_ALWAYS, EVENT(Trench_GoUp)}, {TRIGGER_EXIT, TRENCH_LEAVES, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, TRENCH_TO_WELL, CONDITION_ALWAYS, 2},
    {TRIGGER_RAISED, TRENCH_MEETS_MOTH, CONDITION_ALWAYS, EVENT(Trench_MeetMoth)}, {TRIGGER_RAISED, TRENCH_MOTH_FALLS, CONDITION_ALWAYS, EVENT(Trench_MothFalls)},
    {TRIGGER_RAISED, TRENCH_STRUCK, CONDITION_ALWAYS, EVENT(Trench_Struck)}, {TRIGGERS_END}};
