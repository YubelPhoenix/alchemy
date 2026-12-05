/// @file
/// Ashfall's canvas effect interpreter: plays a generated effect
/// (canvas_fx.h, canvas_fx_data.inc) on the battle canvas, for an ability or
/// a summon, in the manner of falling_wind.c. Particles are round glows of
/// the effect's own ramp drawn with additive blending; nothing here is a
/// recoloured vanilla animation. It sits in the ROM tail, as perfecti.c does.

#include "battle_anim_internal.h"
#include "canvas_fx.h"

#include "canvas_fx_data.inc"

/// Particles alive at once across all emitters.
#define CANVAS_FX_PARTICLES 48
/// Widest glow a definition may ask for.
#define CANVAS_FX_GLOW_MAX 10
/// Frames a struck target flashes white.
#define CANVAS_FX_FLASH_FRAMES 6

/// Particle fields as this file uses them: x and y the start point in
/// texels, z the emitter (bits 7..4) and target (bits 3..0), velocityX a
/// private random value, variant the age plus one (0 for a free slot).
#define FX_EMITTER(p) (((p)->z >> 4) & 15)
#define FX_TARGET(p) ((p)->z & 15)

/// A cheap sine in 1/256 units for a 64-step turn.
static s32 CanvasFx_Sin(s32 step) {
  static const s16 quarter[17] = {0,   25,  50,  74,  98,  121, 142, 162, 181,
                                  198, 213, 226, 237, 245, 251, 255, 256};
  step &= 63;
  if (step < 16) return quarter[step];
  if (step < 32) return quarter[32 - step];
  if (step < 48) return -quarter[step - 32];
  return -quarter[64 - step];
}

/// A round glow `size` texels wide whose levels fall off from `peak`.
static void CanvasFx_BuildGlow(u8 *out, s32 size, s32 peak) {
  s32 x, y, dx, dy, d, r2 = size * size;

  for (y = 0; y < size; y++)
    for (x = 0; x < size; x++) {
      dx = x * 2 - (size - 1);
      dy = y * 2 - (size - 1);
      d = dx * dx + dy * dy;
      out[y * size + x] = d >= r2 ? 0 : (u8)(peak - peak * d / (r2 + 1));
    }
}

/// The 64-level ramp: black at 0 (palette entry 0 is also the backdrop
/// colour), `low` to `high` up to level 44, then on to white.
static void CanvasFx_LoadRamp(const struct CanvasFxDefinition *fx) {
  u16 *palette = (u16 *)BG_PLTT;
  s32 level, c[3], k;

  for (level = 1; level < 64; level++) {
    for (k = 0; k < 3; k++) {
      if (level <= 44)
        c[k] = fx->low[k] + (fx->high[k] - fx->low[k]) * level / 44;
      else
        c[k] = fx->high[k] + (31 - fx->high[k]) * (level - 44) / 19;
    }
    palette[level] = RGB(c[0], c[1], c[2]);
  }
  palette[0] = 0;
}

/// Plays the generated effect args->kind selects (CANVAS_FX_KIND_FIRST on).
/// Reached from BattleAnim_RunFromTable for an ability and from
/// BattleAnim_RunSummon for a summon.
void CanvasFx_Run(struct BattleAnimArgs *args) {
  void **slots;
  void **cursor;
  struct BattleAnimWork *work;
  void *canvas;
  DrawRectangle draw;
  struct ScreenPoint point;
  struct Particle *p;
  const struct CanvasFxDefinition *fx;
  const struct CanvasFxEmitter *em;
  u8 glow[CANVAS_FX_EMITTERS][2][CANVAS_FX_GLOW_MAX * CANVAS_FX_GLOW_MAX];
  s16 tx[8], ty[8];
  s32 index, tick, i, e, t, x, y, size, lean, cx = 60, cy = 64, lastHit = 0;
  u32 seed;

  // Both dispatchers pass the kind already masked to its twelve bits.
  index = args->kind - CANVAS_FX_KIND_FIRST;
  if (index < 0 || index >= gCanvasFx_Count)
    return;
  fx = &gCanvasFx_Definitions[index];
  seed = fx->seed;
  ANIM_GET_SLOTS(slots, cursor, work, canvas);
  work->args = args;
  BattleAnim_StartCanvasLayer(BGCNT_PRIORITY(1));
  CanvasFx_LoadRamp(fx);
  for (e = 0; e < fx->emitterCount; e++) {
    em = &fx->emitters[e];
    CanvasFx_BuildGlow(glow[e][0], em->sizeYoung, em->peak * 3 / 4);
    CanvasFx_BuildGlow(glow[e][1], em->sizeOld, em->peak);
  }
  // Each target's point in texels, and their centre.
  if (args->targetCount > 0) {
    cx = cy = 0;
    for (i = 0; i < args->targetCount && i < 8; i++) {
      Projection_Sprite(args->targets[i], &point);
      tx[i] = point.x / 2;
      ty[i] = point.y;
      cx += tx[i];
      cy += ty[i];
    }
    cx /= i;
    cy /= i;
  }
  for (i = 0; i < CANVAS_FX_HITS; i++)
    if (fx->hitFrames[i] != 0)
      lastHit = fx->hitFrames[i];
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE, ANIM_CLIP_BOUNDS, COMPOSITE_ADDITIVE);
  draw = (DrawRectangle)ANIM_SLOT(slots, HEAP_SLOT_RAM_CODE);
  ANIM_START_TRANSFER(work, CANVAS_COPY_AND_FADE, CANVAS_FADE_THREE_QUARTERS);

  for (i = 0; i < CANVAS_FX_PARTICLES; i++)
    PARTICLES[i].variant = 0;
  for (tick = 0; tick < fx->frames; tick++) {
    // Throw new particles into free slots.
    for (e = 0; e < fx->emitterCount; e++) {
      s32 thrown = 0, target = 0;

      em = &fx->emitters[e];
      if (tick < em->spawnStart || tick >= em->spawnEnd)
        continue;
      for (i = 0; i < CANVAS_FX_PARTICLES && thrown < em->perFrame; i++) {
        p = &PARTICLES[i];
        if (p->variant != 0)
          continue;
        seed = seed * 1103515245 + 12345;
        if (args->targetCount > 0)
          target = (s32)((seed >> 16) % (args->targetCount < 8 ? args->targetCount : 8));
        switch (em->anchor) {
        case CANVAS_FX_ANCHOR_EACH_TARGET:
          x = args->targetCount > 0 ? tx[target] : cx;
          y = args->targetCount > 0 ? ty[target] : cy;
          break;
        case CANVAS_FX_ANCHOR_LEFT:
          x = cx - em->offsetX;
          y = cy;
          break;
        case CANVAS_FX_ANCHOR_RIGHT:
          x = cx + em->offsetX;
          y = cy;
          break;
        default:
          x = cx;
          y = cy;
          break;
        }
        if (em->anchor != CANVAS_FX_ANCHOR_LEFT &&
            em->anchor != CANVAS_FX_ANCHOR_RIGHT)
          x += em->offsetX;
        p->x = x;
        p->y = y + em->offsetY;
        p->z = (e << 4) | target;
        p->velocityX = (s32)((seed >> 8) & 0xff);
        p->variant = 1;
        thrown++;
      }
    }
    lean = 0;
    // Move and draw every live particle.
    for (i = 0; i < CANVAS_FX_PARTICLES; i++) {
      s32 r = (s32)(p = &PARTICLES[i])->velocityX;

      if (p->variant == 0)
        continue;
      em = &fx->emitters[FX_EMITTER(p)];
      t = p->variant++;
      if (t > em->life) {
        p->variant = 0;
        continue;
      }
      switch (em->path) {
      case CANVAS_FX_PATH_SPIRAL: {
        s32 radius = em->radius - em->radius * t * 3 / (em->life * 4);

        x = p->x + radius * CanvasFx_Sin(r + t * em->spin) / 256;
        y = p->y - t * em->speed / 4;
        break;
      }
      case CANVAS_FX_PATH_CONVERGE:
        lean = tick < em->leanStart ? 0
             : tick >= em->leanEnd ? 64
             : (tick - em->leanStart) * 64 / (em->leanEnd - em->leanStart + 1);
        x = p->x + (cx - p->x) * lean * t / (64 * em->life) +
            (r & 7) - 4;
        y = p->y - t * em->speed / 4;
        break;
      case CANVAS_FX_PATH_SWEEP:
        x = p->x - em->radius + t * em->speed / 4;
        y = p->y + ((r & 31) - 16) * em->radius / 32 +
            ((t / 12) & 1 ? 2 : -2);
        break;
      case CANVAS_FX_PATH_BURST:
        x = p->x + CanvasFx_Sin(r) * t * em->speed / (256 * 4);
        y = p->y + CanvasFx_Sin(r + 16) * t * em->speed / (256 * 4);
        break;
      default: // CANVAS_FX_PATH_FALL
        x = p->x + ((r & 31) - 16) * em->radius / 32;
        y = p->y - em->radius * 2 + t * em->speed / 4;
        break;
      }
      size = t * 2 < em->life ? em->sizeYoung : em->sizeOld;
      draw(canvas, glow[FX_EMITTER(p)][t * 2 >= em->life], x - size / 2,
           y - size / 2, size, size);
    }
    if (tick == fx->soundFrames[0] || (fx->soundFrames[1] != 0 &&
                                       tick == fx->soundFrames[1]))
      Sound_PlaySongFar(SE_WHOOSH);
    for (i = 0; i < CANVAS_FX_HITS; i++) {
      if (fx->hitFrames[i] == 0 || tick != fx->hitFrames[i])
        continue;
      if (tick == lastHit)
        ANIM_SHOW_DAMAGE(SE_IMPACT);
      for (e = 0; e < args->targetCount; e++) {
        BattleAnim_TintBattler(args->targets[e], SPRITE_COLOR_WHITE,
                               POSE_DAMAGE, e, CANVAS_FX_FLASH_FRAMES);
        BattleMotion_ApplyKnockbackFar(args->targets[e], KNOCKBACK_JOLT);
      }
    }
    ANIM_END_FRAME(work);
  }
  for (tick = 0; tick < fx->fadeFrames; tick++)
    ANIM_END_FRAME(work);
  ANIM_FINISH_CANVAS_ONE_BLITTER();
}
