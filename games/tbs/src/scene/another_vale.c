/// @file
/// "Another Vale", the playable prologue: the plaza of Vale in another world,
/// burning. A girl the game never names walks it, tries three doors, and finds
/// the Wise One watching. After the fight nobody is left to answer her.
///
/// Nothing here says what happened to the village, who she is, or whether he
/// would not, could not or might not help. START asks whether to skip to the
/// title, as the first screen says. The field menu is closed, so no save can be made in here, and
/// AnotherVale_RestoreNewGame undoes everything on the way out.

#include "graphics/palbuf.h"
#include "event_layer.h"
#include "actor_script.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "save_block.h"
#include "unit/overworld/overworld.h"
#include "unit/overworld/event_commands.h"
#include "sprite_ids.h"
#include "game.h"
#include "text/msg_ids.h"
#include "songs.h"
#include "heart_campaign.h"
#include "frame.h"
#include "engine_call.h"
#include "field.h"
#include "graphics.h"
#include "script_operands.h"
#include "resource_ids.h"
#include "keystate.h"
#include "speaker.h"
#include "system/io_reg.h"
#include "io_reg.h"
#include "audio_engine_symbols.h"
#include "task.h"
#include "map_grid_scroll.h"
#include "unit/window/window.h"
#include "another_vale.h"
#include "another_vale_film.h"
#include "eventforge_walk.h"

/// His own field sprite at its own size, as in Sol Sanctum.
#define POND_REFLECTION_X 264
#define POND_REFLECTION_Z 712
enum {
  WISE_ONE_FLOATS = 1,    ///< and blinks
  WISE_ONE_LOOKS_DOWN = 2
};

enum {
  ACTOR_WISE_ONE = ACTOR_FIRST_PLACED,
  ACTOR_FIRST_FIRE,
  FIRE_COUNT = 12,
  ACTOR_FIRST_ASH = ACTOR_FIRST_FIRE + FIRE_COUNT,
  ASH_COUNT = 6,
  ASH_ROUTE_MAX = 128
};
struct AshLeg { const struct EventforgeWalk *points; s32 count; };
#include "another_vale_ash_route.inc"
static struct EventforgeWalk sAshRoute[ASH_ROUTE_MAX];
static s32 (*const sWalkRoute)(const struct EventforgeWalk *, s32, s32 (*)(void)) =
    Eventforge_WalkRoutesWithTick;

#define POND_X 216
/* Scene-local new entrance; film close destroys field VRAM. Reload the field
 * before the first strike (the prologue cannot save at this entrance). */
enum { ANOTHER_VALE_FIRST_STRIKE = ANOTHER_VALE_WATCH_FALLBACK + 1 };
#define WISE_ONE_WATCH_X (POND_X - 36)
#define WISE_ONE_WATCH_Z 714
#define WISE_ONE_WATCH_HEIGHT 18
/// Three distinct doors remain an alternate route to the pond.
#define DOORS_TO_TRY 3

struct AnotherVale {
  s16 doorsTried; ///< how many
  s16 doorBits;   ///< which, by metatile behavior
  s8 walking; ///< the player has control
  s8 leaving;
  s8 dark; ///< the screen is black: nothing glows
  u8 glowCount;
  u8 crumbled;
  u8 glow[24]; ///< the thatch's colours, which burn
};
static struct AnotherVale sVale;

/* The main image's own routines, reached by address: too far for a call from
 * an overlay. */
static void (*const sPrepareParty)(void) = AnotherVale_PrepareParty;
static void (*const sRestoreNewGame)(void) = AnotherVale_RestoreNewGame;
static void (*const sFilmOpen)(void) = AnotherValeFilm_Open;
static s32 (*const sFilmPlay)(s32) = AnotherValeFilm_Play;
static void (*const sFilmClose)(s32) = AnotherValeFilm_Close;

static const struct SceneEntrance sEntrances[] = {
    {ANOTHER_VALE_FROM_FILE_SCREEN, CONDITION_ALWAYS, 217, 0, 776, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_AFTER_BATTLE, CONDITION_ALWAYS, POND_X, 0, 760, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_WALK, CONDITION_ALWAYS, 217, 0, 776, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_WALK_ASK, CONDITION_ALWAYS, 217, 0, 776, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_WATCH, CONDITION_ALWAYS, POND_X, 0, 760, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_WATCH_ASK, CONDITION_ALWAYS, POND_X, 0, 760, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_SILENCE, CONDITION_ALWAYS, POND_X, 0, 760, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_SILENCE_ASK, CONDITION_ALWAYS, POND_X, 0, 760, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_WATCH_FALLBACK, CONDITION_ALWAYS, POND_X, 0, 760, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_FIRST_STRIKE, CONDITION_ALWAYS, POND_X, 0, 760, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const u32 sExits[] = {
    SCENE_EXITS(AnotherVale),
    SCENE_EXITS_END,
};

#define ASH_FIGURE                                                            \
  { SPRITE_ANOTHER_VALE_ASH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,             \
    PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0 }
#define FIRE(x, z)                                                             \
  { SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0,          \
    PIXELS(z), FACING_SOUTH, TALK_FACING_KEEP,                                 \
    ACTOR_TEMPLATE_SHARE_PREVIOUS_SPRITE }
static const struct ActorTemplate sActors[] = {
    {SPRITE_ANOTHER_VALE_REFLECTION, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(92), 0, PIXELS(560), FACING_SOUTH, TALK_FACING_KEEP, 0},
    FIRE(112, 545), FIRE(190, 505), FIRE(236, 500), FIRE(312, 590), FIRE(336, 606),
    FIRE(392, 600), FIRE(212, 232), FIRE(262, 226), FIRE(368, 262), FIRE(356, 290), FIRE(104, 590),
    ASH_FIGURE, ASH_FIGURE, ASH_FIGURE, ASH_FIGURE, ASH_FIGURE, ASH_FIGURE,
    {SCENE_TABLE_END},
};

/// Ash over everything. The thatch keeps its colour and burns.
static void BurnPalette(s32 dead) {
  struct PaletteFade *work = gPaletteFadeWork;
  s32 i;

  if (work == NULL)
    return;
  sVale.glowCount = 0;
  for (i = 1; i < 224; i++) {
    s32 c = work->palette[i];
    s32 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31;
    s32 grey = (2 * r + 4 * g + b) / 7;
    s32 thatch = r > 21 && g > 14 && b < 13 && r > g + 2;

    if (dead) {
      r = g = b = grey * 9 / 16 + 3;
      r++;
    } else if (thatch) {
      if (sVale.glowCount < 24)
        sVale.glow[sVale.glowCount++] = i;
      g = g * 5 / 8;
      b = b / 4;
    } else {
      r = (grey * 6 + r * 2) / 16 + 1;
      g = (grey * 5 + g) / 16 + 1;
      b = (grey * 5 + b) / 16 + 1;
    }
    work->palette[i] = r | (g << 5) | (b << 10);
  }
}

/// Every few frames the burning colours rise and fall.
static void FlickerTask(void) {
  struct PaletteFade *work = gPaletteFadeWork;
  s32 i, level;
  static const s8 levels[8] = {0, 2, 1, 2, 0, 3, 1, 2};

  if (work == NULL || sVale.dark || work->duration != 0 || (gFrameCount & 7) != 0)
    return;
  level = levels[(gFrameCount >> 3) & 7];
  for (i = 0; i < sVale.glowCount; i++) {
    s32 index = sVale.glow[i];
    s32 c = work->palette[index];
    s32 g = ((c >> 5) & 31) + level;

    if (g > 28)
      g = 28;
    ((volatile u16 *)0x05000000)[index] = (c & ~0x3e0) | (g << 5);
  }
}

/// "Skip the prologue?" Yes sets leaving. Returns it.
static s32 AskSkip(void) {
  FieldMessage_Show(MsgAnotherValeSkip, FIELD_MESSAGE_ZOOM | FIELD_MESSAGE_KEEP_OPEN);
  if (FieldYesNo_Ask(1) == 0)
    sVale.leaving = 1;
  TextPrinter_CloseFinishedWindows();
  return sVale.leaving;
}

/// Waits, unless START asks to skip and the player says yes. Returns 1 once
/// that has happened.
static s32 Pause(s32 frames) {
  while (frames-- > 0 && !sVale.leaving) {
    WaitFrames(1);
    if (gKeysPressed & KEY_START)
      AskSkip();
  }
  return sVale.leaving;
}

static void FadeAll(s32 colour, s32 frames) {
  PaletteFade_SetTarget(colour, PALETTES_ALL);
  PaletteFade_StartInterpolation(frames);
}

/// To the title, and from there to Isaac's bedroom, with the new game as the
/// File Screen made it.
static void Leave(s32 whiteFrames) {
  sVale.walking = 0;
  sVale.dark = 1;
  Sound_PlaySong(SONG_FADE_OUT_ACTION_SE);
  Sound_PlaySong(SONG_FADE_OUT_BGM);
  FadeAll(RGB(31, 31, 31), whiteFrames);
  WaitFrames(whiteFrames + 1);
  sRestoreNewGame();
  Event_SetDestination((s32)&SceneId_Title, TITLE_AFTER_ANOTHER_VALE);
}

static void MenuButton(void) {
  Event_Start();
  if (sVale.leaving || AskSkip())
    Leave(30);
  Event_End();
}

/// Plays the shots from `first` to `last` on the whole screen. Returns 1 if
/// the player confirmed skipping in the film. The next entrance leaves
/// without asking a second time.
static s32 Film(s32 first, s32 last, s32 colourAfter) {
  s32 stopped = 0;

  sVale.dark = 1;
  sFilmOpen();
  while (first <= last && !(stopped = sFilmPlay(first)))
    first++;
  sFilmClose(colourAfter);
  return stopped;
}

/* The figures exist on native terrain, not a second painted map. They share
 * an asset ID, but NOT a live VRAM cache slot: each has its own dissolve. */
static void PrepareAsh(s32 visible) {
  s32 i;
  for (i = 0; i < ASH_COUNT; i++) {
    s32 id = ACTOR_FIRST_ASH + i;
    struct Actor *actor = Actor_Get(id);
    if (actor == NULL)
      continue;
    Actor_SetSpriteFlags(actor, 0); /* no living shadow */
    actor->collisionFlags = visible ? ACTOR_SOLID : 0;
    if (visible) {
      Actor_SetPosition(id, PIXELS(sAshPositions[i][0]), PIXELS(sAshPositions[i][1]));
      Actor_ConfigureSpriteColor(id, SPRITE_COLOR_NORMAL);
      Import_ActorSetAnimation(id, 1 + i * 2);
    } else {
      Actor_ConfigureSpriteColor(id, SPRITE_COLOR_HIDDEN);
    }
  }
}

/* The normal field skip remains available even during a routed walk. */
static s32 AshWalkTick(void) {
  if (gKeysPressed & KEY_START) {
    struct Actor *jenna = Actor_Get(ACTOR_JENNA);
    if (jenna != NULL) {
      jenna->paused = 1;
      Actor_SetAnimationSpeedById(ACTOR_JENNA, 0);
    }
    AskSkip();
    if (jenna != NULL) {
      jenna->paused = 0;
      Actor_SetAnimationSpeedById(ACTOR_JENNA, 16);
    }
  }
  return sVale.leaving;
}

/* Connect the actual player position to the reviewed lattice. No placement
 * call ever moves Jenna. Reject solid cells, pond jumps and abrupt heights
 * on this short connection; the compiled route uses the same native map. */
static s32 AshConnectionClear(struct Actor *jenna, s32 x, s32 z) {
  s32 ox = jenna->x.part.pixel, oz = jenna->z.part.pixel;
  s32 dx = x - ox, dz = z - oz, step;
  s32 height = jenna->groundHeight;
  for (step = 1; step <= 8; step++) {
    s32 xx = PIXELS(ox) + dx * (Q16_ONE / 8) * step;
    s32 zz = PIXELS(oz) + dz * (Q16_ONE / 8) * step;
    s32 next;
    if (MapGrid_GetMetatileBehaviorAt(0, xx, zz) >= 242)
      return 0;
    next = MapGrid_GetTerrainHeight(0, xx, zz);
    if (next - height > PIXELS(8) || height - next > PIXELS(8))
      return 0;
    height = next;
  }
  return 1;
}

static s32 AshRouteAdd(s32 count, s32 x, s32 z) {
  if (count >= ASH_ROUTE_MAX)
    return -1;
  if (count != 0)
    sAshRoute[count - 1].then = 1;
  sAshRoute[count].actor = ACTOR_JENNA;
  sAshRoute[count].speed = 1;
  sAshRoute[count].then = 0;
  sAshRoute[count].unused = 0;
  sAshRoute[count].x = x;
  sAshRoute[count].z = z;
  return count + 1;
}

static s32 ApproachAsh(void) {
  struct Actor *jenna = Actor_Get(ACTOR_JENNA);
  s32 bx = -1, bz = -1, best = 325, x, z, ix, iz, count = 0, dir, prior = 0;
  s32 steps = 0;
  if (jenna == NULL)
    return 0;
  x = jenna->x.part.pixel;
  z = jenna->z.part.pixel;
  /* A free player may have come from any of the doors, not just the gate. */
  for (iz = z / 8 - 2; iz <= z / 8 + 2; iz++) {
    for (ix = x / 8 - 2; ix <= x / 8 + 2; ix++) {
      s32 xx = ix * 8 + 4, zz = iz * 8 + 4;
      s32 distance = (xx - x) * (xx - x) + (zz - z) * (zz - z);
      if (ix < 0 || iz < 0 || ix >= ASH_ROUTE_WIDTH || iz >= ASH_ROUTE_HEIGHT ||
          distance >= best || !sAshApproachMap[iz * ASH_ROUTE_WIDTH + ix] ||
          !AshConnectionClear(jenna, xx, zz))
        continue;
      best = distance;
      bx = ix;
      bz = iz;
    }
  }
  if (bx < 0)
    return 0;
  count = AshRouteAdd(count, bx * 8 + 4, bz * 8 + 4);
  for (;;) {
    dir = sAshApproachMap[bz * ASH_ROUTE_WIDTH + bx];
    if (dir == 5) {
      if (steps)
        count = AshRouteAdd(count, bx * 8 + 4, bz * 8 + 4);
      break;
    }
    if (dir < 1 || dir > 4 || count < 0)
      return 0;
    if (steps && (dir != prior || steps == 8)) {
      count = AshRouteAdd(count, bx * 8 + 4, bz * 8 + 4);
      steps = 0;
    }
    if (dir == 1) bx++;
    if (dir == 2) bx--;
    if (dir == 3) bz++;
    if (dir == 4) bz--;
    prior = dir;
    steps++;
    if (bx < 0 || bz < 0 || bx >= ASH_ROUTE_WIDTH || bz >= ASH_ROUTE_HEIGHT)
      return 0;
  }
  return count > 0 && sWalkRoute(sAshRoute, count, AshWalkTick);
}

#define ALL_ASH ((1 << ASH_COUNT) - 1)

/// Talk targets are paused by Scene_TalkToActor. Resume the one-shot
/// animation before waiting for the final transparent frame.
static s32 CrumbleAsh(s32 i) {
  s32 id = ACTOR_FIRST_ASH + i;
  struct Actor *folk = Actor_Get(id);
  struct Actor *jenna = Actor_Get(ACTOR_JENNA);
  s32 dx, dz;
  if (!folk || !jenna || (sVale.crumbled & (1 << i)))
    return 0;
  dx = jenna->x.part.pixel - folk->x.part.pixel;
  dz = jenna->z.part.pixel - folk->z.part.pixel;
  if (dx * dx + dz * dz > 28 * 28)
    return 0;
  folk->paused = 0;
  Actor_SetAnimationSpeedById(id, 16);
  Event_PlaySong(SE_DUST_PUFF);
  Import_ActorSetAnimation(id, 2 + i * 2);
  folk->collisionFlags = ACTOR_NOT_TARGETED;
  if (Pause(42))
    return 0;
  Actor_ConfigureSpriteColor(id, SPRITE_COLOR_HIDDEN);
  sVale.crumbled |= 1 << i;
  if (sVale.crumbled == ALL_ASH)
    Event_PlaySong(SONG_FADE_OUT_ACTION_SE);
  return 1;
}

static s32 AshPeople(void) {
  static const u16 facing[ASH_COUNT] = {
      FACING_WEST, FACING_SOUTH, FACING_EAST, FACING_EAST, FACING_EAST, FACING_EAST};
  s32 i;
  if (!ApproachAsh())
    return 0;
  for (i = 0; i < ASH_COUNT; i++) {
    if (!sWalkRoute(sAshLegs[i].points, sAshLegs[i].count, AshWalkTick))
      return 0;
    if (sVale.crumbled & (1 << i))
      continue;
    Actor_FaceDirection(ACTOR_JENNA, facing[i], 8);
    if (Pause(i == 0 ? 20 : 10) || !CrumbleAsh(i))
      return 0;
    if (i == 0 || i == ASH_COUNT - 1) {
      Import_ActorSetAnimation(ACTOR_JENNA, ANIM_SHAKE_HEAD);
      if (Pause(i == 0 ? 26 : 40))
        return 0;
      Import_ActorSetAnimation(ACTOR_JENNA, ANIM_STAND);
    } else if (Pause(12)) {
      return 0;
    }
  }
  if (!sWalkRoute(sAshLegs[ASH_COUNT].points, sAshLegs[ASH_COUNT].count, AshWalkTick))
    return 0;
  Actor_FaceDirection(ACTOR_JENNA, FACING_NORTH, 8);
  Pause(24);
  return !sVale.leaving;
}

/* His reflection is on the existing water surface, with no camera or map
 * reload. The actor is a visual effect, not a solid person in the pond. */
static void PondReflection(void) {
  struct Actor *reflection = Actor_Get(ACTOR_WISE_ONE);
  if (reflection == NULL)
    return;
  reflection->collisionFlags = 0;
  Actor_SetSpriteFlags(reflection, 0);
  Actor_SetPosition(ACTOR_WISE_ONE, PIXELS(POND_REFLECTION_X), PIXELS(POND_REFLECTION_Z));
  reflection->motionFlags = 0;
  reflection->frozen = 1;
  reflection->y.fixed = 0;
  Actor_SetSpritePriority(ACTOR_WISE_ONE, 1);
  if (Pause(60))
    return;
  Event_PlaySong(SE_DRIP); /* the first disturbance on the water */
  Import_ActorSetAnimation(ACTOR_WISE_ONE, 1);
  if (Pause(48))
    return;
  Import_ActorSetAnimation(ACTOR_WISE_ONE, 2);
  if (Pause(132))
    return;
  Import_ActorSetAnimation(ACTOR_WISE_ONE, 3);
  if (Pause(60))
    return;
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_SHAKE_HEAD);
  if (Pause(24))
    return;
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_STAND);
  Pause(180);
}

static void TheWiseOneIsWatching(void) {
  s32 complete;
  sVale.walking = 0;
  Event_Start();
  if (sVale.crumbled == ALL_ASH) {
    // The player can finish on either bank. Frame the reflection from here.
    FieldCamera_MoveWithinMapBounds(PIXELS(POND_REFLECTION_X), -1, PIXELS(748), 1);
    FieldCamera_WaitForArrival();
    complete = 1;
  } else {
    complete = AshPeople();
  }
  if (complete)
    PondReflection();
  if (sVale.leaving) {
    Leave(30);
  } else {
    /* Cut to the wide arrival only after the native pond beat. If a route
     * is obstructed, never snap Jenna into position to force the reflection. */
    Event_PlaySong(SONG_FADE_OUT_ACTION_SE);
    Event_PlaySong(SE_RUMBLE);
    MapGrid_SetShake(PIXELS(1), PIXELS(1), 15 * Q16_ONE / 16);
    Pause(18);
    sVale.dark = 1;
    FadeAll(0, 16);
    Pause(18);
    if (sVale.leaving)
      Leave(30);
    else
      Event_SetDestination((s32)&SceneId_AnotherVale,
                           complete ? ANOTHER_VALE_WATCH : ANOTHER_VALE_WATCH_FALLBACK);
  }
  Event_End();
}

static void BeginBattle(void) {
  gSaveBlock.special = (u16)(s32)&ResourceId_AnotherValeBackdrop;
  gSaveBlock.battleMusic = MUS_ANOTHER_VALE_DOOM;
  gSaveBlock.sequenceResult = 0;
  gSaveBlock.battleType = BATTLE_TYPE_SCRIPTED;
  Event_SetAfterBattleDestination((s32)&SceneId_AnotherVale, ANOTHER_VALE_AFTER_BATTLE);
  Event_SetDefeatDestination((s32)&SceneId_AnotherVale, ANOTHER_VALE_AFTER_BATTLE);
  gFieldWork->encounter = FORMATION_ANOTHER_VALE;
}

/// A door. She knocks; nobody answers. Each has its own small sound.
static void TryDoor(s32 door, s32 sound) {
  Event_Start();
  // She knocks, waits, and knocks again.
  Event_PlaySong(sound);
  Pause(34);
  if (!sVale.leaving)
    Event_PlaySong(sound);
  Pause(56);
  if (!(sVale.doorBits & (1 << door))) {
    sVale.doorBits |= 1 << door;
    sVale.doorsTried++;
    Import_ActorSetAnimation(ACTOR_JENNA, ANIM_SHAKE_HEAD);
    Pause(50);
    Import_ActorSetAnimation(ACTOR_JENNA, ANIM_STAND);
  }
  Actor_FaceDirection(ACTOR_JENNA, FACING_SOUTH, 8);
  Event_End();
  if (sVale.leaving)
    MenuButton();
  else if (sVale.doorsTried >= DOORS_TO_TRY)
    TheWiseOneIsWatching();
}
static void DoorNorthwest(void) { TryDoor(1, SE_RATTLE); }
static void DoorCentralWest(void) { TryDoor(3, SE_THUMP); }
static void DoorCentralEast(void) { TryDoor(4, SE_CLATTER); }
static void DoorSouthwest(void) { TryDoor(5, SE_CRACK); }
static void DoorWestEdge(void) { TryDoor(6, SE_RATTLE); }
static void DoorSoutheast(void) { TryDoor(7, SE_THUMP); }

/// The ways out of the plaza are fire and fallen stone: she turns back.
static void TurnBack(void) {
  struct Actor *jenna = Actor_Get(ACTOR_JENNA);
  s32 x = jenna->x.part.pixel, z = jenna->z.part.pixel;

  Event_Start();
  if (z > 780)
    Actor_WalkToAndWait(ACTOR_JENNA, x, z - 24);
  else if (x < 60)
    Actor_WalkToAndWait(ACTOR_JENNA, x + 24, z);
  else
    Actor_WalkToAndWait(ACTOR_JENNA, x, z + 24);
  Event_End();
}

static void TouchAsh(s32 id) {
  s32 i = id - ACTOR_FIRST_ASH;
  if (!sVale.walking || (u32)i >= ASH_COUNT || (sVale.crumbled & (1 << i)))
    return;
  Event_Start();
  CrumbleAsh(i);
  Event_End();
  if (sVale.leaving)
    MenuButton();
  else if (sVale.crumbled == ALL_ASH)
    TheWiseOneIsWatching();
}

static const struct Trigger sTriggers[] = {
    {TRIGGER_TALK, ACTOR_FIRST_ASH + 0, CONDITION_ALWAYS, EVENT(TouchAsh)},
    {TRIGGER_TALK, ACTOR_FIRST_ASH + 1, CONDITION_ALWAYS, EVENT(TouchAsh)},
    {TRIGGER_TALK, ACTOR_FIRST_ASH + 2, CONDITION_ALWAYS, EVENT(TouchAsh)},
    {TRIGGER_TALK, ACTOR_FIRST_ASH + 3, CONDITION_ALWAYS, EVENT(TouchAsh)},
    {TRIGGER_TALK, ACTOR_FIRST_ASH + 4, CONDITION_ALWAYS, EVENT(TouchAsh)},
    {TRIGGER_TALK, ACTOR_FIRST_ASH + 5, CONDITION_ALWAYS, EVENT(TouchAsh)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 1, CONDITION_ALWAYS, EVENT(DoorNorthwest)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 3, CONDITION_ALWAYS, EVENT(DoorCentralWest)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 4, CONDITION_ALWAYS, EVENT(DoorCentralEast)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 5, CONDITION_ALWAYS, EVENT(DoorSouthwest)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 6, CONDITION_ALWAYS, EVENT(DoorWestEdge)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 7, CONDITION_ALWAYS, EVENT(DoorSoutheast)},
    {TRIGGER_STEP, 8, CONDITION_ALWAYS, EVENT(TurnBack)},
    {TRIGGER_STEP, 9, CONDITION_ALWAYS, EVENT(TurnBack)},
    {TRIGGER_STEP, 11, CONDITION_ALWAYS, EVENT(TurnBack)},
    {TRIGGER_RAISED, ANOTHER_VALE_SKIP_REQUEST, CONDITION_ALWAYS, EVENT(MenuButton)},
    {TRIGGERS_END},
};

/// Black, one line, and the flight over the village.
static void Opening(void) {
  s32 stopped = 1;

  Event_Start();
  Event_PlaySong(SONG_FADE_OUT_ACTION_SE); /* no sustained noise-channel wind */
  // The hint and the line on black: the letters are sprites, so only the
  // ground goes dark, and she is left out.
  Actor_ConfigureSpriteColor(ACTOR_JENNA, SPRITE_COLOR_HIDDEN);
  PaletteFade_SetSource(0, PALETTES_BG);
  PaletteFade_SetTarget(0, PALETTES_BG);
  PaletteFade_StartInterpolation(1);
  sVale.dark = 1;
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  Pause(20);
  if (!sVale.leaving) {
    FieldMessage_Show(MsgAnotherValeHint, FIELD_MESSAGE_ZOOM | FIELD_MESSAGE_KEEP_OPEN);
    Pause(100);
    TextPrinter_CloseFinishedWindows();
    Pause(40);
  }
  if (!sVale.leaving) {
    Message_SetVoiceFromActor(ACTOR_JENNA);
    FieldMessage_ShowCentered(MsgAnotherValeCounted, CENTERED_MESSAGE_WINDOW, 0);
  }
  PaletteFade_SetSource(0, PALETTES_ALL);
  PaletteFade_SetTarget(0, PALETTES_ALL);
  PaletteFade_StartInterpolation(1);
  Pause(30);
  Event_End();
  if (sVale.leaving) {
    Leave(30);
    return;
  }
  stopped = Film(FILM_CLOUDS, FILM_FLIGHT, 0);
  Event_SetDestination((s32)&SceneId_AnotherVale, stopped ? ANOTHER_VALE_WALK_ASK : ANOTHER_VALE_WALK);
}

/// The player has her.
static void Say(s32 message, s32 pause);

static void Walk(s32 ask) {
  s32 i;

  Event_Start();
  PrepareAsh(1);
  sVale.dark = 0;
  for (i = 0; i < FIRE_COUNT; i++) {
    struct Actor *fire = Actor_Get(ACTOR_FIRST_FIRE + i);

    if (fire == NULL)
      continue;
    fire->scaleX = fire->scaleY = (i & 1) ? 2 * Q16_ONE - 0x1000 : 3 * Q16_ONE / 2;
    Actor_SetSpritePriority(ACTOR_FIRST_FIRE + i, 1);
    // A flame on a roof has no shadow: it fell on the ground beside the house.
    Actor_SetSpriteFlags(fire, 0);
    // The upper houses stand on the terrace: bring their fires down to the roofs.
    if (fire->z.part.pixel < 400)
      fire->y.fixed -= PIXELS(88);
  }
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  if (ask)
    sVale.leaving = 1;
  if (!sVale.leaving) {
    /* Music enters on the ruined village reveal, after the expensive flight. */
    Event_PlaySong(MUS_FELIX_LEAPS_AFTER_SHEBA | SONG_FLAG_FADE_IN);
    // She takes it in before she can speak.
    Pause(50);
    Actor_FaceDirection(ACTOR_JENNA, FACING_WEST, 45);
    Actor_FaceDirection(ACTOR_JENNA, FACING_EAST, 45);
    Actor_FaceDirection(ACTOR_JENNA, FACING_SOUTH, 30);
    Say(MsgAnotherValeArrival, 30);
    if (!sVale.leaving)
      Actor_FaceDirection(ACTOR_JENNA, FACING_WEST, 12);
    Say(MsgAnotherValeArrivalNames, 30);
  }
  Event_End();
  if (sVale.leaving) {
    MenuButton();
    return;
  }
  sVale.walking = 1;
}

/// The people of ash, the pond, and him: then the battle.
static void Watch(s32 ask) {
  if (ask) {
    Event_Start();
    Event_StartScreenTransition();
    Event_WaitTransitionFrames();
    Leave(30);
    Event_End();
    return;
  }
  if (Film(FILM_WATCH, FILM_WATCH, 0)) {
    Event_SetDestination((s32)&SceneId_AnotherVale, ANOTHER_VALE_WATCH_ASK);
    return;
  }
  // Film_Close clears VRAM and leaves the display blank. A normal field
  // entrance restores its backgrounds, sprites and palettes before animation.
  Event_SetDestination((s32)&SceneId_AnotherVale, ANOTHER_VALE_FIRST_STRIKE);
}

/// Jenna initiates the confrontation, then the player gets the normal battle.
static void FirstStrike(void) {
  Event_Start();
  sVale.dark = 0;
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  Actor_FaceDirection(ACTOR_JENNA, FACING_NORTH, 0);
  Actor_SetSpeed(ACTOR_JENNA, PIXELS(2), PIXELS(1));
  Actor_WalkToAndWait(ACTOR_JENNA, POND_X, 744);
  Actor_Jump(ACTOR_JENNA, 4, 0);
  Actor_RunRepeatedMotion(ACTOR_JENNA, 1);
  Event_PlaySong(SE_FLAME_FLARE);
  PaletteFade_ApplyTarget(RGB(31, 31, 31), PALETTES_ALL);
  PaletteFade_StartInterpolation(4);
  Event_WaitFrames(4);
  // The existing scripted encounter takes over on the strike flash.
  BeginBattle();
  Event_End();
}

/// Native actor-bound window, portrait and original dialogue voice, without labels.
static void Say(s32 message, s32 pause) {
  if (!sVale.leaving) {
    Event_SetMessageId(message);
    Event_ShowMessage(ACTOR_JENNA, 0);
  }
  Pause(pause);
}

/// She won. The fires are out, and so is everything else. Her world ends on
/// the words Isaac's begins with; nothing says how she could hear them.
static void Silence(s32 ask) {
  s32 i;

  Event_Start();
  for (i = 0; i < FIRE_COUNT; i++)
    Actor_SetPosition(ACTOR_FIRST_FIRE + i, PIXELS(-64), PIXELS(-64));
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_STAND);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  if (ask) {
    Leave(30);
    Event_End();
    return;
  }
  Pause(45);
  // The echoes interacted with before the fight stay gone.
  Say(MsgAnotherValeComeOut, 50);
  if (!sVale.leaving) {
    Actor_FaceDirection(ACTOR_JENNA, FACING_WEST, 35);
    Actor_FaceDirection(ACTOR_JENNA, FACING_EAST, 35);
  }
  Say(MsgAnotherValeComeOutAgain, 40);
  if (!sVale.leaving)
    Actor_ShowEmote(ACTOR_JENNA, EMOTE_IN_FRONT | EMOTE_ANGER_VEIN, 0);
  Say(MsgAnotherValeLeavePlea, 50);
  Say(MsgAnotherValeAbandoned, 70);
  if (!sVale.leaving)
    Actor_ShowEmote(ACTOR_JENNA, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 0);
  Pause(110);
  // Hold her bowed head; do not invent a kneeling pose the native sprite lacks.
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_NOD);
  Pause(4);
  Actor_SetAnimationSpeedById(ACTOR_JENNA, 0);
  Pause(70);
  if (!sVale.leaving)
    Actor_ShowEmote(ACTOR_JENNA, EMOTE_IN_FRONT | EMOTE_SWEAT_DROP, 0);
  Pause(40);
  Say(MsgAnotherValeAlone, 105);
  // Rain, where there should be none. Then a voice that is not here.
  if (!sVale.leaving) {
    Weather_StartRain();
    Event_PlaySong(SE_AMBIENT_WATER);
  }
  Pause(150);
  // She looks up at the first drops.
  Actor_SetAnimationSpeedById(ACTOR_JENNA, 16);
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_STAND);
  Pause(30);
  // High above her, so that it cannot be read as hers.
  if (!sVale.leaving)
    FieldMessage_ShowCentered(MsgAnotherValeVoice, CENTERED_MESSAGE_WINDOW, -4);
  Pause(30);
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_STAND);
  if (!sVale.leaving)
    Actor_FaceDirection(ACTOR_JENNA, FACING_NORTH, 30);
  Say(MsgAnotherValeIsaac, 20);
  Say(MsgAnotherValeResentment, 40);
  // Up and away from the empty village, through the rain, to the title.
  if (sVale.leaving) {
    Leave(30);
    Event_End();
    return;
  }
  Pause(30);
  sVale.dark = 1;
  FadeAll(RGB(31, 31, 31), 24);
  WaitFrames(26);
  Event_End();
  Film(FILM_RISE, FILM_TITLE, 0);
  // The title has been shown: on to the game's own opening.
  Event_PlaySong(SONG_FADE_OUT_ACTION_SE);
  Event_PlaySong(SONG_FADE_OUT_BGM);
  WaitFrames(60);
  Event_PlaySong(MUS_SILENCE);
  sRestoreNewGame();
  GameFlag_Set(FLAG_AREA_VISITED(0)); // as the Title scene leaves it
  Event_SetDestination((s32)&SceneId_CottageRoomsB, COTTAGE_ROOMS_B_FROM_VALE_PLAZA_SOUTHEAST);
}

s32 AnotherVale_Initialize(void) {
  sVale.crumbled = 0;
  sVale.doorsTried = sVale.doorBits = 0;
  sVale.walking = sVale.leaving = 0;
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  GameFlag_Set(FLAG_MENUS_RAISE_TRIGGER);
  BurnPalette(gSaveBlock.entrance == ANOTHER_VALE_SILENCE ||
              gSaveBlock.entrance == ANOTHER_VALE_SILENCE_ASK);
  PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);
  if (gSaveBlock.entrance != ANOTHER_VALE_WALK &&
      gSaveBlock.entrance != ANOTHER_VALE_WALK_ASK)
    PrepareAsh(0);
  switch (gSaveBlock.entrance) {
  case ANOTHER_VALE_AFTER_BATTLE:
    sVale.glowCount = 0;
    Event_SetDestination((s32)&SceneId_AnotherVale,
                         Film(FILM_FIRES, FILM_FIRES, 0) ? ANOTHER_VALE_SILENCE_ASK : ANOTHER_VALE_SILENCE);
    break;
  case ANOTHER_VALE_SILENCE:
  case ANOTHER_VALE_SILENCE_ASK:
    sVale.glowCount = 0;
    Silence(gSaveBlock.entrance == ANOTHER_VALE_SILENCE_ASK);
    break;
  case ANOTHER_VALE_WALK:
  case ANOTHER_VALE_WALK_ASK:
    Task_Add(FlickerTask, TASK_PASS_FRAME + 16);
    Walk(gSaveBlock.entrance == ANOTHER_VALE_WALK_ASK);
    break;
  case ANOTHER_VALE_WATCH:
  case ANOTHER_VALE_WATCH_FALLBACK:
  case ANOTHER_VALE_WATCH_ASK:
    Watch(gSaveBlock.entrance == ANOTHER_VALE_WATCH_ASK);
    break;
  case ANOTHER_VALE_FIRST_STRIKE:
    FirstStrike();
    break;
  default:
    Opening();
  }
  return 0;
}

/// The engine asks for the entrances before it places anyone: the moment to
/// make the party hers.
const struct SceneEntrance *Scene_GetEntrances(void) {
  if (gSaveBlock.leaderActorId != JENNA)
    sPrepareParty();
  return sEntrances;
}
const u32 *Scene_GetExits(void) { return sExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return sActors; }
const struct Trigger *Scene_GetTriggers(void) { return sTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
