/* Append-only separate ROM object; emits no code in the default build. */
#include "ashfall_naval_pilot.h"
#if ASHFALL_NAVAL_EASTERN
#include "field_internal.h"
#include "ashfall_lower_world.h"
#include "sprite_ids.h"
#include "event_layer.h"
#include "scene_exits.h"
#include "naval_sailing_mask.inc"
/* Shared by steering and native Continue; coordinates are signed Q16. */
int NavalPilot_InsideOcean(int x, int z) {
  unsigned int row, col, i, end;
  if (!AshfallWorlds_InBounds(x, z)) return 0;
  /* One enclosed sea: the terrain itself says where a hull may go. */
  if (ASHFALL_IN_LOWER_WORLD) return 1;
  row = (unsigned int)z >> 18;
  col = (unsigned int)x >> 18;
  i = sNavalRowOffsets[row];
  end = sNavalRowOffsets[row + 1];
  for (; i < end; i++) {
    if (col < sNavalRuns[2 * i]) return 0;
    if (col < sNavalRuns[2 * i + 1]) return 1;
  }
  return 0;
}
#define NAVAL_PILOT_LINKAGE
#include "field/naval_pilot.inc"
#endif
