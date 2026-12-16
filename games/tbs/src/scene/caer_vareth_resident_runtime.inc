#include "caer_vareth_routine.inc"
/* Keep the existing placed NPC, talk ID, sprite and collision target. Only
 * borrow its idle script while ordinary exploration owns the field. */
static const s32 sCaerResidentEast[]={
    SC_SET(SW_SPEED,CV_RESIDENT_SPEED),SC_SET(SW_ACCELERATION,CV_RESIDENT_SPEED),SC_SET(SW_SNAP,1),
    SC_SET(SW_FACING,FACING_EAST),SC_ANIMATION(2),
    SC_MOVE(PIXELS(CV_RESIDENT_DAY),PIXELS(32),PIXELS(CV_RESIDENT_Z)),SC_CALL(Northroad_CaerCatWait),
    SC_ANIMATION(1),SC_END};
static const s32 sCaerResidentWest[]={
    SC_SET(SW_SPEED,CV_RESIDENT_SPEED),SC_SET(SW_ACCELERATION,CV_RESIDENT_SPEED),SC_SET(SW_SNAP,1),
    SC_SET(SW_FACING,FACING_WEST),SC_ANIMATION(2),
    SC_MOVE(PIXELS(CV_RESIDENT_HOME),PIXELS(32),PIXELS(CV_RESIDENT_Z)),SC_CALL(Northroad_CaerCatWait),
    SC_ANIMATION(1),SC_END};
static void Northroad_UpdateCaerResident(void) {
    struct Actor *p,*leader;
    s32 dx,dz,target;
    unsigned phase;
    if (!Northroad_CaerAmbientAllowed() ||
        (gFrameCount & 15)) return;
    p=Actor_GetById(CV_RESIDENT_ID); leader=Actor_GetById(ACTOR_PARTY_LEADER);
    if (!p || !leader || !p->script || p->paused || leader->paused ||
        p->script[p->scriptCursor]!=SC_END || p->targetX!=ACTOR_NO_TARGET ||
        p->z.fixed!=PIXELS(CV_RESIDENT_Z) || p->x.fixed<PIXELS(CV_RESIDENT_HOME) ||
        p->x.fixed>PIXELS(CV_RESIDENT_DAY)) return;
    phase=AshfallClock_Phase(gSaveBlock.ashfallDayClock);
    target=CV_RESIDENT_HOME;
    if (phase>=10800 && phase<64800 && phase%CV_RESIDENT_PERIOD>=CV_RESIDENT_PERIOD/2)
        target=CV_RESIDENT_DAY;
    if (p->x.fixed==PIXELS(target)) return;
    dx=p->x.part.pixel-leader->x.part.pixel; dz=p->z.part.pixel-leader->z.part.pixel;
    if (dx*dx+dz*dz<CV_RESIDENT_CLEARANCE*CV_RESIDENT_CLEARANCE) return;
    p->radius=CV_RESIDENT_RADIUS;
    p->collisionFlags|=ACTOR_SOLID|ACTOR_BLOCKED_BY_SOLID;
    Actor_StartScript(p,target==CV_RESIDENT_DAY?sCaerResidentEast:sCaerResidentWest);
}
