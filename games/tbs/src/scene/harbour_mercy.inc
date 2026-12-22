/* Harbour Mercy, an island stop west of Varethia: a ward, a trader and an old
 * sailor. Optional; it changes nothing in the story. It shares LowerWorld's
 * overlay. The map is drawn by map_factory/harbour_mercy.py. */
#define HARBOUR_MERCY_X 8128
#define HARBOUR_MERCY_Z 3384
#define HARBOUR_MERCY_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_HarbourMercy)
enum { MERCY_HEALER = ACTOR_FIRST_PLACED, MERCY_TRADER, MERCY_SAILOR, MERCY_CHILD };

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
  } else Mercy_Say(MERCY_SAILOR, MsgMercySailor);
  Event_End();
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
    MERCY_PERSON(SPRITE_WOMAN_IN_BLUE_DRESS, 280, 312, FACING_SOUTH),
    MERCY_PERSON(SPRITE_WOMAN_IN_GREEN_APRON, 104, 232, FACING_SOUTH),
    MERCY_PERSON(SPRITE_OLD_MAN_IN_BLUE_CAP, 56, 136, FACING_WEST),
    MERCY_PERSON(SPRITE_GIRL_WITH_PIGTAILS, 200, 168, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct Trigger sHarbourMercyTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_TALK, MERCY_HEALER, CONDITION_ALWAYS, EVENT(Mercy_TalkHealer)},
    {TRIGGER_TALK, MERCY_TRADER, CONDITION_ALWAYS, EVENT(Mercy_TalkTrader)},
    {TRIGGER_TALK, MERCY_SAILOR, CONDITION_ALWAYS, EVENT(Mercy_TalkSailor)},
    {TRIGGER_TALK, MERCY_CHILD, CONDITION_ALWAYS, MSGNO(MsgMercyChild)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 50, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgMercyDoor))},
    {TRIGGERS_END},
};
