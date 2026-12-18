/* Atmosphereforge ambient emitters: one small, short-lived native sprite at a time from a fixed spot (chimney smoke,
 * fireflies, a ripple on a pool), described by a table row instead of a function of its own.
 *
 * The including scene defines, before the include:
 *   AMBIENT_ALLOWED()            ordinary exploration owns the field: no menu, message, transition or lag
 *   AMBIENT_CAN_SPAWN(cost, n)   its admission guard; n is the free actor count before this one
 *   AMBIENT_WIND()               16.16 pixels a frame, or 0
 * and calls Ambient_Emit for each row from a frame task. An emitter owns no palette, blend, collision or random number, and
 * releases its sprite through its own script. atmosphere/ambient.py writes rows for a new map. */
#define AMBIENT_NO_WIND 31

struct AmbientEmitter {
    s16 x, z, lift;             /* the spot, in map pixels; lift is the height above ground level 0 */
    s16 spread[3];              /* x offsets taken in turn, so fireflies do not pulse on one pixel */
    s16 north, south;           /* how far away the leader may stand, up and down; 96 left and right */
    u16 sprite;
    u8 animation, cost;         /* cost: the guard's effect class */
    u8 minDarkness;             /* AshfallClock_Darkness: 0 always, 4 late dusk, 6 full night */
    u8 windShift;               /* wind divided by 1 << this; AMBIENT_NO_WIND for none */
    u8 priority, underfoot, grey;
    u16 cadenceDim, cadence;    /* frames between tries, powers of two: at minDarkness, and beyond it */
    s32 scale, rise;
    const s32 *script;
};

static void Ambient_Emit(const struct AmbientEmitter *e) {
    struct Actor *leader, *p;
    unsigned darkness, cadence;
    s32 i, free = 0, dx, dz;
    if (!AMBIENT_ALLOWED()) return;
    darkness = AshfallClock_Darkness(gSaveBlock.ashfallDayClock);
    if (darkness < e->minDarkness) return;
    cadence = darkness == e->minDarkness ? e->cadenceDim : e->cadence;
    if (gFrameCount & (cadence - 1)) return;
    leader = Actor_GetById(ACTOR_PARTY_LEADER);
    if (!leader || leader->paused) return;
    dx = leader->x.part.pixel - e->x;
    dz = leader->z.part.pixel - e->z;
    if (dx < -96 || dx > 96 || dz < -e->north || dz > e->south) return;
    for (i = 0; i < 64; i++) {
        if (!gActors[i].script) free++;
        else if (gActors[i].script == e->script) return;
    }
    if (!AMBIENT_CAN_SPAWN(e->cost, free)) return;
    p = Actor_Create(e->sprite, PIXELS(e->x + e->spread[(gFrameCount / cadence) % 3]), PIXELS(e->lift), PIXELS(e->z));
    if (!p) return;
    if (!p->sprite) { Actor_Release(p); return; }
    p->motionFlags = 0;
    p->collisionFlags = 0;
    p->frozen = 1;
    p->priorityFlags = e->underfoot ? ACTOR_PRIORITY_UNDERFOOT : 0;
    p->scaleX = p->scaleY = e->scale;
    if (e->windShift != AMBIENT_NO_WIND) {
        p->velocityX = AMBIENT_WIND() / (1 << e->windShift);
        p->velocityY = e->rise;
    }
    p->sprite->flags = 0;
    p->sprite->image.priority = e->priority;
    Actor_SelectAnimation(p, e->animation);
    if (e->grey) Actor_SetSpriteColor(p, SPRITE_COLOR_GREY);
    Actor_StartScript(p, e->script);
}
