#ifndef ALCHEMY_RESOURCE_H
#define ALCHEMY_RESOURCE_H

/// @file
/// The parts of a battle sprite id.

#include "types.h"
#include "edition.h"
#include "farcall.h"

/// A battle sprite id's low twelve bits; the two-part sprites' second part
/// was their id + 0x2001: the next sprite, two frame cache slots on. Ashfall:
/// Ash Jenna and Heart stand in those two rows, so the halves have their own.
#define SPRITE_ID_MASK 0xfff
#define SPRITE_KRAKEN 476
#define SPRITE_FUSION_DRAGON 483
#define SPRITE_KRAKEN_RIGHT 708
#define SPRITE_FUSION_DRAGON_RIGHT 709
/// The second half of sprite `id`, a bare id; and as it is made in battle,
/// where `id` holds the first half's cache slot too.
#define SPRITE_RIGHT_HALF(id) \
  (((id) & SPRITE_ID_MASK) == SPRITE_KRAKEN ? SPRITE_KRAKEN_RIGHT : SPRITE_FUSION_DRAGON_RIGHT)
#define SPRITE_SECOND_PART(id) ((((id) & ~SPRITE_ID_MASK) + 0x2000) | SPRITE_RIGHT_HALF(id))

#endif
