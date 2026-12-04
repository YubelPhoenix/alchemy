/* Hand-authored service: keep the generated map tables intact. */
static void Northroad_TalkHearthkeeper(void) {
    if (GameFlag_Get(FLAG_WEYARD_NORTHROAD_WOOD_ACCEPTED) &&
        !GameFlag_Get(FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED)) Northroad_TalkHearthDelivery();
    Event_Start();
    Event_SetMessageId(MsgNorthroadHearthKeeperTalk);
    Event_ShowMessageAndWait(ACTOR_FIRST_PLACED, 0);
    Inn_CheckIn(INN_NORTHROAD_REFUGE, ACTOR_FIRST_PLACED);
    Event_End();
}
/* A sheltered guest gives the existing supply allocation a human consequence.
 * Leave both bed approaches, the keeper and the south doorway clear. */
#define NORTHROAD_SHELTERED_GUEST (ACTOR_FIRST_PLACED + 1)
static const struct ActorTemplate sNorthroadRefugeServiceActors[] = {
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(120), 0, PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_IN_GREEN_HEADSCARF, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(200), 0, PIXELS(136), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END },
};
static const struct Trigger sNorthroadRefugeServiceTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED, CONDITION_ALWAYS, EVENT(Northroad_TalkHearthkeeper) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_FIRST_PLACED, CONDITION_ALWAYS, MSGNO(MsgNorthroadHearthKeeperMind) },
    { TRIGGER_TALK, NORTHROAD_SHELTERED_GUEST, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS), MSGNO(MsgWeyardNorthroadGuestPacks) },
    { TRIGGER_TALK, NORTHROAD_SHELTERED_GUEST, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED), MSGNO(MsgWeyardNorthroadGuestReserve) },
    { TRIGGER_TALK, NORTHROAD_SHELTERED_GUEST, CONDITION_ALWAYS, MSGNO(MsgWeyardNorthroadGuestWaiting) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), NORTHROAD_SHELTERED_GUEST, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS), MSGNO(MsgWeyardNorthroadGuestPacksMind) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), NORTHROAD_SHELTERED_GUEST, IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED), MSGNO(MsgWeyardNorthroadGuestReserveMind) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), NORTHROAD_SHELTERED_GUEST, CONDITION_ALWAYS, MSGNO(MsgWeyardNorthroadGuestThought) },
    { TRIGGERS_END },
};
