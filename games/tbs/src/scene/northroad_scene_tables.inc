/* Northroad: generated scene tables (overlay_gen.py). Edit the spec, not this file. */

/* NorthroadWaystation */
static struct SceneEntrance sNorthroadWaystationEntrances[] = {
{ 1, CONDITION_ALWAYS, 280, 0, 456, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 264, 32, 200, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 440, 0, 216, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 392, 0, 424, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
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
    { SPRITE_NERETH_GRANDMOTHER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(296), PIXELS(0), PIXELS(200), FACING_SOUTHEAST, TALK_FACING_PARTY, 0 }, /* Caretaker */
    { SPRITE_NERETH_COOK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(408), PIXELS(0), PIXELS(232), FACING_EAST, TALK_FACING_PARTY, 0 }, /* SupplyKeeper */
    { SPRITE_NERETH_TRAVELER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(344), PIXELS(0), PIXELS(312), FACING_WEST, TALK_FACING_PARTY, 0 }, /* Traveler */
    { SPRITE_NERETH_PILGRIM, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(216), PIXELS(0), PIXELS(440), FACING_EAST, TALK_FACING_PARTY, 0 }, /* Watcher */
    { SPRITE_NERETH_BRAIDED_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(344), PIXELS(0), PIXELS(408), FACING_EAST, TALK_FACING_PARTY, 0 }, /* Resident */
    { SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(312), PIXELS(0), PIXELS(312), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* HearthFire */
    { SPRITE_TORCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(232), PIXELS(0), PIXELS(200), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* RefugeTorch */
    { SPRITE_TORCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(424), PIXELS(0), PIXELS(216), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* StorehouseTorch */
    { SPRITE_TORCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(360), PIXELS(0), PIXELS(408), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* HomeTorch */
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
{ 1, CONDITION_ALWAYS, 176, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadRefugeExits[] = {
SCENE_EXITS(NorthroadRefuge),
SCENE_EXIT(1, NorthroadWaystation, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadRefugeActors[] = {
    { SPRITE_NERETH_BAKER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(120), PIXELS(0), PIXELS(88), FACING_WEST, TALK_FACING_PARTY, 0 }, /* HearthKeeper */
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
{ 1, CONDITION_ALWAYS, 144, 0, 344, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadStorehouseExits[] = {
SCENE_EXITS(NorthroadStorehouse),
SCENE_EXIT(1, NorthroadWaystation, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadStorehouseActors[] = {
    { SPRITE_NERETH_CLERK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(264), FACING_SOUTH, TALK_FACING_PARTY, 0 }, /* Quartermaster */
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
{ 1, CONDITION_ALWAYS, 160, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadHomeExits[] = {
SCENE_EXITS(NorthroadHome),
SCENE_EXIT(1, NorthroadWaystation, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadHomeActors[] = {
    { SPRITE_NERETH_GRANDFATHER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(168), PIXELS(0), PIXELS(152), FACING_WEST, TALK_FACING_PARTY, 0 }, /* Woodkeeper */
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
{ 1, CONDITION_ALWAYS, 376, 0, 640, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 310, 0, 348, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 519, 0, 554, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 183, 0, 489, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 5, CONDITION_ALWAYS, 502, 0, 361, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 6, CONDITION_ALWAYS, 616, 0, 252, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadPortVeylanExits[] = {
SCENE_EXITS(NorthroadPortVeylan),
SCENE_EXIT(1, NorthroadVeylanStorehouse, 1),
SCENE_EXIT(2, NorthroadVeylanLodging, 1),
#if ASHFALL_NAVAL_EASTERN
SCENE_EXIT(3, WorldMap, WORLD_MAP_FROM_LALIVERO_EAST),
#endif
SCENE_EXIT(4, NorthroadVeylanNetmaker, 1),
SCENE_EXIT(5, NorthroadVeylanQuayHome, 1),
SCENE_EXIT(6, NorthroadVeylanPilotHome, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadPortVeylanActors[] = {
    { SPRITE_NERETH_SAILOR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(376), PIXELS(0), PIXELS(200), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_RED_HAIRED_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(408), PIXELS(0), PIXELS(440), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_PORTER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(616), PIXELS(0), PIXELS(568), FACING_NORTH, TALK_FACING_PARTY, 0 },
#if ASHFALL_NAVAL_EASTERN
    { SPRITE_NERETH_RIGGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(408), PIXELS(0), PIXELS(104), FACING_NORTH, TALK_FACING_PARTY, 0 },
#endif
    { SPRITE_MOONLIGHT_BURGUNDY, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), MOVEMENT_TYPE_STAND, PIXELS(568), PIXELS(0), PIXELS(184), FACING_NORTHWEST, TALK_FACING_PARTY, 0 },
    /* Actor 13 stands empty, so that those after it keep their numbers: nobody is here before the door has been seen. */
    { SPRITE_MAN_WITH_PICKAXE, FLAG_NERETH_DOOR_SEEN, MOVEMENT_TYPE_STAND, PIXELS(408), PIXELS(0), PIXELS(568), FACING_WEST, TALK_FACING_PARTY, 0 },
    /* Wren, who has never seen the sun; actor 14 (Garet, src/field/story_scenes.c). */
    { SPRITE_NERETH_GIRL, IF_FLAG_SET(FLAG_NERETH_DOOR_SEEN), MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(472), FACING_NORTH, TALK_FACING_PARTY, 0 },
    /* Pell, back at his forge; actor 15. */
    { SPRITE_NERETH_PELL, IF_FLAG_SET(FLAG_GRAIN_AGREED), MOVEMENT_TYPE_STAND, PIXELS(216), PIXELS(0), PIXELS(582), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadPortVeylanTriggers[] = {
    /* One talk entry: rigging delegates to medical, dispatch, signal,
     * register, then the ordinary dockhand greeting. */
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVeylanRescueRigging_TalkDockhand) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, EVENT(QuestVeylanRegister_MindReadDockhand) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 20, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgVeylanMemorial)) },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 21, FLAG_GRAIN_AGREED, FIND_MESSAGE(MSGNO(MsgVeylanSmithy)) },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 21, IF_FLAG_SET(FLAG_GRAIN_AGREED), FIND_MESSAGE(MSGNO(MsgVeylanSmithyOpen)) },
    { TRIGGER_TALK, 15, CONDITION_ALWAYS, EVENT(Northroad_TalkPell) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 15, CONDITION_ALWAYS, MSGNO(MsgPellForgeMind) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanResident) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, IF_FLAG_SET(FLAG_VEYLAN_FAMILY_NOTICE_DELIVERED), MSGNO(MsgVeylanFamilyNoticeThought) },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanWorker) },
#if ASHFALL_NAVAL_EASTERN
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanBerth) },
    { TRIGGER_STEP, 3, CONDITION_ALWAYS, EVENT(Northroad_LeavePortVeylan) },
#endif
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5 },
    { TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6 },
    { TRIGGER_TALK, 14, CONDITION_ALWAYS, EVENT(Garet_TalkToWren) },
    { TRIGGER_TALK, ACTOR_VEYLAN_BURGUNDY, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), EVENT(Northroad_TalkBurgundyAtVeylan) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_VEYLAN_BURGUNDY, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), MSGNO(MsgMoonlightVeylanVisitorMind) },
    { TRIGGERS_END },
};

/* NorthroadVeylanStorehouse (scene_gen veylan_first: Map Factory map row 245) */
static struct SceneEntrance sNorthroadVeylanStorehouseEntrances[] = {
{ 1, CONDITION_ALWAYS, 122, 0, 163, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanStorehouseExits[] = {
SCENE_EXITS(NorthroadVeylanStorehouse),
SCENE_EXIT(1, NorthroadPortVeylan, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanStorehouseActors[] = {
    { SPRITE_NERETH_CLERK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanStorehouseTriggers[] = {
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, EVENT(QuestVeylanRegister_MindReadKeeper) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanRegionalLead) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgVeylanFirstKeeper) },
    { TRIGGERS_END },
};

/* NorthroadVeylanLodging (scene_gen veylan_lodging: Map Factory map row 246) */
static struct SceneEntrance sNorthroadVeylanLodgingEntrances[] = {
{ 1, CONDITION_ALWAYS, 117, 0, 165, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanLodgingExits[] = {
SCENE_EXITS(NorthroadVeylanLodging),
SCENE_EXIT(1, NorthroadPortVeylan, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanLodgingActors[] = {
    { SPRITE_NERETH_BRAIDED_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(152), PIXELS(0), PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanLodgingTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanLodging) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgVeylanLodgingThought) },
    { TRIGGERS_END },
};

/* NorthroadVeylanNetmaker (scene_gen veylan_residential: Map Factory map row 248) */
static struct SceneEntrance sNorthroadVeylanNetmakerEntrances[] = {
{ 1, CONDITION_ALWAYS, 134, 0, 134, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanNetmakerExits[] = {
SCENE_EXITS(NorthroadVeylanNetmaker),
SCENE_EXIT(1, NorthroadPortVeylan, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanNetmakerActors[] = {
    { SPRITE_NERETH_PILGRIM, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanNetmakerTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 20, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgVeylanNetStore)) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanNetmaker) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialNetmakerThought) },
    { TRIGGERS_END },
};

/* NorthroadVeylanQuayHome (scene_gen veylan_residential: Map Factory map row 249) */
static struct SceneEntrance sNorthroadVeylanQuayHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 121, 0, 165, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanQuayHomeExits[] = {
SCENE_EXITS(NorthroadVeylanQuayHome),
SCENE_EXIT(1, NorthroadPortVeylan, 5),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanQuayHomeActors[] = {
    { SPRITE_NERETH_WIDOW, FLAG_LAMP_MOTHER_AWAY, MOVEMENT_TYPE_STAND, PIXELS(88), PIXELS(0), PIXELS(104), FACING_NORTHEAST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_YOUNG_MAN, IF_FLAG_SET(FLAG_LAMP_SON_HOME), MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(136), FACING_WEST, TALK_FACING_PARTY, 0 },
    { ACTOR_GARET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { ACTOR_IVAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { ACTOR_MIA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanQuayHomeTriggers[] = {
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgLampKnotsHome) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, IF_FLAG_SET(FLAG_LAMP_MOTHER_TOLD), MSGNO(MsgLampMotherMind) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanQuayHome) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialQuayHomeThought) },
    { TRIGGERS_END },
};

/* NorthroadVeylanPilotHome (scene_gen veylan_residential: Map Factory map row 250) */
static struct SceneEntrance sNorthroadVeylanPilotHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 173, 0, 193, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 134, 0, 472, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 102, 0, 165, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 799, 0, 313, FACING_WEST, 0, -1, -1, -1, -1, 0 },
{ 5, CONDITION_ALWAYS, 278, 0, 121, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 6, CONDITION_ALWAYS, 720, 0, 88, FACING_EAST, 0, -1, -1, -1, -1, 0 },
{ 7, CONDITION_ALWAYS, 719, 0, 335, FACING_EAST, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanPilotHomeExits[] = {
SCENE_EXITS(NorthroadVeylanPilotHome),
SCENE_EXIT(1, NorthroadPortVeylan, 6),
SCENE_EXIT(2, NorthroadVeylanPilotHome, 2),
SCENE_EXIT(3, NorthroadVeylanPilotHome, 3),
SCENE_EXIT(4, NorthroadVeylanPilotHome, 4),
SCENE_EXIT(5, NorthroadVeylanPilotHome, 5),
SCENE_EXIT(6, NorthroadVeylanPilotHome, 6),
SCENE_EXIT(7, NorthroadVeylanPilotHome, 7),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanPilotHomeActors[] = {
    { SPRITE_NERETH_GRANDFATHER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(760), PIXELS(0), PIXELS(120), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanPilotHomeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3 },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5 },
    { TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6 },
    { TRIGGER_EXIT, 7, CONDITION_ALWAYS, 7 },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 20, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgVeylanLookout)) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanPilot) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, IF_FLAG_SET(FLAG_VEYLAN_PILOT_SUPPLY_RESERVED), MSGNO(MsgVeylanPilotSupplyThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialPilotHomeThought) },
    { TRIGGERS_END },
};

/* NorthroadEldermere (scene_gen eldermere: Map Factory map row 273) */
static struct SceneEntrance sNorthroadEldermereEntrances[] = {
{ 1, CONDITION_ALWAYS, 24, 0, 488, FACING_EAST, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 152, 32, 280, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 264, 32, 296, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 408, 32, 264, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 5, CONDITION_ALWAYS, 264, 0, 456, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 6, CONDITION_ALWAYS, 408, 0, 472, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 7, CONDITION_ALWAYS, 600, 0, 456, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ ELDERMERE_FROM_HUNT, CONDITION_ALWAYS, 176, 0, 504, FACING_EAST, 0, -1, -1, -1, -1, 0 }, /* after Wheelback */
{ SCENE_TABLE_END },
};
static u32 sNorthroadEldermereExits[] = {
SCENE_EXITS(NorthroadEldermere),
SCENE_EXIT(2, NorthroadEldermereIn01, 1),
SCENE_EXIT(3, NorthroadEldermereIn02, 1),
SCENE_EXIT(4, NorthroadEldermereIn03, 1),
SCENE_EXIT(5, NorthroadEldermereIn04, 1),
SCENE_EXIT(6, NorthroadEldermereIn05, 1),
SCENE_EXIT(7, NorthroadEldermereIn06, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadEldermereActors[] = {
    { SPRITE_NERETH_GRANDFATHER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_CLOSE, PIXELS(536), PIXELS(0), PIXELS(264), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_SEAMSTRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), PIXELS(0), PIXELS(264), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_MILLER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(296), PIXELS(0), PIXELS(504), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_BRAIDED_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(56), PIXELS(0), PIXELS(504), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_CLERK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(472), PIXELS(0), PIXELS(488), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_FARM_BOY, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(536), PIXELS(0), PIXELS(488), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_GRAIN_CART, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(-64), PIXELS(0), PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0 }, /* set down by Hunt_EnterEldermere */
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadEldermereTriggers[] = {
    { TRIGGER_TALK, ACTOR_ELDERMERE_CART, CONDITION_ALWAYS, EVENT(Northroad_HuntWheelback) },
    { TRIGGER_TALK, 12, CONDITION_ALWAYS, EVENT(QuestEldermereLevy_TalkClerk) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, EVENT(QuestEldermereLevy_TalkMiller) },
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, EVENT(Northroad_TalkEldermerePetitioner) },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3 },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5 },
    { TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6 },
    { TRIGGER_EXIT, 7, CONDITION_ALWAYS, 7 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereResidential0) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereResidential1) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereCommercial2) },
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereCommercial3) },
    { TRIGGER_TALK, 12, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereMaritime4) },
    { TRIGGER_TALK, 13, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereMaritime5) },
    { TRIGGERS_END },
};

/* NorthroadEldermereIn01 (scene_gen eldermere: Map Factory map row 274) */
static struct SceneEntrance sNorthroadEldermereIn01Entrances[] = {
{ 1, CONDITION_ALWAYS, 128, 0, 174, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadEldermereIn01Exits[] = {
SCENE_EXITS(NorthroadEldermereIn01),
SCENE_EXIT(1, NorthroadEldermere, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadEldermereIn01Actors[] = {
    { SPRITE_NERETH_GRANDMOTHER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(88), PIXELS(0), PIXELS(88), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadEldermereIn01Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereIn01) },
    { TRIGGERS_END },
};

/* NorthroadEldermereIn02 (scene_gen eldermere: Map Factory map row 275) */
static struct SceneEntrance sNorthroadEldermereIn02Entrances[] = {
{ 1, CONDITION_ALWAYS, 80, 0, 212, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadEldermereIn02Exits[] = {
SCENE_EXITS(NorthroadEldermereIn02),
SCENE_EXIT(1, NorthroadEldermere, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadEldermereIn02Actors[] = {
    { SPRITE_NERETH_WEAVER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(128), PIXELS(0), PIXELS(72), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadEldermereIn02Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereIn02) },
    { TRIGGERS_END },
};

/* NorthroadEldermereIn03 (scene_gen eldermere: Map Factory map row 276) */
static struct SceneEntrance sNorthroadEldermereIn03Entrances[] = {
{ 1, CONDITION_ALWAYS, 128, 0, 164, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadEldermereIn03Exits[] = {
SCENE_EXITS(NorthroadEldermereIn03),
SCENE_EXIT(1, NorthroadEldermere, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadEldermereIn03Actors[] = {
    { SPRITE_NERETH_RED_HAIRED_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(104), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadEldermereIn03Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereIn03) },
    { TRIGGERS_END },
};

/* NorthroadEldermereIn04 (scene_gen eldermere: Map Factory map row 277) */
static struct SceneEntrance sNorthroadEldermereIn04Entrances[] = {
{ 1, CONDITION_ALWAYS, 168, 0, 258, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadEldermereIn04Exits[] = {
SCENE_EXITS(NorthroadEldermereIn04),
SCENE_EXIT(1, NorthroadEldermere, 5),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadEldermereIn04Actors[] = {
    { SPRITE_NERETH_PORTER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(248), PIXELS(0), PIXELS(110), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadEldermereIn04Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 20, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgEldermereGuests)) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkEldermereInn) },
    { TRIGGERS_END },
};

/* NorthroadEldermereIn05 (scene_gen eldermere: Map Factory map row 278) */
static struct SceneEntrance sNorthroadEldermereIn05Entrances[] = {
{ 1, CONDITION_ALWAYS, 190, 0, 148, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadEldermereIn05Exits[] = {
SCENE_EXITS(NorthroadEldermereIn05),
SCENE_EXIT(1, NorthroadEldermere, 6),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadEldermereIn05Actors[] = {
    { SPRITE_NERETH_COOK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(216), PIXELS(0), PIXELS(92), FACING_SOUTH, TALK_FACING_PARTY_AND_BACK, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadEldermereIn05Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 20, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgEldermereSeed)) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkEldermereShop) },
    { TRIGGERS_END },
};

/* NorthroadEldermereIn06 (scene_gen eldermere: Map Factory map row 279) */
static struct SceneEntrance sNorthroadEldermereIn06Entrances[] = {
{ 1, CONDITION_ALWAYS, 96, 0, 212, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadEldermereIn06Exits[] = {
SCENE_EXITS(NorthroadEldermereIn06),
SCENE_EXIT(1, NorthroadEldermere, 7),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadEldermereIn06Actors[] = {
    { SPRITE_NERETH_PILGRIM, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(120), PIXELS(0), PIXELS(104), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadEldermereIn06Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 20, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgEldermereCellar)) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgEldermereEldermereIn06) },
    { TRIGGERS_END },
};

/* NorthroadCaerVareth (scene_gen caer_vareth: Map Factory map row 280) */
static struct SceneEntrance sNorthroadCaerVarethEntrances[] = {
{ 1, CONDITION_ALWAYS, 400, 0, 576, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 104, 32, 360, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 248, 32, 360, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 472, 32, 360, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 5, CONDITION_ALWAYS, 584, 32, 360, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 6, CONDITION_ALWAYS, 744, 32, 328, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 7, CONDITION_ALWAYS, 104, 0, 552, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 8, CONDITION_ALWAYS, 248, 0, 536, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 9, CONDITION_ALWAYS, 472, 0, 552, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 10, CONDITION_ALWAYS, 744, 0, 520, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ CAER_FROM_FORGE, CONDITION_ALWAYS, 584, 0, 552, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ CAER_FROM_VEYRA, CONDITION_ALWAYS, 472, 0, 584, FACING_NORTH, 0, -1, -1, -1, -1, 0 }, /* after her fight */
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethExits[] = {
SCENE_EXITS(NorthroadCaerVareth),
SCENE_EXIT(2, NorthroadCaerVarethIn01, 1),
SCENE_EXIT(3, NorthroadCaerVarethIn02, 1),
SCENE_EXIT(4, NorthroadCaerVarethIn03, 1),
SCENE_EXIT(5, NorthroadCaerVarethIn04, 1),
SCENE_EXIT(6, NorthroadCaerVarethIn05, 1),
SCENE_EXIT(7, NorthroadCaerVarethIn06, 1),
SCENE_EXIT(8, NorthroadCaerVarethIn07, 1),
SCENE_EXIT(9, NorthroadCaerVarethIn08, 1),
SCENE_EXIT(10, NorthroadCaerVarethIn09, 1),
SCENE_EXIT(11, NorthroadCaerVarethForge, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethActors[] = {
    { SPRITE_NERETH_MILLER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), PIXELS(0), PIXELS(344), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_BAKER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(728), PIXELS(0), PIXELS(344), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_CLERK, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(424), PIXELS(0), PIXELS(344), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_GRANDMOTHER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(312), PIXELS(0), PIXELS(344), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_PORTER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(568), PIXELS(0), PIXELS(568), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_TRAVELER, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(456), PIXELS(0), PIXELS(568), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_SAILOR, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(216), PIXELS(0), PIXELS(568), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_RED_HAIRED_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(360), PIXELS(0), PIXELS(568), FACING_NORTHEAST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_PILGRIM, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(120), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_BRAIDED_WOMAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), PIXELS(0), PIXELS(152), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_BARD, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER, PIXELS(552), PIXELS(0), PIXELS(152), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_COOK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(680), PIXELS(0), PIXELS(120), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    /* Orrin's daughter, by the hearing house (story_scenes.c). */
    { SPRITE_NERETH_MAIDEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(430), PIXELS(0), PIXELS(530), FACING_EAST, TALK_FACING_PARTY, 0 },
    /* Veyra, a guard and the cart: set down by Veyra_Enter (story_scenes.c). */
    { SPRITE_VEYRA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(-64), PIXELS(0), PIXELS(-64), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_GUARD, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(-64), PIXELS(0), PIXELS(-64), FACING_EAST, TALK_FACING_KEEP, 0 },
    { SPRITE_FLOUR_SACKS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(-64), PIXELS(0), PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    /* The hunts' board, Odda and the carter (story_hunts.inc). */
    { SPRITE_ALDERWATCH_SIGN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(304), PIXELS(0), PIXELS(612), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_NERETH_ODDA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(336), PIXELS(0), PIXELS(616), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_CARTER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(272), PIXELS(0), PIXELS(620), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_RUNA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(324), PIXELS(0), PIXELS(512), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethTriggers[] = {
    { TRIGGER_TALK, ACTOR_CAER_NOTICE, CONDITION_ALWAYS, EVENT(Hunt_Notice) },
    { TRIGGER_TALK, ACTOR_CAER_ODDA, CONDITION_ALWAYS, EVENT(Hunt_Odda) },
    { TRIGGER_TALK, ACTOR_CAER_CARTER, CONDITION_ALWAYS, EVENT(Hunt_Carter) },
    { TRIGGER_TALK, ACTOR_CAER_RUNA, CONDITION_ALWAYS, EVENT(Runa_Talk) },
    { TRIGGER_TALK, ACTOR_CAER_NELL, CONDITION_ALWAYS, EVENT(Nell_Talk) },
    { TRIGGER_TALK, ACTOR_CAER_VEYRA, CONDITION_ALWAYS, EVENT(Northroad_VeyraTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_CAER_VEYRA, IF_FLAG_SET(FLAG_VEYRA_WON), MSGNO(MsgVeyraMind) },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3 },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5 },
    { TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6 },
    { TRIGGER_EXIT, 7, CONDITION_ALWAYS, 7 },
    { TRIGGER_EXIT, 8, CONDITION_ALWAYS, 8 },
    { TRIGGER_EXIT, 9, CONDITION_ALWAYS, 9 },
    { TRIGGER_EXIT, 10, CONDITION_ALWAYS, 10 },
    { TRIGGER_EXIT, 11, CONDITION_ALWAYS, 11 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethResidential0) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethResidential1) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethResidential2) },
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethResidential3) },
    { TRIGGER_TALK, 12, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethCommercial4) },
    { TRIGGER_TALK, 13, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethCommercial5) },
    { TRIGGER_TALK, 14, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethCommercial6) },
    { TRIGGER_TALK, 15, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethCommercial7) },
    { TRIGGER_TALK, 16, CONDITION_ALWAYS, EVENT(Northroad_CaerVarethSquareExchange) },
    { TRIGGER_TALK, 17, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethMaritime9) },
    { TRIGGER_TALK, 18, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethMaritime10) },
    { TRIGGER_TALK, 19, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethMaritime11) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn01 (scene_gen caer_vareth: Map Factory map row 281) */
static struct SceneEntrance sNorthroadCaerVarethIn01Entrances[] = {
{ 1, CONDITION_ALWAYS, 88, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn01Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn01),
SCENE_EXIT(1, NorthroadCaerVareth, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn01Actors[] = {
    { SPRITE_NERETH_WIDOW, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(136), PIXELS(0), PIXELS(92), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn01Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethIn01) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn02 (scene_gen caer_vareth: Map Factory map row 282) */
static struct SceneEntrance sNorthroadCaerVarethIn02Entrances[] = {
{ 1, CONDITION_ALWAYS, 104, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn02Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn02),
SCENE_EXIT(1, NorthroadCaerVareth, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn02Actors[] = {
    { SPRITE_NERETH_GRANDMOTHER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(104), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn02Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethIn02) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn03 (scene_gen caer_vareth: Map Factory map row 283) */
static struct SceneEntrance sNorthroadCaerVarethIn03Entrances[] = {
{ 1, CONDITION_ALWAYS, 152, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn03Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn03),
SCENE_EXIT(1, NorthroadCaerVareth, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn03Actors[] = {
    { SPRITE_NERETH_LADY, FLAG_CAER_TESTIMONY_ATTENDING, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(120), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn03Triggers[] = {
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestCaerTestimony_TalkHome) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVarethiaReturn_TalkMother) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethIn03) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn04 (scene_gen caer_vareth: Map Factory map row 284) */
static struct SceneEntrance sNorthroadCaerVarethIn04Entrances[] = {
{ 1, CONDITION_ALWAYS, 88, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn04Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn04),
SCENE_EXIT(1, NorthroadCaerVareth, 5),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn04Actors[] = {
    { SPRITE_NERETH_GRANDFATHER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), PIXELS(0), PIXELS(120), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn04Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethIn04) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn05 (scene_gen caer_vareth: Map Factory map row 285) */
static struct SceneEntrance sNorthroadCaerVarethIn05Entrances[] = {
{ 1, CONDITION_ALWAYS, 72, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn05Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn05),
SCENE_EXIT(1, NorthroadCaerVareth, 6),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn05Actors[] = {
    { SPRITE_NERETH_SEAMSTRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(72), PIXELS(0), PIXELS(92), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn05Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethIn05) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn06 (scene_gen caer_vareth: Map Factory map row 286) */
static struct SceneEntrance sNorthroadCaerVarethIn06Entrances[] = {
{ 1, CONDITION_ALWAYS, 248, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn06Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn06),
SCENE_EXIT(1, NorthroadCaerVareth, 7),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn06Actors[] = {
    { SPRITE_NERETH_COOK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(248), PIXELS(0), PIXELS(92), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_RED_HAIRED_WOMAN, IF_FLAG_SET(FLAG_CAER_REFUGE_SHELTERED), MOVEMENT_TYPE_WANDER_NEAR, PIXELS(136), PIXELS(0), PIXELS(104), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn06Triggers[] = {
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(QuestCaerRefuge_TalkResident) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestCaerRefuge_TalkKeeper) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethIn06) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn07 (scene_gen caer_vareth: Map Factory map row 287) */
static struct SceneEntrance sNorthroadCaerVarethIn07Entrances[] = {
{ 1, CONDITION_ALWAYS, 168, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn07Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn07),
SCENE_EXIT(1, NorthroadCaerVareth, 8),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn07Actors[] = {
    { SPRITE_NERETH_WEAVER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(76), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn07Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkCaerVarethShop) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn08 (scene_gen caer_vareth: Map Factory map row 288) */
static struct SceneEntrance sNorthroadCaerVarethIn08Entrances[] = {
{ 1, CONDITION_ALWAYS, 144, 0, 280, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 144, 0, 136, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn08Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn08),
SCENE_EXIT(1, NorthroadCaerVareth, 9),
SCENE_EXIT(2, NorthroadCaerVarethIn10, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn08Actors[] = {
    { SPRITE_NERETH_REGISTRAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(144), PIXELS(0), PIXELS(168), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_LADY, IF_FLAG_SET(FLAG_CAER_TESTIMONY_ATTENDING), MOVEMENT_TYPE_STAND, PIXELS(172), PIXELS(0), PIXELS(184), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_KEEPER, IF_FLAG_SET(FLAG_ORRIN_AT_COURT), MOVEMENT_TYPE_STAND, PIXELS(116), PIXELS(0), PIXELS(184), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn08Triggers[] = {
    { TRIGGER_TALK, 8, IF_FLAG_SET(FLAG_OFFICE_READY), EVENT(Office_Registrar) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, IF_FLAG_SET(FLAG_OFFICE_REPORTED), MSGNO(MsgOfficeMind) },
    { TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_OFFICE_OPEN), 2 },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 3, FLAG_OFFICE_OPEN, FIND_MESSAGE(MSGNO(MsgOfficeLocked)) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestSepulcherRecord_TalkRegistrar) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestCaerTestimony_TalkRegistrar) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(QuestCaerTestimony_TalkWitness) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, MSGNO(MsgOrrinCourt) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 10, CONDITION_ALWAYS, MSGNO(MsgOrrinCourtMind) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVarethiaReturn_TalkRegistrar) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVarethiaHearing_TalkRegistrar) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethIn08) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn09 (scene_gen caer_vareth: Map Factory map row 289) */
static struct SceneEntrance sNorthroadCaerVarethIn09Entrances[] = {
{ 1, CONDITION_ALWAYS, 168, 0, 176, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn09Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn09),
SCENE_EXIT(1, NorthroadCaerVareth, 10),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn09Actors[] = {
    { SPRITE_NERETH_PILGRIM, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(136), PIXELS(0), PIXELS(132), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn09Triggers[] = {
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVarethiaHearing_TalkRollkeeper) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgCaerVarethCaerVarethIn09) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethIn10: the steward's office, map row 300 (Office_* in src/field/story_scenes.c) */
static struct SceneEntrance sNorthroadCaerVarethIn10Entrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 152, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethIn10Exits[] = {
SCENE_EXITS(NorthroadCaerVarethIn10),
SCENE_EXIT(1, NorthroadCaerVarethIn08, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethIn10Actors[] = {
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethIn10Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 10, CONDITION_ALWAYS, EVENT(Office_Hook) },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 11, CONDITION_ALWAYS, EVENT(Office_Cup) },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 12, CONDITION_ALWAYS, EVENT(Office_Ledger) },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 13, CONDITION_ALWAYS, EVENT(Office_Letter) },
    { TRIGGERS_END },
};

/* NorthroadCaerVarethForge: Brenna's forge (Brenna_* in src/field/story_scenes.c; map_factory/brenna_forge.py) */
static struct SceneEntrance sNorthroadCaerVarethForgeEntrances[] = {
{ 1, CONDITION_ALWAYS, 224, 0, 152, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadCaerVarethForgeExits[] = {
SCENE_EXITS(NorthroadCaerVarethForge),
SCENE_EXIT(1, NorthroadCaerVareth, CAER_FROM_FORGE),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadCaerVarethForgeActors[] = {
    { SPRITE_BRENNA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(92), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadCaerVarethForgeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Brenna_Talk) },
    { TRIGGERS_END },
};

/* NorthroadDunrathCitadelF1 (scene_gen dunrath_citadel: Map Factory map row 290) */
static struct SceneEntrance sNorthroadDunrathCitadelF1Entrances[] = {
{ 1, CONDITION_ALWAYS, 392, 0, 664, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 424, 0, 72, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadDunrathCitadelF1Exits[] = {
SCENE_EXITS(NorthroadDunrathCitadelF1),
SCENE_EXIT(2, NorthroadDunrathCitadelF2, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadDunrathCitadelF1Actors[] = {
    { SPRITE_NERETH_GUARD, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(424), PIXELS(0), PIXELS(536), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadDunrathCitadelF1Triggers[] = {
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestDunrathRecords_TalkGateGuard) },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGERS_END },
};

/* NorthroadDunrathCitadelF2 (scene_gen dunrath_citadel: Map Factory map row 291) */
static struct SceneEntrance sNorthroadDunrathCitadelF2Entrances[] = {
{ 1, CONDITION_ALWAYS, 408, 0, 664, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 632, 0, 72, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadDunrathCitadelF2Exits[] = {
SCENE_EXITS(NorthroadDunrathCitadelF2),
SCENE_EXIT(1, NorthroadDunrathCitadelF1, 2),
SCENE_EXIT(2, NorthroadDunrathCitadelF3, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadDunrathCitadelF2Actors[] = {
    { SPRITE_NERETH_LADY, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(184), PIXELS(0), PIXELS(200), FACING_WEST, TALK_FACING_PARTY, 0 },
    /* The statue guards the optional accounts annex; native Move works from either side. */
    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(296), PIXELS(0), PIXELS(328), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadDunrathCitadelF2Triggers[] = {
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestDunrathRecords_TalkClerk) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), 9, CONDITION_ALWAYS, 0 },
    /* Reuse the previously shadowed local idle message; no new shared text row. */
    { EXAMINE_TRIGGER(EXAMINE_SHELF), 200, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgDunrathCitadelDunrathCitadelKeyIdle)) },
    { TRIGGERS_END },
};

/* NorthroadDunrathCitadelF3 (scene_gen dunrath_citadel: Map Factory map row 292) */
static struct SceneEntrance sNorthroadDunrathCitadelF3Entrances[] = {
{ 1, CONDITION_ALWAYS, 408, 0, 664, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadDunrathCitadelF3Exits[] = {
SCENE_EXITS(NorthroadDunrathCitadelF3),
SCENE_EXIT(1, NorthroadDunrathCitadelF2, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadDunrathCitadelF3Actors[] = {
    { SPRITE_NERETH_CAPTAIN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(328), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_SPIRAL_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(584), PIXELS(0), PIXELS(488), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_NERETH_TRAVELER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(520), PIXELS(0), PIXELS(488), FACING_EAST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_GUARD, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(680), PIXELS(0), PIXELS(504), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadDunrathCitadelF3Triggers[] = {
    { PSYNERGY_ON_ACTOR(ABILITY_FORCE), 9, FLAG_DUNRATH_CELL_RELEASED, EVENT(Northroad_DunrathForce) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(Northroad_DunrathTalkPost) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, EVENT(Northroad_DunrathTalkPrisoner) },
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, EVENT(Northroad_DunrathTalkWarder) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestDunrathRecords_TalkCaptain) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgDunrathCitadelDunrathCitadelBossIdle) },
    { TRIGGERS_END },
};

/* NorthroadHollowCrownF1 (scene_gen hollow_crown: Map Factory map row 293) */
static struct SceneEntrance sNorthroadHollowCrownF1Entrances[] = {
{ 1, CONDITION_ALWAYS, 600, 0, 600, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 120, 0, 120, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadHollowCrownF1Exits[] = {
SCENE_EXITS(NorthroadHollowCrownF1),
SCENE_EXIT(2, NorthroadHollowCrownF2, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadHollowCrownF1Actors[] = {
    { SPRITE_NERETH_PILGRIM, CONDITION_ALWAYS, MOVEMENT_TYPE_WANDER_NEAR, PIXELS(632), PIXELS(0), PIXELS(440), FACING_WEST, TALK_FACING_PARTY, 0 },
    { SPRITE_NERETH_WIDOW, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(264), PIXELS(0), PIXELS(360), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadHollowCrownF1Triggers[] = {
    /* The tombs: hollow_crown.py marks their squares. */
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 51, CONDITION_ALWAYS, EVENT(HollowCrown_ExamineSecondTomb) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 50, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgCrownTombFirst)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 52, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgCrownEpitaphCandles)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 53, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgCrownEpitaphGrain)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 54, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgCrownEpitaphBoy)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 55, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgCrownEpitaphNext)) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(QuestHollowCrown_TalkStonecarver) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestHollowCrown_TalkCaretaker) },
    { PSYNERGY_ANYWHERE(ABILITY_REVEAL, PSYNERGY_PHASE_ACTS), 0, FLAG_HOLLOW_CROWN_SEAL_OPEN, EVENT(QuestHollowCrown_RevealBurialSeal) },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgHollowCrownHollowCrownEntryIdle) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgHollowCrownHollowCrownKeyIdle) },
    { TRIGGERS_END },
};

/* NorthroadHollowCrownF2 (scene_gen hollow_crown: Map Factory map row 294) */
static struct SceneEntrance sNorthroadHollowCrownF2Entrances[] = {
{ 1, CONDITION_ALWAYS, 296, 0, 600, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 552, 0, 200, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadHollowCrownF2Exits[] = {
SCENE_EXITS(NorthroadHollowCrownF2),
SCENE_EXIT(1, NorthroadHollowCrownF1, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadHollowCrownF2Actors[] = {
    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(552), PIXELS(0), PIXELS(168), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    /* Procession statue: Move it north into the recessed wall bay. */
    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(328), PIXELS(0), PIXELS(200), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadHollowCrownF2Triggers[] = {
    { TRIGGER_STEP, 60, FLAG_HOLLOW_CROWN_THRONE_SEEN, EVENT(HollowCrown_SeeThrone) },
    { EXAMINE_TRIGGER(EXAMINE_SILENT), 61, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgCrownThroneExamine)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 52, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgCrownEpitaphQuiet)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 53, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgCrownEpitaphWaiting)) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestHollowCrown_TalkMemorial) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgHollowCrownHollowCrownBossIdle) },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), 9, CONDITION_ALWAYS, 0 },
    { TRIGGERS_END },
};

/* NorthroadSepulcherF1 (scene_gen sepulcher: Map Factory map row 295) */
static struct SceneEntrance sNorthroadSepulcherF1Entrances[] = {
{ 1, CONDITION_ALWAYS, 600, 0, 600, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 184, 0, 40, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadSepulcherF1Exits[] = {
SCENE_EXITS(NorthroadSepulcherF1),
SCENE_EXIT(2, NorthroadSepulcherF2, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadSepulcherF1Actors[] = {
    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(664), PIXELS(0), PIXELS(440), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), PIXELS(0), PIXELS(408), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadSepulcherF1Triggers[] = {
    /* The tombs: sepulcher.py marks their squares. */
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 52, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombHarbor)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 53, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombWinter)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 54, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombBrothers)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 55, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombKind)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 56, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombBlank)) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(QuestSepulcher_TalkWest) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestSepulcher_TalkEast) },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgSepulcherSepulcherEntryIdle) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgSepulcherSepulcherKeyIdle) },
    { TRIGGERS_END },
};

/* NorthroadSepulcherF2 (scene_gen sepulcher: Map Factory map row 296) */
static struct SceneEntrance sNorthroadSepulcherF2Entrances[] = {
{ 1, CONDITION_ALWAYS, 328, 0, 600, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 216, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SEPULCHER_GUARD_RETURN, CONDITION_ALWAYS, SEPULCHER_GUARD_X, 0, SEPULCHER_GUARD_Z+32, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadSepulcherF2Exits[] = {
SCENE_EXITS(NorthroadSepulcherF2),
SCENE_EXIT(1, NorthroadSepulcherF1, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadSepulcherF2Actors[] = {
    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(216), PIXELS(0), PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_SPIRAL_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(216), PIXELS(0), PIXELS(328), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(SEPULCHER_WEST_X), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(SEPULCHER_EAST_X), 0, PIXELS(232), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_GOLDEN_STATUE, FLAG_SEPULCHER_GUARD_WON, MOVEMENT_TYPE_STAND, PIXELS(SEPULCHER_GUARD_X), 0, PIXELS(SEPULCHER_GUARD_Z), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    /* The threshold behind the first king, the man who opened it, and room for the party (story_scenes.c). */
    { SPRITE_VIOLET_CRACK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(180), 0, PIXELS(112), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_NERETH_KEEPER, FLAG_ORRIN_AT_COURT, MOVEMENT_TYPE_STAND, PIXELS(180), 0, PIXELS(152), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { ACTOR_GARET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { ACTOR_IVAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { ACTOR_MIA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadSepulcherF2Triggers[] = {
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 52, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombWorn)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 53, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombDoor)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 54, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombHand)) },
    { EXAMINE_TRIGGER(EXAMINE_STONE_COFFIN), 55, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgSepTombSmall)) },
    { TRIGGER_TALK, ACTOR_ORRIN, CONDITION_ALWAYS, EVENT(Orrin_Talk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_ORRIN, CONDITION_ALWAYS, MSGNO(MsgOrrinMind) },
    { TRIGGER_TALK, ACTOR_ORRIN_CRACK, CONDITION_ALWAYS, MSGNO(MsgNerethCrackHum) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, EVENT(QuestSepulcherRecord_TalkWesternSeal) },
    { PSYNERGY_ON_ACTOR(ABILITY_FORCE), 9, FLAG_SEPULCHER_WEIGHT, EVENT(QuestSepulcher_ForceWeight) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(QuestSepulcher_TalkRam) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestSepulcher_TalkMemorial) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgSepulcherSepulcherBossIdle) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgSepulcherSepulcherRamIdle) },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), SEPULCHER_WEST_STATUE, FLAG_SEPULCHER_WEST_SOCKET, EVENT(QuestSepulcher_WestSocket) },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), SEPULCHER_EAST_STATUE, FLAG_SEPULCHER_EAST_SOCKET, EVENT(QuestSepulcher_EastSocket) },
    { TRIGGER_TALK, SEPULCHER_WEST_STATUE, CONDITION_ALWAYS, EVENT(QuestSepulcher_TalkOffering) },
    { TRIGGER_TALK, SEPULCHER_EAST_STATUE, CONDITION_ALWAYS, EVENT(QuestSepulcher_TalkOffering) },
    { TRIGGER_TALK, SEPULCHER_GUARD_ACTOR, FLAG_SEPULCHER_GUARD_WON, EVENT(QuestSepulcher_Guardian) },
    { TRIGGERS_END },
};
