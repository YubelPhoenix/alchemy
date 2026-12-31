/* Nythera: local scene tables. Existing scene and entrance IDs are unchanged. */

/* NorthroadMoonlightVillage (map row 265). Cliffside exterior, Dec 15 2026 (nythera_blockout.py --install prints these
 * rows): four levels 32 px apart. Jezera is actors 16 (first visit, at the stair's foot) and 17 (by the memorial). */
static struct SceneEntrance sNorthroadMoonlightVillageEntrances[] = {
{ 1, CONDITION_ALWAYS, 176, 0, 840, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 520, 96, 280, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 3, CONDITION_ALWAYS, 488, 64, 424, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 4, CONDITION_ALWAYS, 104, 64, 440, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 5, CONDITION_ALWAYS, 488, 32, 568, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 6, CONDITION_ALWAYS, 104, 96, 264, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 7, CONDITION_ALWAYS, 424, 64, 312, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ 8, CONDITION_ALWAYS, 456, 32, 656, FACING_NORTH, 0, -1, -1, -1, -1, 0 }, /* after the duel */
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
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(232), PIXELS(0), PIXELS(680), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(280), PIXELS(0), PIXELS(248), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(72), PIXELS(0), PIXELS(424), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(280), PIXELS(0), PIXELS(600), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(280), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(632), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(408), PIXELS(0), PIXELS(376), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(520), PIXELS(0), PIXELS(648), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_BURGUNDY, FLAG_MOONLIGHT_ATTACK_SEEN, MOVEMENT_TYPE_STAND, PIXELS(176), PIXELS(0), PIXELS(744), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MOVEMENT_TYPE_STAND, PIXELS(456), PIXELS(0), PIXELS(632), FACING_SOUTH, TALK_FACING_PARTY, 0 },
    { ACTOR_GARET, FLAG_NYTHERA_JEZERA_TALKED, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadMoonlightVillageTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2 },
    { TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3 },
    { TRIGGER_EXIT, 4, CONDITION_ALWAYS, 4 },
    { TRIGGER_EXIT, 5, CONDITION_ALWAYS, 5 },
    { TRIGGER_EXIT, 6, CONDITION_ALWAYS, 6 },
    { TRIGGER_STEP, 7, FLAG_NYTHERA_JEZERA_TALKED, EVENT(Nythera_TurnBackAtDoor) },
    { TRIGGER_EXIT, 7, IF_FLAG_SET(FLAG_NYTHERA_JEZERA_TALKED), 7 },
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
    { TRIGGER_TALK, 17, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), EVENT(Nythera_TalkJezera) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 17, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MSGNO(MsgMoonlightVisitorReturnMind) },
    { TRIGGERS_END },
};

/* NorthroadMoonlightKeeperHome (scene_gen moonlight_local: Map Factory map row 260) */
static struct SceneEntrance sNorthroadMoonlightKeeperHomeEntrances[] = {
{ 1, CONDITION_ALWAYS, 176, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightKeeperHomeExits[] = {
SCENE_EXITS(NorthroadMoonlightKeeperHome),
SCENE_EXIT(1, NorthroadMoonlightVillage, 2),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightKeeperHomeActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },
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
{ 1, CONDITION_ALWAYS, 112, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightInnExits[] = {
SCENE_EXITS(NorthroadMoonlightInn),
SCENE_EXIT(1, NorthroadMoonlightVillage, 3),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightInnActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(88), PIXELS(0), PIXELS(152), FACING_SOUTH, TALK_FACING_PARTY, 0 },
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
{ 1, CONDITION_ALWAYS, 144, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightWesternHomeExits[] = {
SCENE_EXITS(NorthroadMoonlightWesternHome),
SCENE_EXIT(1, NorthroadMoonlightVillage, 4),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightWesternHomeActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), PIXELS(0), PIXELS(136), FACING_SOUTH, TALK_FACING_PARTY, 0 },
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
{ 1, CONDITION_ALWAYS, 144, 0, 216, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadMoonlightEasternHomeExits[] = {
SCENE_EXITS(NorthroadMoonlightEasternHome),
SCENE_EXIT(1, NorthroadMoonlightVillage, 5),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadMoonlightEasternHomeActors[] = {
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(136), FACING_SOUTH, TALK_FACING_PARTY, 0 },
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
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), PIXELS(0), PIXELS(104), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SPRITE_MOONLIGHT_VILLAGER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), PIXELS(0), PIXELS(104), FACING_NORTH, TALK_FACING_PARTY, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadMoonlightMeetingHouseTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_TALK, 8, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), EVENT(Nythera_TalkLampkeeper) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, IF_FLAG_SET(FLAG_NYTHERA_CONTAINED), MSGNO(MsgNytheraKeeperAfterMind) },
    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(Nythera_TalkLampkeeper) },
    { PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgMoonlightLocalInside6Mind) },
    { TRIGGER_TALK, 9, CONDITION_ALWAYS, MSGNO(MsgNytheraVigilOne) },
    { TRIGGER_TALK, 10, CONDITION_ALWAYS, MSGNO(MsgNytheraVigilTwo) },
    { TRIGGERS_END },
};

/* NorthroadNytheraAccess (scene_gen nythera_facility: Map Factory map row 266) */
static struct SceneEntrance sNorthroadNytheraAccessEntrances[] = {
{ 1, CONDITION_ALWAYS, 232, 0, 376, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 232, 0, 104, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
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
{ 1, CONDITION_ALWAYS, 152, 0, 392, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 360, 0, 56, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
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
      PIXELS(120), 0, PIXELS(328), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(248), 0, PIXELS(280), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SPRITE_STONE_PILLAR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(376), 0, PIXELS(104), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadNytheraReflectionTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_NYTHERA_REFLECTOR_ALIGNED), 2 },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED, CONDITION_ALWAYS, MSGNO(MsgNytheraReflectorHint) },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED + 1, CONDITION_ALWAYS, MSGNO(MsgNytheraReflectorHint) },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED + 2, CONDITION_ALWAYS, MSGNO(MsgNytheraReflectorHint) },
    { EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_NYTHERA_GALLERY_CHEST, FIND_ITEM(ITEM_WATER_OF_LIFE) },
    { TRIGGER_RAISED, TRIGGER_NYTHERA_PUSH, CONDITION_ALWAYS, EVENT(Nythera_PushStone) },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), ACTOR_FIRST_PLACED, FLAG_NYTHERA_LEAK_1, EVENT(Northroad_MoveReflectionStone) },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), ACTOR_FIRST_PLACED + 1, FLAG_NYTHERA_LEAK_2, EVENT(Northroad_MoveReflectionStone) },
    { PSYNERGY_ON_ACTOR(ABILITY_MOVE), ACTOR_FIRST_PLACED + 2, FLAG_NYTHERA_REFLECTOR_ALIGNED, EVENT(Northroad_MoveReflectionStone) },
    { TRIGGERS_END },
};

/* NorthroadNytheraSpillway (scene_gen nythera_facility: Map Factory map row 268) */
static struct SceneEntrance sNorthroadNytheraSpillwayEntrances[] = {
{ 1, CONDITION_ALWAYS, 232, 0, 312, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
{ 2, CONDITION_ALWAYS, 344, 0, 104, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },
{ SCENE_TABLE_END },
};
static u32 sNorthroadNytheraSpillwayExits[] = {
SCENE_EXITS(NorthroadNytheraSpillway),
SCENE_EXIT(1, NorthroadNytheraReflection, 2),
SCENE_EXIT(2, NorthroadNytheraReceiver, 1),
SCENE_EXITS_END,
};
static struct ActorTemplate sNorthroadNytheraSpillwayActors[] = {
    { SPRITE_BLUE_ORB, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(232), 0, PIXELS(184), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct Trigger sNorthroadNytheraSpillwayTriggers[] = {
    { TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1 },
    { TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_NYTHERA_COOLANT_FROZEN), 2 },
    { TRIGGER_TALK, ACTOR_FIRST_PLACED, CONDITION_ALWAYS, EVENT(Northroad_OperateSpillway) },
    { TRIGGERS_END },
};

/* NorthroadNytheraReceiver (scene_gen nythera_facility: Map Factory map row 269) */
static struct SceneEntrance sNorthroadNytheraReceiverEntrances[] = {
{ 1, CONDITION_ALWAYS, 264, 0, 344, FACING_NORTH, 0, -1, -1, -1, -1, 0 },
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

