/* Native step dispatcher owns the player control lock. Event_Start/End
 * bracket the event; never manually clear FLAG_FIELD_HANDLING_REQUESTS. */
enum { ACTOR_ALDERWATCH_AJA = ACTOR_FIRST_PLACED + 10 };
struct AlderwatchTile { s32 x, z; };
static const struct AlderwatchTile sAlderwatchApproach[] = {
    { 16, 21 },
    { 16, 22 },
    { 16, 23 },
};
/* Keep the visible southbound departure, but do not hold player control
 * for the full walk to the gate. Entrance 9 keeps Isaac at (264,392);
 * (248,488) is intended to be beyond the field viewport. */
static const struct AlderwatchTile sAlderwatchDeparture[] = {
    { 15, 23 },
    { 15, 30 },
};
static s32 Alderwatch_Center(s32 tile) { return tile * 16 + 8; }
static s32 Alderwatch_AtPixel(s32 id, s32 x, s32 z) {
    struct Actor *a = Actor_Lookup(id);
    if (!a) return 0;
    return a->x.fixed == x * 65536 && a->z.fixed == z * 65536;
}
static s32 Alderwatch_WalkTile(s32 id, struct AlderwatchTile tile) {
    struct Actor *a=Actor_Lookup(id);
    u8 snap;
    if (!a) return 0;
    snap=a->snapToTarget;
    a->snapToTarget=1;
    Actor_WalkToAndWait(id, Alderwatch_Center(tile.x), Alderwatch_Center(tile.z));
    a=Actor_Lookup(id);
    if (!a) return 0;
    a->snapToTarget=snap;
    return Alderwatch_AtPixel(id, Alderwatch_Center(tile.x), Alderwatch_Center(tile.z));
}
/* Isaac is the sole party speaker in the approved 13 pre-battle and
 * 11 aftermath messages. Entrance 9 is reserved for the battle victory. */
#define ALDERWATCH_AFTER_AJA_TEST 9
#define ALDERWATCH_NEAR_AJA_TEST 10
static void Alderwatch_TestPauseNPCs(u8 *paused) {
    s32 i;
    for (i=0; i<10; ++i) {
        struct Actor *npc = Actor_Lookup(ACTOR_FIRST_PLACED+i);
        paused[i] = npc ? npc->paused : 0;
        if (npc) npc->paused=1;
    }
}
static void Alderwatch_TestResumeNPCs(const u8 *paused) {
    s32 i;
    for (i=0; i<10; ++i) {
        struct Actor *npc = Actor_Lookup(ACTOR_FIRST_PLACED+i);
        if (npc) npc->paused=paused[i];
    }
}
static void Alderwatch_TestStopAja(void) {
    struct Actor *a = Actor_Lookup(ACTOR_ALDERWATCH_AJA);
    if (a) {
        Actor_Stop(ACTOR_ALDERWATCH_AJA);
        a->targetX=a->targetY=a->targetZ=ACTOR_NO_TARGET;
        a->velocityX=a->velocityY=a->velocityZ=0;
    }
}
/* Commit destinations only after this event has queued its own formation.
 * A rejected request must restore the approach, not leave Aja stranded at
 * the combat position or override the destination of a different battle. */
static s32 Alderwatch_RequestAjaBattle(void) {
    s16 oldSpecial, oldMusic;
    if (gFieldWork->encounter != 0 || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
        GameFlag_Get(FLAG_LINK_BATTLE)) return 0;
    oldSpecial = gSaveBlock.special;
    oldMusic = gSaveBlock.battleMusic;
    Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_ALDERWATCH_AJA,0);
    if (gFieldWork->encounter != 392) {
        gFieldWork->encounter = 0;
        gSaveBlock.special = oldSpecial;
        gSaveBlock.battleMusic = oldMusic;
        return 0;
    }
    /* The Majesty of Ruin - Aja's approved battle theme. */
    gSaveBlock.battleMusic = MUS_AJA_BATTLE;
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
    Event_SetAfterBattleDestination((s32)&SceneId_Alderwatch,ALDERWATCH_AFTER_AJA_TEST);
    Event_SetDefeatDestination((s32)&SceneId_Alderwatch,1);
    GameFlag_Set(FLAG_ALDERWATCH_AJA_PENDING);
    return 1;
}
static void Alderwatch_TestAjaIntro(s32 subject) {
    u8 paused[10];
    s32 i;
    struct Actor *leader=Actor_Lookup(ACTOR_PARTY_LEADER);
    struct AlderwatchTile center={16,24};
    (void)subject;
    if (GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE) || !leader ||
        !Actor_Lookup(ACTOR_ALDERWATCH_AJA)) return;
    Event_Start();
    Alderwatch_TestPauseNPCs(paused);
    Actor_SetSpeed(ACTOR_ALDERWATCH_AJA, PIXELS(1), PIXELS(1)/4);
    if (leader->z.part.pixel/16 != 24) {
        struct AlderwatchTile approach = {leader->x.part.pixel/16, 24};
        if (!Alderwatch_WalkTile(ACTOR_PARTY_LEADER,approach)) goto interrupted;
    }
    if (!Alderwatch_AtPixel(ACTOR_PARTY_LEADER,264,392) &&
        !Alderwatch_WalkTile(ACTOR_PARTY_LEADER,center)) goto interrupted;
    for (i=0;i<3;++i)
        if (!Alderwatch_WalkTile(ACTOR_ALDERWATCH_AJA,sAlderwatchApproach[i])) goto interrupted;
    Actor_SetAngleToward(ACTOR_PARTY_LEADER,ACTOR_ALDERWATCH_AJA,8);
    Actor_SetAngleToward(ACTOR_ALDERWATCH_AJA,ACTOR_PARTY_LEADER,8);
    /* Isaac is the sole party speaker in the approved Aja encounter. */
    Event_SetMessageId(11316);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11317);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(11318);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11319);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(11329);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11330);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11331);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(11332);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11333);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(11334);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11335);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11336);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(11337);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    if (!Alderwatch_RequestAjaBattle()) goto interrupted;
    goto cleanup;
interrupted:
    Alderwatch_TestStopAja();
    Actor_SetPosition(ACTOR_ALDERWATCH_AJA,PIXELS(264),PIXELS(296));
cleanup:
    Alderwatch_TestResumeNPCs(paused);
    Event_End();
}
static void Alderwatch_TestAjaAftermath(void) {
    u8 paused[10];
    s32 i;
    if (GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE)) return;
    /* SceneManager has already placed the actors. Only the scripted battle's
     * victory destination enters this aftermath; defeat enters at 1.
     * Persist the win independently of actor availability and movement. The
     * flag gates future spawns/triggers, not the already placed actor. */
    GameFlag_Set(FLAG_ALDERWATCH_AJA_INTRO_DONE);
    if (!Actor_Lookup(ACTOR_ALDERWATCH_AJA)) return;
    Event_Start();
    Alderwatch_TestPauseNPCs(paused);
    Actor_SetPosition(ACTOR_ALDERWATCH_AJA,PIXELS(264),PIXELS(376));
    Actor_SetAngleToward(ACTOR_ALDERWATCH_AJA,ACTOR_PARTY_LEADER,0);
    Actor_SetAngleToward(ACTOR_PARTY_LEADER,ACTOR_ALDERWATCH_AJA,0);
    Actor_SetSpeed(ACTOR_ALDERWATCH_AJA,PIXELS(1),PIXELS(1)/4);
    gFieldWork->transition=SCENE_TRANSITION(TRANSITION_BACKDROP_FADE,0);
    Event_StartScreenTransition();
    Event_WaitTransitionFrames();
    Event_SetMessageId(11348);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11349);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(11350);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11351);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(11352);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11353);
    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
    Event_SetMessageId(11354);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Event_SetMessageId(11355);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    /* "Who are you?" and her name: not when they met on the road first. */
    if (!GameFlag_Get(FLAG_WEYARD_AJA_DOCKS_WITNESSED) && !GameFlag_Get(FLAG_WEYARD_AJA_COMMANDER_MET) &&
        !GameFlag_Get(FLAG_WEYARD_AJA_XIAN_BARGAIN) && !GameFlag_Get(FLAG_AJA_XIAN_DUEL_WON) && !GameFlag_Get(FLAG_AJA_KALAY_DUEL_WON)) {
        Event_SetMessageId(11356);
        Event_ShowMessageAndWait(ACTOR_PARTY_LEADER,0);
        Event_SetMessageId(11357);
        Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    }
    Event_SetMessageId(11358);
    Event_ShowMessageAndWait(ACTOR_ALDERWATCH_AJA | SPEAKER_WINDOW_BOTTOM_BAND,0);
    Actor_SetSpeed(ACTOR_ALDERWATCH_AJA,PIXELS(2),PIXELS(1)/2);
    for(i=0;i<(s32)(sizeof(sAlderwatchDeparture)/sizeof(sAlderwatchDeparture[0]));++i)
        if(!Alderwatch_WalkTile(ACTOR_ALDERWATCH_AJA,sAlderwatchDeparture[i])) {
            /* The bounded native walk can fail on a blocked tile. Do not
             * strand a victorious encounter's actor in the active scene. */
            Alderwatch_TestStopAja();
            break;
        }
    Actor_ReleaseById(ACTOR_ALDERWATCH_AJA);
    Alderwatch_TestResumeNPCs(paused);
    Event_End();
}

/* The shared sequence return treats every non-defeat result as a return to
 * afterBattleScene. Do not consume a flee, stale result, save reload or an
 * ordinary entry as Aja's win. SceneManager clears KEEP_PARTY_POSITION only
 * after this initialization callback. Always clear stale pending on reentry. */
static void Alderwatch_ResolveAjaReturn(void) {
    s32 victory = gSaveBlock.entrance == ALDERWATCH_AFTER_AJA_TEST &&
        gSaveBlock.sequenceResult == 1 &&
        !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
        GameFlag_Get(FLAG_ALDERWATCH_AJA_PENDING) &&
        !GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE);
    GameFlag_Clear(FLAG_ALDERWATCH_AJA_PENDING);
    if (victory) Alderwatch_TestAjaAftermath();
}
