/* Northroad services: no changes to the editor-owned actor or map tables. */
extern void Inn_PlaySleep(s32 roomPrice);
static void Northroad_Say(s32 actor, s32 msg) {
    Event_SetMessageId(msg);
    Event_ShowMessageAndWait(actor, 0);
}
static s32 Northroad_Offer(s32 actor, s32 msg) {
    Event_SetMessageId(msg);
    Event_OpenMessage(actor, 0);
    return Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0;
}
static void Northroad_TalkSupplyKeeper(s32 actor) {
    Event_Start();
    Northroad_Say(actor, MsgNorthroadSupplyKeeperTalk);
    if (GameFlag_Get(FLAG_NORTHROAD_LANTERN_DELIVERED)) {
        Northroad_Say(actor, MsgNorthroadLanternFinished);
    } else if (GameFlag_Get(FLAG_NORTHROAD_LANTERN_ACCEPTED)) {
        Northroad_Say(actor, MsgNorthroadLanternReminder);
    } else {
        Northroad_Say(actor, MsgNorthroadLanternOffer);
        if (Northroad_Offer(actor, MsgNorthroadLanternChoice)) {
            GameFlag_Set(FLAG_NORTHROAD_LANTERN_ACCEPTED);
            Northroad_Say(actor, MsgNorthroadLanternAccepted);
        } else {
            Northroad_Say(actor, MsgNorthroadLanternDeclined);
        }
    }
    Event_End();
}
static void Northroad_TalkWatcher(s32 actor) {
    Event_Start();
    Northroad_Say(actor, MsgNorthroadWatcherTalk);
    if (GameFlag_Get(FLAG_NORTHROAD_LANTERN_DELIVERED)) {
        Northroad_Say(actor, MsgNorthroadLanternWatcherRepeat);
    } else if (GameFlag_Get(FLAG_NORTHROAD_LANTERN_ACCEPTED)) {
        Northroad_Say(actor, MsgNorthroadLanternDelivery);
        GameFlag_Set(FLAG_NORTHROAD_LANTERN_DELIVERED);
    }
    Event_End();
}
static void Northroad_TalkTraveler(s32 actor) {
    Event_Start();
    Northroad_Say(actor, MsgNorthroadTravelerTalk);
    if (GameFlag_Get(FLAG_NORTHROAD_LANTERN_DELIVERED))
        Northroad_Say(actor, MsgNorthroadLanternTraveler);
    Event_End();
}
static void Northroad_TalkHearthKeeper(s32 actor) {
    Event_Start();
    Northroad_Say(actor, MsgNorthroadHearthKeeperTalk);
    Northroad_Say(actor, MsgNorthroadRefugeOffer);
    if (Northroad_Offer(actor, MsgNorthroadRefugeChoice)) {
        Inn_PlaySleep(0);
        Northroad_Say(actor, MsgNorthroadRefugeRested);
    } else {
        Northroad_Say(actor, MsgNorthroadRefugeDeclined);
    }
    Event_End();
}
