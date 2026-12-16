/* Aja's candidate native canvas handlers. No ability, AI or encounter binding.
 * Native dispatch owns the work block and canvas; this handler owns one
 * blitter and transfer task. Use indexed color without palette-index fading. */
#include "battle_anim_internal.h"
#include "parts/aja_frames.h"
#include "parts/aja_decode.h"
extern const u8 gAjaCompressedFrames[];
#define AJA_PACKED_BYTES 199564u
#define AJA_RECOVERY_TICKS 8

/* The native work block has 0x6980 bytes of image storage before scanlines.
 * Check the real structure at compile time, rather than enlarging the heap. */
typedef char AjaSheetFits[(sizeof(((struct BattleAnimWork *)0)->sheet) >= AJA_W * AJA_H) ? 1 : -1];

static int AjaMoveValid(const struct AjaEffect *move) {
  unsigned int frame, end;
  end = (unsigned int)move->first + move->count;
  if (!move->count || end > AJA_FRAME_COUNT || move->impact >= move->count)
    return 0;
  for (frame = move->first; frame < end; frame++) {
    if (!ajaTicks[frame] || ajaOffsets[frame] >= ajaOffsets[frame + 1] ||
        ajaOffsets[frame + 1] > AJA_PACKED_BYTES)
      return 0;
  }
  return 1;
}

static void Aja_RunEffect(struct BattleAnimArgs *args, unsigned int effect) {
  void **slots, **cursor, *canvas;
  struct BattleAnimWork *work;
  DrawRectangle draw;
  struct ScreenPoint point;
  volatile u16 *palette;
  const struct AjaEffect *move;
  s32 i, frame, tick, level, x, y, shown;

  /* The native target list and tint timer array each have eight entries. */
  if (effect >= AJA_EFFECT_COUNT || args->targetCount <= 0 ||
      args->targetCount > (s32)(sizeof(args->targets) / sizeof(args->targets[0]))) {
    ANIM_SHOW_DAMAGE(SE_IMPACT);
    return;
  }
  move = &ajaEffects[effect];
  if (!AjaMoveValid(move)) {
    ANIM_SHOW_DAMAGE(SE_IMPACT);
    return;
  }
  ANIM_GET_SLOTS(slots, cursor, work, canvas);
  work->args = args;
  BattleAnim_StartCanvasLayer(BGCNT_PRIORITY(1));
  palette = (volatile u16 *)BG_PLTT;
  for (level = 0; level < 64; level++) palette[level] = ajaPalettes[effect][level];
  ANIM_LOAD_BLITTER(HEAP_SLOT_RAM_CODE, ANIM_CLIP_BOUNDS, COMPOSITE_TRANSPARENT);
  draw = (DrawRectangle)ANIM_SLOT(slots, HEAP_SLOT_RAM_CODE);
  ANIM_START_TRANSFER(work, CANVAS_COPY_AND_CLEAR, 0);
  Sound_PlaySongFar(SE_WHOOSH);
  shown = 0;
  for (i = 0; i < move->count; i++) {
    frame = move->first + i;
    if (!AjaDecode(gAjaCompressedFrames + ajaOffsets[frame],
                   gAjaCompressedFrames + ajaOffsets[frame + 1], work->sheet,
                   AJA_W * AJA_H)) break;
    for (tick = 0; tick < ajaTicks[frame]; tick++) {
      /* Like native Perfecti, half-width canvas x; reproject each frame so
       * camera movement and knockback do not leave the effect floating. */
      Projection_Sprite(args->targets[0], &point);
      x = point.x / 2 - AJA_W / 2;
      y = point.y - AJA_H / 2;
      draw(canvas, work->sheet, x, y, AJA_W, AJA_H);
      if (i == move->impact && tick == 0) {
        ANIM_SHOW_DAMAGE(SE_HEAVY_IMPACT);
        shown = 1;
        for (level = 0; level < args->targetCount; level++) {
          ANIM_STRIKE_TARGET(args, level, 6, KNOCKBACK_JOLT);
        }
        work->shakeFrames = 5;
      }
      ANIM_END_FRAME(work);
    }
  }
  /* Decode errors before impact must release paused battle playback once.
   * Errors after impact must never repeat the damage event. */
  if (!shown) ANIM_SHOW_DAMAGE(SE_IMPACT);
  /* Empty frames drain six-frame hit tints and transfer a blank canvas.
   * Keep the native cleanup order: task, blitter, canvas restoration. */
  for (tick = 0; tick < AJA_RECOVERY_TICKS; tick++) ANIM_END_FRAME(work);
  ANIM_FINISH_CANVAS_ONE_BLITTER();
}
void BattleAnim_RunAjaWindBreak(struct BattleAnimArgs *args) { Aja_RunEffect(args, 0); }
void BattleAnim_RunAjaDarkClaw(struct BattleAnimArgs *args) { Aja_RunEffect(args, 1); }
void BattleAnim_RunAjaFlameFinisher(struct BattleAnimArgs *args) { Aja_RunEffect(args, 2); }
void BattleAnim_RunAjaFireSlash2(struct BattleAnimArgs *args) { Aja_RunEffect(args, 3); }
void BattleAnim_RunAjaShockwave(struct BattleAnimArgs *args) { Aja_RunEffect(args, 4); }
void BattleAnim_RunAjaTornadoSlasher(struct BattleAnimArgs *args) { Aja_RunEffect(args, 5); }
void BattleAnim_RunAjaWindArc(struct BattleAnimArgs *args) { Aja_RunEffect(args, 6); }
void BattleAnim_RunAjaFlareCombo(struct BattleAnimArgs *args) { Aja_RunEffect(args, 7); }
