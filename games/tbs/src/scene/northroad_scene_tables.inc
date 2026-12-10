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
{ 4, CONDITION_ALWAYS, 56, 0, 200, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 5, CONDITION_ALWAYS, 360, 0, 168, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 6, CONDITION_ALWAYS, 72, 0, 456, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadPortVeylanExits[] = {
SCENE_EXITS(NorthroadPortVeylan),
SCENE_EXIT(1, NorthroadVeylanStorehouse, 1),
SCENE_EXIT(2, NorthroadVeylanLodging, 1),
#if ASHFALL_NAVAL_EASTERN
SCENE_EXIT(3, WorldMap, WORLD_MAP_FROM_PORT_VEYLAN),
#endif
SCENE_EXIT(4, NorthroadVeylanNetmaker, 1),
SCENE_EXIT(5, NorthroadVeylanQuayHome, 1),
SCENE_EXIT(6, NorthroadVeylanPilotHome, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadPortVeylanActors[] = {
    { SPRITE_MAN_IN_BLUE_BANDANA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), PIXELS(0), PIXELS(264), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(360), PIXELS(0), PIXELS(360), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(280), PIXELS(0), PIXELS(312), FACING_SOUTH, TALK_FACING_PARTY, 0 },
#if ASHFALL_NAVAL_EASTERN
    { SPRITE_MAN_IN_BLUE_BANDANA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(536), PIXELS(0), PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },
#endif
    { SPRITE_MOONLIGHT_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MOVEMENT_TYPE_STAND, PIXELS(376), PIXELS(0), PIXELS(216), FACING_SOUTH, TALK_FACING_PARTY, 0 },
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
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanBerth) },
    { TRIGGER_STEP, 3, CONDITION_ALWAYS, EVENT(Northroad_LeavePortVeylan) },
#endif
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5 },
    { TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6 },
    { TRIGGER_TALK, ACTOR_VEYLAN_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), EVENT(Northroad_TalkBurgundyAtVeylan) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_VEYLAN_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MSGNO(MsgMoonlightVeylanVisitorMind) },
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
    { SPRITE_WOMAN_IN_PINK_APRON, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(136), FACING_SOUTH, TALK_FACING_PARTY, 0 },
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
{ 1, CONDITION_ALWAYS, 136, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanNetmakerExits[] = {
SCENE_EXITS(NorthroadVeylanNetmaker),
SCENE_EXIT(1, NorthroadPortVeylan, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanNetmakerActors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanNetmakerTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialNetmakerTalk) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialNetmakerThought) },
    { TRIGGERS_END },
};

/* NorthroadVeylanQuayHome (scene_gen veylan_residential: Map Factory map row 249) */
static struct SceneEntrance sNorthroadVeylanQuayHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 152, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanQuayHomeExits[] = {
SCENE_EXITS(NorthroadVeylanQuayHome),
SCENE_EXIT(1, NorthroadPortVeylan, 5),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanQuayHomeActors[] = {
    { SPRITE_WOMAN_WITH_PONYTAIL, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanQuayHomeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanQuayHome) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialQuayHomeThought) },
    { TRIGGERS_END },
};

/* NorthroadVeylanPilotHome (scene_gen veylan_residential: Map Factory map row 250) */
static struct SceneEntrance sNorthroadVeylanPilotHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 152, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadVeylanPilotHomeExits[] = {
SCENE_EXITS(NorthroadVeylanPilotHome),
SCENE_EXIT(1, NorthroadPortVeylan, 6),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadVeylanPilotHomeActors[] = {
    { SPRITE_MAN_IN_BLUE_BANDANA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(88), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadVeylanPilotHomeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanPilot) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, IF_FLAG_SET(FLAG_VEYLAN_PILOT_SUPPLY_RESERVED), MSGNO(MsgVeylanPilotSupplyThought) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgVeylanResidentialPilotHomeThought) },
    { TRIGGERS_END },
};

/* NorthroadMoonlightVillage (Map Factory map row 265). Exterior rebuilt Dec 9 2026 (moonlight_village.py); entrances and
 * resident stands follow its DOORS/NPCS, terraces stand 32 px high. Jezera (actors 16/17) keeps her original route. */
static struct SceneEntrance sNorthroadMoonlightVillageEntrances[] = {
{ 1, CONDITION_ALWAYS, 296, 0, 488, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 184, 32, 184, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 440, 32, 184, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 88, 0, 424, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 5, CONDITION_ALWAYS, 472, 0, 408, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 6, CONDITION_ALWAYS, 72, 32, 184, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 7, CONDITION_ALWAYS, 216, 0, 216, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightVillageExits[] = {
SCENE_EXITS(NorthroadMoonlightVillage),
SCENE_EXIT(1, WorldMap, WORLD_MAP_FROM_MOONLIGHT_VILLAGE),
SCENE_EXIT(2, NorthroadMoonlightKeeperHome, 1),
SCENE_EXIT(3, NorthroadMoonlightInn, 1),
SCENE_EXIT(4, NorthroadMoonlightWesternHome, 1),
SCENE_EXIT(5, NorthroadMoonlightEasternHome, 1),
SCENE_EXIT(6, NorthroadMoonlightMeetingHouse, 1),
SCENE_EXIT(7, NorthroadNytheraAccess, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightVillageActors[] = {
    /* Template height is relative to terrain, not absolute elevation. */
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(264), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(360), PIXELS(0), PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(232), PIXELS(0), PIXELS(184), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(216), PIXELS(0), PIXELS(264), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(104), PIXELS(0), PIXELS(168), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(344), PIXELS(0), PIXELS(456), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(344), PIXELS(0), PIXELS(232), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(216), PIXELS(0), PIXELS(456), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_BURGUNDY, FLAG_MOONLIGHT_ATTACK_SEEN, MOVEMENT_TYPE_STAND, PIXELS(296), PIXELS(0), PIXELS(344), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MOVEMENT_TYPE_STAND, PIXELS(168), PIXELS(0), PIXELS(440), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadMoonlightVillageTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3 },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5 },
    { TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6 },
    { TRIGGER_EXIT, 7, CONDITION_ALWAYS, 7 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside0) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside0Mind) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside1) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside1Mind) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside2) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 10, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside2Mind) },
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside3) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 11, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside3Mind) },
    { TRIGGER_TALK, 12, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside4) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 12, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside4Mind) },
    { TRIGGER_TALK, 13, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside5) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 13, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside5Mind) },
    { TRIGGER_TALK, 14, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside6) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 14, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside6Mind) },
    { TRIGGER_TALK, 15, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside7) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 15, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalOutside7Mind) },
    { TRIGGER_TALK, 17, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MSGNO(MsgMoonlightVisitorReturn) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 17, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MSGNO(MsgMoonlightVisitorReturnMind) },
    { TRIGGERS_END },
};

/* NorthroadMoonlightKeeperHome (scene_gen moonlight_local: Map Factory map row 260) */
static struct SceneEntrance sNorthroadMoonlightKeeperHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 152, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightKeeperHomeExits[] = {
SCENE_EXITS(NorthroadMoonlightKeeperHome),
SCENE_EXIT(1, NorthroadMoonlightVillage, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightKeeperHomeActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadMoonlightKeeperHomeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside2) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside2Mind) },
    { TRIGGERS_END },
};

/* NorthroadMoonlightInn (scene_gen moonlight_local: Map Factory map row 261) */
static struct SceneEntrance sNorthroadMoonlightInnEntrances[] = {
{ 1, CONDITION_ALWAYS, 120, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightInnExits[] = {
SCENE_EXITS(NorthroadMoonlightInn),
SCENE_EXIT(1, NorthroadMoonlightVillage, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightInnActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(120), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadMoonlightInnTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Northroad_TalkMoonlightInn) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside3Mind) },
    { TRIGGERS_END },
};

/* NorthroadMoonlightWesternHome (scene_gen moonlight_local: Map Factory map row 262) */
static struct SceneEntrance sNorthroadMoonlightWesternHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 152, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightWesternHomeExits[] = {
SCENE_EXITS(NorthroadMoonlightWesternHome),
SCENE_EXIT(1, NorthroadMoonlightVillage, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightWesternHomeActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(88), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadMoonlightWesternHomeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside4) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside4Mind) },
    { TRIGGERS_END },
};

/* NorthroadMoonlightEasternHome (scene_gen moonlight_local: Map Factory map row 263) */
static struct SceneEntrance sNorthroadMoonlightEasternHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightEasternHomeExits[] = {
SCENE_EXITS(NorthroadMoonlightEasternHome),
SCENE_EXIT(1, NorthroadMoonlightVillage, 5),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightEasternHomeActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadMoonlightEasternHomeTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside5) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside5Mind) },
    { TRIGGERS_END },
};

/* NorthroadMoonlightMeetingHouse (scene_gen moonlight_local: Map Factory map row 264) */
static struct SceneEntrance sNorthroadMoonlightMeetingHouseEntrances[] = {
{ 1, CONDITION_ALWAYS, 168, 0, 248, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightMeetingHouseExits[] = {
SCENE_EXITS(NorthroadMoonlightMeetingHouse),
SCENE_EXIT(1, NorthroadMoonlightVillage, 6),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightMeetingHouseActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), PIXELS(0), PIXELS(136), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadMoonlightMeetingHouseTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), MSGNO(MsgNytheraKeeperAfter) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), MSGNO(MsgNytheraKeeperAfterMind) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside6) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside6Mind) },
    { TRIGGERS_END },
};

/* NorthroadNytheraAccess (scene_gen nythera_facility: Map Factory map row 266) */
static struct SceneEntrance sNorthroadNytheraAccessEntrances[] = {
{ 1, CONDITION_ALWAYS, 232, 0, 424, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 232, 0, 24, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadNytheraAccessExits[] = {
SCENE_EXITS(NorthroadNytheraAccess),
SCENE_EXIT(1, NorthroadMoonlightVillage, 7),
SCENE_EXIT(2, NorthroadNytheraReflection, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadNytheraAccessActors[] = {
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadNytheraAccessTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGERS_END },
};

/* NorthroadNytheraReflection (scene_gen nythera_facility: Map Factory map row 267) */
static struct SceneEntrance sNorthroadNytheraReflectionEntrances[] = {
{ 1, CONDITION_ALWAYS, 264, 0, 488, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 264, 0, 24, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadNytheraReflectionExits[] = {
SCENE_EXITS(NorthroadNytheraReflection),
SCENE_EXIT(1, NorthroadNytheraAccess, 2),
SCENE_EXIT(2, NorthroadNytheraSpillway, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadNytheraReflectionActors[] = {
    { SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(248), 0, PIXELS(328), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadNytheraReflectionTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_NYTHERA_REFLECTOR_ALIGNED), 2 },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), ACTOR_FIRST_PLACED, FLAG_NYTHERA_REFLECTOR_ALIGNED, EVENT(Northroad_MoveReflectionStone) },
    { TRIGGERS_END },
};

/* NorthroadNytheraSpillway (scene_gen nythera_facility: Map Factory map row 268) */
static struct SceneEntrance sNorthroadNytheraSpillwayEntrances[] = {
{ 1, CONDITION_ALWAYS, 264, 0, 488, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 264, 0, 24, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadNytheraSpillwayExits[] = {
SCENE_EXITS(NorthroadNytheraSpillway),
SCENE_EXIT(1, NorthroadNytheraReflection, 2),
SCENE_EXIT(2, NorthroadNytheraReceiver, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadNytheraSpillwayActors[] = {
    { SPRITE_PUDDLE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(264), 0, PIXELS(360), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadNytheraSpillwayTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_NYTHERA_COOLANT_FROZEN), 2 },
    { PSYNERGY_ON_ACTOR(ABILITY_FROST), ACTOR_FIRST_PLACED, FLAG_NYTHERA_COOLANT_FROZEN, EVENT(Northroad_FreezeSpillway) },
    { TRIGGERS_END },
};

/* NorthroadNytheraReceiver (scene_gen nythera_facility: Map Factory map row 269) */
static struct SceneEntrance sNorthroadNytheraReceiverEntrances[] = {
{ 1, CONDITION_ALWAYS, 264, 0, 456, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 264, 0, 216, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadNytheraReceiverExits[] = {
SCENE_EXITS(NorthroadNytheraReceiver),
SCENE_EXIT(1, NorthroadNytheraSpillway, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadNytheraReceiverActors[] = {
    { SPRITE_STONE_STATUE, FLAG_NYTHERA_GUARD_WON, MOVEMENT_TYPE_STAND,
      PIXELS(264), 0, PIXELS(184), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_BLUE_ORB, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(264), 0, PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadNytheraReceiverTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED, FLAG_NYTHERA_GUARD_WON, EVENT(Northroad_ChallengeReceiver) },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED + 1, CONDITION_ALWAYS, EVENT(Northroad_ContainReceiver) },
    { TRIGGERS_END },
};
