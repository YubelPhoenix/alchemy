/* Eventforge's walks. A separate ROM object: it only calls the engine's
 * movement, and changes none of it. See include/eventforge_walk.h. */
#include "field_internal.h"
#include "farcall/overworld.h"
#include "eventforge_walk.h"

#define AHEAD 128 /* pixels: the furthest target the engine is given */
#define NO_TARGET ((s32)0x80000000)

struct Lane {
  struct Actor *actor; /* NULL: done */
  s16 at;              /* its entry in the table */
  s16 frames;          /* left before this leg is given up */
  u8 snap;             /* the actor's own setting, put back at the end */
  u8 aimed;            /* the target is the point itself */
};

/* Aims at the point, or at most AHEAD pixels along the way to it. */
static void Walk_Aim(struct Lane *lane, const struct EventforgeWalk *w) {
  struct Actor *actor = lane->actor;
  s32 x = w->x << 16, z = w->z << 16;
  s32 dx = w->x - actor->x.part.pixel, dz = w->z - actor->z.part.pixel;
  s32 distance = Iwram_Sqrt(dx * dx + dz * dz);
  if (distance > AHEAD) {
    s32 share = (AHEAD << 8) / distance;
    x = actor->x.fixed + ((x - actor->x.fixed) >> 8) * share;
    z = actor->z.fixed + ((z - actor->z.fixed) >> 8) * share;
  } else {
    lane->aimed = 1;
  }
  Actor_SetMoveTarget(actor, x, actor->y.fixed, z);
}

static void Walk_StartLeg(struct Lane *lane, const struct EventforgeWalk *w) {
  struct Actor *actor = lane->actor;
  s32 dx = w->x - actor->x.part.pixel, dz = w->z - actor->z.part.pixel;
  s32 speed = w->speed ? w->speed : 1;
  actor->speedLimit = speed << 16;
  actor->acceleration = speed << 15;
  /* From a stand, so a corner is turned on the spot and not swung wide. */
  actor->velocityX = 0;
  actor->velocityZ = 0;
  actor->refused = 0;
  lane->aimed = 0;
  lane->frames = Iwram_Sqrt(dx * dx + dz * dz) * 3 / speed + 120;
  Walk_Aim(lane, w);
}

static void Walk_Finish(struct Lane *lane) {
  struct Actor *actor = lane->actor;
  actor->targetX = NO_TARGET;
  actor->targetY = NO_TARGET;
  actor->targetZ = NO_TARGET;
  actor->velocityX = 0;
  actor->velocityZ = 0;
  actor->snapToTarget = lane->snap;
  Actor_SelectAnimation(actor, 1);
  lane->actor = NULL;
}

s32 Eventforge_WalkRoutesWithTick(const struct EventforgeWalk *walks, s32 count,
                                 s32 (*tick)(void)) {
  struct Lane lanes[EVENTFORGE_WALK_LANES];
  s32 laneCount = 0, whole = 1, i, walking;

  for (i = 0; i < count; i++) {
    struct Lane *lane = &lanes[laneCount];
    if (i != 0 && walks[i - 1].then) continue;
    if (laneCount == EVENTFORGE_WALK_LANES) { whole = 0; break; }
    laneCount++;
    lane->at = i;
    lane->actor = Actor_GetByIdFar(walks[i].actor);
    if (lane->actor == NULL) { whole = 0; continue; }
    lane->snap = lane->actor->snapToTarget;
    lane->actor->snapToTarget = 1; /* lands exactly on each point */
    lane->actor->paused = 0;
    lane->actor->steeringFlags |= ACTOR_FACES_MOTION;
    Actor_StartIdle(lane->actor);
    Actor_SelectAnimation(lane->actor, 2); /* once: the steps carry on */
    Walk_StartLeg(lane, &walks[i]);
  }
  for (;;) {
    walking = 0;
    for (i = 0; i < laneCount; i++) {
      struct Lane *lane = &lanes[i];
      const struct EventforgeWalk *w = &walks[lane->at];
      struct Actor *actor = lane->actor;
      if (actor == NULL) continue;
      if (Actor_GetByIdFar(w->actor) != actor) { /* released meanwhile */
        lane->actor = NULL;
        whole = 0;
        continue;
      }
      if (actor->targetX == NO_TARGET && lane->aimed) {
        if (w->then) {
          lane->at++;
          Walk_StartLeg(lane, w + 1);
        } else {
          Walk_Finish(lane);
          continue;
        }
      } else if (--lane->frames <= 0 || actor->refused >= 60) {
        Walk_Finish(lane);
        whole = 0;
        continue;
      } else if (!lane->aimed) {
        Walk_Aim(lane, w);
      }
      walking = 1;
    }
    if (!walking) return whole;
    WaitFrames(1);
    if (tick != NULL && tick()) {
      for (i = 0; i < laneCount; i++)
        if (lanes[i].actor != NULL)
          Walk_Finish(&lanes[i]);
      return 0;
    }
  }
}

s32 Eventforge_WalkRoutes(const struct EventforgeWalk *walks, s32 count) {
  return Eventforge_WalkRoutesWithTick(walks, count, NULL);
}
