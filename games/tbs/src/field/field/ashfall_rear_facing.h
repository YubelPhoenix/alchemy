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

/* Imported Jenna cells 14/15 have the native TLA kind-22 convention.
 * Do not change the existing grounded slash or other characters. */
static s32 AshfallJennaUsesNativeLeap(u32 id, s32 frame) {
  return (id & 0xfff) == 477 && frame == 14;
}

/* Aja's rear images (tools/dark_story/refine_aja_battle.py): frame 5 is the
 * back of frame 4, the start of her turning slash, in POSE_LEAP (2) only. Her
 * standing frames 0 and 10 to 26, her cast (6) and her damage pose (8) each
 * have their back in the next frame. The run and the spinning follow-through
 * turn by themselves and have none. */
static s32 AshfallIsAjaSprite(u32 id) {
  id &= 0xfff;
  return id >= 493 && id <= 497;
}
static s32 AshfallAjaFrameValid(u32 id, s32 frame) {
  u32 number = id & 0xfff;
  return AshfallIsAjaSprite(id) && frame >= 0 &&
         frame < (number == 493 ? 36 : 14);
}
static s32 AshfallAjaUseRear(u32 id, s32 frame, u32 nativeFacing, u32 pose) {
  if (!(nativeFacing & 1) || !AshfallAjaFrameValid(id, frame))
    return 0;
  if (frame == 4)
    return pose == 2;
  return (id & 0xfff) == 493 && !(frame & 1) &&
         (frame == 0 || frame == 6 || frame == 8 ||
          (frame >= 10 && frame <= 26));
}
/* Her standing backs are drawn the native way round, like Saturos's; the
 * older slash back is drawn the other way. */
static u32 AshfallAjaRearMirror(s32 rearFrame, u32 nativeFacing) {
  return (rearFrame == 5 ? nativeFacing ^ 0x80 : nativeFacing) & 0x80;
}
static s32 AshfallAjaRearFrame(u32 id, s32 frame, u32 nativeFacing, u32 pose) {
  if (AshfallAjaUseRear(id, frame, nativeFacing, pose))
    return frame + 1;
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
/* Aja's run-up (frame 2), strike (frame 4) and spin (28 to 32) are drawn facing left, the
 * opposite of Heart's dash and strike, which share this unmirrored battle
 * path; mirror them so she faces the way she runs. Her rear frame 5 stands
 * for frame 4 and is mirrored with it. Idle, cast and damage stay as drawn. */
static s32 AshfallAjaMirrorsLeap(u32 animationId, s32 frameBase) {
  return (animationId & 0xfff) == 493 &&
         (frameBase == 2 || frameBase == 4 || frameBase == 28 ||
          frameBase == 30 || frameBase == 32 || frameBase == 34);
}

/* Legacy unused preparation/spin cells retain their old offsets. The active
 * leap and strike pixels share a ground pivot baked by refine_aja_battle.py. */
static s32 AshfallAjaGroundOffsetY(u32 animationId, s32 frame) {
  if ((animationId & 0xfff) != 493)
    return 0;
  switch (frame) {
  case 2:
  case 3:
    return 62 - 41;
  // R576: active strike and airborne frames have baked ground pivots.
  case 4:
  case 5:
  case 34:
  case 35:
    return 0;
  case 28:
  case 29:
    return 62 - 55;
  default:
    return 0;
  }
}
/* Project the body, not the weapon tip, over the actor's ground pivot.
 * These are the hand-measured pelvis centres of the original/local attack
 * cells. Keep all other sprites and every shadow at their original positions. */
static s32 AshfallSwordPoseOffsetX(u32 animationId, s32 frame) {
  switch (animationId & 0xfff) {
  case 493:
    // Active leap/strike cells use the same baked pivot.
    if (frame == 2 || frame == 3)
      return 14;
    if (frame == 28)
      return -15;
    if (frame == 30 || frame == 32)
      return -10;
    break;
  case 477:
    if (frame == 2 || frame == 3)
      return 8;
    if (frame == 14 || frame == 15)
      return 4;
    if (frame == 4)
      return 2;
    break;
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
