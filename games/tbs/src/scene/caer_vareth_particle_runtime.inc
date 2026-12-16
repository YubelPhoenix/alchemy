#include "caer_vareth_admission_runtime.inc"
#include "caer_vareth_wind.inc"
#include "caer_vareth_fireflies.inc"
#define AMBIENT_ALLOWED Northroad_CaerAmbientAllowed
#define AMBIENT_CAN_SPAWN Northroad_CaerCanSpawn
#define AMBIENT_WIND() Northroad_CaerWind(AshfallClock_Phase(gSaveBlock.ashfallDayClock))
#include "ashfall_ambient.inc"
/* Scale the local glimmer only; no shared palette/blend ownership.
 * Start small, peak, recede and release. Four six-frame stages. */
static const s32 sCaerFlyScript[]={
    SC_WAIT(CV_FLY_STEP),
    SC_SET(SW_SCALE_X,CV_FLY_PEAK_SCALE),SC_SET(SW_SCALE_Y,CV_FLY_PEAK_SCALE),
    SC_WAIT(CV_FLY_STEP),
    SC_SET(SW_SCALE_X,CV_FLY_DIM_SCALE),SC_SET(SW_SCALE_Y,CV_FLY_DIM_SCALE),
    SC_WAIT(CV_FLY_STEP),
    SC_SET(SW_SCALE_X,CV_FLY_END_SCALE),SC_SET(SW_SCALE_Y,CV_FLY_END_SCALE),
    SC_WAIT(CV_FLY_STEP),SC_RELEASE};
/* Local garden glimmers. The clock controls opportunity density, not gameplay
 * RNG. Native sparkle loop uses a local scale envelope before release. */
static const struct AmbientEmitter sCaerFireflies={
    CV_FLY_X,CV_FLY_Z,8,{-16,0,32},64,64,CV_FLY_SPRITE,CV_FLY_ANIMATION,CV_ADMIT_FIRE_FLY,CV_FLY_MIN_DARKNESS,1,3,1,0,
    CV_FLY_CADENCE_DIM,CV_FLY_CADENCE_DARK,CV_FLY_SCALE,16384,sCaerFlyScript};
static void Northroad_UpdateCaerFireflies(void) { Ambient_Emit(&sCaerFireflies); }

#include "caer_vareth_smoke.inc"
static const s32 sCaerSmokeScript[]={
    SC_WAIT(CV_SMOKE_STEP),
    SC_SET(SW_SCALE_X,CV_SMOKE_PEAK_SCALE),SC_SET(SW_SCALE_Y,CV_SMOKE_PEAK_SCALE),
    SC_WAIT(CV_SMOKE_STEP),
    SC_SET(SW_SCALE_X,CV_SMOKE_DIM_SCALE),SC_SET(SW_SCALE_Y,CV_SMOKE_DIM_SCALE),
    SC_WAIT(CV_SMOKE_STEP),
    SC_SET(SW_SCALE_X,CV_SMOKE_END_SCALE),SC_SET(SW_SCALE_Y,CV_SMOKE_END_SCALE),
    SC_WAIT(CV_SMOKE_STEP),SC_RELEASE};
/* Smoke from the existing stone chimney. Native grey remap is per actor;
 * no shared palette writes, weather blend or gameplay RNG. */
static const struct AmbientEmitter sCaerSmoke={
    CV_SMOKE_X,CV_SMOKE_Z,36,{0,0,0},64,64,CV_SMOKE_SPRITE,CV_SMOKE_ANIMATION,CV_ADMIT_SMOKE,0,0,1,0,1,
    CV_SMOKE_CADENCE,CV_SMOKE_CADENCE,CV_SMOKE_SCALE,32768,sCaerSmokeScript};
static void Northroad_UpdateCaerSmoke(void) { Ambient_Emit(&sCaerSmoke); }

#include "caer_vareth_ripple.inc"
static const s32 sCaerRippleScript[]={SC_WAIT(CV_RIPPLE_LIFETIME),SC_RELEASE};
/* Local fountain surface animation: an ordinary native ripple OBJ, not a
 * shared water renderer or blend effect. Cull by proximity to the fountain. */
static const struct AmbientEmitter sCaerRipple={
    CV_RIPPLE_X,CV_RIPPLE_Z,32,{0,0,0},64,80,CV_RIPPLE_SPRITE,CV_RIPPLE_ANIMATION,CV_ADMIT_RIPPLE,0,AMBIENT_NO_WIND,3,1,0,
    CV_RIPPLE_CADENCE,CV_RIPPLE_CADENCE,CV_RIPPLE_SCALE,0,sCaerRippleScript};
static void Northroad_UpdateCaerRipple(void) { Ambient_Emit(&sCaerRipple); }

#include "caer_vareth_cat.inc"
/* Scene-local domestic life. Use native directional walking poses rather than
 * rotating artwork. The route is entirely on reviewed flat garden grass. */
/* Yield immediately on contact; SC_SYNC alone waits 60 frames and leaves
 * the old target live on refusal. Clear motion before the idle/reverse. */
static s32 Northroad_CaerCatWait(struct Actor *p) {
    if (p->refused) {
        p->targetX=p->targetY=p->targetZ=ACTOR_NO_TARGET;
        p->velocityX=p->velocityY=p->velocityZ=0;
        p->refused=0;
        return 0;
    }
    return p->targetX!=ACTOR_NO_TARGET;
}
static const s32 sCaerCatScript[]={
    SC_SET(SW_SPEED,CV_CAT_SPEED),SC_SET(SW_ACCELERATION,CV_CAT_SPEED),SC_SET(SW_SNAP,1),
    SC_LABEL(1),SC_ANIMATION(CV_CAT_IDLE),SC_WAIT(CV_CAT_PAUSE_WEST),
    SC_SET(SW_FACING,FACING_EAST),SC_ANIMATION(CV_CAT_WALK),
    SC_MOVE(PIXELS(CV_CAT_EAST),0,PIXELS(CV_CAT_Z)),SC_CALL(Northroad_CaerCatWait),
    SC_ANIMATION(CV_CAT_IDLE),SC_WAIT(CV_CAT_PAUSE_EAST),
    SC_SET(SW_FACING,FACING_WEST),SC_ANIMATION(CV_CAT_WALK),
    SC_MOVE(PIXELS(CV_CAT_WEST),0,PIXELS(CV_CAT_Z)),SC_CALL(Northroad_CaerCatWait),
    SC_LOOP(SC_FOREVER,SC_TO(1)),SC_END};
static void Northroad_UpdateCaerCat(void) {
    struct Actor *p;
    s32 i,free=0;
    if (!Northroad_CaerAmbientAllowed() ||
        (gFrameCount & 15)) return;
    for (i=0;i<64;i++) {
        if (!gActors[i].script) free++;
        else if (gActors[i].script==sCaerCatScript) return;
    }
    if (free<CV_CAT_MIN_FREE || !Northroad_CaerCanSpawn(CV_ADMIT_CAT,free)) return;
    /* Do not materialize a solid animal inside Isaac or another actor. */
    for (i=0;i<64;i++) {
        s32 dx,dz,radius;
        if (!gActors[i].script || !(gActors[i].collisionFlags&ACTOR_SOLID)) continue;
        dx=gActors[i].x.part.pixel-CV_CAT_WEST;
        dz=gActors[i].z.part.pixel-CV_CAT_Z;
        radius=gActors[i].radius+CV_CAT_RADIUS;
        if (dx*dx+dz*dz<radius*radius) return;
    }
    p=Actor_Create(CV_CAT_SPRITE,PIXELS(CV_CAT_WEST),0,PIXELS(CV_CAT_Z));
    if (!p) return;
    if (!p->sprite) { Actor_Release(p); return; }
    p->radius=CV_CAT_RADIUS;
    p->collisionFlags=ACTOR_SOLID|ACTOR_BLOCKED_BY_SOLID|ACTOR_NOT_TARGETED;
    p->priorityFlags=ACTOR_PRIORITY_AUTOMATIC;
    p->facing=FACING_EAST;
    Actor_SelectAnimation(p,CV_CAT_IDLE);
    Actor_StartScript(p,sCaerCatScript);
}

#include "caer_vareth_vegetation.inc"
#include "caer_vareth_reactive_vegetation.inc"
/* Local regional wind driver for particle and crown animation; no shared palettes. */
static void Northroad_UpdateCaerWind(void) {
    s32 i,wind;
    if (!Northroad_CaerAmbientAllowed() ||
        (gFrameCount & 3)) return;
    wind=Northroad_CaerWind(AshfallClock_Phase(gSaveBlock.ashfallDayClock));
    Northroad_UpdateCaerVegetation(wind);
    Northroad_UpdateCaerShrubs();
    for (i=0;i<64;i++) {
        if (gActors[i].script==sCaerSmokeScript) gActors[i].velocityX=wind;
        else if (gActors[i].script==sCaerFlyScript) gActors[i].velocityX=wind/2;
    }
}
