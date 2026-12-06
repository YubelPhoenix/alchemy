/* Northroad: generated scene tables (overlay_gen.py). Edit the spec, not this file. */

/* NorthroadWaystation */
static struct SceneEntrance sNorthroadWaystationEntrances[] = {
{ 1, CONDITION_ALWAYS, 216, 0, 392, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 136, 0, 184, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 376, 0, 200, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 120, 0, 360, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadWaystationExits[] = {
SCENE_EXITS(NorthroadWaystation),
SCENE_EXIT(1, WorldMap, WORLD_MAP_FROM_NORTHROAD),
SCENE_EXIT(2, NorthroadRefuge, 1),
SCENE_EXIT(3, NorthroadStorehouse, 1),
SCENE_EXIT(4, NorthroadHome, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadWaystationActors[] = {
    { SPRITE_OLD_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(200), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* Caretaker */
    { SPRITE_STOUT_MAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(376), PIXELS(0), PIXELS(248), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* SupplyKeeper */
    { SPRITE_YOUNG_MAN_IN_BLUE_JACKET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(360), PIXELS(0), PIXELS(328), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* Traveler */
    { SPRITE_OLD_MAN_IN_BLUE_CAP, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(248), PIXELS(0), PIXELS(360), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* Watcher */
    { SPRITE_WOMAN_IN_GREEN_APRON, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(184), PIXELS(0), PIXELS(296), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* Resident */
    { SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(296), PIXELS(0), PIXELS(168), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* HearthFire */
    { SPRITE_TORCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(184), PIXELS(0), PIXELS(168), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* RefugeTorch */
    { SPRITE_TORCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(328), PIXELS(0), PIXELS(168), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* StorehouseTorch */
    { SPRITE_TORCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), PIXELS(0), PIXELS(312), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* HomeTorch */
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadWaystationTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3 },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadCaretakerTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadCaretakerMind) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgNorthroadSupplyKeeperTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, CONDITION_ALWAYS, MSGNO(MsgNorthroadSupplyKeeperMind) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, MSGNO(MsgNorthroadTravelerTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 10, CONDITION_ALWAYS, MSGNO(MsgNorthroadTravelerMind) },
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, MSGNO(MsgNorthroadWatcherTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 11, CONDITION_ALWAYS, MSGNO(MsgNorthroadWatcherMind) },
    { TRIGGER_TALK, 12, CONDITION_ALWAYS, MSGNO(MsgNorthroadResidentTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 12, CONDITION_ALWAYS, MSGNO(MsgNorthroadResidentMind) },
    { TRIGGERS_END },
};

/* NorthroadRefuge */
static struct SceneEntrance sNorthroadRefugeEntrances[] = {
{ 1, CONDITION_ALWAYS, 152, 0, 216, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadRefugeExits[] = {
SCENE_EXITS(NorthroadRefuge),
SCENE_EXIT(1, NorthroadWaystation, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadRefugeActors[] = {
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* HearthKeeper */
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadRefugeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadHearthKeeperTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadHearthKeeperMind) },
    { TRIGGERS_END },
};

/* NorthroadStorehouse */
static struct SceneEntrance sNorthroadStorehouseEntrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadStorehouseExits[] = {
SCENE_EXITS(NorthroadStorehouse),
SCENE_EXIT(1, NorthroadWaystation, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadStorehouseActors[] = {
    { SPRITE_MAN_WITH_GLASSES, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(184), PIXELS(0), PIXELS(120), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* Quartermaster */
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadStorehouseTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadQuartermasterTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadQuartermasterMind) },
    { TRIGGERS_END },
};

/* NorthroadHome */
static struct SceneEntrance sNorthroadHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadHomeExits[] = {
SCENE_EXITS(NorthroadHome),
SCENE_EXIT(1, NorthroadWaystation, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadHomeActors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), PIXELS(0), PIXELS(168), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* Woodkeeper */
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadHomeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadWoodkeeperTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgNorthroadWoodkeeperMind) },
    { TRIGGERS_END },
};

/* NorthroadPortVeylan (scene_gen veylan_first: Map Factory map row 244) */
static struct SceneEntrance sNorthroadPortVeylanEntrances[] = {
{ 1, CONDITION_ALWAYS, 152, 0, 424, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 136, 0, 200, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 312, 0, 216, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadPortVeylanExits[] = {
SCENE_EXITS(NorthroadPortVeylan),
SCENE_EXIT(1, NorthroadVeylanStorehouse, 1),
SCENE_EXIT(2, NorthroadVeylanLodging, 1),
#if ASHFALL_NAVAL_EASTERN
SCENE_EXIT(3, WorldMap, WORLD_MAP_FROM_PORT_VEYLAN),
#endif
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadPortVeylanActors[] = {
    { SPRITE_MAN_IN_BLUE_BANDANA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), PIXELS(0), PIXELS(264), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(360), PIXELS(0), PIXELS(360), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(280), PIXELS(0), PIXELS(312), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadPortVeylanTriggers[] = {
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, EVENT(QuestVeylanRegister_MindReadDockhand) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVeylanRegister_TalkDockhand) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgVeylanFirstDockhand) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanResident) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, IF_FLAG_SET(FLAG_VEYLAN_FAMILY_NOTICE_DELIVERED), MSGNO(MsgVeylanFamilyNoticeThought) },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanWorker) },
#if ASHFALL_NAVAL_EASTERN
    { TRIGGER_STEP, 3, CONDITION_ALWAYS, EVENT(Northroad_LeavePortVeylan) },
#endif
    { TRIGGERS_END },
};

/* NorthroadVeylanStorehouse (scene_gen veylan_first: Map Factory map row 245) */
static struct SceneEntrance sNorthroadVeylanStorehouseEntrances[] = {
{ 1, CONDITION_ALWAYS, 88, 0, 200, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanStorehouseExits[] = {
SCENE_EXITS(NorthroadVeylanStorehouse),
SCENE_EXIT(1, NorthroadPortVeylan, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanStorehouseActors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(136), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanStorehouseTriggers[] = {
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, EVENT(QuestVeylanRegister_MindReadKeeper) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVeylanRegister_TalkKeeper) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgVeylanFirstKeeper) },
    { TRIGGERS_END },
};

/* NorthroadVeylanLodging (scene_gen veylan_lodging: Map Factory map row 246) */
static struct SceneEntrance sNorthroadVeylanLodgingEntrances[] = {
{ 1, CONDITION_ALWAYS, 88, 0, 200, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanLodgingExits[] = {
SCENE_EXITS(NorthroadVeylanLodging),
SCENE_EXIT(1, NorthroadPortVeylan, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanLodgingActors[] = {
    { SPRITE_WOMAN_IN_GREEN_HEADSCARF, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(136), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanLodgingTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanLodging) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgVeylanLodgingThought) },
    { TRIGGERS_END },
};
