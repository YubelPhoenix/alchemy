/// @file
/// The Cathedral of the Unsetting Flame, in Namaris (docs/namaris-story.md), and
/// the room under the false sun. One beam of it comes in at the west window.
/// Mirrors turn it; ice that it touches is gone for good; three lamps that have
/// had it on them open the great door. The nave is drawn by
/// map_factory/cathedral.py, which keeps four pictures of it on the map; a cell
/// of three squares is copied from one of them as the light changes.
/// cathedral_plan.py walks through every way there is.
#include "ashfall_demo.h"
#include "event_layer.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "game.h"
#include "field.h"
#include "ashfall_lower_world.h"
#include "sprite_ids.h"
#include "ability_ids.h"
#include "text/msg_ids.h"
#include "story_scenes.h"
#include "save_block.h"
#include "task.h"
#include "songs.h"
#include "script_operands.h"
#include "item_ids.h"
#include "djinn_ids.h"
#include "resource_ids.h"
#include "heart_campaign.h"

struct GrottoFall { u8 left, top, floor, floorRows, foot; u16 stays; };
#include "nave_plan.inc"

#define IN_SUN_ROOM ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_SunRoom)
#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
#define SUN_FROM_FIGHT 5
#define MIRROR_FOOT 60 /* on the map: the stand of each mirror */
#define LAMPS 3
#define ICES (sizeof(sIce) / sizeof(sIce[0]))
#define ACTOR_NAVE_LAMP ACTOR_FIRST_PLACED
#if ASHFALL_DEMO
enum { SUN_MEET = 90, SUN_WON, SUN_RING, DEMO_BEGIN };
#define FLAG_DEMO_BEGUN 0xe07
#else
enum { SUN_MEET = 90, SUN_WON, SUN_RING };
#endif
/* The four pictures: dark, lit from west to east, lit from north to south, and the last, which is whatever is left over. */
enum { PICTURE_DARK, PICTURE_ACROSS, PICTURE_DOWN, PICTURE_OTHER };
static s8 sShown[NAVE_H][NAVE_W];
static u8 sLight[NAVE_H][NAVE_W]; /* 1 across, 2 down */

static void Nave_Show(s32 x, s32 z, s32 picture) {
  s32 fromX = sPictures[picture][0] + x * 3, fromZ = sPictures[picture][1] + z * 3;
  if (sShown[z][x] == picture) return;
  sShown[z][x] = picture;
  MapGrid_CopyMetatileCellsRect(fromX, fromZ, 3, 3, x * 3, z * 3);
  MapGrid_CopyCellAttributeRect(fromX, fromZ, 3, 3, x * 3, z * 3);
}
static s32 Mirror_IsBack(s32 i) { return sMirrors[i][2] ^ (GameFlag_Get(FLAG_NAVE_MIRROR + i) != 0); }
static s32 Nave_Index(const u8 *list, s32 size, s32 count, s32 x, s32 z) {
  s32 i;
  for (i = 0; i < count; i++)
    if (list[i * size] == x && list[i * size + 1] == z) return i;
  return -1;
}
static s32 Nave_IsOpen(void) { return GameFlag_Get(FLAG_NAVE_LAMP) && GameFlag_Get(FLAG_NAVE_LAMP + 1) && GameFlag_Get(FLAG_NAVE_LAMP + 2); }
/* Follows the light. Returns what it has done: 1 some ice has gone, 2 a lamp is lit. */
static s32 Nave_Follow(void) {
  s32 x = -1, z = NAVE_BEAM_Z, dx = 1, dz = 0, steps, i, turn, done = 0;
  for (i = 0; i < NAVE_W * NAVE_H; i++) sLight[0][i] = 0;
  for (steps = 0; steps < 200; steps++) {
    s32 cell;
    x += dx, z += dz;
    if (x < 0 || x >= NAVE_W || z < 0 || z >= NAVE_H) break;
    cell = sNave[z][x];
    if (cell == CELL_WALL || cell == CELL_DOOR) break;
    sLight[z][x] |= dx ? 1 : 2;
    if (cell == CELL_LAMP) {
      i = Nave_Index(sLamps[0], 2, LAMPS, x, z);
      if (!GameFlag_Get(FLAG_NAVE_LAMP + i)) GameFlag_Set(FLAG_NAVE_LAMP + i), done |= 2;
      break;
    }
    if (cell == CELL_ICE) {
      i = Nave_Index(sIce[0], 2, ICES, x, z);
      if (!GameFlag_Get(FLAG_NAVE_ICE + i)) GameFlag_Set(FLAG_NAVE_ICE + i), done |= 1;
    }
    if (cell == CELL_MIRROR) {
      turn = dx;
      if (Mirror_IsBack(Nave_Index(sMirrors[0], 3, NAVE_MIRRORS, x, z))) dx = dz, dz = turn;
      else dx = -dz, dz = -turn;
    }
  }
  return done;
}
static void Nave_Draw(void) {
  s32 x, z, i, picture, light;
  for (z = 0; z < NAVE_H; z++)
    for (x = 0; x < NAVE_W; x++) {
      light = sLight[z][x], picture = light;
      switch (sNave[z][x]) {
      case CELL_WALL: case CELL_LAMP: continue;
      case CELL_GRILLE: picture = light & 2 ? PICTURE_DOWN : PICTURE_DARK; break;
      case CELL_ICE:
        if (light == 0 && GameFlag_Get(FLAG_NAVE_ICE + Nave_Index(sIce[0], 2, ICES, x, z))) picture = PICTURE_OTHER;
        break;
      case CELL_MIRROR:
        i = Mirror_IsBack(Nave_Index(sMirrors[0], 3, NAVE_MIRRORS, x, z));
        picture = i ? light ? PICTURE_DOWN : PICTURE_OTHER : light ? PICTURE_ACROSS : PICTURE_DARK;
        break;
      case CELL_DOOR: picture = Nave_IsOpen() ? PICTURE_OTHER : PICTURE_DARK; break;
      }
      Nave_Show(x, z, picture);
    }
  for (i = 0; i < LAMPS; i++) Import_ActorSetAnimation(ACTOR_NAVE_LAMP + i, GameFlag_Get(FLAG_NAVE_LAMP + i) ? TORCH_ANIMATION_LIT : TORCH_ANIMATION_UNLIT);
}
static void Nave_Turn(s32 i) {
  s32 done, open = Nave_IsOpen();
  Event_Start();
  if (GameFlag_Get(FLAG_NAVE_MIRROR + i)) GameFlag_Clear(FLAG_NAVE_MIRROR + i);
  else GameFlag_Set(FLAG_NAVE_MIRROR + i);
  Sound_PlaySong(SE_MENU_CONFIRM);
  done = Nave_Follow();
  Nave_Draw();
  Event_WaitFrames(12);
  if (done & 1) Sound_PlaySong(SE_CRACK), Event_WaitFrames(30);
  if (done & 2) Sound_PlaySong(SE_WHOOSH), Event_WaitFrames(30);
  if (!open && Nave_IsOpen()) {
    Event_WaitFrames(20);
    Sound_PlaySong(SE_THUNDER);
    Event_WaitFrames(30);
  }
  Event_End();
}
static void Nave_Turn0(void) { Nave_Turn(0); }
static void Nave_Turn1(void) { Nave_Turn(1); }
static void Nave_Turn2(void) { Nave_Turn(2); }
static void Nave_Turn3(void) { Nave_Turn(3); }
static void Nave_Turn4(void) { Nave_Turn(4); }
static void Nave_Turn5(void) { Nave_Turn(5); }
static void Nave_Turn6(void) { Nave_Turn(6); }

/* Under the sun two pictures stand side by side: the ring whole and the sun dim, the ring broken and the sun bright (map_factory/sun_room.py). The sun is on the layer above. */
static void Sun_ShowBroken(void) {
  MapGrid_CopyMetatileCellsRect(21, 0, 21, 20, 0, 0);
  MapGrid_CopyMetatileCellsRect(63, 0, 21, 20, 42, 0);
}
static void Sun_Ring(void) {
  STORY_CALL(Sun_StandBack, (void))() STORY_CALL_END;
  Sound_PlaySong(SE_CRACK);
  Event_WaitFrames(24);
  Sound_PlaySong(SE_THUNDER);
  MapGrid_SetScreenShake(PIXELS(2), PIXELS(1), Q16_ONE);
  Event_WaitFrames(8);
  Sun_ShowBroken();
  Event_WaitFrames(36);
  MapGrid_SetScreenShake(0, 0, 0);
  STORY_CALL(Sun_GoodFire, (void))() STORY_CALL_END;
}
#if ASHFALL_DEMO
static void Sun_After(void) {
  STORY_CALL(Sun_HisName, (void))() STORY_CALL_END;
  /* the end of the demo */
  Event_Start();
  Event_WaitFrames(50);
  Sound_PlaySong(MUS_NERETH_BREAD);
  Event_WaitFrames(60);
  FieldMessage_ShowCentered(MsgDemoThanks, 1, 0);
  FieldMessage_ShowCentered(MsgDemoMore, 1, 0);
  FieldMessage_ShowCentered(MsgDemoReddit, 1, 0);
  Event_SetDestination((s32)&SceneId_Title, TITLE_FROM_WORLD_MAP);
  Event_End();
}
static void Demo_Begin(void) {
  Event_Start();
  GameFlag_Set(FLAG_DEMO_BEGUN);
  Event_WaitFrames(40);
  FieldMessage_ShowCentered(MsgDemoWhere, 1, 0);
  FieldMessage_ShowCentered(MsgDemoWhy, 1, 0);
  FieldMessage_ShowCentered(MsgDemoMirrors, 1, 0);
  Event_End();
}
static void Demo_Task(void) {
  if (!GameFlag_Get(FLAG_DEMO_BEGUN) && !GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) && !gFieldWork->raisedTrigger) gFieldWork->raisedTrigger = DEMO_BEGIN;
}
#else
static void Sun_After(void) { STORY_CALL(Sun_HisName, (void))() STORY_CALL_END; }
#endif
static void Sun_Fight(void) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  STORY_CALL(Sun_OnceMore, (void))() STORY_CALL_END;
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = FORMATION_LETHE_NEMESIS; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = (u16)(s32)&ResourceId_NerethCathedralBackdrop;
    gSaveBlock.battleMusic = MUS_LETHE_BATTLE;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(FLAG_SUN_PENDING);
    Event_SetAfterBattleDestination((s32)&SceneId_SunRoom, SUN_FROM_FIGHT);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
static s32 Sun_JezeraIsHere(void) { return GameFlag_Get(FLAG_FOUNDRY_WON) && !GameFlag_Get(FLAG_FIRE_BACK); }
static void Sun_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  if (leader == NULL || (GameFlag_Get(FLAG_SUN_WON) && !Sun_JezeraIsHere()) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  if (GameFlag_Get(FLAG_SUN_PENDING)) gFieldWork->raisedTrigger = SUN_WON;
  else if (leader->z.part.pixel < 262) gFieldWork->raisedTrigger = GameFlag_Get(FLAG_SUN_WON) ? SUN_RING : SUN_MEET;
}
s32 Cathedral_Initialize(void) {
  s32 i;
  if (IN_SUN_ROOM) GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA); /* only the two of them */
  if (!IN_SUN_ROOM) {
    for (i = 0; i < NAVE_W * NAVE_H; i++) sShown[0][i] = -1;
    Nave_Follow();
    Nave_Draw();
#if ASHFALL_DEMO
    if (!GameFlag_Get(FLAG_DEMO_BEGUN)) Task_Add(Demo_Task, TASK_PASS_FRAME - 10);
#endif
    return 0;
  }
  if (gSaveBlock.entrance != SUN_FROM_FIGHT || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(FLAG_SUN_PENDING); /* the result counts the beaten */
  if (GameFlag_Get(FLAG_SUN_PENDING)) {
    Actor_SetPosition(ACTOR_SUN_SITTING, PIXELS(176), PIXELS(250));
    Actor_SetPosition(ACTOR_SUN_NEMESIS, PIXELS(208), PIXELS(252));
  }
  if (GameFlag_Get(FLAG_SUN_WON)) Actor_SetPosition(ACTOR_SUN_ASH, PIXELS(-64), PIXELS(-64));
  if (Sun_JezeraIsHere()) Actor_SetPosition(ACTOR_SUN_JEZERA, PIXELS(168), PIXELS(156));
  if (GameFlag_Get(FLAG_FIRE_BACK)) Sun_ShowBroken();
  if (!GameFlag_Get(FLAG_SUN_WON) || Sun_JezeraIsHere()) Task_Add(Sun_Task, TASK_PASS_FRAME - 10);
  return 0;
}

static const struct SceneEntrance sNaveEntrances[] = {IN(1, 312, 504, FACING_NORTH), IN(2, 312, 60, FACING_SOUTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sSunEntrances[] = {IN(1, 168, 296, FACING_NORTH), IN(SUN_FROM_FIGHT, 168, 190, FACING_SOUTH), {SCENE_TABLE_END}};
#if ASHFALL_DEMO
static const u32 sNaveExits[] = {SCENE_EXITS(Cathedral), SCENE_EXIT(1, Cathedral, 1), SCENE_EXIT(2, SunRoom, 1), SCENE_EXITS_END};
#else
static const u32 sNaveExits[] = {SCENE_EXITS(Cathedral), SCENE_EXIT(1, Canyon, 2), SCENE_EXIT(2, SunRoom, 1), SCENE_EXITS_END};
#endif
static const u32 sSunExits[] = {SCENE_EXITS(SunRoom), SCENE_EXIT(1, Cathedral, 2), SCENE_EXITS_END};
static const struct ActorTemplate sNaveActors[] = {
    KEEPS_FACING(SPRITE_TORCH, 72, 126, FACING_SOUTH),
    KEEPS_FACING(SPRITE_TORCH, 72, 414, FACING_SOUTH),
    KEEPS_FACING(SPRITE_TORCH, 552, 78, FACING_SOUTH),
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sSunActors[] = {
    KEEPS_FACING(SPRITE_ASH_JENNA, 168, 150, FACING_NORTH), KEEPS_FACING(SPRITE_LETHE, -64, -64, FACING_NORTH), KEEPS_FACING(SPRITE_NEMESIS, -64, -64, FACING_NORTH), KEEPS_FACING(SPRITE_LETHE_DOWN, -64, -64, FACING_SOUTH),
    KEEPS_FACING(SPRITE_MOONLIGHT_BURGUNDY, -64, -64, FACING_NORTH), FRIENDS, {SCENE_TABLE_END},
};
#define TURNS(n) {EXAMINE_TRIGGER(EXAMINE_SILENT), MIRROR_FOOT + n, CONDITION_ALWAYS, EVENT(Nave_Turn##n)}
static const struct Trigger sNaveTriggers[] = {
#if ASHFALL_DEMO
    {TRIGGER_RAISED, DEMO_BEGIN, CONDITION_ALWAYS, EVENT(Demo_Begin)}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, TURNS(0), TURNS(1), TURNS(2), TURNS(3), TURNS(4), TURNS(5), TURNS(6),
#else
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2}, TURNS(0), TURNS(1), TURNS(2), TURNS(3), TURNS(4), TURNS(5), TURNS(6),
#endif
    {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_NAVE_CHEST, FIND_ITEM(ITEM_PSY_CRYSTAL)}, {TRIGGERS_END},
};
static const struct Trigger sSunTriggers[] = {
    {TRIGGER_RAISED, SUN_MEET, CONDITION_ALWAYS, EVENT(Sun_Fight)}, {TRIGGER_RAISED, SUN_WON, CONDITION_ALWAYS, EVENT(Sun_After)}, {TRIGGER_RAISED, SUN_RING, CONDITION_ALWAYS, EVENT(Sun_Ring)}, {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_TALK, ACTOR_SUN_SITTING, CONDITION_ALWAYS, MSGNO(MsgSunComeBack)}, {TRIGGERS_END},
};
const struct SceneEntrance *Scene_GetEntrances(void) { return IN_SUN_ROOM ? sSunEntrances : sNaveEntrances; }
const u32 *Scene_GetExits(void) { return IN_SUN_ROOM ? sSunExits : sNaveExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return IN_SUN_ROOM ? sSunActors : sNaveActors; }
const struct Trigger *Scene_GetTriggers(void) { return IN_SUN_ROOM ? sSunTriggers : sNaveTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
