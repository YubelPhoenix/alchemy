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
enum { UNDER_FIRST_SPOT = ACTOR_FIRST_PLACED };
enum { UNDER_SWEPT = 90 };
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
  Under_CopySolid(frozen ? UNDER_SPARE_X + 5 : UNDER_SPARE_X, sUnderSpots[spot].x, sUnderSpots[spot].z);
}
static void Under_Freeze(s32 spot) {
  GameFlag_Set(UNDER_FROZEN(spot));
  Under_Stand(spot, 1);
}
#define UNDER_FREEZES(n) static void Under_Freeze##n(void) { Under_Freeze(n); }
UNDER_FREEZES(0) UNDER_FREEZES(1) UNDER_FREEZES(2) UNDER_FREEZES(3) UNDER_FREEZES(4) UNDER_FREEZES(5) UNDER_FREEZES(6) UNDER_FREEZES(7)
UNDER_FREEZES(8) UNDER_FREEZES(9) UNDER_FREEZES(10) UNDER_FREEZES(11) UNDER_FREEZES(12) UNDER_FREEZES(13) UNDER_FREEZES(14) UNDER_FREEZES(15)
UNDER_FREEZES(16) UNDER_FREEZES(17)
/* The water of one wheel's streams, drawn the way it runs now. The four ways stand beside the map. */
static void Under_DrawStreams(s32 wheel) {
  s32 i, x, z;
  for (i = 0; i < UNDER_STREAMS; i++) {
    const struct UnderStream *stream = &sUnderStreams[i];
    if (stream->wheel != wheel) continue;
    for (z = stream->top; z < stream->bottom; z++)
      for (x = stream->left; x < stream->right; x++)
        if (MapGrid_GetMetatileBehaviorAt(0, UNDER_CENTRE(x), UNDER_CENTRE(z)) == 0)
          MapGrid_CopyMetatileCellsRect(UNDER_SPARE_X + (stream->way ^ (GameFlag_Get(UNDER_TURNED(wheel)) != 0)), 0, 1, 1, x, z);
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
static void Under_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 x, z, way;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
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
  Task_Add(Under_Task, TASK_PASS_FRAME - 10);
}

static const struct SceneEntrance sUnderEntrances[] = {
    {1, CONDITION_ALWAYS, 120, 0, 88, FACING_SOUTH, 0, 0, 0, UNDER_MAP_WIDTH * 16, UNDER_MAP_HEIGHT * 16, 0}, {SCENE_TABLE_END},
};
static const u32 sUnderExits[] = {SCENE_EXITS(UndertowCisterns), SCENE_EXIT(1, LastQuays, 1), SCENE_EXITS_END};
#define SPOT(at, down) {SPRITE_PUDDLE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS((at) * 16 + 8), 0, PIXELS((down) * 16 + 10), FACING_SOUTH, TALK_FACING_KEEP, 0}
static const struct ActorTemplate sUnderActors[] = {UNDER_SPOT_ACTORS, {SCENE_TABLE_END}};
#define FREEZES(n) {PSYNERGY_ON_ACTOR(ABILITY_FROST), UNDER_FIRST_SPOT + n, UNDER_FROZEN(n), EVENT(Under_Freeze##n)}
#define UNDER_WHEEL(n, event) {EXAMINE_TRIGGER(EXAMINE_SILENT), n, CONDITION_ALWAYS, EVENT(event)}
static const struct Trigger sUnderTriggers[] = {
    OUT(1), {TRIGGER_RAISED, UNDER_SWEPT, CONDITION_ALWAYS, EVENT(Under_Ride)},
    UNDER_WHEEL(40, Under_TurnFirst), UNDER_WHEEL(41, Under_TurnSecond), UNDER_WHEEL(42, Under_TurnSecond),
    FREEZES(0), FREEZES(1), FREEZES(2), FREEZES(3), FREEZES(4), FREEZES(5), FREEZES(6), FREEZES(7), FREEZES(8), FREEZES(9), FREEZES(10), FREEZES(11), FREEZES(12),
    FREEZES(13), FREEZES(14), FREEZES(15), FREEZES(16), FREEZES(17), {TRIGGERS_END},
};
