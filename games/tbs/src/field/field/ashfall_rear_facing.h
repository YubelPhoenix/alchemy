#ifndef ASHFALL_REAR_FACING_H
#define ASHFALL_REAR_FACING_H

/* Only approved pose pairs are directional. Unsupported poses retain the
 * legacy camera-flip behavior, including blank frames. Cache tags occupy
 * the upper bits of the animation id. */
static u32 AshfallRearFacing(u32 animationId, s32 frame, u32 nativeFacing,
                            u32 fallback) {
  if ((nativeFacing & 1) == 0)
    return fallback;
  // Approved rear artwork uses the opposite horizontal convention.
  // Invert only the mirror bit, never the rear frame index.
  nativeFacing ^= 0x80;
  switch (animationId & 0xfff) {
  case 477: /* Ash Jenna */
  case 487: /* Kegare */
    return frame == 4 ? nativeFacing : fallback;
  case 484: /* Heart */
    return (frame == 0 || frame == 10) ? nativeFacing : fallback;
  case 491: /* Vengeful Wraith */
    return frame == 6 ? nativeFacing : fallback;
  case 492: /* Menardi Atropos */
    return frame == 10 ? nativeFacing : fallback;
  default:
    return fallback;
  }
}

/* Aja's locked bank contains a single actual rear image (frame 5).
 * Keep the animation script's base frame intact; substitute only the
 * displayed frame while the actor faces away from the camera. Blank and
 * unknown frames must remain blank/unchanged. Other poses have no distinct
 * approved rear artwork: using the rear slash is a temporary visual fallback. */
/* Aja is row 493; the HD multi-part build draws rows 494-497 (ashfall_aja_hd.h). */
static s32 AshfallIsAjaSprite(u32 id) {
  id &= 0xfff;
  return id >= 493 && id <= 497;
}
/* The approved native bank has 34 paired frames; retain the old range
 * only for the disabled HD diagnostic bank. Never substitute a blank. */
static s32 AshfallAjaFrameValid(u32 id, s32 frame) {
  u32 number = id & 0xfff;
  return AshfallIsAjaSprite(id) && frame >= 0 &&
         frame < (number == 493 ? 34 : 14);
}
static s32 AshfallAjaRearFrame(u32 id, s32 frame, u32 nativeFacing) {
  if (AshfallAjaFrameValid(id, frame) && (nativeFacing & 1))
    return 5;
  return frame;
}

/* Align the rear slash's feet with the original pose without shortening
 * the weapon. Apply only to the projected image, before native mirroring. */
static s32 AshfallRearOffsetX(u32 animationId, s32 frame) {
  if (frame == 5) {
    if ((animationId & 0xfff) == 477)
      return 18;
    if ((animationId & 0xfff) == 487)
      return 8;
  }
  return 0;
}
/* T-007: the upright rear slash is 48 pixels high versus 60 for idle.
 * Use one uniform 5/4 multiplier, only on that pose and within the native
 * affine limit. Other poses, actors and the original shadow stay unchanged. */
static s32 AshfallJennaRearCanScale(u32 id, s32 frame, s32 sx, s32 sy,
                                  s32 rotation, u32 matrices) {
  return (id & 0xfff) == 477 && frame == 5 && rotation == 0 &&
         sx > 0 && sy > 0 && sx <= 0x19333 && sy <= 0x19333 && matrices < 24;
}
static s32 AshfallJennaRearScale(s32 scale) {
  return scale + scale / 4;
}
#endif
