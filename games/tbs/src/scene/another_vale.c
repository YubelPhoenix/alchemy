/// @file
/// "Another Vale", the playable prologue: the plaza of Vale in another world,
/// burning. A girl the game never names walks it, tries three doors, and finds
/// the Wise One watching. After the fight nobody is left to answer her.
///
/// Nothing here says what happened to the village, who she is, or whether he
/// would not, could not or might not help. START asks whether to skip to the
/// title, as the first screen says. The field menu is closed, so no save can be made in here, and
/// AnotherVale_RestoreNewGame undoes everything on the way out.

#include "graphics/palbuf.h"
#include "event_layer.h"
#include "actor_script.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "save_block.h"
#include "unit/overworld/overworld.h"
#include "unit/overworld/event_commands.h"
#include "sprite_ids.h"
#include "game.h"
#include "text/msg_ids.h"
#include "songs.h"
#include "heart_campaign.h"
#include "frame.h"
#include "engine_call.h"
#include "field.h"
#include "graphics.h"
#include "script_operands.h"
#include "resource_ids.h"
#include "keystate.h"
#include "speaker.h"
#include "system/io_reg.h"
#include "io_reg.h"
#include "audio_engine_symbols.h"
#include "task.h"
#include "map_grid_scroll.h"
#include "unit/window/window.h"
#include "another_vale.h"
#include "another_vale_film.h"
#include "eventforge_walk.h"

#include "menu_list.h"

/* The boss arena, a test build for the author alone. */
struct ArenaFight { s16 formation, song; s32 name; s16 first, second; };
enum { ARENA_CAST = ACTOR_FIRST_PLACED + 2, ARENA_FIRST = 100, ARENA_SECOND = 101, ARENA_GUARD = ACTOR_FIRST_PLACED };
enum { ARENA_STAGE_X = 312, ARENA_STAGE_Z = 252 };
static s16 sX, sZ; /* where the one who is talked to stands */
static const s16 sHomes[][2] = {
    {104, 216},
    {376, 344},
    {168, 216},
    {248, 392},
    {136, 216},
    {280, 152},
    {280, 392},
    {408, 184},
    {472, 216},
    {424, 264},
    {392, 264},
    {632, 408},
    {600, 152},
    {648, 152},
    {696, 152},
    {680, 264},
    {632, 264},
    {312, 392}
};
static const struct ArenaFight sFights[] = {
    {420, 68, MsgArenaAja0, ARENA_CAST + 0, -1},
    {386, 57, MsgArenaAshJenna0, ARENA_CAST + 1, -1},
    {384, 65, MsgArenaKegare0, ARENA_CAST + 2, -1},
    {383, 36, MsgArenaSarah0, ARENA_CAST + 3, -1},
    {430, 66, MsgArenaJezera0, ARENA_CAST + 4, -1},
    {390, 33, MsgArenaWraith0, ARENA_CAST + 5, -1},
    {391, 36, MsgArenaAtropos0, ARENA_CAST + 6, -1},
    {385, 13, MsgArenaHeart0, ARENA_CAST + 7, -1},
    {388, 69, MsgArenaMystery0, ARENA_CAST + 8, -1},
    {389, 36, MsgArenaMystery1, ARENA_CAST + 8, ARENA_CAST + 7},
    {438, 49, MsgArenaVeyra0, ARENA_CAST + 9, -1},
    {446, 36, MsgArenaCorvus0, ARENA_CAST + 10, -1},
    {451, 36, MsgArenaDresk0, ARENA_CAST + 11, -1},
    {462, 48, MsgArenaMaelis0, ARENA_CAST + 12, -1},
    {463, 47, MsgArenaVaelen0, ARENA_CAST + 13, -1},
    {460, 47, MsgArenaVaelen1, ARENA_CAST + 13, ARENA_CAST + 14},
    {456, 36, MsgArenaLethe0, ARENA_CAST + 15, -1},
    {458, 36, MsgArenaLethe1, ARENA_CAST + 15, ARENA_CAST + 16},
    {457, 36, MsgArenaNemesis0, ARENA_CAST + 16, -1},
    {459, 36, MsgArenaNemesis1, ARENA_CAST + 16, ARENA_CAST + 14},
    {464, 36, MsgArenaAchlys0, ARENA_CAST + 14, -1},
    {447, 36, MsgArenaSaltmaw0, -1, -1},
    {453, 36, MsgArenaMoth0, -1, -1},
    {429, 36, MsgArenaSentinel0, -1, -1},
    {431, 36, MsgArenaRusk0, ARENA_CAST + 17, -1},
    {396, 36, MsgArenaGolem0, -1, -1},
    {404, 36, MsgArenaDune0, -1, -1},
    {409, 36, MsgArenaLens0, -1, -1},
    {410, 36, MsgArenaRite0, -1, -1},
    {427, 36, MsgArenaBeast0, -1, -1},
    {450, 36, MsgArenaOssuary0, -1, -1},
};
enum { ARENA_FIGHTS = 31, ARENA_ROWS = 8, ARENA_RETURN = 10 };
#define ARENA_BEATEN (gSaveBlock.unusedAfterPrizes)          /* one a fight */
#define ARENA_PENDING (gSaveBlock.unusedAfterPrizes[60])     /* 1 + the fight */
#define ARENA_LEVEL (gSaveBlock.unusedAfterPrizes[61])
#define ARENA_GREETED (gSaveBlock.unusedAfterPrizes[62])
#define ARENA_AT_HOME (gSaveBlock.unusedAfterPrizes[59])     /* she was talked to where she stands */
#define ARENA_LAST (gSaveBlock.unusedAfterPrizes[63])        /* where the list stood */
static void (*const sSetParty)(void) = AnotherVale_PrepareParty;
static void Arena_Line(s32 message) { FieldMessage_Show(message, FIELD_MESSAGE_ZOOM); }
static struct Window *Arena_DrawList(s32 page) {
  struct Window *window = Window_Create(4, 0, 22, ARENA_ROWS * 2 + 3, WINDOW_FLAG_INSTANT);
  s32 i;
  for (i = 0; i < ARENA_ROWS && page * ARENA_ROWS + i < ARENA_FIGHTS; i++) {
    Text_DrawMessage(sFights[page * ARENA_ROWS + i].name, window, 14, i * 15 + 2);
    if (ARENA_BEATEN[page * ARENA_ROWS + i]) Text_DrawMessage(MsgArenaStar, window, 148, i * 15 + 2);
  }
  Text_DrawMessageAsTiles(MsgArenaPageUp, window, 8, ARENA_ROWS * 15 + 6);
  return window;
}
/* The fight he wants, or -1. */
static s32 Arena_Choose(void) {
  struct MenuSprite cursor;
  struct Window *window;
  s32 slot, at = ARENA_LAST, page = at / ARENA_ROWS, row = at % ARENA_ROWS, pages = (ARENA_FIGHTS + ARENA_ROWS - 1) / ARENA_ROWS, turned, rows;
  window = Arena_DrawList(page);
  MenuArrow_Create(&cursor, &slot);
  WaitFrames(4);
  for (;;) {
    rows = ARENA_FIGHTS - page * ARENA_ROWS;
    if (rows > ARENA_ROWS) rows = ARENA_ROWS;
    if (row >= rows) row = rows - 1;
    MenuArrow_SetPosition(&cursor, 38, 8 + row * 15);
    WaitFrames(1);
    if (gKeysPressed & KEY_A) { Event_PlaySong(SE_MENU_CONFIRM); at = page * ARENA_ROWS + row; ARENA_LAST = at; break; }
    if (gKeysPressed & KEY_B) { Event_PlaySong(SE_MENU_CANCEL); at = -1; break; }
    if (gKeysRepeat & KEY_DOWN) { Event_PlaySong(SE_MENU_CURSOR_MOVE); row = row + 1 < rows ? row + 1 : 0; }
    if (gKeysRepeat & KEY_UP) { Event_PlaySong(SE_MENU_CURSOR_MOVE); row = row ? row - 1 : rows - 1; }
    turned = gKeysRepeat & KEY_RIGHT ? 1 : gKeysRepeat & KEY_LEFT ? -1 : 0;
    if (turned) {
      Event_PlaySong(SE_MENU_CURSOR_MOVE);
      page = (page + turned + pages) % pages;
      Window_Close(window, 1);
      WaitFrames(2);
      window = Arena_DrawList(page);
    }
  }
  MenuArrow_Release(slot);
  Window_Close(window, 2);
  WaitFrames(8);
  return at;
}
/* Who says what, before a fight (0), after a win (1) or a loss (2). */
static const struct ArenaSaid { s16 formation, when, who; s32 message; } sSaid[] = {
    {420, 0, ARENA_FIRST, MsgArenaSaid000},
    {420, 0, ACTOR_MIA, MsgArenaSaid001},
    {420, 0, ARENA_FIRST, MsgArenaSaid002},
    {420, 0, ACTOR_PARTY_LEADER, MsgArenaSaid003},
    {386, 0, ARENA_FIRST, MsgArenaSaid004},
    {386, 0, ACTOR_IVAN, MsgArenaSaid005},
    {386, 0, ARENA_FIRST, MsgArenaSaid006},
    {386, 0, ACTOR_PARTY_LEADER, MsgArenaSaid007},
    {384, 0, ARENA_FIRST, MsgArenaSaid008},
    {384, 0, ACTOR_MIA, MsgArenaSaid009},
    {384, 0, ARENA_FIRST, MsgArenaSaid010},
    {384, 0, ACTOR_PARTY_LEADER, MsgArenaSaid011},
    {383, 0, ARENA_FIRST, MsgArenaSaid012},
    {383, 0, ACTOR_IVAN, MsgArenaSaid013},
    {383, 0, ARENA_FIRST, MsgArenaSaid014},
    {383, 0, ACTOR_PARTY_LEADER, MsgArenaSaid015},
    {430, 0, ARENA_FIRST, MsgArenaSaid016},
    {430, 0, ACTOR_MIA, MsgArenaSaid017},
    {430, 0, ARENA_FIRST, MsgArenaSaid018},
    {430, 0, ACTOR_PARTY_LEADER, MsgArenaSaid019},
    {390, 0, ARENA_FIRST, MsgArenaSaid020},
    {390, 0, ACTOR_GARET, MsgArenaSaid021},
    {390, 0, ACTOR_IVAN, MsgArenaSaid022},
    {390, 0, ARENA_FIRST, MsgArenaSaid023},
    {390, 0, ACTOR_IVAN, MsgArenaSaid024},
    {390, 0, ARENA_FIRST, MsgArenaSaid025},
    {390, 0, ACTOR_PARTY_LEADER, MsgArenaSaid026},
    {391, 0, ARENA_FIRST, MsgArenaSaid027},
    {391, 0, ACTOR_GARET, MsgArenaSaid028},
    {391, 0, ARENA_FIRST, MsgArenaSaid029},
    {391, 0, ACTOR_PARTY_LEADER, MsgArenaSaid030},
    {385, 0, ARENA_FIRST, MsgArenaSaid031},
    {385, 0, ACTOR_PARTY_LEADER, MsgArenaSaid032},
    {385, 0, ARENA_FIRST, MsgArenaSaid033},
    {385, 0, ACTOR_MIA, MsgArenaSaid034},
    {385, 0, ARENA_FIRST, MsgArenaSaid035},
    {388, 0, ARENA_FIRST, MsgArenaSaid036},
    {388, 0, ACTOR_IVAN, MsgArenaSaid037},
    {388, 0, ARENA_FIRST, MsgArenaSaid038},
    {388, 0, ACTOR_PARTY_LEADER, MsgArenaSaid039},
    {388, 0, ARENA_FIRST, MsgArenaSaid040},
    {389, 0, ARENA_FIRST, MsgArenaSaid041},
    {389, 0, ARENA_SECOND, MsgArenaSaid042},
    {389, 0, ARENA_FIRST, MsgArenaSaid043},
    {389, 0, ACTOR_GARET, MsgArenaSaid044},
    {389, 0, ACTOR_PARTY_LEADER, MsgArenaSaid045},
    {438, 0, ARENA_FIRST, MsgArenaSaid046},
    {438, 0, ACTOR_PARTY_LEADER, MsgArenaSaid047},
    {438, 0, ARENA_FIRST, MsgArenaSaid048},
    {438, 0, ACTOR_GARET, MsgArenaSaid049},
    {446, 0, ARENA_FIRST, MsgArenaSaid050},
    {446, 0, ACTOR_MIA, MsgArenaSaid051},
    {446, 0, ARENA_FIRST, MsgArenaSaid052},
    {446, 0, ACTOR_PARTY_LEADER, MsgArenaSaid053},
    {451, 0, ARENA_FIRST, MsgArenaSaid054},
    {451, 0, ACTOR_GARET, MsgArenaSaid055},
    {451, 0, ARENA_FIRST, MsgArenaSaid056},
    {451, 0, ACTOR_PARTY_LEADER, MsgArenaSaid057},
    {462, 0, ACTOR_IVAN, MsgArenaSaid058},
    {462, 0, ARENA_FIRST, MsgArenaSaid059},
    {462, 0, ACTOR_PARTY_LEADER, MsgArenaSaid060},
    {462, 0, ARENA_FIRST, MsgArenaSaid061},
    {463, 0, ARENA_FIRST, MsgArenaSaid062},
    {463, 0, ACTOR_GARET, MsgArenaSaid063},
    {463, 0, ARENA_FIRST, MsgArenaSaid064},
    {463, 0, ACTOR_PARTY_LEADER, MsgArenaSaid065},
    {460, 0, ARENA_FIRST, MsgArenaSaid066},
    {460, 0, ARENA_SECOND, MsgArenaSaid067},
    {460, 0, ACTOR_IVAN, MsgArenaSaid068},
    {460, 0, ACTOR_PARTY_LEADER, MsgArenaSaid069},
    {456, 0, ARENA_FIRST, MsgArenaSaid070},
    {456, 0, ACTOR_MIA, MsgArenaSaid071},
    {456, 0, ARENA_FIRST, MsgArenaSaid072},
    {456, 0, ACTOR_GARET, MsgArenaSaid073},
    {456, 0, ACTOR_PARTY_LEADER, MsgArenaSaid074},
    {458, 0, ARENA_FIRST, MsgArenaSaid075},
    {458, 0, ARENA_SECOND, MsgArenaSaid076},
    {458, 0, ACTOR_IVAN, MsgArenaSaid077},
    {458, 0, ARENA_FIRST, MsgArenaSaid078},
    {458, 0, ACTOR_PARTY_LEADER, MsgArenaSaid079},
    {457, 0, ARENA_FIRST, MsgArenaSaid080},
    {457, 0, ACTOR_MIA, MsgArenaSaid081},
    {457, 0, ARENA_FIRST, MsgArenaSaid082},
    {457, 0, ACTOR_PARTY_LEADER, MsgArenaSaid083},
    {459, 0, ARENA_SECOND, MsgArenaSaid084},
    {459, 0, ARENA_FIRST, MsgArenaSaid085},
    {459, 0, ACTOR_GARET, MsgArenaSaid086},
    {459, 0, ACTOR_PARTY_LEADER, MsgArenaSaid087},
    {431, 0, ARENA_FIRST, MsgArenaSaid088},
    {431, 0, ACTOR_GARET, MsgArenaSaid089},
    {431, 0, ARENA_FIRST, MsgArenaSaid090},
    {431, 0, ACTOR_MIA, MsgArenaSaid091},
    {431, 0, ACTOR_IVAN, MsgArenaSaid092},
    {431, 0, ACTOR_PARTY_LEADER, MsgArenaSaid093},
    {464, 0, ARENA_FIRST, MsgArenaSaid094},
    {464, 0, ACTOR_MIA, MsgArenaSaid095},
    {464, 0, ARENA_FIRST, MsgArenaSaid096},
    {464, 0, ACTOR_PARTY_LEADER, MsgArenaSaid097},
    {431, 1, ARENA_FIRST, MsgArenaSaid098},
    {420, 1, ARENA_FIRST, MsgArenaSaid099},
    {386, 1, ARENA_FIRST, MsgArenaSaid100},
    {384, 1, ARENA_FIRST, MsgArenaSaid101},
    {383, 1, ARENA_FIRST, MsgArenaSaid102},
    {430, 1, ARENA_FIRST, MsgArenaSaid103},
    {390, 1, ACTOR_IVAN, MsgArenaSaid104},
    {390, 1, ARENA_FIRST, MsgArenaSaid105},
    {391, 1, ARENA_FIRST, MsgArenaSaid106},
    {385, 1, ARENA_FIRST, MsgArenaSaid107},
    {388, 1, ARENA_FIRST, MsgArenaSaid108},
    {389, 1, ARENA_FIRST, MsgArenaSaid109},
    {438, 1, ARENA_FIRST, MsgArenaSaid110},
    {446, 1, ARENA_FIRST, MsgArenaSaid111},
    {451, 1, ARENA_FIRST, MsgArenaSaid112},
    {462, 1, ARENA_FIRST, MsgArenaSaid113},
    {463, 1, ARENA_FIRST, MsgArenaSaid114},
    {460, 1, ARENA_FIRST, MsgArenaSaid114},
    {456, 1, ARENA_FIRST, MsgArenaSaid115},
    {458, 1, ARENA_FIRST, MsgArenaSaid115},
    {457, 1, ARENA_FIRST, MsgArenaSaid116},
    {459, 1, ARENA_FIRST, MsgArenaSaid116},
    {464, 1, ARENA_FIRST, MsgArenaSaid117},
    {390, 2, ARENA_FIRST, MsgArenaSaid118},
};
extern const struct ActorTemplate sActors[];
static s32 Arena_HasWords(s32 fight, s32 when) {
  u32 i;
  for (i = 0; i < sizeof(sSaid) / sizeof(sSaid[0]); i++)
    if (sSaid[i].formation == sFights[fight].formation && sSaid[i].when == when) return 1;
  return 0;
}
static void Arena_Talk(s32 fight, s32 when) {
  u32 i;
  for (i = 0; i < sizeof(sSaid) / sizeof(sSaid[0]); i++) {
    s32 who = sSaid[i].who;
    if (sSaid[i].formation != sFights[fight].formation || sSaid[i].when != when) continue;
    Event_SetMessageId(sSaid[i].message);
    if (who >= ARENA_FIRST) {
      s32 actor = who == ARENA_FIRST ? sFights[fight].first : sFights[fight].second, sprite = sActors[actor - ACTOR_FIRST_PLACED].sprite;
      s32 face = sprite == SPRITE_ALDERWATCH_AJA || sprite == SPRITE_ASH_JENNA || sprite == SPRITE_KEGARE || sprite == SPRITE_SARAH || sprite == SPRITE_JEZERA_UNVEILED ||
                 sprite == SPRITE_HEART || sprite == SPRITE_MYSTERY_SEEN || sprite == SPRITE_MENARDI_ATROPOS;
      s32 flag = sprite == SPRITE_ASH_JENNA ? FLAG_DARK_ASH_JENNA_SPEAKING : sprite == SPRITE_SARAH ? FLAG_DARK_SARAH_SPEAKING : 0;
      if (flag) GameFlag_Set(flag); /* their faces are asked for by a flag */
      Event_ShowMessageThenWait(actor | SPEAKER_WINDOW_ABOVE | (face ? SPEAKER_PORTRAIT_LEFT : 0), 0, 10);
      if (face) Portrait_CloseWindow(actor);
      if (flag) GameFlag_Clear(flag);
    } else {
      Event_ShowMessageThenWait(who | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0, 10);
      Portrait_CloseWindow(who);
    }
  }
}
static void Arena_Stand(s32 who, s32 x, s32 z, s32 facing) {
  Actor_SetPosition(who, PIXELS(x), PIXELS(z));
  Actor_ConfigureSpriteColor(who, SPRITE_COLOR_NORMAL);
  Actor_FaceDirection(who, facing, 0);
}
/* Where a fight is talked over: a pair, or a fight picked from the list, in the middle of the hall; otherwise where she stands. */
static void Arena_FindPlace(s32 fight, s32 home) {
  if (home && sFights[fight].second < 0) {
    sX = sHomes[sFights[fight].first - ARENA_CAST][0];
    sZ = sHomes[sFights[fight].first - ARENA_CAST][1];
  } else {
    sX = ARENA_STAGE_X;
    sZ = ARENA_STAGE_Z;
  }
}
static const s16 sLine[4][2] = {{-12, 28}, {12, 28}, {-14, 48}, {14, 48}}; /* the four of them, two and two: clear of walls and of her portrait */
static void Arena_Places(s32 fight) {
  s32 two = sFights[fight].second >= 0, i;
  for (i = ACTOR_PARTY_LEADER; i <= ACTOR_MIA; i++) Arena_Stand(i, sX + sLine[i][0], sZ + sLine[i][1], FACING_NORTH);
  Arena_Stand(sFights[fight].first, two ? sX - 14 : sX, sZ, FACING_SOUTH);
  if (two) Arena_Stand(sFights[fight].second, sX + 14, sZ, FACING_SOUTH);
}
static void Arena_Dark(s32 dark) {
  PaletteFade_SetTarget(dark ? RGB(0, 0, 0) : PALETTE_TINT_NONE, PALETTES_ALL);
  PaletteFade_StartInterpolation(20);
  Event_WaitFrames(24);
}
/* She is talked to where she stands: the other three step out beside him. */
static void Arena_StepUp(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 i, x = leader->x.fixed, z = leader->z.fixed;
  for (i = ACTOR_GARET; i <= ACTOR_MIA; i++) {
    Actor_SetPosition(i, x, z);
    Actor_ConfigureSpriteColor(i, SPRITE_COLOR_NORMAL);
  }
  for (i = ACTOR_MIA; i >= ACTOR_PARTY_LEADER; i--) Actor_WalkTo(i, sX + sLine[i][0], sZ + sLine[i][1]);
  for (i = ACTOR_PARTY_LEADER; i <= ACTOR_MIA; i++) {
    Actor_WaitForMoveById(i);
    Actor_FaceDirection(i, FACING_NORTH, 0);
  }
  Event_WaitFrames(10);
}
/* And back into him; whoever left her place goes home. */
static void Arena_StepBack(s32 fight) {
  s32 i, one = sFights[fight].first, two = sFights[fight].second;
  if (sX == ARENA_STAGE_X) {
    Arena_Dark(1);
    Actor_SetPosition(one, PIXELS(sHomes[one - ARENA_CAST][0]), PIXELS(sHomes[one - ARENA_CAST][1]));
    if (two >= 0) Actor_SetPosition(two, PIXELS(sHomes[two - ARENA_CAST][0]), PIXELS(sHomes[two - ARENA_CAST][1]));
    for (i = ACTOR_GARET; i <= ACTOR_MIA; i++) Actor_SetPosition(i, 0, 0);
    Arena_Dark(0);
    return;
  }
  for (i = ACTOR_GARET; i <= ACTOR_MIA; i++) Actor_WalkTo(i, sX + sLine[0][0], sZ + sLine[0][1]);
  for (i = ACTOR_GARET; i <= ACTOR_MIA; i++) {
    Actor_WaitForMoveById(i);
    Actor_SetPosition(i, 0, 0);
  }
}
static void Arena_Fight(s32 fight) {
  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (!gFieldWork->encounter) return;
  gFieldWork->encounter = sFights[fight].formation;
  gSaveBlock.special = (u16)(s32)&ResourceId_IrisArenaBackdrop;
  gSaveBlock.battleMusic = sFights[fight].song;
  gSaveBlock.sequenceResult = 0;
  if (sFights[fight].formation == 383) {
    GameFlag_Set(FLAG_DARK_SARAH_STAGE_BIT0);
    GameFlag_Set(FLAG_DARK_SARAH_STAGE_BIT1);
  }
  ARENA_PENDING = 1 + fight;
  Event_SetAfterBattleDestination((s32)&SceneId_AnotherVale, ARENA_RETURN);
  Event_SetDefeatDestination((s32)&SceneId_AnotherVale, ARENA_RETURN);
  Battle_SetType(BATTLE_TYPE_SCRIPTED);
}
static void Arena_Keeper(void) {
  s32 fight;
  Event_Start();
  Arena_Line(MsgArenaAsk);
  fight = Arena_Choose();
  if (fight >= 0) {
    if (sFights[fight].first >= 0) {
      Arena_FindPlace(fight, 0);
      Arena_Dark(1);
      Arena_Places(fight);
      MapGrid_CenterOnFollowedPoint();
      WaitFrames(1);
      Arena_Dark(0);
      Arena_Talk(fight, 0);
    }
    ARENA_AT_HOME = 0;
    Arena_Fight(fight);
  }
  Event_End();
}
/* Whoever stands about the hall: talk to her, and it is her fight. */
static void Arena_Meet(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 who = ARENA_CAST, i, best = 0x7fffffff;
  for (i = 0; i < (s32)(sizeof(sHomes) / sizeof(sHomes[0])); i++) { /* the nearest one is the one he spoke to */
    s32 dx = (leader->x.fixed >> 16) - sHomes[i][0], dz = (leader->z.fixed >> 16) - sHomes[i][1];
    if (dx * dx + dz * dz < best) {
      best = dx * dx + dz * dz;
      who = ARENA_CAST + i;
    }
  }
  for (i = 0; i < ARENA_FIGHTS && (sFights[i].first != who || sFights[i].second >= 0); i++) {}
  if (i == ARENA_FIGHTS) return;
  Event_Start();
  ARENA_LAST = i;
  Arena_FindPlace(i, 1);
  Actor_FaceDirection(who, FACING_SOUTH, 0);
  Arena_StepUp();
  Arena_Talk(i, 0);
  ARENA_AT_HOME = 1;
  Arena_Fight(i);
  Event_End();
}
static void Arena_Trainer(void) {
  static const s32 names[3] = {MsgArenaLv30, MsgArenaLv36, MsgArenaLv45};
  struct MenuSprite cursor;
  struct Window *window;
  s32 slot, row = ARENA_LEVEL, i;
  Event_Start();
  Arena_Line(MsgArenaHow);
  window = Window_Create(6, 5, 20, 8, WINDOW_FLAG_INSTANT);
  for (i = 0; i < 3; i++) Text_DrawMessage(names[i], window, 14, i * 15 + 2);
  MenuArrow_Create(&cursor, &slot);
  WaitFrames(4);
  for (;;) {
    MenuArrow_SetPosition(&cursor, 54, 48 + row * 15);
    WaitFrames(1);
    if (gKeysPressed & KEY_A) { Event_PlaySong(SE_MENU_CONFIRM); break; }
    if (gKeysPressed & KEY_B) { Event_PlaySong(SE_MENU_CANCEL); row = -1; break; }
    if (gKeysRepeat & KEY_DOWN) { Event_PlaySong(SE_MENU_CURSOR_MOVE); row = row < 2 ? row + 1 : 0; }
    if (gKeysRepeat & KEY_UP) { Event_PlaySong(SE_MENU_CURSOR_MOVE); row = row ? row - 1 : 2; }
  }
  MenuArrow_Release(slot);
  Window_Close(window, 2);
  WaitFrames(8);
  if (row >= 0) {
    ARENA_LEVEL = row;
    sSetParty();
    Arena_Line(MsgArenaLevelSet);
  }
  Event_End();
}
static struct SceneEntrance sEntrances[] = {
    {ANOTHER_VALE_FROM_FILE_SCREEN, CONDITION_ALWAYS, 312, 0, 296, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ARENA_RETURN, CONDITION_ALWAYS, 300, 0, 280, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const u32 sExits[] = {SCENE_EXITS(AnotherVale), SCENE_EXITS_END};
const struct ActorTemplate sActors[] = {
    {SPRITE_WARRIOR_IN_GOLDEN_HELMET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(280), 0, PIXELS(248), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {SPRITE_MAN_WITH_DARK_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(344), 0, PIXELS(248), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {SPRITE_ALDERWATCH_AJA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(104), 0, PIXELS(216), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_ASH_JENNA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(376), 0, PIXELS(344), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_KEGARE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(168), 0, PIXELS(216), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_SARAH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(248), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_JEZERA_UNVEILED, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(136), 0, PIXELS(216), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_WRAITH_UNHOODED, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(280), 0, PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MENARDI_ATROPOS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(280), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_HEART, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(408), 0, PIXELS(184), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MYSTERY_SEEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(472), 0, PIXELS(216), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_VEYRA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(424), 0, PIXELS(264), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_CORVUS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(392), 0, PIXELS(264), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_DRESK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(632), 0, PIXELS(408), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MAELIS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(600), 0, PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_VAELEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(648), 0, PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_ACHLYS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(696), 0, PIXELS(152), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_LETHE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(680), 0, PIXELS(264), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NEMESIS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(632), 0, PIXELS(264), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_WARRIOR_IN_GOLDEN_HELMET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(312), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {ACTOR_GARET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0},
    {ACTOR_IVAN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0},
    {ACTOR_MIA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, FACING_NORTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
static const struct Trigger sTriggers[] = {
    {TRIGGER_TALK, ACTOR_FIRST_PLACED, CONDITION_ALWAYS, EVENT(Arena_Keeper)},
    {TRIGGER_TALK, ACTOR_FIRST_PLACED + 1, CONDITION_ALWAYS, EVENT(Arena_Trainer)},
    {TRIGGER_TALK, ARENA_CAST + 0, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 1, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 2, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 3, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 4, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 5, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 6, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 7, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 8, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 9, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 10, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 11, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 12, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 13, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 14, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 15, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 16, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 17, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGERS_END},
};
// The keeper and direct challenges share one completion list. Leave only
// when the last previously unbeaten encounter is won, after its dialogue.
static s32 Arena_RecordVictory(s32 fight) {
  s32 i;
  if (ARENA_BEATEN[fight])
    return 0;
  ARENA_BEATEN[fight] = 1;
  for (i = 0; i < ARENA_FIGHTS; i++)
    if (!ARENA_BEATEN[i])
      return 0;
  return 1;
}

static void Arena_Result(s32 line, s32 finished) {
  if (!finished) {
    Arena_Line(line);
    return;
  }
  Arena_Line(MsgArenaComplete);
  Sound_PlaySong(SONG_FADE_OUT_BGM);
  Arena_Dark(1);
  Event_SetDestination((s32)&SceneId_FileScreen, FILE_SCREEN_FROM_SANCTUM);
}

s32 AnotherVale_Initialize(void) {
  s32 finished = 0;
  s32 pending = ARENA_PENDING, won = gSaveBlock.sequenceResult > 0 && gSaveBlock.sequenceResult != 999, line = 0;
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  GameFlag_Set(FLAG_NYTHERA_CONTAINED); /* Jezera's face is known */
  if (pending && gSaveBlock.entrance == ARENA_RETURN) {
    ARENA_PENDING = 0;
    Party_RestoreHpPp(1);
    if (won) finished = Arena_RecordVictory(pending - 1);
    line = won ? MsgArenaWon : MsgArenaLost;
  } else if (!ARENA_GREETED) {
    ARENA_GREETED = 1;
    line = MsgArenaWelcome;
  }
  if (line == MsgArenaWon || line == MsgArenaLost) {
    s32 fight = pending - 1, when = won ? 1 : 2;
    if (sFights[fight].first >= 0 && Arena_HasWords(fight, when)) {
      Event_Start();
      Arena_FindPlace(fight, ARENA_AT_HOME);
      Arena_Places(fight);
      MapGrid_CenterOnFollowedPoint();
      WaitFrames(1);
      Event_StartScreenTransition();
      Event_WaitTransitionFrames();
      Arena_Talk(fight, when);
      Arena_StepBack(fight);
      Arena_Result(line, finished);
      Event_End();
      return 0;
    }
  }
  if (line) {
    Event_Start();
    Event_StartScreenTransition();
    Event_WaitTransitionFrames();
    Arena_Result(line, finished);
    Event_End();
  }
  return 0;
}
const struct SceneEntrance *Scene_GetEntrances(void) {
  if (ARENA_PENDING) {
    sSetParty();
    if (sFights[ARENA_PENDING - 1].first >= 0) {
      Arena_FindPlace(ARENA_PENDING - 1, ARENA_AT_HOME);
      sEntrances[1].x = sX - 12;
      sEntrances[1].z = sZ + 28;
    }
  }
  return sEntrances;
}
const u32 *Scene_GetExits(void) { return sExits; }
const struct ActorTemplate *Scene_GetActorTemplates(void) { return sActors; }
const struct Trigger *Scene_GetTriggers(void) { return sTriggers; }
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
