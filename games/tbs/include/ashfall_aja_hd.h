#ifndef ASHFALL_AJA_HD_H
#define ASHFALL_AJA_HD_H

/// @file
/// Aja's original-art battle sprite as a 2x2 multi-part group.
///
/// ASHFALL_AJA_HD 1 (default) draws Aja from rows 494-497: four 64x64 parts
/// (top-left, top-right, bottom-left, bottom-right) built from her original
/// SFF frames by editor/aja_hd/build_aja_hd.py. Build with -DASHFALL_AJA_HD=0
/// to restore the approved single-sprite row 493 baseline (assets untouched).
/// Debug-only; never ships anything but the sprite.

#ifndef ASHFALL_AJA_HD
#define ASHFALL_AJA_HD 1
#endif

#define AJA_BASE_SPRITE 493
#define AJA_HD_SPRITE 494 ///< first part; parts are 494..497
#define AJA_HD_PARTS 4

#if ASHFALL_AJA_HD
#define AJA_BATTLE_SPRITE AJA_HD_SPRITE
#else
#define AJA_BATTLE_SPRITE AJA_BASE_SPRITE
#endif

/// Part k of a group whose first part was loaded into slot S has the id
/// (S + k) << 12 | (494 + k), loaded in consecutive single slots.
#define AJA_HD_PART_STEP 0x1001

#endif
