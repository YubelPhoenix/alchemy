/* Atmosphereforge: wind-driven tree crown, fixed trunk and collision. */
static s32 sCaerVegetationPhase;
static void Northroad_UpdateCaerVegetation(s32 wind) {
    s32 phase;
    phase=wind < -28672 ? 0 : wind < -8192 ? 1 : wind <=8192 ? 2 : wind <=28672 ? 3 : 4;
    if (phase==sCaerVegetationPhase) return;
    MapGrid_CopyCells(80+phase*3,108,3,3,3,41);
    sCaerVegetationPhase=phase;
}
