/// TLA Vengeance art and seven-blade cadence adapted to the TBS canvas.
/// The original TLA tiled BG/window implementation is not shared by TBS.
#include "../battle_anim_internal.h"
#include "heart_campaign.h"
#include "another_vale.h"

extern const u8 gVengeanceArt[];

void BattleAnim_RunVengeance(struct BattleAnimArgs *args) {
  static const u8 hits[3][7] = {
    {0, 0, 1, 0, 0, 0, 1}, {1, 0, 1, 1, 0, 0, 1}, {1, 1, 1, 1, 1, 1, 1}
  };
  void **slots, **cursor, *canvas;
  struct BattleAnimWork *work;
  DrawRectangle draw;
  struct ScreenPoint target;
  volatile u16 *palette = (volatile u16 *)BG_PLTT;
  const u16 *colors = (const u16 *)gVengeanceArt;
  const u8 *figure = gVengeanceArt + 128;
  const u8 *tip = figure + 44 * 192;
  const u8 *blade = tip + 9 * 12;
  const u8 *spark = blade + 26 * 12;
  s32 frame, i, variant, direction, x, y, age, tx, ty, origin, launchX;
  if (args->targetCount < 1) {
    ANIM_SHOW_DAMAGE(SE_IMPACT);
    return;
  }
  variant = args->variant;
  if (variant < 0 || variant > 2) variant = 0;
  direction = args->side == ANIM_SIDE_PARTY ? 1 : -1;
  ANIM_GET_SLOTS(slots, cursor, work, canvas);
  work->args = args;
  BattleAnim_StartCanvasLayer(BGCNT_PRIORITY(1));
  for (i = 0; i < 64; i++) palette[i] = colors[i];
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE,
                    ANIM_CLIP_BOUNDS | (direction > 0 ? COMPOSITE_FLIP_X : 0),
                    COMPOSITE_TRANSPARENT);
  draw = (DrawRectangle)ANIM_SLOT(slots, HEAP_SLOT_RAM_CODE);
  ANIM_START_TRANSFER(work, CANVAS_COPY_AND_CLEAR, 0);
  for (frame = 0; frame < 132; frame++) {
    Projection_Sprite(args->targets[0], &target);
    tx = target.x / 2;
    ty = target.y - 12;
    origin = direction > 0 ? 8 : 76;
    launchX = origin + (direction > 0 ? 40 : 4);
    x = origin;
    if (frame < 20) x -= direction * (20 - frame) * 3;
    if (frame >= 116) x -= direction * (frame - 116) * 3;
    y = 16;
    draw(canvas, figure + ((frame > 105 || (frame >= 22 &&
                              (frame - 22) % 12 > 3)) ? 44 * 96 : 0),
         x, y, 44, 96);
    for (i = 0; i < 7; i++) {
      age = frame - (26 + 12 * i);
      if (age == 0) Sound_PlaySongFar(SE_WHOOSH);
      if (age < 0 || age > 11) continue;
      x = launchX + (tx - launchX) * age / 10;
      y = 45 + (ty - 45) * age / 10;
      if (!hits[variant][i]) y -= 18;
      if (age < 10) {
        draw(canvas, blade, x - 13, y - 6, 26, 12);
        draw(canvas, tip, x - 4 + direction * 12, y - 6, 9, 12);
      } else if (hits[variant][i]) {
        draw(canvas, spark, tx - 3, ty - 6, 7, 13);
        if (age == 10)
          AnotherVale_BarrierImpact(args->targets[0], WISE_BARRIER_PSYNERGY);
      }
    }
    if (frame == 108) {
      ANIM_SHOW_DAMAGE(SE_HEAVY_IMPACT);
      // The Wise One absorbs every non-Meteor attack; never show injury.
      if (Unit_GetFar(args->targets[0])->id != ENEMY_ID_FIRST + ENEMY_ROW_WISE_ONE)
        ANIM_STRIKE_TARGET(args, 0, 6, KNOCKBACK_JOLT);
    }
    ANIM_END_FRAME(work);
  }
  ANIM_FINISH_CANVAS_ONE_BLITTER();
}
