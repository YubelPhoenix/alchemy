/* The Undertow Cisterns (docs/nereth-places-and-story.md; map_factory/undertow_plan.py has the plan, and tries every way through it). A current takes whoever
 * steps into it and sets them down on the first stone it meets. Frost makes a pillar of a still spot, and a pillar stops the rider, who can then step aside.
 * Two wheels turn two of the currents about, and the turn breaks the ice in them. */
struct UnderStream { s8 left, top, right, bottom, way, wheel; };
struct UnderSquare { s8 x, z; };
enum { UNDER_WEST, UNDER_EAST, UNDER_NORTH, UNDER_SOUTH };
#include "undertow_plan.inc"
#define UNDER_STREAMS 7
#define UNDER_FROZEN(spot) (FLAG_SCENE_TEMP_FIRST + (spot))
#define UNDER_TURNED(wheel) (FLAG_SCENE_TEMP_FIRST + UNDER_SPOTS + (wheel))
enum { UNDER_FIRST_SPOT = ACTOR_FIRST_PLACED, UNDER_HEART = UNDER_FIRST_SPOT + UNDER_SPOTS, UNDER_CREATURE };
enum { UNDER_SWEPT = 90, UNDER_CREATURE_BEATEN, UNDER_LINNA_STOPS, UNDER_LINNA_LOST };
#define UNDER_FROM_FIGHT 2
#define UNDER_LEAVES 70
#define UNDER_TO_THE_DOOR 71
#define UNDER_FROM_BELOW 3 /* back at the first room, through the drain */
#define UNDER_CENTRE(n) PIXELS((n) * 16 + 8)
#define UNDER_SPEED PIXELS(3)
#define UNDER_SOLID 255
static const s8 sUnderSteps[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
static const u16 sUnderFacings[4] = {FACING_WEST, FACING_EAST, FACING_NORTH, FACING_SOUTH};

/* Which way the water runs in a square, or -1 where none does. */
static s32 Under_Way(s32 x, s32 z) {
  s32 i;
  if (GameFlag_Get(FLAG_REACH_DRAINED)) return -1;
  for (i = 0; i < UNDER_STREAMS; i++) {
    const struct UnderStream *stream = &sUnderStreams[i];
    if (x < stream->left || x >= stream->right || z < stream->top || z >= stream->bottom) continue;
    if (MapGrid_GetMetatileBehaviorAt(0, UNDER_CENTRE(x), UNDER_CENTRE(z)) != 0) return -1;
    return stream->way ^ (stream->wheel >= 0 && GameFlag_Get(UNDER_TURNED(stream->wheel)) != 0);
  }
  return -1;
}
static s32 Under_Closed(s32 x, s32 z) { return MapGrid_GetMetatileBehaviorAt(0, UNDER_CENTRE(x), UNDER_CENTRE(z)) == UNDER_SOLID; }
static void Under_CopySolid(s32 from, s32 x, s32 z) {
  s32 part;
  for (part = 0; part < 4; part++) MapGrid_CopyCellAttributeRect(from, 0, 1, 1, x + (part & 1) * 64, z + (part >> 1) * 64);
}
/* Off their feet, until something stops them. */
static void Under_Ride(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 x = leader->x.fixed, z = leader->z.fixed, way, squares = 0;
  Event_Start();
  Sound_PlaySong(SE_SPLASH_SMALL);
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_LEADER_LEAN_BACK);
  while ((way = Under_Way(x >> 20, z >> 20)) >= 0) {
    s32 cellX = x >> 20, cellZ = z >> 20, toX = UNDER_CENTRE(cellX + sUnderSteps[way][0]), toZ = UNDER_CENTRE(cellZ + sUnderSteps[way][1]);
    s32 stops = Under_Closed(cellX + sUnderSteps[way][0], cellZ + sUnderSteps[way][1]) || ++squares > 100;
    if (stops) toX = UNDER_CENTRE(cellX), toZ = UNDER_CENTRE(cellZ);
    leader->facing = sUnderFacings[way];
    while (x != toX || z != toZ) {
      x = x < toX ? (x + UNDER_SPEED > toX ? toX : x + UNDER_SPEED) : (x - UNDER_SPEED < toX ? toX : x - UNDER_SPEED);
      z = z < toZ ? (z + UNDER_SPEED > toZ ? toZ : z + UNDER_SPEED) : (z - UNDER_SPEED < toZ ? toZ : z - UNDER_SPEED);
      Actor_SetPosition(gSaveBlock.leaderActorId, x, z);
      Event_WaitFrames(1);
    }
    if (stops) break;
  }
  Import_ActorSetAnimation(gSaveBlock.leaderActorId, ANIM_STAND);
  Event_End();
}
static void Under_Stand(s32 spot, s32 frozen) {
  struct Actor *ice = Actor_GetById(UNDER_FIRST_SPOT + spot);
  if (ice == NULL) return;
  if (frozen) {
    ice->priorityFlags &= ~ACTOR_PRIORITY_UNDERFOOT;
    ice->collisionFlags |= ACTOR_NOT_TARGETED;
  } else {
    ice->priorityFlags |= ACTOR_PRIORITY_UNDERFOOT;
    ice->collisionFlags &= ~ACTOR_NOT_TARGETED;
  }
  Under_CopySolid(frozen ? UNDER_SPARE_X + 8 : UNDER_SPARE_X, sUnderSpots[spot].x, sUnderSpots[spot].z);
}
static void Under_Freeze(s32 spot) {
  GameFlag_Set(UNDER_FROZEN(spot));
  Under_Stand(spot, 1);
}
#define UNDER_FREEZES(n) static void Under_Freeze##n(void) { Under_Freeze(n); }
UNDER_FREEZES(0) UNDER_FREEZES(1) UNDER_FREEZES(2) UNDER_FREEZES(3) UNDER_FREEZES(4) UNDER_FREEZES(5) UNDER_FREEZES(6) UNDER_FREEZES(7)
UNDER_FREEZES(8) UNDER_FREEZES(9) UNDER_FREEZES(10) UNDER_FREEZES(11) UNDER_FREEZES(12) UNDER_FREEZES(13) UNDER_FREEZES(14) UNDER_FREEZES(15)
UNDER_FREEZES(16) UNDER_FREEZES(17)
/* The water of one wheel's streams, drawn the way it runs now. The four ways stand beside the map, two squares by two. */
static void Under_DrawStreams(s32 wheel) {
  s32 i, x, z;
  for (i = 0; i < UNDER_STREAMS; i++) {
    const struct UnderStream *stream = &sUnderStreams[i];
    if (stream->wheel != wheel) continue;
    for (z = stream->top; z < stream->bottom; z++)
      for (x = stream->left; x < stream->right; x++)
        if (MapGrid_GetMetatileBehaviorAt(0, UNDER_CENTRE(x), UNDER_CENTRE(z)) == 0)
          MapGrid_CopyMetatileCellsRect(UNDER_SPARE_X + (stream->way ^ (GameFlag_Get(UNDER_TURNED(wheel)) != 0)) * 2 + (x & 1), z & 1, 1, 1, x, z);
  }
}
static s32 Under_WheelOf(s32 spot) {
  s32 i;
  for (i = 0; i < UNDER_STREAMS; i++)
    if (sUnderSpots[spot].x >= sUnderStreams[i].left && sUnderSpots[spot].x < sUnderStreams[i].right && sUnderSpots[spot].z >= sUnderStreams[i].top &&
        sUnderSpots[spot].z < sUnderStreams[i].bottom)
      return sUnderStreams[i].wheel;
  return -1;
}
static void Under_Turn(s32 wheel) {
  s32 spot, broke = 0;
  Event_Start();
  Sound_PlaySong(SE_STONE_GRIND);
  Event_WaitFrames(30);
  for (spot = 0; spot < UNDER_SPOTS; spot++)
    if (GameFlag_Get(UNDER_FROZEN(spot)) && Under_WheelOf(spot) == wheel) {
      GameFlag_Clear(UNDER_FROZEN(spot));
      Import_ActorSetAnimation(UNDER_FIRST_SPOT + spot, PUDDLE_ANIMATION_MELT);
      Under_Stand(spot, 0);
      broke = 1;
    }
  if (broke) Sound_PlaySong(SE_ITEM_BREAK);
  if (GameFlag_Get(UNDER_TURNED(wheel))) GameFlag_Clear(UNDER_TURNED(wheel));
  else GameFlag_Set(UNDER_TURNED(wheel));
  MapGrid_SetShake(PIXELS(1), 0, Q16_ONE);
  Event_WaitFrames(20);
  Sound_PlaySong(SE_WATER_DRAIN);
  Under_DrawStreams(wheel);
  Event_WaitFrames(30);
  MapGrid_SetShake(0, 0, 0);
  Event_End();
}
static void Under_TurnFirst(void) { Under_Turn(0); }
static void Under_TurnSecond(void) { Under_Turn(1); }
/* ---- The great drain. Its water goes down a row at a time, from the wall toward us, and comes back the other way. */
static const struct UnderStream sUnderPit[] = {{10, 51, 24, 54, 0, 0}, {10, 54, 14, 62, 0, 0}, {14, 57, 46, 62, 0, 0}, {38, 51, 41, 57, 0, 0}};
#define UNDER_PIT_TOP 51
#define UNDER_PIT_FOOT 62
static void Under_DrawRow(s32 z, s32 dry) {
  s32 i, x;
  for (i = 0; i < 4; i++)
    if (z >= sUnderPit[i].top && z < sUnderPit[i].bottom)
      for (x = sUnderPit[i].left; x < sUnderPit[i].right; x++) MapGrid_CopyMetatileCellsRect(UNDER_SPARE_X + (dry ? x & 3 : 8 + (x & 1)), dry ? 2 + (z & 1) : z & 1, 1, 1, x, z);
}
static void Under_PitFalls(void) {
  s32 z;
  Sound_PlaySong(SE_WATER_DRAIN);
  MapGrid_SetShake(PIXELS(1), 0, Q16_ONE);
  for (z = UNDER_PIT_TOP; z < UNDER_PIT_FOOT; z++) {
    Under_DrawRow(z, 1);
    Event_WaitFrames(9);
  }
  MapGrid_SetShake(0, 0, 0);
}
static void Under_PitRises(void) {
  s32 z;
  Sound_PlaySong(SE_WATER_LEVEL);
  for (z = UNDER_PIT_FOOT - 1; z >= UNDER_PIT_TOP; z--) {
    Under_DrawRow(z, 0);
    Event_WaitFrames(5);
  }
}
/* Once the drains are open there is no water anywhere, and all of the floor under it can be walked on. */
static void Under_DryAll(void) {
  static const struct UnderStream sDeeps[] = {{9, 37, 37, 47, 0, 0}};
  s32 i, x, z;
  for (i = 0; i < UNDER_STREAMS + 1; i++) {
    const struct UnderStream *area = i < UNDER_STREAMS ? &sUnderStreams[i] : sDeeps;
    for (z = area->top; z < area->bottom; z++)
      for (x = area->left; x < area->right; x++) {
        s32 is = MapGrid_GetMetatileBehaviorAt(0, UNDER_CENTRE(x), UNDER_CENTRE(z));
        if (i < UNDER_STREAMS ? is != 0 : is != UNDER_SOLID || (x == 25 && z == 42)) continue;
        MapGrid_CopyMetatileCellsRect(UNDER_SPARE_X + (x & 3), 2 + (z & 1), 1, 1, x, z);
        Under_CopySolid(UNDER_SPARE_X, x, z);
      }
  }
  for (z = UNDER_PIT_TOP; z < UNDER_PIT_FOOT; z++) Under_DrawRow(z, 1);
  for (i = 0; i < UNDER_SPOTS; i++) Actor_SetPosition(UNDER_FIRST_SPOT + i, PIXELS(-64), PIXELS(-64));
}
static void Under_Surface(void) {
  struct Actor *it = Actor_GetById(UNDER_CREATURE);
  s32 up;
  Sound_PlaySong(SE_SPLASH);
  MapGrid_SetShake(PIXELS(2), 0, Q16_ONE);
  Actor_SetPosition(UNDER_CREATURE, UNDER_CENTRE(21), UNDER_CENTRE(58));
  Actor_ConfigureSpriteColor(UNDER_CREATURE, SPRITE_COLOR_WHITE);
  for (up = -24; up <= 0; up += 2) {
    it->y.fixed = PIXELS(up);
    Event_WaitFrames(2);
  }
  Actor_ConfigureSpriteColor(UNDER_CREATURE, SPRITE_COLOR_NORMAL);
  MapGrid_SetShake(0, 0, 0);
}
static void Under_MainWheel(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  if (GameFlag_Get(FLAG_REACH_DRAINED)) return;
  Event_Start();
  FieldCamera_MoveWithinMapBounds(UNDER_CENTRE(29), -1, UNDER_CENTRE(54), 1);
  if (!GameFlag_Get(FLAG_UNDER_SHUT)) {
    STORY_CALL(Reach_DrainFound, (void))() STORY_CALL_END;
    Sound_PlaySong(SE_STONE_GRIND);
    Event_WaitFrames(40);
    Under_PitFalls();
    Event_WaitFrames(40);
    FieldCamera_MoveWithinMapBounds(PIXELS(612), -1, UNDER_CENTRE(53), 1);
    STORY_CALL(Reach_DrainShuts, (void))() STORY_CALL_END;
    Sound_PlaySong(SE_STONE_GRIND);
    Event_WaitFrames(30);
    Under_PitRises();
    STORY_CALL(Reach_DrainChoice, (void))() STORY_CALL_END;
    GameFlag_Set(FLAG_UNDER_SHUT);
  }
  FieldCamera_MoveWithinMapBounds(UNDER_CENTRE(24), -1, UNDER_CENTRE(56), 1);
  STORY_CALL(Reach_DrainAgain, (void))() STORY_CALL_END;
  Sound_PlaySong(SE_STONE_GRIND);
  Event_WaitFrames(60);
  Under_Surface();
  Actor_FaceActor(ACTOR_PARTY_LEADER, UNDER_CREATURE, 20);
  Sound_PlaySong(SE_VOICE_ANIMAL_3);
  Event_WaitFrames(50);
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_UNDERTOW; /* a room's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethDrillBackdrop;
    gSaveBlock.battleMusic = MUS_NERETH_BOSS;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_UNDER_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_UndertowCisterns, UNDER_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
/* It is dead; the drain runs, and it runs out under the Lower Quays, which is where they come up. */
static void Under_DrainsRun(void) {
  Event_Start();
  GameFlag_Clear(FLAG_UNDER_PENDING);
  GameFlag_Set(FLAG_REACH_DRAINED);
  Event_WaitFrames(40);
  Sound_PlaySong(SE_STONE_GRIND);
  Event_WaitFrames(30);
  Under_PitFalls();
  Under_DryAll();
  Event_WaitFrames(70);
  Event_End();
  gFieldWork->stepTrigger = GameFlag_Get(FLAG_LINNA_MET) && !GameFlag_Get(FLAG_LINNA_DEAD) ? UNDER_TO_THE_DOOR : UNDER_LEAVES;
}
static void Under_LinnaStops(void) { STORY_CALL(Reach_LinnaAtTheDoor, (void))() STORY_CALL_END; }
/* The door is barred behind her captain: the way out is the drain, and the town it ran out of. */
static void Under_LinnaLost(void) {
  STORY_CALL(Reach_LinnaDies, (void))() STORY_CALL_END;
  gFieldWork->stepTrigger = UNDER_LEAVES;
}
static void Under_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 x, z, way;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_UNDER_PENDING)) {
    gFieldWork->raisedTrigger = UNDER_CREATURE_BEATEN;
    return;
  }
  if (gSaveBlock.entrance == 1 && !GameFlag_Get(FLAG_LINNA_MET) && !GameFlag_Get(FLAG_REACH_DRAINED)) {
    gFieldWork->raisedTrigger = UNDER_LINNA_STOPS;
    return;
  }
  if (gSaveBlock.entrance == UNDER_FROM_BELOW && !GameFlag_Get(FLAG_LINNA_DEAD)) {
    gFieldWork->raisedTrigger = UNDER_LINNA_LOST;
    return;
  }
  x = leader->x.fixed >> 20;
  z = leader->z.fixed >> 20;
  way = Under_Way(x, z);
  if (way >= 0 && !Under_Closed(x + sUnderSteps[way][0], z + sUnderSteps[way][1])) gFieldWork->raisedTrigger = UNDER_SWEPT;
}
static void Under_Initialize(void) {
  s32 spot;
  for (spot = 0; spot < UNDER_SPOTS; spot++) {
    struct Actor *ice = Actor_GetById(UNDER_FIRST_SPOT + spot);
    s32 frozen = GameFlag_Get(UNDER_FROZEN(spot)) != 0;
    if (ice == NULL) continue;
    Import_ActorSetAnimation(UNDER_FIRST_SPOT + spot, frozen ? PUDDLE_ANIMATION_PILLAR : PUDDLE_ANIMATION_PUDDLE);
    ice->sprite->flags = 0; /* no shadow on the water */
    ice->collisionFlags = (ice->collisionFlags & ~ACTOR_SOLID) | ACTOR_NEAR_PSYNERGY; /* Frost reaches the next square, and no further */
    Under_Stand(spot, frozen);
  }
  Under_DrawStreams(0);
  Under_DrawStreams(1);
  if (gSaveBlock.entrance != UNDER_FROM_FIGHT || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult > 7) GameFlag_Clear(FLAG_UNDER_PENDING); /* the result counts the beaten */
  if (GameFlag_Get(FLAG_REACH_DRAINED)) Under_DryAll();
  Actor_GetById(UNDER_CREATURE)->collisionFlags &= ~ACTOR_SOLID;
  Actor_GetById(UNDER_CREATURE)->motionFlags = 0;
  if (!GameFlag_Get(FLAG_REACH_DRAINED)) Actor_SetPosition(ACTOR_UNDER_LINNA, GameFlag_Get(FLAG_LINNA_MET) ? PIXELS(152) : PIXELS(144), GameFlag_Get(FLAG_LINNA_MET) ? PIXELS(100) : PIXELS(116));
  Actor_GetById(ACTOR_UNDER_FALLEN)->sprite->flags = 0;
  GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA);
  Task_Add(Under_Task, TASK_PASS_FRAME - 10);
}

static const struct SceneEntrance sUnderEntrances[] = {
    {1, CONDITION_ALWAYS, 120, 0, 88, FACING_SOUTH, 0, 0, 0, UNDER_MAP_WIDTH * 16, UNDER_MAP_HEIGHT * 16, 0},
    {UNDER_FROM_FIGHT, CONDITION_ALWAYS, 424, 0, 904, FACING_SOUTH, 0, 0, 0, UNDER_MAP_WIDTH * 16, UNDER_MAP_HEIGHT * 16, 0},
    {UNDER_FROM_BELOW, CONDITION_ALWAYS, 232, 0, 144, FACING_WEST, 0, 0, 0, UNDER_MAP_WIDTH * 16, UNDER_MAP_HEIGHT * 16, 0}, {SCENE_TABLE_END},
};
static const u32 sUnderExits[] = {SCENE_EXITS(UndertowCisterns), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_UNDERTOW)), SCENE_EXIT(2, LowerQuaysDry, 7), SCENE_EXIT(3, UndertowCisterns, UNDER_FROM_BELOW), SCENE_EXITS_END};
#define SPOT(at, down) {SPRITE_PUDDLE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS((at) * 16 + 8), 0, PIXELS((down) * 16 + 10), FACING_SOUTH, TALK_FACING_KEEP, 0}
static const struct ActorTemplate sUnderActors[] = {
    UNDER_SPOT_ACTORS, KEEPS_FACING(SPRITE_HEART, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_UNDERTOW, -64, -64, FACING_SOUTH),
    KEEPS_FACING(SPRITE_LINNA, 520, -64, FACING_WEST), KEEPS_FACING(SPRITE_ACHLYS, 520, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_LINNA_FALLEN, 520, -64, FACING_SOUTH),
    KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH), {SCENE_TABLE_END}};
#define FREEZES(n) {PSYNERGY_ON_ACTOR(ABILITY_FROST), UNDER_FIRST_SPOT + n, UNDER_FROZEN(n), EVENT(Under_Freeze##n)}
#define UNDER_WHEEL(n, event) {EXAMINE_TRIGGER(EXAMINE_SILENT), n, CONDITION_ALWAYS, EVENT(event)}
static const struct Trigger sUnderTriggers[] = {
    OUT(1), {TRIGGER_RAISED, UNDER_SWEPT, CONDITION_ALWAYS, EVENT(Under_Ride)},
    UNDER_WHEEL(40, Under_TurnFirst), UNDER_WHEEL(41, Under_TurnSecond), UNDER_WHEEL(42, Under_TurnSecond), UNDER_WHEEL(43, Under_MainWheel),
    {TRIGGER_RAISED, UNDER_CREATURE_BEATEN, CONDITION_ALWAYS, EVENT(Under_DrainsRun)}, {TRIGGER_EXIT, UNDER_LEAVES, CONDITION_ALWAYS, 2}, {TRIGGER_EXIT, UNDER_TO_THE_DOOR, CONDITION_ALWAYS, 3},
    {TRIGGER_RAISED, UNDER_LINNA_STOPS, CONDITION_ALWAYS, EVENT(Under_LinnaStops)}, {TRIGGER_RAISED, UNDER_LINNA_LOST, CONDITION_ALWAYS, EVENT(Under_LinnaLost)},
    TALK(ACTOR_UNDER_LINNA, CONDITION_ALWAYS, MSGNO(MsgLinnaWait)), MIND(ACTOR_UNDER_LINNA, CONDITION_ALWAYS, MSGNO(MsgLinnaMind)),
    {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_UNDER_CRYSTAL, FIND_ITEM(ITEM_PSY_CRYSTAL)}, {EXAMINE_TRIGGER(EXAMINE_CHEST), 101, FLAG_UNDER_JACKET, FIND_ITEM(ITEM_WATER_JACKET)},
    FREEZES(0), FREEZES(1), FREEZES(2), FREEZES(3), FREEZES(4), FREEZES(5), FREEZES(6), FREEZES(7), FREEZES(8), FREEZES(9), FREEZES(10), FREEZES(11), FREEZES(12),
    FREEZES(13), FREEZES(14), FREEZES(15), FREEZES(16), FREEZES(17), {TRIGGERS_END},
};
