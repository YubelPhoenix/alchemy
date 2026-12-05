/// @file
/// Ashfall's demonstration Psynergy and summon (diagnostic content: no
/// campaign event teaches or unlocks them). Both are canvas animations drawn
/// from procedural shapes rather than recoloured vanilla effects, in the
/// manner of falling_wind.c. They sit in the ROM tail, as perfecti.c does.
///
/// - Cinder Spiral (ABILITY_DEMO_CINDER_SPIRAL): embers rise around each
///   target in a tightening spiral, then flare.
/// - Twin Pyre (ABILITY_DEMO_TWIN_PYRE), a Venus and Mars summon: a column of
///   stone-gold motes rises on the left and a column of flame on the right;
///   they lean together over the enemies and burst.

#include "battle_anim_internal.h"

/// Embers alive at once; each is a particle (PARTICLES).
#define CINDER_EMBERS 24
#define CINDER_TICKS 72
#define CINDER_FADE_FRAMES 12
#define PYRE_MOTES 32
#define PYRE_TICKS 120
#define PYRE_FADE_FRAMES 16
#define DEMO_FLASH_FRAMES 6

/// A round glow `size` texels wide, drawn at half width as every canvas
/// shape is; levels fall off from the centre. Built once into `out`.
static void Demo_BuildGlow(u8 *out, s32 size, s32 peak) {
  s32 x, y, dx, dy, r = size / 2, d;

  for (y = 0; y < size; y++)
    for (x = 0; x < size; x++) {
      dx = x * 2 - (size - 1);
      dy = y * 2 - (size - 1);
      d = dx * dx + dy * dy;
      out[y * size + x] =
          d >= 4 * r * r ? 0 : (u8)(peak - peak * d / (4 * r * r + 1));
    }
}

/// A 64-step ramp from `low` to `high` and on to near white.
static void Demo_LoadRamp(s32 lr, s32 lg, s32 lb, s32 hr, s32 hg, s32 hb) {
  u16 *palette = (u16 *)BG_PLTT;
  s32 level;

  for (level = 0; level < 64; level++) {
    if (level <= 44)
      palette[level] = RGB(lr + (hr - lr) * level / 44,
                           lg + (hg - lg) * level / 44,
                           lb + (hb - lb) * level / 44);
    else
      palette[level] = RGB(hr + (31 - hr) * (level - 44) / 19,
                           hg + (31 - hg) * (level - 44) / 19,
                           hb + (31 - hb) * (level - 44) / 19);
  }
  // Level 0 is clear, and palette entry 0 is also the screen's backdrop
  // colour: it stays black.
  palette[0] = 0;
}

/// A cheap sine in 1/256 units for a 64-step turn (0..63).
static s32 Demo_Sin(s32 step) {
  static const s16 quarter[17] = {0,   25,  50,  74,  98,  121, 142, 162, 181,
                                  198, 213, 226, 237, 245, 251, 255, 256};
  step &= 63;
  if (step < 16) return quarter[step];
  if (step < 32) return quarter[32 - step];
  if (step < 48) return -quarter[step - 32];
  return -quarter[64 - step];
}

/// Abilities: Cinder Spiral (ABILITY_DEMO_CINDER_SPIRAL). Embers spiral up
/// from each target's feet, narrowing as they climb; the targets flash and
/// the damage lands as the spiral closes.
void BattleAnim_RunDemoCinderSpiral(struct BattleAnimArgs *args) {
  void **slots;
  void **cursor;
  struct BattleAnimWork *work;
  void *canvas;
  DrawRectangle draw;
  struct ScreenPoint point;
  struct Particle *ember;
  u8 glow[3][64];
  s32 tick, i, t, radius, x, y, size;
  u32 seed = 0x2c1d9e37;

  ANIM_GET_SLOTS(slots, cursor, work, canvas);
  work->args = args;
  BattleAnim_StartCanvasLayer(BGCNT_PRIORITY(1));
  Demo_LoadRamp(6, 0, 0, 31, 14, 2);
  Demo_BuildGlow(glow[0], 4, 40);
  Demo_BuildGlow(glow[1], 6, 52);
  Demo_BuildGlow(glow[2], 8, 63);
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE, ANIM_CLIP_BOUNDS, COMPOSITE_ADDITIVE);
  draw = (DrawRectangle)ANIM_SLOT(slots, HEAP_SLOT_RAM_CODE);
  ANIM_START_TRANSFER(work, CANVAS_COPY_AND_FADE, CANVAS_FADE_THREE_QUARTERS);

  for (i = 0; i < CINDER_EMBERS; i++)
    PARTICLES[i].variant = 0;
  for (tick = 0; tick < CINDER_TICKS; tick++) {
    // One new ember a frame for the first 48 frames, each on a target.
    if (tick < 48 && args->targetCount > 0) {
      for (i = 0; i < CINDER_EMBERS; i++) {
        ember = &PARTICLES[i];
        if (ember->variant != 0)
          continue;
        seed = seed * 1103515245 + 12345;
        ember->z = (s32)((seed >> 16) % args->targetCount); // its target
        ember->velocityX = (s32)((seed >> 8) & 63);         // phase
        ember->variant = 1;                                 // age + 1
        break;
      }
    }
    for (i = 0; i < CINDER_EMBERS; i++) {
      ember = &PARTICLES[i];
      if (ember->variant == 0)
        continue;
      t = ember->variant++;
      if (t > 40) {
        ember->variant = 0;
        continue;
      }
      Projection_Sprite(args->targets[ember->z], &point);
      radius = 18 - t * 14 / 40;
      x = point.x / 2 + radius * Demo_Sin(ember->velocityX + t * 2) / 512;
      y = point.y + 20 - t * 3 / 2;
      size = t < 14 ? 0 : t < 28 ? 1 : 2;
      draw(canvas, glow[size], x - (4 + size * 2) / 2,
           y - (4 + size * 2) / 2, 4 + size * 2, 4 + size * 2);
    }
    if (tick == 0)
      Sound_PlaySongFar(SE_WHOOSH);
    if (tick == 52) {
      ANIM_SHOW_DAMAGE(SE_IMPACT);
      for (i = 0; i < args->targetCount; i++) {
        BattleAnim_TintBattler(args->targets[i], SPRITE_COLOR_WHITE,
                               POSE_DAMAGE, i, DEMO_FLASH_FRAMES);
        BattleMotion_ApplyKnockbackFar(args->targets[i], KNOCKBACK_JOLT);
      }
    }
    ANIM_END_FRAME(work);
  }
  for (tick = 0; tick < CINDER_FADE_FRAMES; tick++)
    ANIM_END_FRAME(work);
  ANIM_FINISH_CANVAS_ONE_BLITTER();
}

/// Abilities: Twin Pyre (ABILITY_DEMO_TWIN_PYRE), a summon needing one Venus
/// and one Mars Djinni. Two columns rise at the screen's edges, stone-gold on
/// the left and flame on the right, lean together over the enemies and burst
/// across them.
void BattleAnim_RunDemoTwinPyre(struct BattleAnimArgs *args) {
  void **slots;
  void **cursor;
  struct BattleAnimWork *work;
  void *canvas;
  DrawRectangle draw;
  struct ScreenPoint point;
  struct Particle *mote;
  u8 glow[2][100];
  s32 tick, i, t, side, baseX, x, y, centreX = 60, centreY = 64, lean;
  u32 seed = 0x7f4a7c15;

  ANIM_GET_SLOTS(slots, cursor, work, canvas);
  work->args = args;
  BattleAnim_StartCanvasLayer(BGCNT_PRIORITY(1));
  // Earth gold through flame orange to white: both columns share one ramp.
  Demo_LoadRamp(4, 2, 0, 30, 18, 4);
  Demo_BuildGlow(glow[0], 6, 44);
  Demo_BuildGlow(glow[1], 10, 63);
  if (args->targetCount > 0) {
    centreX = 0;
    centreY = 0;
    for (i = 0; i < args->targetCount; i++) {
      Projection_Sprite(args->targets[i], &point);
      centreX += point.x / 2;
      centreY += point.y;
    }
    centreX /= args->targetCount;
    centreY /= args->targetCount;
  }
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE, ANIM_CLIP_BOUNDS, COMPOSITE_ADDITIVE);
  draw = (DrawRectangle)ANIM_SLOT(slots, HEAP_SLOT_RAM_CODE);
  ANIM_START_TRANSFER(work, CANVAS_COPY_AND_FADE, CANVAS_FADE_THREE_QUARTERS);

  for (i = 0; i < PYRE_MOTES; i++)
    PARTICLES[i].variant = 0;
  for (tick = 0; tick < PYRE_TICKS; tick++) {
    if (tick < 80) {
      s32 thrown = 0;
      for (i = 0; i < PYRE_MOTES && thrown < 2; i++) {
        mote = &PARTICLES[i];
        if (mote->variant != 0)
          continue;
        seed = seed * 1103515245 + 12345;
        mote->z = (tick + thrown) & 1;                // 0 earth, 1 flame
        mote->velocityX = (s32)((seed >> 16) % 9) - 4; // jitter
        mote->variant = 1;
        thrown++;
      }
    }
    // The columns lean in from frame 40 and meet by frame 90.
    lean = tick < 40 ? 0 : tick > 90 ? 64 : (tick - 40) * 64 / 50;
    for (i = 0; i < PYRE_MOTES; i++) {
      mote = &PARTICLES[i];
      if (mote->variant == 0)
        continue;
      t = mote->variant++;
      if (t > 44) {
        mote->variant = 0;
        continue;
      }
      side = mote->z;
      // Each column starts 44 texels to one side of the enemies.
      baseX = side ? centreX + 44 : centreX - 44;
      x = baseX + (centreX - baseX) * lean * t / (64 * 44) + mote->velocityX;
      y = centreY + 46 - t * 2;
      draw(canvas, glow[t > 22], x - (t > 22 ? 5 : 3), y - (t > 22 ? 5 : 3),
           t > 22 ? 10 : 6, t > 22 ? 10 : 6);
    }
    if (tick == 0 || tick == 40)
      Sound_PlaySongFar(SE_WHOOSH);
    if (tick == 96 || tick == 104) {
      if (tick == 104)
        ANIM_SHOW_DAMAGE(SE_IMPACT);
      for (i = 0; i < args->targetCount; i++) {
        BattleAnim_TintBattler(args->targets[i], SPRITE_COLOR_WHITE,
                               POSE_DAMAGE, i, DEMO_FLASH_FRAMES);
        BattleMotion_ApplyKnockbackFar(args->targets[i], KNOCKBACK_JOLT);
      }
    }
    ANIM_END_FRAME(work);
  }
  for (tick = 0; tick < PYRE_FADE_FRAMES; tick++)
    ANIM_END_FRAME(work);
  ANIM_FINISH_CANVAS_ONE_BLITTER();
}
