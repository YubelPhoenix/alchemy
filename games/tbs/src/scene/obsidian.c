/// @file
/// The Obsidian Expanse (docs/obsidian-story.md): Cinderpost, the mining camp
/// on a shelf of black rock over the lava; the mine under it, with the Broken
/// Pillar at its end; the Lava Altar behind the gate; the Warning Galleries on
/// the way up; and the seal. Drawn by map_factory/cinderpost.py, broken_pillar.py,
/// lava_altar.py, warning_galleries.py and the_seal.py; the scenes are
/// field/story_obsidian.inc.
///
/// Two streams of fire cross the mine. A square of the crust on them carries
/// the party once and sinks when they step off it. When all of it has gone in,
/// the stream has set, and there is a way over for good. Back on the rock
/// before it, a new crust forms; with nowhere left to step they go back there.
/// broken_pillar.py proves that both can be done.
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
#include "text/msg_ids.h"
#include "story_scenes.h"
#include "save_block.h"
#include "task.h"
#include "songs.h"
#include "script_operands.h"
#include "resource_ids.h"
#include "heart_campaign.h"
#include "item_ids.h"

#define IN(n, x, z, facing) {n, CONDITION_ALWAYS, x, 0, z, facing, 0, -1, -1, -1, -1, 0}
#define KEEPS_FACING(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, TALK_FACING_KEEP, 0}
#define STANDS(sprite, x, z, facing) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(x), 0, PIXELS(z), facing, 0, 0}
#define FRIENDS KEEPS_FACING(ACTOR_GARET, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_IVAN, 0, 0, FACING_NORTH), KEEPS_FACING(ACTOR_MIA, 0, 0, FACING_NORTH)
#include "pillar_plan.inc"

#define HERE(name) ((s16)gSaveBlock.sceneId == (s16)(s32)&SceneId_##name)
#define TALK(who, flag, event) {TRIGGER_TALK, who, flag, event}
#define AFTER_FIRST_FIGHT 5
#define AFTER_SECOND_FIGHT 6
enum { CINDER_EAT = 90, CINDER_KAELEN, PILLAR_KAELEN, PILLAR_GATE_FALLS, PILLAR_UP, PILLAR_AFTER_BEAST, PILLAR_STUCK, ALTAR_BEAST, ALTAR_AFTER_BEAST, ALTAR_ATROPOS, ALTAR_AFTER_ATROPOS,
       GALLERY_WRAITH, GALLERY_GUARDS, GALLERY_AFTER, SEAL_VAELEN, SEAL_AFTER, SUN_WREN, COURT_SITS, AFTER_GATE, AFTER_SARAH, AFTER_KALAY, CLIFF_DAWN };

/* A scene that ends in a fight: its talk, the fight, and where they stand afterwards. The scene's own function begins the event. */
static void Obsidian_Fight(void (*talk)(void), s32 formation, s32 backdrop, s32 music, s32 pending, s32 scene, s32 entrance) {
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  talk();
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = formation; /* a scene's own fight: the table only opens the way */
    gSaveBlock.special = backdrop;
    gSaveBlock.battleMusic = music;
    gSaveBlock.sequenceResult = 0;
    GameFlag_Set(pending);
    Event_SetAfterBattleDestination(scene, entrance);
    Event_SetDefeatDestination(-1, -1);
    Battle_SetType(BATTLE_TYPE_SCRIPTED);
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_End();
}
#define FIGHT(name, talk, formation, backdrop, music, pending, scene, entrance)                                                                     \
  static void name(void) {                                                                                                                          \
    static void (*const say)(void) = talk;                                                                                                          \
    Obsidian_Fight(say, formation, (u16)(s32)&ResourceId_##backdrop, music, pending, (s32)&SceneId_##scene, entrance);                             \
  }
FIGHT(Pillar_Kaelen, Pillar_LastWarning, FORMATION_KAELEN, NerethMineBackdrop, MUS_NERETH_BOSS, FLAG_KAELEN_PENDING, BrokenPillar, AFTER_FIRST_FIGHT)
FIGHT(Pillar_Beast, Pillar_BeastComes, FORMATION_CINDERBACK, NerethMineBackdrop, MUS_NERETH_BOSS, FLAG_CINDERBACK_PENDING, BrokenPillar, AFTER_SECOND_FIGHT)
FIGHT(Altar_Beast, Altar_BeastComes, FORMATION_CINDERBACK, NerethMineBackdrop, MUS_NERETH_BOSS, FLAG_CINDERBACK_PENDING, LavaAltar, AFTER_FIRST_FIGHT)
FIGHT(Altar_Atropos, Altar_SheCounts, FORMATION_ATROPOS_ALTAR, NerethMineBackdrop, MUS_ATROPOS_BATTLE, FLAG_ALTAR_PENDING, LavaAltar, AFTER_SECOND_FIGHT)
FIGHT(Gallery_Guards, Gallery_TheTwo, FORMATION_NEMESIS_ACHLYS, NerethSealBackdrop, MUS_ACHLYS_BATTLE, FLAG_SEAL_GUARDS_PENDING, WarningGalleries, AFTER_FIRST_FIGHT)
FIGHT(Seal_Vaelen, Seal_SixPlaces, FORMATION_VAELEN_ACHLYS, NerethSealBackdrop, MUS_NERETH_VAELEN_BATTLE, FLAG_VAELEN_PENDING, TheSeal, AFTER_FIRST_FIGHT)
#define TELLS(name, story) static void name(void) { STORY_CALL(story, (void))() STORY_CALL_END; }
TELLS(Cinder_Cook, Cinder_EatFirst)
TELLS(Cinder_Bowl, Cinder_TalkToCook)
TELLS(Cinder_Mine, Cinder_GetOut)
TELLS(Pillar_Falls, Pillar_GateFalls)
TELLS(Pillar_BeastGone, Pillar_AfterBeast)
TELLS(Altar_Sword, Altar_InAMinute)
TELLS(Altar_Fire, Altar_AFireToKeep)
TELLS(Altar_TalkEbba, Altar_TalkToEbba)
TELLS(Gallery_Wraith, Gallery_AWorldEnd)
TELLS(Gallery_Down, Gallery_GetUp)
TELLS(Seal_Beaten, Seal_TheSunIsThere)
TELLS(Seal_Door, Seal_Through)
TELLS(Sun_Wren, SunSide_WrenFirst)
TELLS(Court_Sits, Court_SheStays)
TELLS(After_Gate, After_TheGateIsShut)
TELLS(After_Sarah, After_SarahGoesToLook)
TELLS(After_Kalay, After_ItLooksTheSame)
TELLS(Cliff_Dawn, Cliff_WhoLitIt)

/* ---- the streams ---- */
static u8 sBroken[5], sCount, sStuck;
static s16 sOnX, sOnZ;
enum { SPARE_FIRE, SPARE_CRUST = 2, SPARE_ROCK = 4 };
static void Stream_Lay(s32 kind, s32 x, s32 z) {
  MapGrid_CopyMetatileCellsRect(PILLAR_SPARE_X + kind + (x & 1), PILLAR_SPARE_Z + (z & 1), 1, 1, x, z);
  MapGrid_CopyCellAttributeRect(PILLAR_SPARE_X + kind + (x & 1), PILLAR_SPARE_Z + (z & 1), 1, 1, x, z);
}
/* Whether this square of the field ever had crust on it. */
static s32 Stream_Had(const struct PillarField *f, s32 x, s32 z) {
  x -= f->left;
  z -= f->top;
  return x >= 0 && z >= 0 && x < f->wide && z < f->high && (f->rows[z] >> x & 1);
}
static s32 Stream_Holds(const struct PillarField *f, s32 x, s32 z) { return Stream_Had(f, x, z) && !(sBroken[z - f->top] >> (x - f->left) & 1); }
static void Stream_Fill(const struct PillarField *f, s32 kind) {
  s32 x, z;
  for (z = f->top; z < f->top + f->high; z++)
    for (x = f->left; x < f->left + f->wide; x++)
      if (Stream_Had(f, x, z) && (kind == SPARE_ROCK || !Stream_Holds(f, x, z))) Stream_Lay(kind, x, z);
  for (z = 0; z < 5; z++) sBroken[z] = 0;
  sCount = 0;
}
static void Stream_Set(const struct PillarField *f) {
  Stream_Fill(f, SPARE_ROCK);
  Stream_Lay(SPARE_ROCK, f->offX, f->top - 1);
}
static void Stream_Step(s32 x, s32 z) {
  const struct PillarField *f = &sFields[z < 40];
  s32 done = f == &sFields[1] ? FLAG_PILLAR_STREAM_SECOND : FLAG_PILLAR_STREAM;
  if (GameFlag_Get(done)) return;
  if (x != sOnX || z != sOnZ) {
    if (Stream_Holds(f, sOnX, sOnZ)) { /* they are off it: it goes in behind them */
      Stream_Lay(SPARE_FIRE, sOnX, sOnZ);
      sBroken[sOnZ - f->top] |= 1 << (sOnX - f->left);
      sCount++;
      Sound_PlaySong(SE_CRACK);
    }
    if (!Stream_Had(f, x, z) && sCount) Stream_Fill(f, SPARE_CRUST);
    sOnX = x;
    sOnZ = z;
    sStuck = 0;
  }
  if (!Stream_Had(f, x, z)) return;
  if (sCount == f->count - 1) {
    GameFlag_Set(done);
    Stream_Set(f);
    Sound_PlaySong(SE_STONE_RUMBLE);
  } else if (!Stream_Holds(f, x + 1, z) && !Stream_Holds(f, x - 1, z) && !Stream_Holds(f, x, z + 1) && !Stream_Holds(f, x, z - 1) && !(x == f->onX && z == f->top + f->high - 1) && ++sStuck > 40)
    gFieldWork->raisedTrigger = PILLAR_STUCK;
}
/* Nowhere left to step: back to the rock before it. */
static void Pillar_Back(void) {
  const struct PillarField *f = &sFields[sOnZ < 40];
  Event_Start();
  Sound_PlaySong(SE_JUMP);
  Actor_SetPosition(gSaveBlock.leaderActorId, PIXELS(f->onX * 16 + 8), PIXELS((f->top + f->high) * 16 + 24));
  Stream_Fill(f, SPARE_CRUST);
  sOnX = sOnZ = sStuck = 0;
  if (!GameFlag_Get(FLAG_PILLAR_CRUST_TOLD)) {
    STORY_CALL(Pillar_CrustTold, (void))() STORY_CALL_END;
  }
  Event_End();
}

/* ---- the gate ---- */
void Pillar_Gate(s32 down) {
  MapGrid_CopyMetatileCellsRect(PILLAR_SPARE_X + (down ? 2 : 0), PILLAR_SPARE_Z + 3, 2, 3, PILLAR_GATE_X, PILLAR_GATE_Z - 2);
  MapGrid_CopyMetatileCellsRect(PILLAR_WIDE + PILLAR_SPARE_X + (down ? 2 : 0), PILLAR_SPARE_Z + 3, 2, 3, PILLAR_WIDE + PILLAR_GATE_X, PILLAR_GATE_Z - 2); /* the bars are in the upper layer, which is kept beside the ground */
  MapGrid_CopyCellAttributeRect(PILLAR_SPARE_X + (down ? 2 : 0), PILLAR_SPARE_Z + 3, 2, 3, PILLAR_GATE_X, PILLAR_GATE_Z - 2);
}
static void Pillar_AtTheGate(void) {
  static s32 (*const lift)(void) = Pillar_LiftIt;
  Event_Start();
  if (lift()) {
    Pillar_Gate(0);
    GameFlag_Set(FLAG_PILLAR_BACK);
  }
  Event_End();
}
/* The way up, with the others still behind the gate. */
static void Pillar_AtTheWayUp(void) {
  static s32 (*const leave)(void) = Pillar_LeaveThem;
  Event_Start();
  if (leave()) {
    GameFlag_Set(FLAG_PILLAR_LEFT);
    Pillar_Beast();
    return;
  }
  Event_End();
}

static void Obsidian_Task(void) {
  struct Actor *leader = Actor_GetById(gSaveBlock.leaderActorId);
  s32 x, z, raise = 0;
  if (leader == NULL || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->raisedTrigger) return;
  x = leader->x.part.pixel;
  z = leader->z.part.pixel;
  if (HERE(Cinderpost)) {
    if (!GameFlag_Get(FLAG_CINDER_COOK)) raise = z < 452 ? CINDER_EAT : 0;
    else if (!GameFlag_Get(FLAG_CINDER_MINE) && z < 232) raise = CINDER_KAELEN;
  } else if (HERE(BrokenPillar)) {
    Stream_Step(x >> 4, z >> 4);
    if (z < 400 || (z > 440 && z < 560) || (z > 750 && z < 860)) GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA); /* nothing comes at them on the crust, nor by the Pillar */
    else GameFlag_Clear(FLAG_NO_ENCOUNTERS_IN_AREA);
    if (gFieldWork->raisedTrigger) return;
    if (GameFlag_Get(FLAG_KAELEN_PENDING)) raise = PILLAR_GATE_FALLS;
    else if (GameFlag_Get(FLAG_CINDERBACK_PENDING)) raise = PILLAR_AFTER_BEAST;
    else if (!GameFlag_Get(FLAG_KAELEN_WON)) raise = z < 288 ? PILLAR_KAELEN : 0;
    else if (x > 464 && z < 178 && !(GameFlag_Get(FLAG_CINDERBACK_WON) && (GameFlag_Get(FLAG_PILLAR_LEFT) || GameFlag_Get(FLAG_ALTAR_WON)))) raise = PILLAR_UP;
  } else if (HERE(LavaAltar)) {
    if (GameFlag_Get(FLAG_CINDERBACK_PENDING)) raise = ALTAR_AFTER_BEAST;
    else if (GameFlag_Get(FLAG_ALTAR_PENDING)) raise = ALTAR_AFTER_ATROPOS;
    else if (!GameFlag_Get(FLAG_CINDERBACK_WON)) raise = z < 520 ? ALTAR_BEAST : 0;
    else if (!GameFlag_Get(FLAG_ALTAR_WON) && (GameFlag_Get(FLAG_PILLAR_LEFT) ? z < 500 : z > 524 || z < 408)) raise = ALTAR_ATROPOS;
  } else if (HERE(WarningGalleries)) {
    if (GameFlag_Get(FLAG_SEAL_GUARDS_PENDING)) raise = GALLERY_AFTER;
    else if (!GameFlag_Get(FLAG_WRAITH_JOINS) && x > 560 && Actor_GetById(ACTOR_GALLERY_WRAITH)->x.fixed > 0) raise = GALLERY_WRAITH;
    else if (!GameFlag_Get(FLAG_SEAL_GUARDS_WON) && x > 672) raise = GALLERY_GUARDS;
  } else if (HERE(SunSide)) {
    if (!GameFlag_Get(FLAG_SUN_SEEN)) raise = SUN_WREN;
  } else if (HERE(CourtDay)) {
    raise = COURT_SITS;
  } else if (HERE(GateDay)) {
    raise = AFTER_GATE;
  } else if (HERE(ShoreDay)) {
    raise = AFTER_SARAH;
  } else if (HERE(KalayDay)) {
    raise = AFTER_KALAY;
  } else if (HERE(CliffDawn)) {
    raise = CLIFF_DAWN;
  } else {
    if (GameFlag_Get(FLAG_VAELEN_PENDING)) raise = SEAL_AFTER;
    else if (!GameFlag_Get(FLAG_VAELEN_WON) && z < 420) raise = SEAL_VAELEN;
  }
  if (raise) gFieldWork->raisedTrigger = raise;
}
/* A fight that was not won leaves no mark; the result counts the beaten. */
static void Obsidian_Settle(s32 pending, s32 entrance) {
  if (gSaveBlock.entrance != entrance || gSaveBlock.sequenceResult <= 0 || gSaveBlock.sequenceResult >= 99) GameFlag_Clear(pending);
}
static void Obsidian_Away(s32 actor) { Actor_SetPosition(actor, PIXELS(-64), PIXELS(-64)); }
s32 Obsidian_Initialize(void) {
  s32 i;
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  if (HERE(Cinderpost)) {
    if (GameFlag_Get(FLAG_CINDER_MINE)) { /* they have gone down */
      Obsidian_Away(ACTOR_CINDER_KAELEN);
      Obsidian_Away(ACTOR_CINDER_EBBA);
    }
  } else if (HERE(BrokenPillar)) {
    Obsidian_Settle(FLAG_KAELEN_PENDING, AFTER_FIRST_FIGHT);
    Obsidian_Settle(FLAG_CINDERBACK_PENDING, AFTER_SECOND_FIGHT);
    for (i = 0; i < 2; i++)
      if (GameFlag_Get(FLAG_PILLAR_STREAM + i)) Stream_Set(&sFields[i]);
    sOnX = sOnZ = 0;
    if (GameFlag_Get(FLAG_KAELEN_WON)) {
      for (i = ACTOR_PILLAR_KAELEN; i <= ACTOR_PILLAR_BEAST; i++) Obsidian_Away(i);
      if (!GameFlag_Get(FLAG_PILLAR_BACK)) {
        Pillar_Gate(1);
        if (!GameFlag_Get(FLAG_PILLAR_LEFT)) { /* they are still at the bars */
          Actor_SetPosition(ACTOR_PILLAR_KAELEN, PIXELS(168), PIXELS(140));
          Actor_SetPosition(ACTOR_PILLAR_EBBA, PIXELS(152), PIXELS(134));
        }
      }
    }
  } else if (HERE(LavaAltar)) {
    Obsidian_Settle(FLAG_CINDERBACK_PENDING, AFTER_FIRST_FIGHT);
    Obsidian_Settle(FLAG_ALTAR_PENDING, AFTER_SECOND_FIGHT);
    if (GameFlag_Get(FLAG_PILLAR_LEFT) || GameFlag_Get(FLAG_KAELEN_SAVED))
      for (i = ACTOR_ALTAR_KAELEN; i <= ACTOR_ALTAR_MINER_THREE; i++) Obsidian_Away(i);
  } else if (HERE(WarningGalleries)) {
    Obsidian_Settle(FLAG_SEAL_GUARDS_PENDING, AFTER_FIRST_FIGHT);
    if (GameFlag_Get(FLAG_WRAITH_JOINS) || !GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN) || !GameFlag_Get(FLAG_INFIRM_WRAITH)) Obsidian_Away(ACTOR_GALLERY_WRAITH);
    if (GameFlag_Get(FLAG_SEAL_GUARDS_WON) && !GameFlag_Get(FLAG_VAELEN_WON)) Actor_SetPosition(ACTOR_GALLERY_NEMESIS, PIXELS(756), PIXELS(204));
  } else if (HERE(CourtDay) || HERE(CliffDawn)) {
    Actor_SetPosition(gSaveBlock.leaderActorId, PIXELS(8), PIXELS(8)); /* it goes on without them */
  } else if (HERE(GateDay) || HERE(ShoreDay) || HERE(KalayDay)) {
    /* back up in Weyard; everything happens in field/story_obsidian.inc */
  } else if (HERE(SunSide)) {
    STORY_CALL(SunSide_Stand, (void))() STORY_CALL_END;
  } else {
    if (GameFlag_Get(FLAG_SUN_SEEN)) MapGrid_CopyMetatileCellsRect(SEAL_DOOR_KEPT_X, SEAL_DOOR_KEPT_Z, SEAL_DOOR_WIDE, SEAL_DOOR_WIDE, SEAL_DOOR_LEFT, SEAL_DOOR_TOP);
    Obsidian_Settle(FLAG_VAELEN_PENDING, AFTER_FIRST_FIGHT);
    if (GameFlag_Get(FLAG_VAELEN_WON)) {
      Obsidian_Away(ACTOR_SEAL_VAELEN);
      Obsidian_Away(ACTOR_SEAL_ACHLYS);
    }
  }
  Task_Add(Obsidian_Task, TASK_PASS_FRAME - 10);
  return 0;
}
static void Gallery_Look(s32 picture) {
  static void (*const look)(s32) = Gallery_Picture;
  look(picture);
}
#define PICTURE(n) static void Gallery_Look##n(void) { Gallery_Look(n); }
PICTURE(0) PICTURE(1) PICTURE(2) PICTURE(3) PICTURE(4)

static const struct SceneEntrance sCinderEntrances[] = {IN(1, 344, 600, FACING_NORTH), IN(3, 352, 176, FACING_SOUTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sPillarEntrances[] = {IN(1, 328, 984, FACING_NORTH), IN(2, 160, 172, FACING_SOUTH), IN(3, 496, 172, FACING_SOUTH), IN(AFTER_FIRST_FIGHT, 328, 240, FACING_NORTH), IN(AFTER_SECOND_FIGHT, 440, 236, FACING_EAST), {SCENE_TABLE_END}};
static const struct SceneEntrance sAltarEntrances[] = {IN(1, 280, 600, FACING_NORTH), IN(AFTER_FIRST_FIGHT, 288, 460, FACING_NORTH), IN(AFTER_SECOND_FIGHT, 288, 460, FACING_NORTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sGalleryEntrances[] = {IN(1, 136, 404, FACING_NORTH), IN(2, 736, 196, FACING_SOUTH), IN(AFTER_FIRST_FIGHT, 684, 220, FACING_EAST), {SCENE_TABLE_END}};
static const struct SceneEntrance sSealEntrances[] = {IN(1, 288, 690, FACING_NORTH), IN(3, 288, 214, FACING_SOUTH), IN(AFTER_FIRST_FIGHT, 288, 276, FACING_NORTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sSideEntrances[] = {IN(1, 320, 232, FACING_SOUTH), IN(2, 250, 372, FACING_SOUTHWEST), {SCENE_TABLE_END}};
static const struct SceneEntrance sCourtEntrances[] = {IN(1, 144, 200, FACING_NORTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sGateEntrances[] = {IN(1, 184, 206, FACING_NORTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sShoreEntrances[] = {IN(1, 104, 216, FACING_SOUTH), {SCENE_TABLE_END}};
static const struct SceneEntrance sKalayEntrances[] = {IN(1, 226, 182, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sCinderExits[] = {SCENE_EXITS(Cinderpost), SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_CINDERPOST)), SCENE_EXIT(3, BrokenPillar, 1), SCENE_EXITS_END};
static const u32 sPillarExits[] = {SCENE_EXITS(BrokenPillar), SCENE_EXIT(1, Cinderpost, 3), SCENE_EXIT(2, LavaAltar, 1), SCENE_EXIT(3, WarningGalleries, 1), SCENE_EXITS_END};
static const u32 sAltarExits[] = {SCENE_EXITS(LavaAltar), SCENE_EXIT(1, BrokenPillar, 2), SCENE_EXITS_END};
static const u32 sGalleryExits[] = {SCENE_EXITS(WarningGalleries), SCENE_EXIT(1, BrokenPillar, 3), SCENE_EXIT(2, TheSeal, 1), SCENE_EXITS_END};
static const u32 sSealExits[] = {SCENE_EXITS(TheSeal), SCENE_EXIT(1, WarningGalleries, 2), SCENE_EXIT(2, SunSide, 1), SCENE_EXITS_END};
static const u32 sSideExits[] = {SCENE_EXITS(SunSide), SCENE_EXIT(1, TheSeal, 3), SCENE_EXIT(4, CourtDay, 1), SCENE_EXITS_END};
static const u32 sCourtExits[] = {SCENE_EXITS(CourtDay), SCENE_EXIT(4, SunSide, 2), SCENE_EXITS_END};
static const u32 sGateExits[] = {SCENE_EXITS(GateDay), SCENE_EXIT(1, ShoreDay, 1), SCENE_EXITS_END};
static const u32 sShoreExits[] = {SCENE_EXITS(ShoreDay), SCENE_EXIT(1, KalayDay, 1), SCENE_EXIT(2, Lalivero, 1), SCENE_EXITS_END};
static const u32 sKalayExits[] = {SCENE_EXITS(KalayDay), SCENE_EXIT(1, Lalivero, 1), SCENE_EXITS_END};
static const struct ActorTemplate sCinderActors[] = {
    STANDS(SPRITE_CINDER_WOMAN, 264, 398, FACING_EAST), KEEPS_FACING(SPRITE_FIRE, 290, 402, FACING_SOUTH),
    KEEPS_FACING(SPRITE_KAELEN, 364, 186, FACING_WEST), KEEPS_FACING(SPRITE_EBBA, 330, 190, FACING_EAST),
    STANDS(SPRITE_NERETH_CINDER_MINER, 474, 344, FACING_WEST), STANDS(SPRITE_NERETH_CINDER_WOMAN_MINER, 248, 438, FACING_NORTHEAST),
    STANDS(SPRITE_NERETH_CINDER_LAD, 236, 316, FACING_SOUTH), STANDS(SPRITE_NERETH_CINDER_OLD_MINER, 132, 524, FACING_SOUTH),
    FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sPillarActors[] = {
    KEEPS_FACING(SPRITE_KAELEN, 328, 186, FACING_SOUTH), KEEPS_FACING(SPRITE_EBBA, 232, 208, FACING_EAST), KEEPS_FACING(SPRITE_NERETH_CINDER_MINER, 152, 224, FACING_NORTH), KEEPS_FACING(SPRITE_NERETH_CINDER_WOMAN_MINER, 184, 238, FACING_WEST),
    KEEPS_FACING(SPRITE_NERETH_CINDER_OLD_MINER, 128, 206, FACING_EAST), KEEPS_FACING(SPRITE_VAELEN, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_PERSEPHONE, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_CINDERBACK, -64, -64, FACING_SOUTH),
    FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sAltarActors[] = {
    STANDS(SPRITE_KAELEN, 376, 440, FACING_WEST), STANDS(SPRITE_EBBA, 424, 436, FACING_WEST), STANDS(SPRITE_NERETH_CINDER_MINER, 440, 470, FACING_WEST), STANDS(SPRITE_NERETH_CINDER_WOMAN_MINER, 404, 478, FACING_NORTHWEST),
    STANDS(SPRITE_NERETH_CINDER_OLD_MINER, 472, 446, FACING_WEST), KEEPS_FACING(SPRITE_PERSEPHONE, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_CINDERBACK, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_MENARDI_ATROPOS, -64, -64, FACING_SOUTH),
    FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sGalleryActors[] = {
    KEEPS_FACING(SPRITE_WRAITH_UNHOODED, 624, 206, FACING_NORTH), KEEPS_FACING(SPRITE_ACHLYS, -64, -64, FACING_SOUTH), KEEPS_FACING(SPRITE_NEMESIS, -64, -64, FACING_WEST), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sSealActors[] = {
    KEEPS_FACING(SPRITE_VAELEN, 288, 216, FACING_NORTH), KEEPS_FACING(SPRITE_ACHLYS, 256, 232, FACING_SOUTH), KEEPS_FACING(SPRITE_KAELEN, -64, -64, FACING_NORTH), KEEPS_FACING(SPRITE_VEYRA, -64, -64, FACING_NORTH), KEEPS_FACING(SPRITE_WRAITH_UNHOODED, -64, -64, FACING_NORTH),
    KEEPS_FACING(SPRITE_MYSTERY_SEEN, -64, -64, FACING_NORTH), KEEPS_FACING(SPRITE_HEART, -64, -64, FACING_NORTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sSideActors[] = {
    STANDS(SPRITE_NERETH_GIRL, -64, -64, FACING_SOUTH), STANDS(SPRITE_NERETH_CALE, -64, -64, FACING_SOUTH), STANDS(SPRITE_NERETH_TILLY, -64, -64, FACING_SOUTH), STANDS(SPRITE_NERETH_BERIT, -64, -64, FACING_SOUTH), STANDS(SPRITE_NERETH_ELIN, -64, -64, FACING_SOUTH),
    STANDS(SPRITE_NERETH_CASSIAN, -64, -64, FACING_SOUTH), STANDS(SPRITE_NERETH_BRAM, -64, -64, FACING_SOUTH), STANDS(SPRITE_NERETH_SHOAL_BOY, -64, -64, FACING_SOUTH), STANDS(SPRITE_CINDER_WOMAN, -64, -64, FACING_SOUTH), STANDS(SPRITE_KAELEN, -64, -64, FACING_SOUTH),
    STANDS(SPRITE_EBBA, -64, -64, FACING_SOUTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sCourtActors[] = {
    KEEPS_FACING(SPRITE_NERETH_REGISTRAR, 144, 152, FACING_SOUTH), KEEPS_FACING(SPRITE_MAELIS, 144, 196, FACING_NORTH), KEEPS_FACING(SPRITE_VEYRA, 144, 262, FACING_NORTH), KEEPS_FACING(SPRITE_NERETH_LADY, 192, 184, FACING_WEST), KEEPS_FACING(SPRITE_NERETH_KEEPER, 100, 184, FACING_EAST), {SCENE_TABLE_END},
};
static const struct ActorTemplate sGateActors[] = {FRIENDS, {SCENE_TABLE_END}};
static const struct ActorTemplate sShoreActors[] = {
    KEEPS_FACING(SPRITE_SARAH, 232, 200, FACING_WEST), KEEPS_FACING(SPRITE_SOLDIER, 56, 184, FACING_EAST), STANDS(SPRITE_WOMAN_IN_GREEN_DRESS, 136, 296, FACING_EAST), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sKalayActors[] = {
    KEEPS_FACING(SPRITE_WRAITH_UNHOODED, 232, 142, FACING_NORTH), STANDS(SPRITE_BOY_WITH_FAIR_HAIR, 312, 128, FACING_NORTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct ActorTemplate sCliffActors[] = {
    KEEPS_FACING(SPRITE_VAELEN, 236, 162, FACING_NORTH), KEEPS_FACING(SPRITE_ACHLYS, 208, 186, FACING_NORTHEAST), KEEPS_FACING(SPRITE_LETHE, 280, 172, FACING_NORTH), KEEPS_FACING(SPRITE_NEMESIS, 256, 198, FACING_NORTH), FRIENDS, {SCENE_TABLE_END},
};
static const struct SceneEntrance sCliffEntrances[] = {IN(1, 236, 180, FACING_NORTH), {SCENE_TABLE_END}};
static const u32 sCliffExits[] = {SCENE_EXITS(CliffDawn), SCENE_EXITS_END};
static const struct Trigger sCliffTriggers[] = {{TRIGGER_RAISED, CLIFF_DAWN, CONDITION_ALWAYS, EVENT(Cliff_Dawn)}, {TRIGGERS_END}};
static const struct Trigger sGateTriggers[] = {{TRIGGER_RAISED, AFTER_GATE, CONDITION_ALWAYS, EVENT(After_Gate)}, {TRIGGERS_END}};
static const struct Trigger sShoreTriggers[] = {{TRIGGER_RAISED, AFTER_SARAH, CONDITION_ALWAYS, EVENT(After_Sarah)}, {TRIGGERS_END}};
static const struct Trigger sKalayTriggers[] = {{TRIGGER_RAISED, AFTER_KALAY, CONDITION_ALWAYS, EVENT(After_Kalay)}, {TRIGGERS_END}};
static const struct Trigger sCourtTriggers[] = {{TRIGGER_RAISED, COURT_SITS, CONDITION_ALWAYS, EVENT(Court_Sits)}, {TRIGGERS_END}};
static const struct Trigger sCinderTriggers[] = {
    {TRIGGER_RAISED, CINDER_EAT, CONDITION_ALWAYS, EVENT(Cinder_Cook)}, {TRIGGER_RAISED, CINDER_KAELEN, CONDITION_ALWAYS, EVENT(Cinder_Mine)},
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3},
    TALK(ACTOR_CINDER_COOK, CONDITION_ALWAYS, EVENT(Cinder_Bowl)),
    TALK(ACTOR_CINDER_MINER, FLAG_SUN_SEEN, MSGNO(MsgCinderMinerDug)), TALK(ACTOR_CINDER_MINER, IF_FLAG_SET(FLAG_SUN_SEEN), MSGNO(MsgCinderMinerAfter)),
    TALK(ACTOR_CINDER_WOMAN_MINER, FLAG_SUN_SEEN, MSGNO(MsgCinderMinerKaelen)), TALK(ACTOR_CINDER_WOMAN_MINER, IF_FLAG_SET(FLAG_SUN_SEEN), MSGNO(MsgCinderMinerHome)),
    TALK(ACTOR_CINDER_LAD, CONDITION_ALWAYS, MSGNO(MsgCinderMinerLad)),
    TALK(ACTOR_CINDER_OLD_MINER, CONDITION_ALWAYS, MSGNO(MsgCinderMinerOld)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, MSGNO(MsgCinderAsleep)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 42, CONDITION_ALWAYS, MSGNO(MsgCinderPots)},
    {TRIGGERS_END},
};
static const struct Trigger sPillarTriggers[] = {
    {TRIGGER_RAISED, PILLAR_KAELEN, CONDITION_ALWAYS, EVENT(Pillar_Kaelen)}, {TRIGGER_RAISED, PILLAR_GATE_FALLS, CONDITION_ALWAYS, EVENT(Pillar_Falls)}, {TRIGGER_RAISED, PILLAR_UP, CONDITION_ALWAYS, EVENT(Pillar_AtTheWayUp)},
    {TRIGGER_RAISED, PILLAR_AFTER_BEAST, CONDITION_ALWAYS, EVENT(Pillar_BeastGone)}, {TRIGGER_RAISED, PILLAR_STUCK, CONDITION_ALWAYS, EVENT(Pillar_Back)},
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_PILLAR_BACK), 2}, {TRIGGER_EXIT, 3, IF_FLAG_SET(FLAG_CINDERBACK_WON), 3},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 45, CONDITION_ALWAYS, EVENT(Pillar_AtTheGate)}, {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_PILLAR_CHEST, FIND_ITEM(ITEM_WATER_OF_LIFE)}, {TRIGGERS_END},
};
static const struct Trigger sAltarTriggers[] = {
    {TRIGGER_RAISED, ALTAR_BEAST, CONDITION_ALWAYS, EVENT(Altar_Beast)}, {TRIGGER_RAISED, ALTAR_AFTER_BEAST, CONDITION_ALWAYS, EVENT(Altar_Sword)}, {TRIGGER_RAISED, ALTAR_ATROPOS, CONDITION_ALWAYS, EVENT(Altar_Atropos)},
    {TRIGGER_RAISED, ALTAR_AFTER_ATROPOS, CONDITION_ALWAYS, EVENT(Altar_Fire)}, {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    TALK(ACTOR_ALTAR_KAELEN, CONDITION_ALWAYS, MSGNO(MsgAltarKaelenBreath)), TALK(ACTOR_ALTAR_EBBA, CONDITION_ALWAYS, EVENT(Altar_TalkEbba)), TALK(ACTOR_ALTAR_MINER, CONDITION_ALWAYS, MSGNO(MsgAltarMinerThanks)),
    TALK(ACTOR_ALTAR_MINER + 1, CONDITION_ALWAYS, MSGNO(MsgAltarMinerBoots)), {TRIGGERS_END},
};
static const struct Trigger sGalleryTriggers[] = {
    {TRIGGER_RAISED, GALLERY_WRAITH, CONDITION_ALWAYS, EVENT(Gallery_Wraith)}, {TRIGGER_RAISED, GALLERY_GUARDS, CONDITION_ALWAYS, EVENT(Gallery_Guards)}, {TRIGGER_RAISED, GALLERY_AFTER, CONDITION_ALWAYS, EVENT(Gallery_Down)},
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, {TRIGGER_EXIT, 2, IF_FLAG_SET(FLAG_SEAL_GUARDS_WON), 2}, TALK(ACTOR_GALLERY_NEMESIS, CONDITION_ALWAYS, MSGNO(MsgGuardsNemesisTalk)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 60, CONDITION_ALWAYS, EVENT(Gallery_Look0)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 61, CONDITION_ALWAYS, EVENT(Gallery_Look1)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 62, CONDITION_ALWAYS, EVENT(Gallery_Look2)},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 63, CONDITION_ALWAYS, EVENT(Gallery_Look3)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 64, CONDITION_ALWAYS, EVENT(Gallery_Look4)}, {EXAMINE_TRIGGER(EXAMINE_CHEST), 100, FLAG_GALLERY_CHEST, FIND_ITEM(ITEM_PSY_CRYSTAL)}, {TRIGGERS_END},
};
static const struct Trigger sSealTriggers[] = {
    {TRIGGER_RAISED, SEAL_VAELEN, CONDITION_ALWAYS, EVENT(Seal_Vaelen)}, {TRIGGER_RAISED, SEAL_AFTER, CONDITION_ALWAYS, EVENT(Seal_Beaten)}, {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 46, FLAG_VAELEN_WON, MSGNO(MsgSealDoor)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 46, IF_FLAG_SET(FLAG_VAELEN_WON), EVENT(Seal_Door)}, {TRIGGERS_END},
};
static const struct Trigger sSideTriggers[] = {
    {TRIGGER_RAISED, SUN_WREN, CONDITION_ALWAYS, EVENT(Sun_Wren)}, {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1}, TALK(ACTOR_SUN_SIDE_WREN, CONDITION_ALWAYS, MSGNO(MsgFarWrenTalk)), TALK(ACTOR_SUN_SIDE_CALE, CONDITION_ALWAYS, MSGNO(MsgFarCale)), TALK(ACTOR_SUN_SIDE_TILLY, CONDITION_ALWAYS, MSGNO(MsgFarTilly)), TALK(ACTOR_SUN_SIDE_BERIT, CONDITION_ALWAYS, MSGNO(MsgFarBerit)),
    TALK(ACTOR_SUN_SIDE_ELIN, CONDITION_ALWAYS, MSGNO(MsgFarElin)), TALK(ACTOR_SUN_SIDE_CASSIAN, CONDITION_ALWAYS, MSGNO(MsgFarCassian)), TALK(ACTOR_SUN_SIDE_BRAM, CONDITION_ALWAYS, MSGNO(MsgFarBram)), TALK(ACTOR_SUN_SIDE_PIM, CONDITION_ALWAYS, MSGNO(MsgFarPim)), TALK(ACTOR_SUN_SIDE_COOK, CONDITION_ALWAYS, MSGNO(MsgFarCook)), TALK(ACTOR_SUN_SIDE_KAELEN, CONDITION_ALWAYS, MSGNO(MsgFarKaelenHome)), TALK(ACTOR_SUN_SIDE_EBBA, CONDITION_ALWAYS, MSGNO(MsgFarEbba)),
    {EXAMINE_TRIGGER(EXAMINE_SILENT), 41, CONDITION_ALWAYS, MSGNO(MsgFarBedroll)}, {EXAMINE_TRIGGER(EXAMINE_SILENT), 43, CONDITION_ALWAYS, MSGNO(MsgFarSky)}, {TRIGGERS_END},
};
#define TABLE(what) (HERE(Cinderpost) ? sCinder##what : HERE(BrokenPillar) ? sPillar##what : HERE(LavaAltar) ? sAltar##what : HERE(WarningGalleries) ? sGallery##what : HERE(SunSide) ? sSide##what : HERE(CourtDay) ? sCourt##what : HERE(GateDay) ? sGate##what : HERE(ShoreDay) ? sShore##what : HERE(KalayDay) ? sKalay##what : HERE(CliffDawn) ? sCliff##what : sSeal##what)
const struct SceneEntrance *Scene_GetEntrances(void) { return TABLE(Entrances); }
const u32 *Scene_GetExits(void) { return TABLE(Exits); }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return TABLE(Actors); }
const struct Trigger *Scene_GetTriggers(void) { return TABLE(Triggers); }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
