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

/// His own field sprite at its own size, as in Sol Sanctum.
#define SPRITE_WISE_ONE 0xfc
enum {
  WISE_ONE_FLOATS = 1,    ///< and blinks
  WISE_ONE_LOOKS_DOWN = 2
};

enum { ACTOR_WISE_ONE = ACTOR_FIRST_PLACED, ACTOR_FIRST_FIRE, FIRE_COUNT = 12 };

#define POND_X 216
#define WISE_ONE_WATCH_X (POND_X - 36)
#define WISE_ONE_WATCH_Z 714
#define WISE_ONE_WATCH_HEIGHT 18
#define DOORS_TO_TRY 3
/// She is not kept waiting for a door she does not find: 25 seconds of free exploration.
#define WALK_FRAMES_MAX 1500
#define RAISED_TIME_IS_UP 251

struct AnotherVale {
  s16 doorsTried; ///< how many
  s16 doorBits;   ///< which, by metatile behavior
  s16 walkFrames;
  s8 walking; ///< the player has control
  s8 leaving;
  s8 dark; ///< the screen is black: nothing glows
  u8 glowCount;
  u8 glow[24]; ///< the thatch's colours, which burn
};
static struct AnotherVale sVale;

/* The main image's own routines, reached by address: too far for a call from
 * an overlay. */
static void (*const sPrepareParty)(void) = AnotherVale_PrepareParty;
static void (*const sRestoreNewGame)(void) = AnotherVale_RestoreNewGame;

static const struct SceneEntrance sEntrances[] = {
    {ANOTHER_VALE_FROM_FILE_SCREEN, CONDITION_ALWAYS, 217, 0, 776, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ANOTHER_VALE_AFTER_BATTLE, CONDITION_ALWAYS, POND_X, 0, 760, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const u32 sExits[] = {
    SCENE_EXITS(AnotherVale),
    SCENE_EXITS_END,
};

#define FIRE(x, z)                                                             \
  { SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0,          \
    PIXELS(z), FACING_SOUTH, TALK_FACING_KEEP,                                 \
    ACTOR_TEMPLATE_SHARE_PREVIOUS_SPRITE }
static const struct ActorTemplate sActors[] = {
    {SPRITE_WISE_ONE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(92), 0, PIXELS(560), FACING_SOUTH, TALK_FACING_KEEP, 0},
    FIRE(112, 545), FIRE(190, 505), FIRE(236, 500), FIRE(312, 590), FIRE(336, 606),
    FIRE(392, 600), FIRE(212, 232), FIRE(262, 226), FIRE(368, 262), FIRE(356, 290), FIRE(104, 590),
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

  // A player who finds no third door is not left walking: he appears anyway.
  if (sVale.walking && ++sVale.walkFrames > WALK_FRAMES_MAX &&
      gFieldWork->raisedTrigger == 0)
    gFieldWork->raisedTrigger = RAISED_TIME_IS_UP;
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

/// He is simply there. He has been there the whole time.
static void TheWiseOneIsWatching(void) {
  struct Actor *wiseOne;

  sVale.walking = 0;
  Event_Start();
  Event_PlaySong(SONG_FADE_OUT_ACTION_SE);
  Event_PlaySong(SE_RUMBLE);
  MapGrid_SetShake(PIXELS(2), PIXELS(2), 15 * Q16_ONE / 16);
  Pause(50);
  sVale.dark = 1;
  FadeAll(0, 24);
  Pause(60);
  // In the dark: she on the same shore; he floats beside, not over, the stone.
  Actor_SetPosition(ACTOR_JENNA, PIXELS(POND_X), PIXELS(756));
  Actor_FaceDirection(ACTOR_JENNA, FACING_NORTHWEST, 0);
  Actor_SetPosition(ACTOR_WISE_ONE, PIXELS(WISE_ONE_WATCH_X), PIXELS(WISE_ONE_WATCH_Z));
  wiseOne = Actor_Get(ACTOR_WISE_ONE);
  wiseOne->motionFlags = ACTOR_FLOATS | ACTOR_FLOATS_HIGH;
  wiseOne->y.fixed = PIXELS(WISE_ONE_WATCH_HEIGHT);
  wiseOne->bounce = 0;
  Actor_SetSpriteFlags(wiseOne, 0);
  Actor_SetSpritePriority(ACTOR_WISE_ONE, 1);
  Actor_FaceDirection(ACTOR_WISE_ONE, FACING_SOUTH, 0);
  Import_ActorSetAnimation(ACTOR_WISE_ONE, WISE_ONE_FLOATS);
  FieldCamera_MoveWithinMapBounds(PIXELS(POND_X - 12), -1, PIXELS(728), 0);
  Pause(20);
  PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolation(40);
  sVale.dark = 0;
  Pause(110);
  Import_ActorSetAnimation(ACTOR_WISE_ONE, WISE_ONE_LOOKS_DOWN);
  // Native floating motion continues in silence, without manual height steps.
  Pause(168);
  if (sVale.leaving) {
    Leave(30);
    Event_End();
    return;
  }
  Event_PlaySong(SE_FLAME_FLARE);
  sVale.dark = 1;
  FadeAll(RGB(31, 31, 31), 16);
  WaitFrames(18);
  gSaveBlock.special = (u16)(s32)&ResourceId_AnotherValeBackdrop;
  gSaveBlock.battleMusic = MUS_ANOTHER_VALE_DOOM;
  gSaveBlock.sequenceResult = 0;
  gSaveBlock.battleType = BATTLE_TYPE_SCRIPTED;
  Event_SetAfterBattleDestination((s32)&SceneId_AnotherVale, ANOTHER_VALE_AFTER_BATTLE);
  Event_SetDefeatDestination((s32)&SceneId_AnotherVale, ANOTHER_VALE_AFTER_BATTLE);
  gFieldWork->encounter = FORMATION_ANOTHER_VALE;
  Event_End();
}

/// A door. She knocks; nobody answers. Each has its own small sound.
static void TryDoor(s32 door, s32 sound) {
  Event_Start();
  Event_PlaySong(sound);
  Pause(50);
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
  if (x < 60)
    Actor_WalkToAndWait(ACTOR_JENNA, x + 24, z);
  else if (z > 780)
    Actor_WalkToAndWait(ACTOR_JENNA, x, z - 24);
  else
    Actor_WalkToAndWait(ACTOR_JENNA, x, z + 24);
  Event_End();
}

static const struct Trigger sTriggers[] = {
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 1, CONDITION_ALWAYS, EVENT(DoorNorthwest)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 3, CONDITION_ALWAYS, EVENT(DoorCentralWest)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 4, CONDITION_ALWAYS, EVENT(DoorCentralEast)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 5, CONDITION_ALWAYS, EVENT(DoorSouthwest)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 6, CONDITION_ALWAYS, EVENT(DoorWestEdge)},
    {STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 7, CONDITION_ALWAYS, EVENT(DoorSoutheast)},
    {TRIGGER_STEP, 8, CONDITION_ALWAYS, EVENT(TurnBack)},
    {TRIGGER_STEP, 9, CONDITION_ALWAYS, EVENT(TurnBack)},
    {TRIGGER_STEP, 11, CONDITION_ALWAYS, EVENT(TurnBack)},
    {TRIGGER_RAISED, FIELD_RAISED_TRIGGER_MENUS, CONDITION_ALWAYS, EVENT(MenuButton)},
    {TRIGGER_RAISED, RAISED_TIME_IS_UP, CONDITION_ALWAYS, EVENT(TheWiseOneIsWatching)},
    {TRIGGERS_END},
};

/// Black, and one line. Then the village from above, and down to her.
static void Opening(void) {
  s32 i;

  Event_Start();
  for (i = 0; i < FIRE_COUNT; i++) {
    struct Actor *fire = Actor_Get(ACTOR_FIRST_FIRE + i);

    if (fire == NULL)
      continue;
    fire->scaleX = fire->scaleY = (i & 1) ? 2 * Q16_ONE - 0x1000 : 3 * Q16_ONE / 2;
    Actor_SetSpritePriority(ACTOR_FIRST_FIRE + i, 1);
    // The upper houses stand on the terrace: bring their fires down to the roofs.
    if (fire->z.part.pixel < 400)
      fire->y.fixed -= PIXELS(88);
  }
  Event_PlaySong(SE_AMBIENT_WIND);
  // The hint and the line on black: the letters are sprites, so only the
  // ground goes dark, and she is left out until the camera has gone.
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
  if (!sVale.leaving)
    FieldMessage_Show(MsgAnotherValeCounted, FIELD_MESSAGE_ZOOM);
  PaletteFade_SetSource(0, PALETTES_ALL);
  PaletteFade_SetTarget(0, PALETTES_ALL);
  PaletteFade_StartInterpolation(1);
  FieldCamera_MoveWithinMapBounds(PIXELS(300), -1, PIXELS(250), 0);
  Actor_ConfigureSpriteColor(ACTOR_JENNA, SPRITE_COLOR_NORMAL);
  Pause(50);
  PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolation(60);
  sVale.dark = 0;
  FieldCamera_SetSpeedParameters(PIXELS(1) + PIXELS(1) / 4, PIXELS(1) / 32);
  Pause(50);
  if (!sVale.leaving) {
    FieldCamera_MoveWithinMapBounds(PIXELS(200), -1, PIXELS(480), 1);
    Pause(230);
    FieldCamera_MoveWithinMapBounds(PIXELS(217), -1, PIXELS(770), 1);
    Pause(270);
  }
  Event_End();
  if (sVale.leaving) {
    MenuButton();
    return;
  }
  sVale.walking = 1;
}

/// A line with no speaker: a portrait would say who she is.
static void Say(s32 message, s32 pause) {
  if (!sVale.leaving)
    FieldMessage_Show(message, FIELD_MESSAGE_ZOOM);
  Pause(pause);
}

/// She won. The fires are out, and so is everything else. Her world ends on
/// the words Isaac's begins with; nothing says how she could hear them.
static void Silence(void) {
  s32 i;

  Event_Start();
  for (i = 0; i < FIRE_COUNT; i++)
    Actor_SetPosition(ACTOR_FIRST_FIRE + i, PIXELS(-64), PIXELS(-64));
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_STAND);
  Event_StartScreenTransition();
  Event_WaitTransitionFrames();
  Pause(120);
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_STAND);
  Pause(40);
  if (!sVale.leaving)
    Actor_FaceDirection(ACTOR_JENNA, FACING_WEST, 40);
  if (!sVale.leaving)
    Actor_FaceDirection(ACTOR_JENNA, FACING_EAST, 40);
  if (!sVale.leaving)
    Actor_FaceDirection(ACTOR_JENNA, FACING_SOUTH, 30);
  Say(MsgAnotherValeAnyone, 100);
  Say(MsgAnotherValeComeOut, 70);
  if (!sVale.leaving)
    Actor_FaceDirection(ACTOR_JENNA, FACING_WEST, 30);
  Say(MsgAnotherValeNames, 60);
  if (!sVale.leaving)
    Actor_FaceDirection(ACTOR_JENNA, FACING_SOUTH, 20);
  // Her head goes down and stays down: ANIM_NOD's bowed frame, stopped there.
  Import_ActorSetAnimation(ACTOR_JENNA, ANIM_NOD);
  Pause(4);
  Actor_SetAnimationSpeedById(ACTOR_JENNA, 0);
  Pause(110);
  Say(MsgAnotherValeQuiet, 90);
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
  if (!sVale.leaving) {
    FieldCamera_SetSpeedParameters(PIXELS(1) / 2, PIXELS(1) / 64);
    FieldCamera_MoveWithinMapBounds(PIXELS(POND_X), -1, PIXELS(660), 1);
  }
  Pause(70);
  Leave(sVale.leaving ? 30 : 90);
  Event_End();
}

s32 AnotherVale_Initialize(void) {
  sVale.doorsTried = sVale.doorBits = sVale.walkFrames = 0;
  sVale.walking = sVale.leaving = 0;
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  GameFlag_Set(FLAG_MENUS_RAISE_TRIGGER);
  BurnPalette(gSaveBlock.entrance == ANOTHER_VALE_AFTER_BATTLE);
  PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL);
  if (gSaveBlock.entrance == ANOTHER_VALE_AFTER_BATTLE) {
    sVale.glowCount = 0;
    Silence();
  } else {
    Task_Add(FlickerTask, TASK_PASS_FRAME + 16);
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
