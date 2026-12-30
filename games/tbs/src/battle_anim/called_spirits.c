/// @file
/// The unleashes of the weapons found in Nereth (Ashfall): each calls one of
/// the old spirits for a single deed, much smaller than being summoned. The
/// figures are The Lost Age's; what they do here is new. The light around
/// them is painted by tools/ashfall_devkit/battleforge/arms/art.py. It sits
/// in the ROM tail, as perfecti.c does.

#include "battle_anim_internal.h"
#include "parts/nereth_arms_art.h"

/// Frames the canvas keeps fading at the end, so its trails clear.
#define SPIRIT_FADE_FRAMES 12
#define SPIRIT_FLASH_FRAMES 6
#define SPIRIT_DIM_FRAMES 24
/// Sparks in the air at once; each is a particle (PARTICLES).
#define SPIRIT_SPARKS 40
#define SPIRIT_RIPPLES 6

#define MEGAERA_PIECES 11
#define ZAGAN_PIECES 12
/// Zagan's pictures: his axe raised, and brought down (one piece fewer).
#define ZAGAN_RAISED 12
#define ZAGAN_STRIKES 24
#define ZAGAN_STRIKE_PIECES 11
#define CHARON_PIECES 12

/// What every one of them draws with. Places are screen pixels; the canvas
/// is half as wide, and the drawing functions halve x.
struct SpiritStage {
  struct BattleAnimArgs *args;
  struct BattleAnimWork *work;
  void *canvas;
  DrawRectangle light; ///< adds, for glows
  DrawRectangle solid; ///< keeps the brighter
  s32 x, middle, feet; ///< the first target
  u32 seed;
};

/// A ramp's colours at levels 21, 42 and 63.
struct SpiritRamp {
  u8 low[3], middle[3], high[3];
};

static const struct SpiritRamp sFuryRamp = {
    {9, 1, 17}, {23, 9, 28}, {31, 28, 31}};
static const struct SpiritRamp sScaleRamp = {
    {9, 6, 1}, {29, 21, 7}, {31, 31, 27}};
/// Where Zagan's pieces sit, in pixels from his corner, in either picture.
static const u8 sZaganRaised[ZAGAN_PIECES][2] = {
    {0, 16},  {0, 48},  {32, 0},  {32, 32}, {32, 64}, {64, 0},
    {64, 32}, {64, 64}, {64, 96}, {96, 0},  {96, 64}, {96, 96}};
static const u8 sZaganStrikes[ZAGAN_STRIKE_PIECES][2] = {
    {0, 0},   {0, 32},  {32, 0},  {32, 32}, {32, 64}, {64, 0},
    {64, 32}, {64, 64}, {96, 0},  {96, 32}, {96, 64}};
static const struct SpiritRamp sFareRamp = {
    {1, 7, 10}, {5, 21, 18}, {24, 31, 27}};
/// Where Charon's pieces sit (battleforge/arms/charon.py).
static const u8 sCharon[CHARON_PIECES][2] = {
    {0, 0},  {32, 0},  {64, 0}, {96, 0},  {0, 32},  {32, 32},
    {64, 32}, {96, 32}, {0, 64}, {32, 64}, {64, 64}, {96, 64}};
/// Where Megaera's eleven pieces sit, in pixels from her corner.
static const s8 sMegaeraX[MEGAERA_PIECES] = {16, 48, 80, 16, 48, 80,
                                             -16, 16, 48, 80, 42};
static const u8 sMegaeraY[MEGAERA_PIECES] = {0, 0, 0, 32, 32, 32,
                                             50, 64, 64, 64, 96};

static s32 Spirit_Random(struct SpiritStage *stage, s32 count) {
  stage->seed = stage->seed * 1103515245 + 12345;
  return (s32)((stage->seed >> 16) % (u32)count);
}

/// Opens the canvas on `ramp` with the battlefield going dark behind it.
static void Spirit_Start(struct BattleAnimArgs *args,
                         struct SpiritStage *stage,
                         const struct SpiritRamp *ramp) {
  static const u8 sBlack[3] = {0, 0, 0};
  void **slots;
  void **cursor;
  struct ScreenPoint point;
  u16 *palette;
  s32 level, part, step, i;
  s32 color[3];
  const u8 *from, *to;

  ANIM_GET_SLOTS(slots, cursor, stage->work, stage->canvas);
  stage->args = args;
  stage->work->args = args;
  stage->seed = 0x51ed2701;
  BattleAnim_StartCanvasLayer(BGCNT_PRIORITY(1));
  palette = (u16 *)BG_PLTT;
  for (level = 0; level < 64; level++) {
    part = level / 21;
    step = level % 21;
    from = part == 0   ? sBlack
           : part == 1 ? ramp->low
           : part == 2 ? ramp->middle
                       : ramp->high;
    to = part == 0 ? ramp->low : part == 1 ? ramp->middle : ramp->high;
    for (i = 0; i < 3; i++)
      color[i] = from[i] + (to[i] - from[i]) * step / 21;
    palette[level] = RGB(color[0], color[1], color[2]);
  }
  Projection_Sprite(args->targets[0], &point);
  stage->x = point.x;
  stage->middle = point.y;
  Projection_Unit(args->targets[0], &point);
  stage->feet = point.y;
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE, ANIM_CLIP_BOUNDS, COMPOSITE_ADDITIVE);
  stage->light = (DrawRectangle)ANIM_SLOT(slots, HEAP_SLOT_RAM_CODE);
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE_2, ANIM_CLIP_BOUNDS, COMPOSITE_LIGHTEN);
  stage->solid = (DrawRectangle)ANIM_SLOT(slots, HEAP_SLOT_RAM_CODE_2);
  ANIM_START_TRANSFER(stage->work, CANVAS_COPY_AND_FADE,
                      CANVAS_FADE_THREE_QUARTERS);
  // The cast has darkened the field already: take it straight back there.
  stage->work->fadeStep = SPIRIT_DIM_FRAMES - 1;
  stage->work->fadeFrames = 1;
  for (i = 0; i < SPIRIT_SPARKS; i++)
    PARTICLES[i].variant = 0;
}

/// Draws `picture` with its middle at screen `x`, `y`.
static void Spirit_Draw(struct SpiritStage *stage, DrawRectangle draw,
                        const struct ArmsPicture *picture, s32 x, s32 y) {
  draw(stage->canvas, (void *)picture->levels, x / 2 - picture->width / 2,
       y - picture->height / 2, picture->width, picture->height);
}

/// Throws `count` sparks from screen `x`, `y`.
static void Spirit_Throw(struct SpiritStage *stage, s32 x, s32 y, s32 count,
                         s32 speed) {
  s32 i;
  struct Particle *spark;

  for (i = 0; i < SPIRIT_SPARKS && count > 0; i++) {
    spark = &PARTICLES[i];
    if (spark->variant != 0)
      continue;
    spark->x = (x + Spirit_Random(stage, 25) - 12) << 8;
    spark->y = (y + Spirit_Random(stage, 13) - 6) << 8;
    spark->velocityX = Spirit_Random(stage, speed * 2) - speed;
    spark->velocityY = -speed / 4 - Spirit_Random(stage, speed);
    spark->z = Spirit_Random(stage, 4);
    spark->variant = 14 + Spirit_Random(stage, 16);
    count--;
  }
}

static void Spirit_MoveSparks(struct SpiritStage *stage) {
  s32 i;
  struct Particle *spark;

  for (i = 0; i < SPIRIT_SPARKS; i++) {
    spark = &PARTICLES[i];
    if (spark->variant == 0)
      continue;
    spark->variant--;
    spark->x += spark->velocityX;
    spark->y += spark->velocityY;
    spark->velocityY += 0x18;
    Spirit_Draw(stage, stage->light, &sGlow[spark->z], spark->x >> 8,
                spark->y >> 8);
  }
}

/// Rings spreading on the ground from the first target, `tick` frames on.
static void Spirit_Ripple(struct SpiritStage *stage, s32 tick) {
  if (tick >= 0 && tick / 3 < SPIRIT_RIPPLES)
    Spirit_Draw(stage, stage->solid, &sRipple[tick / 3], stage->x,
                stage->feet);
}

/// Every target flashes and is thrown back; the last blow shows the damage.
static void Spirit_Hit(struct SpiritStage *stage, s32 knockback, s32 shake,
                       s32 last) {
  s32 i;

  if (last)
    ANIM_SHOW_DAMAGE(SE_HEAVY_IMPACT);
  else
    Sound_PlaySongFar(SE_IMPACT);
  stage->work->shakeFrames = shake;
  ANIM_FOR_EACH_TARGET(i, stage->args) {
    BattleAnim_TintBattler(stage->args->targets[i], SPRITE_COLOR_WHITE,
                           POSE_DAMAGE, i, SPIRIT_FLASH_FRAMES);
    if (knockback >= 0)
      BattleMotion_ApplyKnockbackFar(stage->args->targets[i], knockback);
  }
}

static void Spirit_EndFrame(struct SpiritStage *stage) {
  Spirit_MoveSparks(stage);
  BattleCamera_Shake(12, 12);
  ANIM_END_FRAME(stage->work);
}

/// Shows sprite piece `piece` with its corner at `x`, `y`.
static void Spirit_Place(struct SpiritStage *stage, s32 piece, s32 x, s32 y) {
  static const struct SpriteScale sFull = {{{Q16_ONE, Q16_ONE}}};
  struct SpriteScale scale = sFull;
  struct SpritePlacement place;

  // Far above the screen a sprite would come round at the bottom of it.
  if (y < -4)
    x = -120;
  place.x = x << 16;
  // Lower on the ground and as much higher off it: the drawing order follows
  // y alone, so the figure stands in front of everyone.
  place.y = (y + 160) << 16;
  place.height = 159 << 16;
  place.groundHeight = 0;
  Actor_ApplyProjectedPlacementFar(stage->work->animations[piece], &place,
                                   &scale, 0);
}

/// Shows Megaera's eleven pieces with her corner at `x`, `y`.
static void Megaera_Place(struct SpiritStage *stage, s32 x, s32 y) {
  s32 i;

  for (i = 0; i < MEGAERA_PIECES; i++)
    Spirit_Place(stage, i, x + sMegaeraX[i], y + sMegaeraY[i]);
}

/// Undying Grudge (the Moon Sword, ABILITY_UNDYING_GRUDGE). Fire gathers beside
/// the enemy and the Fury is in it. She hangs there a moment, draws back, and
/// goes through the enemy in one pass, her sword's light behind her.
void BattleAnim_RunUndyingGrudge(struct BattleAnimArgs *args) {
  struct SpiritStage stage;
  s32 tick, x, y, i, atX, atY, step;

  Spirit_Start(args, &stage, &sFuryRamp);
  x = stage.x + 34;
  y = 46;
  Sound_PlaySongFar(SE_POWER_UP);
  for (tick = 0; tick < 24; tick++) {
    i = tick / 4;
    Spirit_Draw(&stage, stage.light, &sGlow[i], x + 52, y + 6);
    // Embers drawn in from all round.
    for (i = 0; i < 6; i++) {
      s32 angle = (i * 0x2AAB + tick * 0x300) & 0xFFFF;
      s32 far = 60 - tick * 5 / 2;

      Spirit_Draw(&stage, stage.light, &sGlow[1 + (i & 1)],
                  x + 52 + ((Trig_Sin(angle) * far) >> 16),
                  y + 6 + ((Trig_Cos(angle) * far) >> 16));
    }
    Spirit_EndFrame(&stage);
  }
  // At the enemies' own priority: above it, the light on an enemy behind one
  // of her pieces would be cut out along the piece's edges.
  BattleAnim_SpawnObjects(MEGAERA_PIECES, SPRITE_MEGAERA, 2);
  Iwram_FillWords(stage.canvas, CANVAS_BYTES, CANVAS_FILL_WORD(52));
  for (tick = 0; tick < 84; tick++) {
    if (tick < 36) { // hangs, riding up and down
      atX = x;
      atY = y + ((Trig_Sin((tick * 0x700) & 0xFFFF) * 3) >> 16);
    } else if (tick < 46) { // draws back
      step = tick - 36;
      atX = x + step * 2;
      atY = y - step / 2;
    } else { // through, 18 pixels a frame
      step = tick - 45;
      atX = x + 18 - step * 18;
      atY = y - 5 + step * 2;
    }
    if (tick == 44)
      Sound_PlaySongFar(SE_WHOOSH);
    if (tick < 62)
      Megaera_Place(&stage, atX, atY);
    if (tick >= 46 && tick < 58)
      Spirit_Throw(&stage, atX + 90, atY + 12, 3, 0x100);
    if (tick >= 48 && tick < 55)
      Spirit_Draw(&stage, stage.solid, &sArc[0], stage.x + 20, stage.middle);
    if (tick == 50) {
      Spirit_Hit(&stage, KNOCKBACK_JOLT, 20, 1);
      Iwram_FillWords(stage.canvas, CANVAS_BYTES, CANVAS_FILL_WORD(48));
      Spirit_Throw(&stage, stage.x, stage.middle, 40, 0x480);
    }
    if (tick > 50 && tick < 70 && (tick & 1))
      Spirit_Throw(&stage, stage.x, stage.feet, 3, 0x280);
    Spirit_Ripple(&stage, tick - 51);
    if (tick == 62)
      for (i = 0; i < MEGAERA_PIECES; i++)
        Sprite_DestroyFar(stage.work->animations[i]);
    Spirit_EndFrame(&stage);
  }
  for (tick = 0; tick < SPIRIT_FADE_FRAMES; tick++)
    Spirit_EndFrame(&stage);
  ANIM_FINISH_CANVAS();
}

/// The scales over the first target: two lights on a beam, the near one
/// `sink` pixels lower.
static void Spirit_Scales(struct SpiritStage *stage, s32 y, s32 sink,
                          s32 size) {
  s32 i;

  for (i = -5; i <= 5; i++)
    Spirit_Draw(stage, stage->light, &sGlow[1], stage->x + i * 8,
                y + i * sink / 5);
  for (i = -1; i <= 1; i += 2) {
    Spirit_Draw(stage, stage->light, &sGlow[size], stage->x + i * 40,
                y + 14 + i * sink);
    Spirit_Draw(stage, stage->light, &sGlow[1], stage->x + i * 40,
                y + 6 + i * sink);
  }
  Spirit_Draw(stage, stage->light, &sGlow[2], stage->x, y - 4);
}

/// Weight of Guilt (Weigher's Axe, ABILITY_WEIGHT_OF_GUILT). Two lights are
/// weighed over the enemy until one side sinks; then Zagan comes down out of
/// the sky, axe first, and is gone the way he came.
void BattleAnim_RunWeightOfGuilt(struct BattleAnimArgs *args) {
  struct SpiritStage stage;
  s32 tick, x, y, land, i, sink;

  Spirit_Start(args, &stage, &sScaleRamp);
  y = stage.middle - 44;
  if (y < 34)
    y = 34;
  Sound_PlaySongFar(SE_POWER_UP);
  for (tick = 0; tick < 54; tick++) {
    // It swings less and less, and then does not come back up.
    if (tick < 40)
      sink = (Trig_Sin((tick * 0x1000) & 0xFFFF) * (12 - tick / 4)) >> 16;
    else
      sink = (tick - 40) * 3 / 2;
    if (tick == 40)
      Sound_PlaySongFar(SE_BELL);
    Spirit_Scales(&stage, y, sink, tick < 6 ? 2 : tick < 40 ? 3 : 4);
    Spirit_EndFrame(&stage);
  }
  // His axe's edge is 60 across his picture and 96 down it.
  x = stage.x - 44;
  // His axe stays clear of the message window, whoever is under it.
  land = stage.feet - 32;
  if (land > 82)
    land = 82;
  BattleAnim_SpawnObjects(ZAGAN_PIECES, SPRITE_ZAGAN, 2);
  for (i = 0; i < ZAGAN_PIECES; i++) {
    Sprite_StartAnimFar(stage.work->animations[i], ZAGAN_RAISED + i);
    Spirit_Place(&stage, i, x + sZaganRaised[i][0], -140);
  }
  Sound_PlaySongFar(SE_WHOOSH);
  for (tick = 0; tick < 69; tick++) {
    if (tick < 10) { // down, his axe raised
      y = land - 24 - (11 - tick) * (11 - tick) * 5 / 4;
      for (i = 0; i < ZAGAN_PIECES; i++)
        Spirit_Place(&stage, i, x + sZaganRaised[i][0],
                     y + sZaganRaised[i][1]);
    } else if (tick < 17) {
      // Out of sight behind the flash of the blow, and only then, since a
      // picture changes before its place does, his pieces' next pictures.
      if (tick == 13) {
        for (i = 0; i < ZAGAN_STRIKE_PIECES; i++)
          Sprite_StartAnimFar(stage.work->animations[i], ZAGAN_STRIKES + i);
      }
      for (i = 0; i < ZAGAN_PIECES; i++)
        Spirit_Place(&stage, i, x, -140);
      Iwram_FillWords(stage.canvas, CANVAS_BYTES,
                      CANVAS_FILL_WORD(36 + (tick - 10) * 4));
    } else {
      y = tick < 51 ? land : land - (tick - 51) * (tick - 51);
      for (i = 0; i < ZAGAN_STRIKE_PIECES; i++)
        Spirit_Place(&stage, i, x + sZaganStrikes[i][0],
                     y + sZaganStrikes[i][1]);
    }
    if (tick == 51)
      Sound_PlaySongFar(SE_WHOOSH);
    if (tick == 16) {
      Spirit_Hit(&stage, KNOCKBACK_JOLT, 28, 1);
      Spirit_Throw(&stage, stage.x, stage.middle, 40, 0x500);
    }
    if (tick > 17 && tick < 39 && (tick & 1))
      Spirit_Throw(&stage, stage.x, stage.feet, 3, 0x300);
    Spirit_Ripple(&stage, tick - 17);
    Spirit_EndFrame(&stage);
  }
  for (i = 0; i < ZAGAN_PIECES; i++)
    Sprite_DestroyFar(stage.work->animations[i]);
  for (tick = 0; tick < SPIRIT_FADE_FRAMES; tick++)
    Spirit_EndFrame(&stage);
  ANIM_FINISH_CANVAS();
}

/// Last Fare (the Ferryman's Mace, ABILITY_LAST_FARE). Dead water spreads under
/// the enemy. Charon drifts in over it from the right as a boat would, waits,
/// closes his hands, and drifts on with the enemy's light beside him.
void BattleAnim_RunLastFare(struct BattleAnimArgs *args) {
  struct SpiritStage stage;
  s32 tick, x, y, i, stop, light, left;

  Spirit_Start(args, &stage, &sFareRamp);
  // His near hand hangs 20 to 40 across his picture and 35 to 65 down it.
  stop = stage.x - 34;
  y = 62; // under the status window, over the message window
  Sound_PlaySongFar(SE_WATER_LEVEL);
  for (tick = 0; tick < 30; tick++) {
    Spirit_Ripple(&stage, tick % 15);
    if ((tick & 3) == 0)
      Spirit_Throw(&stage, stage.x, stage.feet, 1, 0x100);
    Spirit_EndFrame(&stage);
  }
  BattleAnim_SpawnObjects(CHARON_PIECES, SPRITE_CHARON, 2);
  for (tick = 0; tick < 150; tick++) {
    if (tick < 48) { // in, slower and slower
      left = 48 - tick;
      x = stop + (242 - stop) * left * left / (48 * 48);
    } else if (tick < 84)
      x = stop;
    else // and on
      x = stop - (tick - 84) * (tick - 84) / 9;
    for (i = 0; i < CHARON_PIECES; i++)
      Spirit_Place(&stage, i, x + sCharon[i][0],
                   y + sCharon[i][1] + ((Trig_Sin((tick * 0x500) & 0xFFFF) * 2) >> 16));
    if (tick < 84)
      Spirit_Ripple(&stage, tick % 24);
    if (tick == 52)
      Sound_PlaySongFar(SE_BELL);
    if (tick >= 50 && tick < 72) // what is owed is drawn out of the enemy
      Spirit_Draw(&stage, stage.light, &sGlow[(tick - 50) / 5], stage.x,
                  stage.middle);
    if (tick == 72) {
      Spirit_Hit(&stage, KNOCKBACK_JOLT, 26, 1);
      Iwram_FillWords(stage.canvas, CANVAS_BYTES, CANVAS_FILL_WORD(44));
      Spirit_Throw(&stage, stage.x, stage.middle, 40, 0x400);
    }
    if (tick > 72 && tick < 140) { // and goes with him
      light = tick < 84 ? 0 : (tick - 84) * (tick - 84) / 9;
      Spirit_Draw(&stage, stage.light, &sGlow[4], stage.x + 14 - light,
                  stage.middle - (tick - 72) / 3);
      Spirit_Draw(&stage, stage.light, &sGlow[2], stage.x + 14 - light,
                  stage.middle - (tick - 72) / 3);
    }
    if (tick == 84)
      Sound_PlaySongFar(SE_WHOOSH);
    Spirit_EndFrame(&stage);
    if (tick > 84 && x < -130)
      break;
  }
  for (i = 0; i < CHARON_PIECES; i++)
    Sprite_DestroyFar(stage.work->animations[i]);
  for (tick = 0; tick < SPIRIT_FADE_FRAMES; tick++)
    Spirit_EndFrame(&stage);
  ANIM_FINISH_CANVAS();
}

#include "parts/forged_beasts.inc"
