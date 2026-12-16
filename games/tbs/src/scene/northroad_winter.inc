/* Original Northroad episode: the last dry supplies. Keep the generated tables
 * intact. Static cargo actors are not movable puzzle objects. Both loads must
 * be inspected before the player makes an irreversible distribution choice. */
enum { NORTHROAD_QUARTERMASTER = 8, NORTHROAD_PACKS = 9, NORTHROAD_RESERVE = 10 };
static void Northroad_Say(s32 actor, s32 msg) {
    Event_SetMessageId(msg);
    Event_ShowMessageAndWait(actor, 0);
}
static void Northroad_TalkQuartermaster(void) {
    Event_Start();
    if (GameFlag_Get(FLAG_WEYARD_NORTHROAD_DECIDED)) {
        Northroad_Say(NORTHROAD_QUARTERMASTER, GameFlag_Get(FLAG_WEYARD_NORTHROAD_ROAD_PACKS)
            ? MsgWeyardNorthroadPacksRepeat : MsgWeyardNorthroadReserveRepeat);
    } else if (GameFlag_Get(FLAG_WEYARD_NORTHROAD_PACKS) && GameFlag_Get(FLAG_WEYARD_NORTHROAD_RESERVE)) {
        Northroad_Say(NORTHROAD_QUARTERMASTER, MsgWeyardNorthroadTradeoff);
        Event_SetMessageId(MsgWeyardNorthroadDecision);
        Event_OpenMessage(NORTHROAD_QUARTERMASTER, 0);
        if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
            GameFlag_Set(FLAG_WEYARD_NORTHROAD_ROAD_PACKS);
            GameFlag_Set(FLAG_WEYARD_NORTHROAD_DECIDED);
            Northroad_Say(NORTHROAD_QUARTERMASTER, MsgWeyardNorthroadPacksChosen);
        } else {
            GameFlag_Set(FLAG_WEYARD_NORTHROAD_DECIDED);
            Northroad_Say(NORTHROAD_QUARTERMASTER, MsgWeyardNorthroadReserveChosen);
        }
    } else {
        Northroad_Say(NORTHROAD_QUARTERMASTER, MsgNorthroadQuartermasterTalk);
        Northroad_Say(NORTHROAD_QUARTERMASTER, MsgWeyardNorthroadInventory);
    }
    Event_End();
}
static void Northroad_InspectPacks(void) {
    Event_Start();
    Northroad_Say(ACTOR_PARTY_LEADER, GameFlag_Get(FLAG_WEYARD_NORTHROAD_DECIDED)
        ? MsgWeyardNorthroadSorted : MsgWeyardNorthroadInspectPacks);
    GameFlag_Set(FLAG_WEYARD_NORTHROAD_PACKS);
    Event_End();
}
static void Northroad_InspectReserve(void) {
    Event_Start();
    Northroad_Say(ACTOR_PARTY_LEADER, GameFlag_Get(FLAG_WEYARD_NORTHROAD_DECIDED)
        ? MsgWeyardNorthroadSorted : MsgWeyardNorthroadInspectReserve);
    GameFlag_Set(FLAG_WEYARD_NORTHROAD_RESERVE);
    Event_End();
}
static const struct ActorTemplate sNorthroadWinterActors[] = {
    { SPRITE_MAN_WITH_GLASSES, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(184), 0, PIXELS(120), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), 0, PIXELS(104), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(88), 0, PIXELS(104), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static const struct Trigger sNorthroadWinterTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, NORTHROAD_QUARTERMASTER, CONDITION_ALWAYS, EVENT(Northroad_TalkQuartermaster) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), NORTHROAD_QUARTERMASTER, CONDITION_ALWAYS, MSGNO(MsgNorthroadQuartermasterMind) },
    { TRIGGER_TALK, NORTHROAD_PACKS, CONDITION_ALWAYS, EVENT(Northroad_InspectPacks) },
    { TRIGGER_TALK, NORTHROAD_RESERVE, CONDITION_ALWAYS, EVENT(Northroad_InspectReserve) },
    { TRIGGERS_END },
};
static const struct Trigger sNorthroadWinterExteriorTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3 },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadCaretakerTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadCaretakerMind) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgNorthroadSupplyKeeperTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS), MSGNO(MsgWeyardNorthroadSupplyPacksMind) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED), MSGNO(MsgWeyardNorthroadSupplyReserveMind) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, CONDITION_ALWAYS, MSGNO(MsgNorthroadSupplyKeeperMind) },
    { TRIGGER_TALK, 10, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS), MSGNO(MsgWeyardNorthroadTravelerPacks) },
    { TRIGGER_TALK, 10, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED), MSGNO(MsgWeyardNorthroadTravelerReserve) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, MSGNO(MsgNorthroadTravelerTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 10, CONDITION_ALWAYS, MSGNO(MsgNorthroadTravelerMind) },
    { TRIGGER_TALK, 11, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS), MSGNO(MsgWeyardNorthroadWatcherPacks) },
    { TRIGGER_TALK, 11, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED), MSGNO(MsgWeyardNorthroadWatcherReserve) },
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, MSGNO(MsgNorthroadWatcherTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 11, CONDITION_ALWAYS, MSGNO(MsgNorthroadWatcherMind) },
    { TRIGGER_TALK, 12, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED), MSGNO(MsgWeyardNorthroadResidentWoodTalk) },
    { TRIGGER_TALK, 12, CONDITION_ALWAYS, MSGNO(MsgNorthroadResidentTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 12, CONDITION_ALWAYS, MSGNO(MsgNorthroadResidentMind) },
    { TRIGGERS_END },
};

/* The woodkeeper's delivery is independent of the allocation decision. A
 * player can decline, help later, or return when there is room for the gift. */
static void Northroad_TalkWoodkeeper(void) {
    Event_Start();
    if (GameFlag_Get(FLAG_WEYARD_NORTHROAD_WOOD_REWARDED)) {
        Northroad_Say(ACTOR_FIRST_PLACED, MsgWeyardNorthroadWoodThanks);
    } else if (GameFlag_Get(FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED)) {
        if (PartyInventory_Add(ITEM_NUT) == -1) Northroad_Say(ACTOR_FIRST_PLACED, MsgWeyardNorthroadWoodFull);
        else { GameFlag_Set(FLAG_WEYARD_NORTHROAD_WOOD_REWARDED); Northroad_Say(ACTOR_FIRST_PLACED, MsgWeyardNorthroadWoodReward); }
    } else if (GameFlag_Get(FLAG_WEYARD_NORTHROAD_WOOD_ACCEPTED)) {
        Northroad_Say(ACTOR_FIRST_PLACED, MsgWeyardNorthroadWoodReminder);
    } else {
        Northroad_Say(ACTOR_FIRST_PLACED, MsgWeyardNorthroadWoodRequest);
        Event_SetMessageId(MsgWeyardNorthroadWoodChoice);
        Event_OpenMessage(ACTOR_FIRST_PLACED, 0);
        if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
            GameFlag_Set(FLAG_WEYARD_NORTHROAD_WOOD_ACCEPTED);
            Northroad_Say(ACTOR_FIRST_PLACED, MsgWeyardNorthroadWoodReminder);
        }
    }
    Event_End();
}
static void Northroad_TalkHearthDelivery(void) {
    if (!GameFlag_Get(FLAG_WEYARD_NORTHROAD_WOOD_ACCEPTED) ||
        GameFlag_Get(FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED)) return;
    Event_Start();
    Northroad_Say(ACTOR_FIRST_PLACED, MsgWeyardNorthroadWoodDelivery);
    GameFlag_Set(FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED);
    Event_End();
}
static const struct Trigger sNorthroadHomeDeliveryTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED, CONDITION_ALWAYS, EVENT(Northroad_TalkWoodkeeper) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_FIRST_PLACED, CONDITION_ALWAYS, MSGNO(MsgNorthroadWoodkeeperMind) },
    { TRIGGERS_END },
};
