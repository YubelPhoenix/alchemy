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

/* Full-grid diagnostic overview. The inset leaves space for the native
 * 16x16 hand cursor and the experimental legend; use the same transform for
 * every marker, shoulder recenter and the generated picture. */
#define ASHFALL_OVERVIEW_LEFT 18
#define ASHFALL_OVERVIEW_TOP 2
#define ASHFALL_OVERVIEW_WIDTH 216
#define ASHFALL_OVERVIEW_HEIGHT 136
static __inline__ int Ashfall_OverviewAxis(int q16, int start, int span) {
  int pixel;
  if (q16 <= 0) return start;
  if (q16 >= (ASHFALL_WORLD_PIXELS << 16)) return start + span - 1;
  pixel = q16 >> 16;
  return start + pixel * span / ASHFALL_WORLD_PIXELS;
}
static __inline__ int Ashfall_OverviewX(int x) {
  return Ashfall_OverviewAxis(x, ASHFALL_OVERVIEW_LEFT, ASHFALL_OVERVIEW_WIDTH);
}
static __inline__ int Ashfall_OverviewY(int z) {
  return Ashfall_OverviewAxis(z, ASHFALL_OVERVIEW_TOP, ASHFALL_OVERVIEW_HEIGHT);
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
