/* Append-only separate ROM object; emits no code in the default build. */
#include "ashfall_naval_pilot.h"
#if ASHFALL_NAVAL_EASTERN
#include "field_internal.h"
#include "sprite_ids.h"
#include "scene_exits.h"
#define NAVAL_PILOT_LINKAGE
#include "field/naval_pilot.inc"
#endif
