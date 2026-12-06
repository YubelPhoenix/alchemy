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

/* NorthroadTfHarbor (scene_gen forge_demo: Map Factory map row 244) */
static struct SceneEntrance sNorthroadTfHarborEntrances[] = {
{ 1, CONDITION_ALWAYS, 24, 0, 408, FACING_EAST, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 88, 0, 200, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 216, 0, 200, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 456, 0, 200, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 5, CONDITION_ALWAYS, 696, 0, 200, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 6, CONDITION_ALWAYS, 104, 0, 408, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 7, CONDITION_ALWAYS, 216, 0, 408, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 8, CONDITION_ALWAYS, 488, 0, 408, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 9, CONDITION_ALWAYS, 664, 0, 408, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborExits[] = {
SCENE_EXITS(NorthroadTfHarbor),
SCENE_EXIT(1, NorthroadDfGaolF1, 1),
SCENE_EXIT(2, NorthroadTfHarborIn01, 1),
SCENE_EXIT(3, NorthroadTfHarborIn02, 1),
SCENE_EXIT(4, NorthroadTfHarborIn03, 1),
SCENE_EXIT(5, NorthroadTfHarborIn04, 1),
SCENE_EXIT(6, NorthroadTfHarborIn05, 1),
SCENE_EXIT(7, NorthroadTfHarborIn06, 1),
SCENE_EXIT(8, NorthroadTfHarborIn07, 1),
SCENE_EXIT(9, NorthroadTfHarborIn08, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborActors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(232), PIXELS(0), PIXELS(216), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), PIXELS(0), PIXELS(216), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(472), PIXELS(0), PIXELS(424), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(360), PIXELS(0), PIXELS(424), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(152), PIXELS(0), PIXELS(504), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(680), PIXELS(0), PIXELS(504), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3 },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5 },
    { TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6 },
    { TRIGGER_EXIT, 7, CONDITION_ALWAYS, 7 },
    { TRIGGER_EXIT, 8, CONDITION_ALWAYS, 8 },
    { TRIGGER_EXIT, 9, CONDITION_ALWAYS, 9 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborResidential0) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborResidential1) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborCommercial2) },
    { TRIGGER_TALK, 11, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborCommercial3) },
    { TRIGGER_TALK, 12, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborMaritime4) },
    { TRIGGER_TALK, 13, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborMaritime5) },
    { TRIGGERS_END },
};

/* NorthroadTfHarborIn01 (scene_gen forge_demo: Map Factory map row 245) */
static struct SceneEntrance sNorthroadTfHarborIn01Entrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborIn01Exits[] = {
SCENE_EXITS(NorthroadTfHarborIn01),
SCENE_EXIT(1, NorthroadTfHarbor, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborIn01Actors[] = {
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborIn01Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborIn01) },
    { TRIGGERS_END },
};

/* NorthroadTfHarborIn02 (scene_gen forge_demo: Map Factory map row 246) */
static struct SceneEntrance sNorthroadTfHarborIn02Entrances[] = {
{ 1, CONDITION_ALWAYS, 152, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborIn02Exits[] = {
SCENE_EXITS(NorthroadTfHarborIn02),
SCENE_EXIT(1, NorthroadTfHarbor, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborIn02Actors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborIn02Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborIn02) },
    { TRIGGERS_END },
};

/* NorthroadTfHarborIn03 (scene_gen forge_demo: Map Factory map row 247) */
static struct SceneEntrance sNorthroadTfHarborIn03Entrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 216, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborIn03Exits[] = {
SCENE_EXITS(NorthroadTfHarborIn03),
SCENE_EXIT(1, NorthroadTfHarbor, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborIn03Actors[] = {
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(104), PIXELS(0), PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborIn03Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborIn03) },
    { TRIGGERS_END },
};

/* NorthroadTfHarborIn04 (scene_gen forge_demo: Map Factory map row 248) */
static struct SceneEntrance sNorthroadTfHarborIn04Entrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 152, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborIn04Exits[] = {
SCENE_EXITS(NorthroadTfHarborIn04),
SCENE_EXIT(1, NorthroadTfHarbor, 5),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborIn04Actors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(88), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborIn04Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborIn04) },
    { TRIGGERS_END },
};

/* NorthroadTfHarborIn05 (scene_gen forge_demo: Map Factory map row 249) */
static struct SceneEntrance sNorthroadTfHarborIn05Entrances[] = {
{ 1, CONDITION_ALWAYS, 152, 0, 216, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborIn05Exits[] = {
SCENE_EXITS(NorthroadTfHarborIn05),
SCENE_EXIT(1, NorthroadTfHarbor, 6),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborIn05Actors[] = {
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborIn05Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborIn05) },
    { TRIGGERS_END },
};

/* NorthroadTfHarborIn06 (scene_gen forge_demo: Map Factory map row 250) */
static struct SceneEntrance sNorthroadTfHarborIn06Entrances[] = {
{ 1, CONDITION_ALWAYS, 136, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborIn06Exits[] = {
SCENE_EXITS(NorthroadTfHarborIn06),
SCENE_EXIT(1, NorthroadTfHarbor, 7),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborIn06Actors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(120), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborIn06Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborIn06) },
    { TRIGGERS_END },
};

/* NorthroadTfHarborIn07 (scene_gen forge_demo: Map Factory map row 251) */
static struct SceneEntrance sNorthroadTfHarborIn07Entrances[] = {
{ 1, CONDITION_ALWAYS, 120, 0, 168, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborIn07Exits[] = {
SCENE_EXITS(NorthroadTfHarborIn07),
SCENE_EXIT(1, NorthroadTfHarbor, 8),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborIn07Actors[] = {
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(72), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborIn07Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborIn07) },
    { TRIGGERS_END },
};

/* NorthroadTfHarborIn08 (scene_gen forge_demo: Map Factory map row 252) */
static struct SceneEntrance sNorthroadTfHarborIn08Entrances[] = {
{ 1, CONDITION_ALWAYS, 184, 0, 216, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadTfHarborIn08Exits[] = {
SCENE_EXITS(NorthroadTfHarborIn08),
SCENE_EXIT(1, NorthroadTfHarbor, 9),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadTfHarborIn08Actors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), PIXELS(0), PIXELS(88), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadTfHarborIn08Triggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoTfHarborIn08) },
    { TRIGGERS_END },
};

/* NorthroadDfGaolF1 (scene_gen forge_demo: Map Factory map row 253) */
static struct SceneEntrance sNorthroadDfGaolF1Entrances[] = {
{ 1, CONDITION_ALWAYS, 648, 0, 600, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 264, 0, 40, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadDfGaolF1Exits[] = {
SCENE_EXITS(NorthroadDfGaolF1),
SCENE_EXIT(1, NorthroadTfHarbor, 1),
SCENE_EXIT(2, NorthroadDfGaolF2, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadDfGaolF1Actors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(680), PIXELS(0), PIXELS(472), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_WOMAN_IN_GREEN_DRESS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(472), PIXELS(0), PIXELS(440), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadDfGaolF1Triggers[] = {
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(QuestDfGaol_TalkPrisoner) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoDfGaolEntryIdle) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgForgeDemoDfGaolKeyIdle) },
    { TRIGGERS_END },
};

/* NorthroadDfGaolF2 (scene_gen forge_demo: Map Factory map row 254) */
static struct SceneEntrance sNorthroadDfGaolF2Entrances[] = {
{ 1, CONDITION_ALWAYS, 104, 0, 600, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 568, 0, 200, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadDfGaolF2Exits[] = {
SCENE_EXITS(NorthroadDfGaolF2),
SCENE_EXIT(1, NorthroadDfGaolF1, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadDfGaolF2Actors[] = {
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(520), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_OLD_MAN_IN_BLUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(568), PIXELS(0), PIXELS(168), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadDfGaolF2Triggers[] = {
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(QuestDfGaol_TalkWarden) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestDfGaol_TalkKeeper) },
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgForgeDemoDfGaolEntryIdle) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgForgeDemoDfGaolBossIdle) },
    { TRIGGERS_END },
};
