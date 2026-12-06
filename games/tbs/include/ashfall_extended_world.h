#ifndef ASHFALL_EXTENDED_WORLD_H
#define ASHFALL_EXTENDED_WORLD_H

/* Experimental 24x24 quarter grid. Original 640 block IDs stay unchanged.
 * Appended diagnostic banks: 320 new quarters per layer, plus ocean sentinel.
 * Requires the corresponding generated block table; never enable alone. */
#ifndef ASHFALL_EXTENDED_WORLD
#define ASHFALL_EXTENDED_WORLD 0
#endif
#define ASHFALL_WORLD_QUARTERS 24
#define ASHFALL_WORLD_PIXELS (ASHFALL_WORLD_QUARTERS * 512)
#define ASHFALL_EXT_LAYER_QUARTERS 320
#define ASHFALL_EXT_FIRST_BLOCK 640
#define ASHFALL_EXT_SENTINEL 1280

/* Q16 coordinates must not alias the circular render/collision buffers.
 * In particular, off-grid space is not navigable water for a future ship. */
static __inline__ int Ashfall_ExtendedPositionInBounds(int x, int z) {
  return x >= 0 && z >= 0 && x < (ASHFALL_WORLD_PIXELS << 16) &&
         z < (ASHFALL_WORLD_PIXELS << 16);
}

static __inline__ int Ashfall_ExtendedBlockId(int x, int z, int layer,
                                              const unsigned short *original) {
  int offset;
  if (x >= 0 && x < 16 && z >= 0 && z < 16)
    return original[z * 16 + x] + layer * 320;
  if (x < 0 || z < 0 || x >= 24 || z >= 24)
    return ASHFALL_EXT_SENTINEL + layer;
  if (z < 16)
    offset = z * 8 + x - 16;
  else
    offset = 128 + (z - 16) * 24 + x;
  return ASHFALL_EXT_FIRST_BLOCK + layer * ASHFALL_EXT_LAYER_QUARTERS + offset;
}
#endif
