/* Hand-authored service: keep the generated map tables intact. */
static void Northroad_TalkHearthkeeper(void) {
    Event_Start();
    Event_SetMessageId(MsgNorthroadHearthKeeperTalk);
    Event_ShowMessageAndWait(ACTOR_FIRST_PLACED, 0);
    Inn_CheckIn(INN_NORTHROAD_REFUGE, ACTOR_FIRST_PLACED);
    Event_End();
}
static const struct Trigger sNorthroadRefugeServiceTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED, CONDITION_ALWAYS, EVENT(Northroad_TalkHearthkeeper) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_FIRST_PLACED, CONDITION_ALWAYS, MSGNO(MsgNorthroadHearthKeeperMind) },
    { TRIGGERS_END },
};
