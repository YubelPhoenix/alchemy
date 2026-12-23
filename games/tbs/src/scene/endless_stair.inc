/* The Endless Stair: the way down from the Tunnel Ruins to Nereth, and back.
 * No fight and no puzzle. The light goes step by step: the background alone
 * is darkened, by how far down the party stands, so the people stay lit by
 * the lamp they carry. It shares LowerWorld's overlay. The map is drawn by
 * map_factory/endless_stair.py. */
#define ENDLESS_STAIR_IS_HERE ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_EndlessStair)
enum { STAIR_CRYSTAL_TOP = ACTOR_FIRST_PLACED, STAIR_CRYSTAL_FOOT, STAIR_LAMP, STAIR_CRACK };
enum { STAIR_TO_RUINS = 1, STAIR_TO_NERETH = 2 };
/* In pixels: where the dark begins, where it is deepest, where the moonlight starts to reach, and the balcony. */
enum { STAIR_DARK_FROM = 56, STAIR_DARKEST_AT = 640, STAIR_MOON_FROM = 800, STAIR_VIEW_AT = 936, STAIR_DARKEST = 14, STAIR_BY_MOONLIGHT = 2 };

static void Stair_LightTask(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 z, dark;
  if (leader == NULL) return;
  z = leader->z.fixed >> 16;
  if (z < STAIR_DARK_FROM) dark = 0;
  else if (z < STAIR_DARKEST_AT) dark = (z - STAIR_DARK_FROM) * STAIR_DARKEST / (STAIR_DARKEST_AT - STAIR_DARK_FROM);
  else if (z < STAIR_MOON_FROM) dark = STAIR_DARKEST;
  else if (z < STAIR_VIEW_AT)
    dark = STAIR_DARKEST - (z - STAIR_MOON_FROM) * (STAIR_DARKEST - STAIR_BY_MOONLIGHT) / (STAIR_VIEW_AT - STAIR_MOON_FROM);
  else dark = STAIR_BY_MOONLIGHT;
  /* Not BG2: the crystals have that layer to themselves, and shine. */
  REG_BLDCNT = BLDCNT_TGT1_BG1 | BLDCNT_TGT1_BG3 | BLDCNT_EFFECT_DARKEN | BLDCNT_TGT2_ALL;
  REG_BLDY = dark;
}
/* The friends are not standing about: one portrait at a time, by the text. */
static void Stair_Say(s32 who, s32 message) {
  Event_SetMessageId(message);
  Event_ShowMessageThenWait(who | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 10);
  Portrait_CloseWindow(who);
}
static void Stair_Lamp(void) {
  Event_Start();
  GameFlag_Set(FLAG_STAIR_LAMP);
  Stair_Say(ACTOR_PARTY_LEADER, MsgStairLamp);
  Stair_Say(ACTOR_GARET, MsgStairLampGaret);
  Event_End();
}
static void Stair_Tremor(void) {
  Event_Start();
  GameFlag_Set(FLAG_STAIR_TREMOR);
  Sound_PlaySong(SE_STONE_RUMBLE);
  MapGrid_SetScreenShake(PIXELS(2), 0, Q16_ONE);
  Event_WaitFrames(70);
  MapGrid_SetScreenShake(0, 0, 0);
  Event_WaitFrames(30);
  Stair_Say(ACTOR_GARET, MsgStairShakeGaret);
  Stair_Say(ACTOR_PARTY_LEADER, MsgStairShakeIsaac);
  Stair_Say(ACTOR_MIA, MsgStairShakeMia);
  Stair_Say(ACTOR_IVAN, MsgStairShakeIvan);
  Event_End();
}
static void Stair_View(void) {
  Event_Start();
  GameFlag_Set(FLAG_STAIR_WALKED);
  Actor_SetPositionAndReset(ACTOR_PARTY_LEADER, 264, 960);
  Actor_WaitForMoveById(ACTOR_PARTY_LEADER);
  Actor_ArmCallback(ACTOR_PARTY_LEADER, FACING_NORTH, 90);
  Stair_Say(ACTOR_GARET, MsgStairViewGaret);
  Stair_Say(ACTOR_MIA, MsgStairViewMia);
  Stair_Say(ACTOR_IVAN, MsgStairViewIvan);
  Stair_Say(ACTOR_PARTY_LEADER, MsgStairViewIsaac);
  Event_End();
}
/* After the first walk down, a crystal at each end shows the other. */
static void Stair_Crystal(s32 crystal, s32 way) {
  s32 yes;
  Event_Start();
  Event_SetMessageId(MsgStairCrystal);
  Event_OpenMessage(crystal, 0);
  yes = Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0;
  if (yes) {
    Sound_PlaySong(SE_WARP);
    Event_SetExitRequest(way);
  }
  Event_End();
}
static void Stair_CrystalTop(void) { Stair_Crystal(STAIR_CRYSTAL_TOP, STAIR_TO_NERETH); }
static void Stair_CrystalFoot(void) { Stair_Crystal(STAIR_CRYSTAL_FOOT, STAIR_TO_RUINS); }

static const struct SceneEntrance sStairEntrances[] = {
    {1, CONDITION_ALWAYS, 200, 0, 66, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {2, CONDITION_ALWAYS, 392, 0, 960, FACING_WEST, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const u32 sStairExits[] = {
    SCENE_EXITS(EndlessStair),
    SCENE_EXIT(STAIR_TO_RUINS, TunnelRuinsGreatStatue, TUNNEL_RUINS_GREAT_STATUE_FROM_LOWER_WORLD),
    SCENE_EXIT(STAIR_TO_NERETH, LowerWorld, LOWER_WORLD_FROM(LOWER_PASSAGE)),
    SCENE_EXITS_END,
};
static const struct ActorTemplate sStairActors[] = {
    {SPRITE_CRYSTAL_LARGE, IF_FLAG_SET(FLAG_STAIR_WALKED), MOVEMENT_TYPE_STAND, PIXELS(152), 0, PIXELS(60), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_CRYSTAL_LARGE, IF_FLAG_SET(FLAG_STAIR_WALKED), MOVEMENT_TYPE_STAND, PIXELS(376), 0, PIXELS(950), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_TORCH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), 0, PIXELS(460), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_VIOLET_CRACK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), 0, PIXELS(49), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
static const struct Trigger sStairTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, STAIR_TO_RUINS},
    {TRIGGER_EXIT, 2, CONDITION_ALWAYS, STAIR_TO_NERETH},
    {TRIGGER_STEP, 60, FLAG_STAIR_LAMP, EVENT(Stair_Lamp)},
    {TRIGGER_STEP, 61, FLAG_STAIR_TREMOR, EVENT(Stair_Tremor)},
    {TRIGGER_STEP, 62, FLAG_STAIR_WALKED, EVENT(Stair_View)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 50, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgStairTally))},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 52, CONDITION_ALWAYS, FIND_MESSAGE(MSGNO(MsgStairArrow))},
    {TRIGGER_TALK, STAIR_LAMP, CONDITION_ALWAYS, MSGNO(MsgStairOldLamp)},
    {TRIGGER_TALK, STAIR_CRYSTAL_TOP, CONDITION_ALWAYS, EVENT(Stair_CrystalTop)},
    {TRIGGER_TALK, STAIR_CRYSTAL_FOOT, CONDITION_ALWAYS, EVENT(Stair_CrystalFoot)},
    {TRIGGERS_END},
};
