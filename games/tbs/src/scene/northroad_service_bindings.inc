/* Only bind the verified original unconditional talk rows.
 * Keep all other generated triggers, including Mind Read and exits. */
static void Northroad_BindLanternTalks(void) {
    struct Trigger *matches[3] = {0, 0, 0};
    struct Trigger *row;
    s32 i;
    static const s16 subjects[3] = {9, 10, 11};
    static const u32 original[3] = {
        MSGNO(MsgNorthroadSupplyKeeperTalk), MSGNO(MsgNorthroadTravelerTalk),
        MSGNO(MsgNorthroadWatcherTalk)
    };
    static const u32 replacement[3] = {
        EVENT(Northroad_TalkSupplyKeeper), EVENT(Northroad_TalkTraveler),
        EVENT(Northroad_TalkWatcher)
    };
    for (row = sNorthroadWaystationTriggers; row->kind != TRIGGERS_END; ++row) {
        if (row->kind != TRIGGER_TALK || row->condition != CONDITION_ALWAYS) continue;
        for (i = 0; i < 3; ++i) {
            if (row->subject != subjects[i]) continue;
            if (matches[i] || (row->value != original[i] && row->value != replacement[i])) return;
            matches[i] = row;
        }
    }
    for (i = 0; i < 3; ++i) if (!matches[i]) return;
    for (i = 0; i < 3; ++i) matches[i]->value = replacement[i];
}
static void Northroad_BindRefugeTalk(void) {
    struct Trigger *row, *match = 0;
    for (row = sNorthroadRefugeTriggers; row->kind != TRIGGERS_END; ++row) {
        if (row->kind != TRIGGER_TALK || row->subject != 8 ||
            row->condition != CONDITION_ALWAYS) continue;
        if (match || (row->value != MSGNO(MsgNorthroadHearthKeeperTalk) &&
                      row->value != EVENT(Northroad_TalkHearthKeeper))) return;
        match = row;
    }
    if (match) match->value = EVENT(Northroad_TalkHearthKeeper);
}
