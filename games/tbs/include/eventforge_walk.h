#ifndef EVENTFORGE_WALK_H
#define EVENTFORGE_WALK_H
#include "types.h"
/* Eventforge's walks (field/eventforge_walk.c), for plans with
 * "movement": "routed" (tools/ashfall_devkit/scene/eventforge.py).
 *
 * The engine's own Actor_WalkToAndWait is right for a target under 181 pixels
 * away. From 181 to 255 the squared distance overflows 16.16, its root reads 0
 * and the actor is put on the target in one frame; from 256 it hardly moves,
 * and the wait gives up after 600 frames. It also keeps its speed through a
 * corner, and every call starts the walking animation over. */
struct EventforgeWalk {
  u8 actor;
  u8 speed; /* whole pixels a frame; the acceleration is half of it */
  u8 then;  /* 1: the next entry is this same actor's next point */
  u8 unused;
  s16 x, z; /* pixels */
};
enum { EVENTFORGE_WALK_LANES = 8 };

/* Walks every route of the table at once and returns when the last is done: 1,
 * or 0 if one was given up (its actor is gone, blocked, or far too late). An
 * actor is never placed: one that gives up stands where it got to. */
s32 Eventforge_WalkRoutes(const struct EventforgeWalk *walks, s32 count);
/* Optional per-frame scene input hook. A nonzero result stops all lanes
 * in place, without teleporting. Existing callers retain the same behavior. */
s32 Eventforge_WalkRoutesWithTick(const struct EventforgeWalk *walks, s32 count,
                                 s32 (*tick)(void));

/* Scene overlays are out of a direct call's reach of the ROM. */
#define EVENTFORGE_WALK(table)                                                 \
  do {                                                                         \
    static s32 (*const walk)(const struct EventforgeWalk *, s32) =             \
        Eventforge_WalkRoutes;                                                 \
    walk(table, sizeof(table) / sizeof((table)[0]));                           \
  } while (0)
#endif
