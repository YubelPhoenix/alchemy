/* Atmosphereforge: two roadside shrubs; local art, no collision changes. */
static unsigned char sCaerShrubPhase[2];
static void Northroad_ResetCaerShrubs(void) {
    sCaerShrubPhase[0]=sCaerShrubPhase[1]=2;
}
static void Northroad_UpdateCaerShrubs(void) {
    static const s16 coords[2][2]={{17,18},{31,32}};
    struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
    s32 i;
    if (!leader || leader->paused) return;
    for (i=0;i<2;i++) {
        s32 x=coords[i][0],z=coords[i][1];
        s32 dx=leader->x.part.pixel-(x*16+24),dz=leader->z.part.pixel-(z*16+28+(i==0?32:0));
        s32 target=2,phase=sCaerShrubPhase[i];
        if (dx>=-22 && dx<=22 && dz>=-8 && dz<=12) {
            if (leader->velocityX>0) target=3;
            else if (leader->velocityX<0) target=0;
        }
        if (phase==target) continue;
        phase+=phase<target?1:-1;
        MapGrid_CopyCells(80+phase*3,112,3,2,x,z+38);
        sCaerShrubPhase[i]=phase;
    }
}
