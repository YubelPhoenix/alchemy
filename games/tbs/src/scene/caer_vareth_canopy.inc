/* Atmosphereforge canopy: local daylight shade under existing tree. */
static s32 sCaerCanopyPhase;
static void Northroad_UpdateCaerCanopy(void) {
    s32 phase;
    if (!Northroad_CaerAmbientAllowed()) return;
    phase=AshfallClock_Darkness(gSaveBlock.ashfallDayClock);
    phase=phase<2 ? 2 : phase<4 ? 1 : 0;
    if (phase==sCaerCanopyPhase) return;
    MapGrid_CopyCells(80+phase*3,100,3,3,3,5);
    sCaerCanopyPhase=phase;
}
