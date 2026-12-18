/// Direct source port of TLA BattleEffect_RunVengeance (081811d4).
/// Original art, tiled BG2 map, camera, fixed-point cadence and blade cels.
/// TBS engine entry points and the opening's shield contact are adapters.
#include "../battle_anim_internal.h"
#include "heart_campaign.h"
#include "enemy_ids.h"
#include "another_vale.h"

extern const u8 gVengeanceArt[];
#define HI(v) ((s32)(v) >> 16)
#define VENGEANCE_FRAMES 124
#define BLADES 7
static const u8 hits[3][7] = {
  {0, 0, 1, 0, 0, 0, 1}, {1, 0, 1, 1, 0, 0, 1}, {1, 1, 1, 1, 1, 1, 1}
};

void BattleAnim_RunVengeance(struct BattleAnimArgs *args) {
  struct BattleAnimWork *work;
  void *canvas;
  s32 frame;
  struct BattleCamera *camera;
  // The plain and the flipped blitter, as one pair: as two locals their
  // spills take two unrelated slots (714 to 744 of 861 differ).
  DrawRectangle draw[2];
  struct ScreenPoint pos, shell;
  struct Particle *blade;
  s32 backgroundX;
  s32 speed;
  s32 raised;
  s32 row;
  s32 column;
  s32 i, side, shellTarget, variant, offset, hitX, bladeY;
  const u16 *colors = (const u16 *)gVengeanceArt;
  volatile u16 *palette = (volatile u16 *)BG_PLTT;

  if (args->targetCount < 1) {
    ANIM_SHOW_DAMAGE(SE_IMPACT);
    return;
  }
  /* Both engines encode the target side: zero fires left. */
  side = args->side;
  shellTarget = Unit_GetFar(args->targets[0])->id ==
      ENEMY_ID_FIRST + ENEMY_ROW_WISE_ONE;
  variant = args->variant;
  if (variant < 0 || variant > 2)
    variant = 0;
  work = HEAP_SLOT_BLOCK(HEAP_SLOT_BATTLE_ANIM);
  canvas = HEAP_SLOT_BLOCK(HEAP_SLOT_BATTLE_CANVAS);
  work->args = args;
  BattleAnim_StartTiledCanvas(0);
  REG_BG2PA = 0x100;
  REG_BLDALPHA = 0x410;

  // The avenger's tile map: the body, and its arm in rows 3 to 6.
  i = 0;
  for (row = 0; row != 16; row++) {
    for (column = 0; column != 16; column++) {
      s32 tileX;
      s32 tileY;
      s32 tile;

      if (side == 0) {
        if (column > 7) {
          goto body;
        }
        if ((u32)(row - 3) > 3) {
          goto blank;
        }
        tileX = column;
        tileY = row + 9;
      } else {
        if (column <= 7) {
        body:
          if (row > 11) {
            goto blank;
          }
          tileX = column & 7;
          tileY = row;
        } else {
          if ((u32)(row - 3) > 3) {
            goto blank;
          }
          tileX = column & 7;
          tileY = row + 9;
        }
      }
      goto store;
    blank:
      tileX = 0;
      tileY = 0;
    store:
      tile = (tileY * 8 + tileX) * 2;
      BG_CANVAS_MAP[i++] = (s16)((tile + 1) << 8 | tile);
    }
  }
  REG_BG2Y = 0xffffd800;
  REG_WIN0H = 0xf0;
  REG_WIN0V = 0x2888;
  REG_WIN1H = 0xf0;
  REG_WIN1V = 0x2888;
  REG_WININ = 0x3737;
  REG_WINOUT = 0x2033;
  for (i = 0; i < 64; i++)
    palette[i] = colors[i];
  /* The original four full-size TLA cels, in their original byte order. */
  for (i = 0; i < 0x45e6; i++)
    work->sheet[i] = gVengeanceArt[128 + i];
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE, ANIM_CLIP_BOUNDS, COMPOSITE_TRANSPARENT);
  draw[0] = (DrawRectangle)gHeapSlots[HEAP_SLOT_RAM_CODE];
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE_2, ANIM_CLIP_BOUNDS | COMPOSITE_FLIP_X,
                    COMPOSITE_TRANSPARENT);
  draw[1] = (DrawRectangle)gHeapSlots[HEAP_SLOT_RAM_CODE_2];
  ANIM_START_TRANSFER(work, CANVAS_COPY_AND_CLEAR, 0);
  backgroundX = 0x560000;
  speed = 0x100000;

  for (frame = 0; frame != VENGEANCE_FRAMES; frame++) {
    camera = gBattleCamera;
    Projection_ScaledUnit(args->targets[0], &pos);
    if (shellTarget)
      Projection_Sprite(args->targets[0], &shell);
    if (frame <= 31) {
      if (side == 0) {
        camera->yaw -= 128;
      } else {
        camera->yaw += 128;
      }
    }
    if (frame >= 108) {
      REG_BLDALPHA = (124 - frame - 1) | 0x1000;
    }
    if (frame == 0) {
      if (side == 0) {
        backgroundX = 0x560000;
        speed = 0x100000;
      } else {
        backgroundX = 0xffaa0000;
        speed = 0xfff00000;
      }
      for (i = 0; i != BLADES; i++) {
        blade = &work->particles[i];
        if (side == 0) {
          blade->x = 0xa00000;
          blade->velocityX = 0xc0000;
        } else {
          blade->x = 0x200000;
          blade->velocityX = -0xc0000;
        }
        blade->y = 0xc0000;
        blade->z = hits[variant][i] != 0;
        blade->velocityY = (Random16() & 0xffff) - 0x8000;
        blade->velocityZ = 0;
        blade->variant = 0;
      }
    }

    // The avenger slides in, its window following.
    if (frame <= 24) {
      s32 x = backgroundX >> 16;

      REG_BG2X = -x * 256;
      if (side == 0) {
        REG_WIN0H = (x + 120) << 8 | 0xf0;
        REG_WIN1H = (x + 120) << 8 | 0xf0;
      } else {
        REG_WIN0H = x + 240;
        REG_WIN1H = x + 240;
      }
    } else {
      REG_BG2X = -(backgroundX >> 16) * 256;
      REG_WIN0H = 0xf0;
      REG_WIN1H = 0xf0;
    }
    offset = backgroundX >> 16;
    backgroundX -= speed;
    speed = speed * 52 / 64;

    raised = 0;
    if (frame > 105) {
      raised = 1;
    } else if (frame > 21 && (frame - 22) % 12 > 3) {
      raised = 1;
    }
    if (side == 0) {
      if (raised == 0) {
        draw[0](canvas, work->sheet, 32, 0, 88, 96);
      } else {
        draw[0](canvas, work->sheet + 0x2100, 32, 0, 88, 96);
      }
    } else if (raised == 0) {
      draw[1](canvas, work->sheet, 8, 0, 88, 96);
    } else {
      draw[1](canvas, work->sheet + 0x2100, 8, 0, 88, 96);
    }

    // The blades.
    for (i = 0, blade = work->particles; i != BLADES; i++, blade++) {
      s32 state;

      if (frame < i * 12 + 22 && (frame > 21 || i != 0)) {
        continue;
      }
      if (frame >= i * 12 + 26 && blade->variant == 0) {
        blade->x -= blade->velocityX;
        blade->y += blade->velocityY;
      }
      state = blade->variant;
      if (state > 4) {
        continue;
      }
      if (state > 0) {
        blade->variant = ++state;
      }
      if (blade->z == 1 && state == 0) {
        s32 hit = 0;

        if (side == 0) {
          if ((blade->x >> 16) < pos.x / 2 + 16) {
            hit = 1;
          }
        } else if ((blade->x >> 16) > pos.x / 2 + 48) {
          hit = 1;
        }
        /* Only the opening's larger invulnerable barrier needs a different
         * contact point. The normal TLA timing, geometry and hit mask stay intact. */
        if (shellTarget) {
          hitX = shell.x - offset + (side == 0 ? 16 : -16 - 68);
          hit = side == 0 ? HI(blade->x) <= hitX : HI(blade->x) >= hitX;
          if (hit)
            blade->x = hitX * 65536;
        }
        if (hit == 1) {
          work->shakeFrames = 4;
          if (shellTarget) {
            AnotherVale_BarrierImpact(args->targets[0], WISE_BARRIER_PSYNERGY);
          } else {
            BattleAnim_TintBattler(args->targets[0], SPRITE_COLOR_WHITE, POSE_DAMAGE, 0, 4);
            BattleMotion_ApplyKnockbackFar(args->targets[0], KNOCKBACK_JOLT);
          }
          if (i == 6)
            ANIM_SHOW_DAMAGE(SE_HEAVY_IMPACT);
          else
            Sound_PlaySongFar(SE_IMPACT);
          blade->variant = 1;
          if (shellTarget)
            blade->x = HI(blade->x) - shell.x;
          else if (side == 0)
            blade->x = pos.x / 2 - HI(blade->x);
          else
            blade->x = pos.x / 2 - HI(blade->x) + 128;
          state = 1;
        }
      }
      bladeY = HI(blade->y);
      hitX = state ? (shellTarget ? shell.x : pos.x / 2) + blade->x : 0;
      if (side == 0) {
        if (state == 0) {
          draw[0](canvas, work->sheet + 0x42cc, (blade->x >> 16) - 111,
               bladeY + 24, 51, 12);
          draw[0](canvas, work->sheet + 0x42cc, HI(blade->x) + 17,
               bladeY + 96, 51, 12);
          draw[0](canvas, work->sheet + 0x4200, HI(blade->x) - 128,
               bladeY + 24, 17, 12);
          draw[0](canvas, work->sheet + 0x4200, HI(blade->x), bladeY + 96,
               17, 12);
        } else {
          draw[0](canvas, work->sheet + 0x42cc, hitX - 111,
               bladeY + 24, 51, 12);
          draw[0](canvas, work->sheet + 0x42cc, hitX + 17,
               bladeY + 96, 51, 12);
        }
      } else if (state == 0) {
        draw[1](canvas, work->sheet + 0x42cc, blade->x >> 16,
                    bladeY + 24, 51, 12);
        draw[1](canvas, work->sheet + 0x42cc, HI(blade->x) - 128,
                    bladeY + 96, 51, 12);
        draw[1](canvas, work->sheet + 0x4200, HI(blade->x) + 51,
                    bladeY + 24, 17, 12);
        draw[1](canvas, work->sheet + 0x4200, HI(blade->x) - 77,
                    bladeY + 96, 17, 12);
      } else {
        draw[1](canvas, work->sheet + 0x42cc, hitX,
                    bladeY + 24, 51, 12);
        draw[1](canvas, work->sheet + 0x42cc, hitX - 128,
                    bladeY + 96, 51, 12);
      }
    }

    // The avenger's eye, while the arm is down.
    if (raised == 0) {
      if (side == 0) {
        draw[0](canvas, work->sheet + 0x4530, 88, 29, 14, 13);
      } else {
        draw[1](canvas, work->sheet + 0x4530, 26, 29, 14, 13);
      }
    }
    BattleAnim_TickBattlerTints();
    BattleCamera_Shake(2, 4);
    if (frame == 108)
      ANIM_SHOW_DAMAGE(SE_HEAVY_IMPACT);
    ANIM_PRESENT_FRAME(work);
  }
  ANIM_SET_BATTLE_WINDOWS();
  ANIM_FINISH_CANVAS();
}
