#ifndef ASHFALL_REAR_FACING_H
#define ASHFALL_REAR_FACING_H

/* Only approved pose pairs are directional. Unsupported poses retain the
 * legacy camera-flip behavior, including blank frames. Cache tags occupy
 * the upper bits of the animation id. */
static u32 AshfallRearFacing(u32 animationId, s32 frame, u32 nativeFacing,
                            u32 fallback) {
  s32 rear;

  animationId &= 0xfff;
  /* Ash Jenna 477 to Menardi Atropos 492, and Aja 493. Each is drawn from one side and
   * always looks at whoever she fights: turned over whenever the camera has
   * swung round and she stands on the right (author, 24 and 26 December 2026:
   * ???, then the Vengeful Wraith, stood with her back to Isaac). */
  if (animationId - 477 > 16)
    return fallback;
  fallback = ((nativeFacing << 7) ^ nativeFacing) & 0x80;
  /* The poses with a drawn back, in the next frame. */
  rear = animationId == 477 || animationId == 487 ? 4 : animationId == 491 ? 6 : animationId == 492 ? 10 : -1;
  if ((nativeFacing & 1) && (frame == rear || (animationId == 484 && (frame == 0 || frame == 10))))
    fallback |= 1;
  return fallback;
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
  /* Her standing, cast and damage backs, redrawn 28 December 2026: they had
   * the legs of her front. */
  return (id & 0xfff) == 493 && !(frame & 1) &&
         (frame == 0 || frame == 6 || frame == 8 ||
          (frame >= 10 && frame <= 26));
}
/* Her backs are stored facing right, the way her other poses stand, so that no
 * pose has to be turned over when the next begins. */
static u32 AshfallAjaRearMirror(u32 nativeFacing) {
  return (nativeFacing ^ 0x80) & 0x80;
}
static s32 AshfallAjaRearFrame(u32 id, s32 frame, u32 nativeFacing, u32 pose) {
  if (AshfallAjaUseRear(id, frame, nativeFacing, pose))
    return frame + 1;
  return frame;
}

/* "???" from behind (the author's sheet, 30 December 2026): she stands (0 to 7),
 * casts (16) and is hurt (17); her backs are 18, 19 and 20. -1 when a pose has
 * none. Casting she is drawn with her arm out to the right; standing and hurt she
 * looks to the left, and is turned over ("make sure they are facing the right
 * direction", the author, the same day). */
static s32 AshfallMysteryBack(u32 id, s32 frame, u32 nativeFacing) {
  if ((id & 0xfff) != 489 || !(nativeFacing & 1))
    return -1;
  return frame >= 0 && frame < 8 ? 18 : frame == 16 || frame == 17 ? frame + 3 : -1;
}

static u32 AshfallMysteryBackMirror(s32 back, u32 nativeFacing) {
  return (back == 19 ? nativeFacing ^ 0x80 : nativeFacing) & 0x80;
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
      return -14;
    if (frame == 28)
      return 15;
    if (frame == 30 || frame == 32)
      return 10;
    break;
  case 477:
    if (frame == 2 || frame == 3)
      return 8;
    if (frame == 14 || frame == 15)
      return -4;
    if (frame == 4)
      return 2;
    break;
  }
  return 0;
}
/* Achlys, Lethe and the four of Namaris (battle/battle/feet.c). */
s32 Battle_FeetOffsetX(u32 animationId, s32 frame);
/* Wheelback, once its cart is broken (battle/hunts.c). */
s32 Hunt_Frame(u32 animationId, s32 frame);
#define AshfallStandsOverShadow(id) ((u32)(id) - 649 < 2 || (u32)(id) - 669 < 4)
/* Poses shown an eighth smaller, from the feet up, so that nobody grows as she
 * attacks: Ash Jenna's leap (cells 14 and 15), drawn at full stretch, and Aja's
 * strike (4 and 5), where she stands upright right in front of the party. */
static s32 AshfallShowSmaller(u32 id, s32 frame) {
  id &= 0xfff;
  return (id == 477 && (frame == 14 || frame == 15)) ||
         (id == 493 && (frame == 4 || frame == 5));
}
/* "???" stands 12 pixels left of the middle of her cell as she fires (15): the
 * shadow goes under her boots. */
static s32 AshfallShadowOffsetX(u32 id, s32 frame) {
  return (id & 0xfff) == 489 && frame == 15 ? -12 : 0;
}
/* These characters' shadows lie on the ground by themselves
 * (objects.c), so no pose can slide them. The ground shadow is half as wide as
 * the one they had, so it is drawn twice as wide. */
static s32 AshfallWideGroundShadow(u32 id, u32 matrices) {
  id &= 0xfff;
  return (id == 477 || id == 487 || id == 489 || id == 493 ||
          AshfallStandsOverShadow(id)) && matrices < 24;
}
#endif
