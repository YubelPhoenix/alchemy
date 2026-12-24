/* Harbour Mercy, an island stop west of Varethia: a ward, a trader and an old
 * sailor. Optional; it changes nothing in the story. It shares LowerWorld's
 * overlay. The map is drawn by map_factory/harbour_mercy.py. */
#define HARBOUR_MERCY_X 8128
#define HARBOUR_MERCY_Z 3384
#define HARBOUR_MERCY_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_HarbourMercy)
enum { MERCY_HEALER = ACTOR_FIRST_PLACED, MERCY_TRADER, MERCY_SAILOR, MERCY_CHILD, MERCY_EDDA = ACTOR_MERCY_MOTHER + 1, MERCY_NELL };

static void Mercy_Say(s32 actor, s32 message) {
  Actor_FaceActor(actor, ACTOR_PARTY_LEADER, 4);
  Event_SetMessageId(message);
  Event_ShowMessageAndWait(actor, 0);
}
/* Port Veylan's errands end here: its warning of the shifted shoals, for the
 * old sailor, and afterwards the ward's medicine for its rescue crews. */
static void Mercy_TalkSailor(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_VEYLAN_DISPATCH_ACCEPTED) &&
      !GameFlag_Get(FLAG_VEYLAN_DISPATCH_RECEIVED)) {
    Mercy_Say(MERCY_SAILOR, MsgVeylanDispatchMainland);
    GameFlag_Set(FLAG_VEYLAN_DISPATCH_RECEIVED);
  } else Mercy_Say(MERCY_SAILOR, GameFlag_Get(FLAG_LAMP_MOTHER_TOLD) ? MsgLampSailorAfter : MsgMercySailor);
  Event_End();
}
/* The man from the wreck: he watches the water and ties his knots. */
static void Mercy_TalkWil(void) {
  STORY_CALL(Lamp_TalkToWil, (void))() STORY_CALL_END;
}
static void Mercy_ReadWil(void) {
  Event_Start();
  Event_SetMessageId(GameFlag_Get(FLAG_LAMP_MOTHER_TOLD) ? MsgLampName : MsgLampThought);
  Event_ShowMessageAndWait(ACTOR_MERCY_WIL, 0);
  Event_End();
  if (!GameFlag_Get(FLAG_LAMP_MOTHER_TOLD)) STORY_CALL(Lamp_WilRead, (void))() STORY_CALL_END;
}
static void Mercy_OfferMedicine(void) {
  if (!GameFlag_Get(FLAG_VEYLAN_DISPATCH_REWARDED) ||
      GameFlag_Get(FLAG_VEYLAN_MEDICAL_LOADED)) return;
  Event_SetMessageId(MsgVeylanMedicalMainlandOffer);
  Event_OpenMessage(MERCY_HEALER, 0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
    Mercy_Say(MERCY_HEALER, MsgVeylanMedicalMainlandDecline);
  } else if (PartyInventory_HasSpace() &&
             PartyInventory_GiveItem(ITEM_VIAL, 0) != -1) {
    GameFlag_Set(FLAG_VEYLAN_MEDICAL_LOADED);
    Mercy_Say(MERCY_HEALER, MsgVeylanMedicalMainlandLoaded);
  } else Mercy_Say(MERCY_HEALER, MsgVeylanMedicalMainlandFull);
}
static void Mercy_TalkHealer(void) {
  Event_Start();
  Mercy_OfferMedicine();
  Mercy_Say(MERCY_HEALER, MsgMercyHealer);
  Inn_CheckIn(INN_MOONLIGHT_VILLAGE, MERCY_HEALER); /* the same small flat fee */
  Event_End();
}
static void Mercy_TalkTrader(void) {
  Event_Start();
  Mercy_Say(MERCY_TRADER, MsgMercyTrader);
  Shop_Run(38, MERCY_TRADER); /* voyage supplies, as in Port Veylan */
  Event_End();
}
static const struct SceneEntrance sHarbourMercyEntrances[] = {
    {1, CONDITION_ALWAYS, 248, 0, 344, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const u32 sHarbourMercyExits[] = {
    SCENE_EXITS(HarbourMercy),
    SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_HARBOUR_MERCY)),
    SCENE_EXITS_END,
};
#define MERCY_PERSON(sprite, x, z, facing) \
  {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_PARTY, 0}
static const struct ActorTemplate sHarbourMercyActors[] = {
    MERCY_PERSON(SPRITE_NERETH_BAKER, 280, 312, FACING_SOUTH),
    MERCY_PERSON(SPRITE_NERETH_BRAIDED_WOMAN, 104, 232, FACING_EAST),
    MERCY_PERSON(SPRITE_NERETH_PILGRIM, 56, 136, FACING_WEST),
    {SPRITE_NERETH_BOY, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(200), 0, PIXELS(168), FACING_EAST, TALK_FACING_PARTY, 0},
    {SPRITE_NERETH_YOUNG_MAN, FLAG_LAMP_SON_HOME, MOVEMENT_TYPE_STAND, PIXELS(184), 0, PIXELS(316), FACING_WEST, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_WIDOW, IF_FLAG_SET(FLAG_LAMP_MOTHER_AWAY), MOVEMENT_TYPE_STAND, PIXELS(184), 0, PIXELS(294), FACING_SOUTH, TALK_FACING_KEEP, 0},
    MERCY_PERSON(SPRITE_NERETH_EDDA, 200, 252, FACING_SOUTH),
    MERCY_PERSON(SPRITE_NERETH_NELL, 222, 264, FACING_WEST),
    {ACTOR_GARET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0},
    {ACTOR_IVAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0},
    {ACTOR_MIA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
static const struct Trigger sHarbourMercyTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_TALK, MERCY_HEALER, CONDITION_ALWAYS, EVENT(Mercy_TalkHealer)},
    {TRIGGER_TALK, MERCY_TRADER, CONDITION_ALWAYS, EVENT(Mercy_TalkTrader)},
    {TRIGGER_TALK, MERCY_SAILOR, CONDITION_ALWAYS, EVENT(Mercy_TalkSailor)},
    {TRIGGER_TALK, ACTOR_MERCY_WIL, CONDITION_ALWAYS, EVENT(Mercy_TalkWil)},
    {TRIGGER_TALK, ACTOR_MERCY_MOTHER, CONDITION_ALWAYS, EVENT(Mercy_TalkWil)},
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_MERCY_WIL, CONDITION_ALWAYS, EVENT(Mercy_ReadWil)},
    /* From Tilly's cellar (salt_vein.inc). */
    {TRIGGER_TALK, MERCY_EDDA, FLAG_SALT_TOLD, MSGNO(MsgSaltEddaBefore)}, {TRIGGER_TALK, MERCY_EDDA, IF_FLAG_SET(FLAG_SALT_TOLD), MSGNO(MsgSaltEddaAfter)},
    {TRIGGER_TALK, MERCY_NELL, FLAG_SALT_TOLD, MSGNO(MsgSaltNellBefore)}, {TRIGGER_TALK, MERCY_NELL, IF_FLAG_SET(FLAG_SALT_TOLD), MSGNO(MsgSaltNellPlate)},
    {TRIGGER_TALK, MERCY_CHILD, CONDITION_ALWAYS, MSGNO(MsgMercyChild)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 50, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgMercyDoor))},
    {TRIGGERS_END},
};
