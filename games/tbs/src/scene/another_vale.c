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
enum { ARENA_CAST = ACTOR_FIRST_PLACED + 2, ARENA_FIRST = 100, ARENA_SECOND = 101, ARENA_GUARD = ACTOR_FIRST_PLACED, ARENA_FIRE = ARENA_CAST + 24 };
enum { ARENA_STAGE_X = 504, ARENA_STAGE_Z = 744 };
static s16 sX, sZ; /* where the one who is talked to stands */
static const s16 sHomes[][2] = { /* Weyard's before the bridge, Nereth's on the floor */
    {200, 732},
    {264, 732},
    {328, 732},
    {264, 824},
    {328, 824},
    {808, 732},
    {680, 824},
    {680, 732},
    {744, 732},
    {636, 300},
    {656, 392},
    {716, 392},
    {364, 300},
    {420, 300},
    {580, 300},
    {400, 392},
    {340, 392},
    {736, 824},
    {364, 516},
    {428, 516},
    {568, 516},
    {632, 516},
    {280, 392},
    {596, 392},
};
static const struct ArenaFight sFights[] = {
    {420, 68, MsgArenaAja0, ARENA_CAST + 0, -1},
    {386, 57, MsgArenaAshJenna0, ARENA_CAST + 1, -1},
    {384, 65, MsgArenaKegare0, ARENA_CAST + 2, -1},
    {383, 36, MsgArenaSarah0, ARENA_CAST + 3, -1},
    {430, 66, MsgArenaJezera0, ARENA_CAST + 4, -1},
    {390, 33, MsgArenaWraith0, ARENA_CAST + 5, -1},
    {391, 73, MsgArenaAtropos0, ARENA_CAST + 6, -1},
    {385, 13, MsgArenaHeart0, ARENA_CAST + 7, -1},
    {388, 69, MsgArenaMystery0, ARENA_CAST + 8, -1},
    {389, 36, MsgArenaMystery1, ARENA_CAST + 8, ARENA_CAST + 7},
    {438, 49, MsgArenaVeyra0, ARENA_CAST + 9, -1},
    {446, 36, MsgArenaCorvus0, ARENA_CAST + 10, -1},
    {451, 36, MsgArenaDresk0, ARENA_CAST + 11, -1},
    {462, 48, MsgArenaMaelis0, ARENA_CAST + 12, -1},
    {463, 47, MsgArenaVaelen0, ARENA_CAST + 13, -1},
    {460, 47, MsgArenaVaelen1, ARENA_CAST + 13, ARENA_CAST + 14},
    {456, 78, MsgArenaLethe0, ARENA_CAST + 15, -1},
    {458, 78, MsgArenaLethe1, ARENA_CAST + 15, ARENA_CAST + 16},
    {457, 36, MsgArenaNemesis0, ARENA_CAST + 16, -1},
    {459, 77, MsgArenaNemesis1, ARENA_CAST + 16, ARENA_CAST + 14},
    {464, 77, MsgArenaAchlys0, ARENA_CAST + 14, -1},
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
    {465, 34, MsgArenaMakaria, ARENA_CAST + 18, -1},
    {466, 34, MsgArenaKeres, ARENA_CAST + 19, -1},
    {467, 34, MsgArenaMelinoe, ARENA_CAST + 20, -1},
    {468, 34, MsgArenaAlecto, ARENA_CAST + 21, -1},
    {469, 34, MsgArenaKeresPair, ARENA_CAST + 19, ARENA_CAST + 20},
    {470, 34, MsgArenaMakariaPair, ARENA_CAST + 18, ARENA_CAST + 21},
    {576, 48, MsgArenaKaelen, ARENA_CAST + 22, -1},
    {577, 78, MsgArenaPersephone, ARENA_CAST + 23, -1},
};
enum { ARENA_FIGHTS = 39, ARENA_ROWS = 8, ARENA_RETURN = 10 };
#define ARENA_BEATEN (gSaveBlock.unusedAfterPrizes)          /* one a fight */
#define ARENA_PENDING (gSaveBlock.unusedAfterPrizes[60])     /* 1 + the fight */
#define ARENA_LEVEL (gSaveBlock.unusedAfterPrizes[61])
#define ARENA_GREETED (gSaveBlock.unusedAfterPrizes[62])
#define ARENA_AT_HOME (gSaveBlock.unusedAfterPrizes[59])     /* she was talked to where she stands */
#define ARENA_LAST (gSaveBlock.unusedAfterPrizes[63])        /* where the list stood */
#define ARENA_SORRY (gSaveBlock.unusedAfterPrizes[58])       /* Heart has said it */
#define ARENA_SORRY_SAID 0xA5 /* older builds wrote 1 after the fight; those hear it again */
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
/* What is said, and what is done between: a row whose message is below ACT_LAST is acting. When: 0 before, 1 won, 2 lost; 3 and 4
 * before and won once Heart has said she is sorry, 5 when she says it. (The author, 28 December 2026: "the player should feel emotion".) */
enum { ARENA_ALL = 102, ARENA_ALL_AND_FIRST = 103 };
enum { ACT_START, ACT_ASK, ACT_DOTS, ACT_WINCE, ACT_ANGER, ACT_NOD, ACT_SHAKE, ACT_AWAY, ACT_BACK, ACT_TOWARD, ACT_NEAR, ACT_WAIT, ACT_SHOCK, ACT_LAST };
static const struct ArenaSaid { s16 formation, when, who; s32 message; } sSaid[] = {
    {388, 0, ARENA_FIRST, MsgArenaSaid005},
    {388, 0, ACTOR_PARTY_LEADER, MsgArenaSaid006},
    {388, 0, ARENA_FIRST, ACT_DOTS},
    {388, 0, ARENA_FIRST, MsgArenaSaid007},
    {388, 0, ACTOR_IVAN, MsgArenaSaid008},
    {388, 0, ARENA_FIRST, MsgArenaSaid009},
    {390, 0, ARENA_FIRST, MsgArenaSaid015},
    {390, 0, ACTOR_IVAN, ACT_ASK},
    {390, 0, ACTOR_IVAN, MsgArenaSaid016},
    {390, 0, ARENA_FIRST, MsgArenaSaid017},
    {390, 0, ACTOR_IVAN, MsgArenaSaid018},
    {390, 0, ARENA_FIRST, MsgArenaSaid019},
    {390, 0, ACTOR_GARET, MsgArenaSaid020},
    {390, 0, ARENA_FIRST, ACT_ANGER},
    {390, 0, ARENA_FIRST, MsgArenaSaid021},
    {390, 0, ACTOR_IVAN, ACT_START},
    {390, 0, ACTOR_MIA, MsgArenaSaid022},
    {386, 0, ARENA_FIRST, MsgArenaSaid023},
    {386, 0, ACTOR_PARTY_LEADER, MsgArenaSaid024},
    {386, 0, ARENA_FIRST, MsgArenaSaid025},
    {386, 0, ACTOR_MIA, MsgArenaSaid026},
    {386, 0, ARENA_FIRST, ACT_AWAY},
    {386, 0, ARENA_FIRST, MsgArenaSaid027},
    {386, 0, ARENA_FIRST, ACT_BACK},
    {420, 0, ARENA_FIRST, MsgArenaSaid028},
    {420, 0, ACTOR_PARTY_LEADER, MsgArenaSaid029},
    {420, 0, ARENA_FIRST, MsgArenaSaid030},
    {420, 0, ACTOR_GARET, MsgArenaSaid031},
    {420, 0, ARENA_FIRST, MsgArenaSaid032},
    {384, 0, ARENA_FIRST, MsgArenaSaid033},
    {384, 0, ACTOR_MIA, ACT_START},
    {384, 0, ACTOR_MIA, MsgArenaSaid034},
    {384, 0, ACTOR_IVAN, MsgArenaSaid035},
    {384, 0, ARENA_FIRST, MsgArenaSaid036},
    {384, 0, ARENA_FIRST, ACT_DOTS},
    {384, 0, ARENA_FIRST, MsgArenaSaid037},
    {383, 0, ARENA_FIRST, MsgArenaSaid038},
    {383, 0, ACTOR_PARTY_LEADER, MsgArenaSaid039},
    {383, 0, ARENA_FIRST, MsgArenaSaid040},
    {383, 0, ACTOR_MIA, MsgArenaSaid041},
    {383, 0, ARENA_FIRST, ACT_DOTS},
    {383, 0, ARENA_FIRST, MsgArenaSaid042},
    {430, 0, ARENA_FIRST, MsgArenaSaid043},
    {430, 0, ACTOR_PARTY_LEADER, MsgArenaSaid044},
    {430, 0, ARENA_FIRST, MsgArenaSaid045},
    {430, 0, ACTOR_GARET, ACT_ASK},
    {430, 0, ACTOR_GARET, MsgArenaSaid046},
    {430, 0, ARENA_FIRST, MsgArenaSaid047},
    {391, 0, ARENA_FIRST, MsgArenaSaid048},
    {391, 0, ACTOR_MIA, MsgArenaSaid049},
    {391, 0, ARENA_FIRST, MsgArenaSaid050},
    {391, 0, ACTOR_GARET, MsgArenaSaid051},
    {391, 0, ARENA_FIRST, MsgArenaSaid052},
    {438, 0, ARENA_FIRST, MsgArenaSaid053},
    {438, 0, ACTOR_PARTY_LEADER, MsgArenaSaid054},
    {438, 0, ARENA_FIRST, ACT_DOTS},
    {438, 0, ARENA_FIRST, MsgArenaSaid055},
    {438, 0, ACTOR_GARET, MsgArenaSaid056},
    {438, 0, ARENA_FIRST, MsgArenaSaid057},
    {438, 0, ACTOR_PARTY_LEADER, MsgArenaSaid058},
    {462, 0, ARENA_FIRST, MsgArenaSaid059},
    {462, 0, ACTOR_PARTY_LEADER, MsgArenaSaid060},
    {462, 0, ARENA_FIRST, MsgArenaSaid061},
    {462, 0, ACTOR_GARET, MsgArenaSaid062},
    {462, 0, ARENA_FIRST, ACT_ANGER},
    {462, 0, ARENA_FIRST, MsgArenaSaid063},
    {446, 0, ARENA_FIRST, MsgArenaSaid064},
    {446, 0, ACTOR_IVAN, MsgArenaSaid065},
    {446, 0, ARENA_FIRST, MsgArenaSaid066},
    {446, 0, ACTOR_MIA, MsgArenaSaid067},
    {446, 0, ARENA_FIRST, MsgArenaSaid068},
    {451, 0, ARENA_FIRST, ACT_ANGER},
    {451, 0, ARENA_FIRST, MsgArenaSaid069},
    {451, 0, ACTOR_GARET, MsgArenaSaid070},
    {451, 0, ARENA_FIRST, MsgArenaSaid071},
    {451, 0, ACTOR_PARTY_LEADER, MsgArenaSaid072},
    {463, 0, ARENA_FIRST, MsgArenaSaid073},
    {463, 0, ACTOR_PARTY_LEADER, MsgArenaSaid074},
    {463, 0, ARENA_FIRST, MsgArenaSaid075},
    {463, 0, ACTOR_IVAN, MsgArenaSaid076},
    {463, 0, ARENA_FIRST, MsgArenaSaid077},
    {463, 0, ACTOR_GARET, MsgArenaSaid078},
    {463, 0, ARENA_FIRST, ACT_DOTS},
    {463, 0, ARENA_FIRST, MsgArenaSaid079},
    {463, 0, ACTOR_PARTY_LEADER, MsgArenaSaid080},
    {460, 0, ARENA_SECOND, MsgArenaSaid081},
    {460, 0, ARENA_FIRST, ACT_TOWARD},
    {460, 0, ARENA_FIRST, MsgArenaSaid082},
    {460, 0, ARENA_FIRST, ACT_BACK},
    {460, 0, ACTOR_IVAN, MsgArenaSaid083},
    {460, 0, ACTOR_PARTY_LEADER, MsgArenaSaid084},
    {464, 0, ARENA_FIRST, MsgArenaSaid085},
    {464, 0, ACTOR_MIA, MsgArenaSaid086},
    {464, 0, ARENA_FIRST, MsgArenaSaid087},
    {464, 0, ACTOR_GARET, MsgArenaSaid088},
    {464, 0, ARENA_FIRST, MsgArenaSaid089},
    {456, 0, ARENA_FIRST, ACT_WINCE},
    {456, 0, ARENA_FIRST, MsgArenaSaid090},
    {456, 0, ACTOR_MIA, MsgArenaSaid091},
    {456, 0, ACTOR_IVAN, MsgArenaSaid092},
    {456, 0, ACTOR_MIA, ACT_START},
    {456, 0, ARENA_FIRST, ACT_DOTS},
    {456, 0, ARENA_FIRST, MsgArenaSaid093},
    {456, 0, ACTOR_PARTY_LEADER, MsgFourSaid50},
    {456, 0, ARENA_FIRST, MsgFourSaid51},
    {458, 0, ARENA_SECOND, ACT_TOWARD},
    {458, 0, ARENA_SECOND, MsgArenaSaid094},
    {458, 0, ARENA_FIRST, MsgArenaSaid095},
    {458, 0, ARENA_SECOND, ACT_BACK},
    {458, 0, ACTOR_GARET, MsgArenaSaid096},
    {458, 0, ARENA_FIRST, MsgArenaSaid097},
    {458, 0, ACTOR_IVAN, MsgFourSaid54},
    {457, 0, ARENA_FIRST, MsgArenaSaid098},
    {457, 0, ACTOR_IVAN, MsgArenaSaid099},
    {457, 0, ARENA_FIRST, MsgArenaSaid100},
    {457, 0, ACTOR_MIA, ACT_WINCE},
    {457, 0, ACTOR_GARET, MsgArenaSaid101},
    {457, 0, ARENA_FIRST, MsgArenaSaid102},
    {459, 0, ARENA_SECOND, MsgArenaSaid103},
    {459, 0, ARENA_FIRST, MsgArenaSaid104},
    {459, 0, ARENA_SECOND, ACT_TOWARD},
    {459, 0, ARENA_SECOND, MsgArenaSaid105},
    {459, 0, ARENA_FIRST, MsgArenaSaid106},
    {459, 0, ACTOR_IVAN, MsgArenaSaid107},
    {459, 0, ARENA_FIRST, MsgArenaSaid108},
    {459, 0, ARENA_SECOND, ACT_BACK},
    {431, 0, ARENA_FIRST, ACT_ANGER},
    {431, 0, ARENA_FIRST, MsgArenaSaid109},
    {431, 0, ACTOR_IVAN, MsgArenaSaid110},
    {431, 0, ARENA_FIRST, MsgArenaSaid111},
    {431, 0, ACTOR_MIA, MsgArenaSaid112},
    {388, 1, ARENA_FIRST, MsgArenaSaid118},
    {388, 1, ACTOR_PARTY_LEADER, MsgArenaSaid119},
    {388, 1, ARENA_FIRST, ACT_AWAY},
    {388, 1, ARENA_FIRST, MsgArenaSaid120},
    {390, 1, ACTOR_IVAN, MsgArenaSaid121},
    {390, 1, ARENA_FIRST, ACT_ANGER},
    {390, 1, ARENA_FIRST, MsgArenaSaid122},
    {390, 1, ACTOR_IVAN, MsgArenaSaid123},
    {390, 1, ARENA_FIRST, ACT_DOTS},
    {390, 1, ARENA_FIRST, MsgArenaSaid124},
    {390, 1, ACTOR_IVAN, MsgArenaSaid125},
    {390, 1, ARENA_FIRST, MsgArenaSaid126},
    {390, 1, ARENA_FIRST, ACT_AWAY},
    {390, 1, 0, ACT_WAIT},
    {390, 1, ARENA_FIRST, MsgArenaSaid127},
    {390, 1, ACTOR_IVAN, MsgArenaSaid128},
    {390, 1, ARENA_FIRST, MsgArenaSaid129},
    {390, 1, 0, ACT_WAIT},
    {390, 1, ACTOR_GARET, MsgArenaSaid130},
    {390, 1, ACTOR_IVAN, ACT_SHAKE},
    {390, 1, ACTOR_IVAN, MsgArenaSaid131},
    {386, 1, ACTOR_PARTY_LEADER, MsgArenaSaid132},
    {386, 1, ARENA_FIRST, MsgArenaSaid133},
    {386, 1, ACTOR_PARTY_LEADER, ACT_WINCE},
    {386, 1, ACTOR_GARET, MsgArenaSaid134},
    {386, 1, ARENA_FIRST, ACT_AWAY},
    {386, 1, ARENA_FIRST, MsgArenaSaid135},
    {420, 1, ACTOR_MIA, ACT_NEAR},
    {420, 1, ACTOR_MIA, MsgArenaSaid136},
    {420, 1, ARENA_FIRST, ACT_ANGER},
    {420, 1, ARENA_FIRST, MsgArenaSaid137},
    {420, 1, ACTOR_PARTY_LEADER, MsgArenaSaid138},
    {420, 1, ARENA_FIRST, ACT_DOTS},
    {420, 1, ARENA_FIRST, MsgArenaSaid139},
    {384, 1, ACTOR_MIA, ACT_NEAR},
    {384, 1, ACTOR_MIA, MsgArenaSaid140},
    {384, 1, ARENA_FIRST, ACT_ASK},
    {384, 1, ARENA_FIRST, MsgArenaSaid141},
    {384, 1, ACTOR_MIA, MsgArenaSaid142},
    {384, 1, 0, ACT_WAIT},
    {384, 1, ARENA_FIRST, MsgArenaSaid143},
    {384, 1, ACTOR_MIA, ACT_DOTS},
    {384, 1, ACTOR_MIA, MsgArenaSaid144},
    {384, 1, ARENA_FIRST, ACT_DOTS},
    {384, 1, ARENA_FIRST, MsgArenaSaid145},
    {384, 1, ACTOR_PARTY_LEADER, MsgArenaSaid146},
    {383, 1, ACTOR_GARET, MsgArenaSaid147},
    {383, 1, ARENA_FIRST, ACT_DOTS},
    {383, 1, ARENA_FIRST, MsgArenaSaid148},
    {383, 1, ACTOR_IVAN, MsgArenaSaid149},
    {383, 1, ARENA_FIRST, MsgArenaSaid150},
    {430, 1, ARENA_FIRST, MsgArenaSaid151},
    {430, 1, ACTOR_PARTY_LEADER, MsgArenaSaid152},
    {430, 1, ARENA_FIRST, MsgArenaSaid153},
    {430, 1, ACTOR_IVAN, MsgArenaSaid154},
    {430, 1, ARENA_FIRST, ACT_DOTS},
    {430, 1, ARENA_FIRST, MsgArenaSaid155},
    {391, 1, ACTOR_IVAN, MsgArenaSaid156},
    {391, 1, ARENA_FIRST, MsgArenaSaid157},
    {391, 1, ACTOR_IVAN, ACT_WINCE},
    {391, 1, ACTOR_MIA, MsgArenaSaid158},
    {391, 1, ARENA_FIRST, ACT_DOTS},
    {391, 1, ARENA_FIRST, MsgArenaSaid159},
    {438, 1, ACTOR_GARET, MsgArenaSaid160},
    {438, 1, ARENA_FIRST, MsgArenaSaid161},
    {438, 1, ACTOR_MIA, MsgArenaSaid162},
    {438, 1, ARENA_FIRST, ACT_DOTS},
    {438, 1, ARENA_FIRST, MsgArenaSaid163},
    {462, 1, ARENA_FIRST, MsgArenaSaid164},
    {462, 1, ACTOR_MIA, MsgArenaSaid165},
    {462, 1, ARENA_FIRST, ACT_AWAY},
    {462, 1, ARENA_FIRST, MsgArenaSaid166},
    {462, 1, 0, ACT_WAIT},
    {462, 1, ACTOR_IVAN, MsgArenaSaid167},
    {462, 1, ARENA_FIRST, MsgArenaSaid168},
    {446, 1, ARENA_FIRST, MsgArenaSaid169},
    {446, 1, ACTOR_GARET, MsgArenaSaid170},
    {446, 1, ARENA_FIRST, ACT_DOTS},
    {446, 1, ARENA_FIRST, MsgArenaSaid171},
    {451, 1, ARENA_FIRST, MsgArenaSaid172},
    {451, 1, ACTOR_MIA, MsgArenaSaid173},
    {451, 1, ARENA_FIRST, MsgArenaSaid174},
    {451, 1, ACTOR_IVAN, MsgArenaSaid175},
    {463, 1, ARENA_FIRST, MsgArenaSaid176},
    {463, 1, ACTOR_MIA, MsgArenaSaid177},
    {463, 1, ARENA_FIRST, MsgArenaSaid178},
    {463, 1, ACTOR_PARTY_LEADER, MsgArenaSaid179},
    {463, 1, ARENA_FIRST, ACT_AWAY},
    {463, 1, ARENA_FIRST, ACT_DOTS},
    {463, 1, ARENA_FIRST, MsgArenaSaid180},
    {460, 1, ARENA_SECOND, ACT_WINCE},
    {460, 1, ARENA_SECOND, MsgArenaSaid181},
    {460, 1, ARENA_FIRST, ACT_TOWARD},
    {460, 1, ARENA_FIRST, MsgArenaSaid182},
    {460, 1, ACTOR_GARET, MsgArenaSaid183},
    {460, 1, ARENA_FIRST, ACT_BACK},
    {460, 1, ARENA_FIRST, MsgArenaSaid184},
    {464, 1, ARENA_FIRST, MsgArenaSaid185},
    {464, 1, ACTOR_PARTY_LEADER, MsgArenaSaid186},
    {464, 1, ARENA_FIRST, ACT_DOTS},
    {464, 1, ARENA_FIRST, MsgArenaSaid187},
    {456, 1, ARENA_FIRST, ACT_WINCE},
    {456, 1, ARENA_FIRST, MsgArenaSaid188},
    {456, 1, ACTOR_GARET, MsgArenaSaid189},
    {456, 1, ARENA_FIRST, MsgArenaSaid190},
    {456, 1, ACTOR_MIA, MsgFourSaid52},
    {456, 1, ARENA_FIRST, ACT_DOTS},
    {456, 1, ARENA_FIRST, MsgFourSaid53},
    {458, 1, ARENA_SECOND, MsgArenaSaid191},
    {458, 1, ARENA_FIRST, MsgArenaSaid192},
    {458, 1, ACTOR_MIA, ACT_WINCE},
    {458, 1, ACTOR_GARET, MsgArenaSaid193},
    {458, 1, ARENA_SECOND, MsgArenaSaid194},
    {458, 1, ARENA_FIRST, MsgArenaSaid195},
    {457, 1, ARENA_FIRST, MsgArenaSaid197},
    {457, 1, ACTOR_PARTY_LEADER, MsgArenaSaid198},
    {457, 1, ARENA_FIRST, MsgArenaSaid199},
    {457, 1, ACTOR_GARET, ACT_ANGER},
    {459, 1, ARENA_SECOND, MsgArenaSaid200},
    {459, 1, ARENA_FIRST, MsgArenaSaid106},
    {459, 1, ARENA_SECOND, ACT_DOTS},
    {459, 1, ARENA_SECOND, MsgArenaSaid201},
    {459, 1, ACTOR_IVAN, MsgArenaSaid202},
    {459, 1, ARENA_SECOND, ACT_ANGER},
    {459, 1, ARENA_SECOND, MsgArenaSaid203},
    {431, 1, ARENA_FIRST, MsgArenaSaid204},
    {431, 1, ACTOR_GARET, MsgArenaSaid205},
    {431, 1, ARENA_FIRST, ACT_DOTS},
    {390, 2, ARENA_FIRST, MsgArenaSaid206},
    {385, 3, ARENA_FIRST, MsgArenaSaid207},
    {385, 3, ACTOR_PARTY_LEADER, MsgArenaSaid208},
    {385, 3, ACTOR_MIA, MsgArenaSaid209},
    {385, 3, ARENA_FIRST, MsgArenaSaid210},
    {389, 3, ARENA_SECOND, MsgArenaSaid211},
    {389, 3, ARENA_FIRST, MsgArenaSaid212},
    {389, 3, ACTOR_IVAN, MsgArenaSaid213},
    {389, 3, ARENA_SECOND, ACT_TOWARD},
    {389, 3, ARENA_SECOND, MsgArenaSaid214},
    {389, 3, ARENA_SECOND, ACT_BACK},
    {389, 3, ACTOR_PARTY_LEADER, MsgArenaSaid215},
    {385, 4, ARENA_FIRST, MsgArenaSaid216},
    {385, 4, ACTOR_PARTY_LEADER, MsgArenaSaid217},
    {385, 4, ARENA_FIRST, MsgArenaSaid218},
    {389, 4, ARENA_FIRST, MsgArenaSaid219},
    {389, 4, ARENA_SECOND, MsgArenaSaid220},
    {389, 4, ACTOR_GARET, MsgArenaSaid221},
    {389, 5, ARENA_SECOND, ACT_DOTS},
    {389, 5, ARENA_SECOND, MsgArenaSaid222},
    {389, 5, ACTOR_PARTY_LEADER, MsgArenaSaid223},
    {389, 5, ARENA_SECOND, MsgArenaSaid224},
    {389, 5, ARENA_ALL_AND_FIRST, ACT_SHOCK},
    {389, 5, ACTOR_MIA, MsgArenaSaid225},
    {389, 5, ACTOR_GARET, MsgArenaSaid226},
    {389, 5, ACTOR_IVAN, MsgArenaSaid227},
    {389, 5, ARENA_FIRST, ACT_BACK},
    {389, 5, ARENA_SECOND, MsgArenaSaid228},
    {389, 5, ACTOR_PARTY_LEADER, MsgArenaSaid229},
    {389, 5, ARENA_SECOND, ACT_DOTS},
    {389, 5, ARENA_SECOND, MsgArenaSaid230},
    {389, 5, ARENA_SECOND, ACT_NEAR},
    {389, 5, ARENA_SECOND, MsgArenaSaid231},
    {389, 5, 0, ACT_WAIT},
    {389, 5, ARENA_FIRST, MsgArenaSaid232},
    {389, 5, ARENA_SECOND, ACT_WINCE},
    {389, 5, ACTOR_PARTY_LEADER, MsgArenaSaid233},
    {389, 5, ARENA_FIRST, MsgArenaSaid234},
    {389, 5, ARENA_SECOND, ACT_TOWARD},
    {389, 5, ARENA_SECOND, MsgArenaSaid235},
    {389, 5, ARENA_FIRST, ACT_AWAY},
    {389, 5, ARENA_FIRST, ACT_DOTS},
    {389, 5, ACTOR_PARTY_LEADER, MsgArenaSaid236},
    {389, 5, ARENA_SECOND, ACT_BACK},
    {389, 5, ACTOR_PARTY_LEADER, MsgArenaSaid237},
    {389, 5, 0, ACT_WAIT},
    {389, 5, ARENA_SECOND, ACT_AWAY},
    {389, 5, 0, ACT_WAIT},
    {389, 5, ARENA_SECOND, MsgArenaSaid218},
    {389, 5, ARENA_FIRST, ACT_TOWARD},
    {389, 5, ARENA_FIRST, MsgArenaSaid238},
    {389, 5, ARENA_SECOND, ACT_START},
    {389, 5, ARENA_SECOND, ACT_TOWARD},
    {389, 5, ARENA_SECOND, MsgArenaSaid239},
    {389, 5, ARENA_FIRST, MsgArenaSaid240},
    {389, 5, 0, ACT_WAIT},
    {389, 5, ARENA_SECOND, ACT_BACK},
    {389, 5, ARENA_FIRST, ACT_BACK},
    {389, 5, ARENA_SECOND, MsgArenaSaid241},
    {389, 5, ACTOR_PARTY_LEADER, ACT_NOD},
    {389, 5, ACTOR_PARTY_LEADER, MsgArenaSaid242},
    {465, 0, ARENA_FIRST, MsgFourSaid00},
    {465, 0, ACTOR_GARET, MsgFourSaid01},
    {465, 0, ARENA_FIRST, MsgFourSaid02},
    {465, 0, ACTOR_MIA, ACT_WINCE},
    {465, 0, ACTOR_MIA, MsgFourSaid03},
    {465, 0, ARENA_FIRST, ACT_DOTS},
    {465, 0, ARENA_FIRST, MsgFourSaid04},
    {466, 0, ARENA_FIRST, MsgFourSaid05},
    {466, 0, ACTOR_GARET, MsgFourSaid06},
    {466, 0, ACTOR_IVAN, MsgFourSaid07},
    {466, 0, ARENA_FIRST, MsgFourSaid08},
    {466, 0, ACTOR_IVAN, ACT_START},
    {467, 0, ARENA_FIRST, MsgFourSaid09},
    {467, 0, ACTOR_IVAN, MsgFourSaid10},
    {467, 0, ARENA_FIRST, MsgFourSaid11},
    {467, 0, ACTOR_GARET, ACT_ANGER},
    {467, 0, ACTOR_MIA, MsgFourSaid12},
    {467, 0, ARENA_FIRST, MsgFourSaid13},
    {468, 0, ARENA_FIRST, MsgFourSaid14},
    {468, 0, ACTOR_GARET, ACT_ASK},
    {468, 0, ARENA_FIRST, MsgFourSaid15},
    {468, 0, ACTOR_GARET, ACT_SHAKE},
    {468, 0, ACTOR_GARET, MsgFourSaid16},
    {468, 0, ARENA_FIRST, MsgFourSaid17},
    {469, 0, ARENA_SECOND, MsgFourSaid18},
    {469, 0, ARENA_FIRST, MsgFourSaid19},
    {469, 0, ARENA_SECOND, MsgFourSaid20},
    {469, 0, ACTOR_IVAN, MsgFourSaid21},
    {470, 0, ARENA_SECOND, MsgFourSaid22},
    {470, 0, ARENA_FIRST, MsgFourSaid23},
    {470, 0, ARENA_SECOND, MsgFourSaid24},
    {470, 0, ARENA_FIRST, ACT_SHAKE},
    {470, 0, ARENA_FIRST, MsgFourSaid25},
    {465, 1, ARENA_FIRST, ACT_DOTS},
    {465, 1, ARENA_FIRST, MsgFourSaid26},
    {465, 1, ACTOR_PARTY_LEADER, MsgFourSaid27},
    {465, 1, ARENA_FIRST, MsgFourSaid28},
    {465, 1, ACTOR_MIA, MsgFourSaid29},
    {465, 1, ARENA_FIRST, ACT_DOTS},
    {465, 1, ARENA_FIRST, MsgFourSaid30},
    {466, 1, ARENA_FIRST, MsgFourSaid31},
    {466, 1, ACTOR_GARET, MsgFourSaid32},
    {466, 1, ARENA_FIRST, MsgFourSaid33},
    {466, 1, ARENA_FIRST, ACT_NOD},
    {467, 1, ARENA_FIRST, MsgFourSaid34},
    {467, 1, ACTOR_PARTY_LEADER, MsgFourSaid35},
    {467, 1, ARENA_FIRST, ACT_SHAKE},
    {467, 1, ARENA_FIRST, MsgFourSaid36},
    {467, 1, ACTOR_MIA, ACT_DOTS},
    {467, 1, ACTOR_MIA, MsgFourSaid37},
    {468, 1, ARENA_FIRST, ACT_WINCE},
    {468, 1, ARENA_FIRST, MsgFourSaid38},
    {468, 1, ACTOR_PARTY_LEADER, MsgFourSaid39},
    {468, 1, ARENA_FIRST, MsgFourSaid40},
    {468, 1, ACTOR_MIA, MsgFourSaid41},
    {468, 1, ARENA_FIRST, ACT_DOTS},
    {468, 1, ARENA_FIRST, MsgFourSaid42},
    {469, 1, ARENA_FIRST, MsgFourSaid43},
    {469, 1, ARENA_SECOND, MsgFourSaid44},
    {469, 1, ARENA_FIRST, ACT_ANGER},
    {470, 1, ARENA_FIRST, MsgFourSaid45},
    {470, 1, ARENA_SECOND, MsgFourSaid46},
    {470, 1, ARENA_FIRST, MsgFourSaid47},
    {470, 1, ARENA_SECOND, ACT_DOTS},
    {470, 1, ARENA_SECOND, MsgFourSaid48},
    {470, 1, ACTOR_MIA, MsgFourSaid49},
    {576, 0, ARENA_FIRST, MsgKaelenSaid00},
    {576, 0, ACTOR_PARTY_LEADER, MsgKaelenSaid01},
    {576, 0, ARENA_FIRST, ACT_SHAKE},
    {576, 0, ARENA_FIRST, MsgKaelenSaid02},
    {576, 0, ACTOR_GARET, ACT_ANGER},
    {576, 0, ACTOR_GARET, MsgKaelenSaid03},
    {576, 0, ARENA_FIRST, ACT_DOTS},
    {576, 0, ARENA_FIRST, MsgKaelenSaid04},
    {576, 1, ARENA_FIRST, ACT_WINCE},
    {576, 1, ARENA_FIRST, MsgKaelenSaid05},
    {576, 1, ACTOR_MIA, ACT_NEAR},
    {576, 1, ACTOR_MIA, MsgKaelenSaid06},
    {576, 1, ARENA_FIRST, ACT_DOTS},
    {576, 1, ARENA_FIRST, MsgKaelenSaid07},
    {576, 1, ACTOR_IVAN, ACT_ASK},
    {576, 1, ACTOR_IVAN, MsgKaelenSaid08},
    {576, 1, ARENA_FIRST, MsgKaelenSaid09},
    {577, 0, ARENA_FIRST, MsgPerseSaid00},
    {577, 0, ACTOR_PARTY_LEADER, MsgPerseSaid01},
    {577, 0, ARENA_FIRST, MsgPerseSaid02},
    {577, 0, ACTOR_IVAN, MsgPerseSaid03},
    {577, 0, ARENA_FIRST, ACT_SHAKE},
    {577, 0, ARENA_FIRST, MsgPerseSaid04},
    {577, 1, ARENA_FIRST, MsgPerseSaid05},
    {577, 1, ACTOR_GARET, ACT_ANGER},
    {577, 1, ACTOR_GARET, MsgPerseSaid06},
    {577, 1, ACTOR_MIA, MsgPerseSaid07},
    {577, 1, ARENA_FIRST, MsgPerseSaid08},
};
extern const struct ActorTemplate sActors[];
enum { ARENA_PAIR = 9 }; /* sFights: ??? and Heart */
/* The first time Heart is beaten on her own: ??? comes to stand beside her, in the middle of the hall. */
/* Before the first fight with Heart, alone or with ???, she says she is sorry (the author: "from the beginning and not after defeat"). */
static s32 Arena_IsSorry(s32 fight) {
  return (sFights[fight].formation == 385 || sFights[fight].formation == 389) && ARENA_SORRY != ARENA_SORRY_SAID;
}
static s32 Arena_When(s32 fight, s32 when) {
  s32 formation = sFights[fight].formation;
  return when < 2 && (formation == 385 || formation == 389) ? when + 3 : when;
}
static s32 Arena_HasWords(s32 fight, s32 when) {
  u32 i;
  for (i = 0; i < sizeof(sSaid) / sizeof(sSaid[0]); i++)
    if (sSaid[i].formation == sFights[fight].formation && sSaid[i].when == when) return 1;
  return 0;
}
static void Arena_Emote(s32 actor, s32 emote) {
  Actor_ShowEmote(actor, EMOTE_IN_FRONT | emote, 0);
  Event_WaitFrames(40);
}
static void Arena_Act(s32 fight, s32 who, s32 act) {
  s32 first = sFights[fight].first, second = sFights[fight].second, i;
  s32 actor = who == ARENA_FIRST || who == ARENA_ALL_AND_FIRST ? first : who == ARENA_SECOND ? second : who;
  switch (act) {
  case ACT_START:
    Actor_Jump(actor, 2, 0);
    Arena_Emote(actor, EMOTE_EXCLAMATION);
    break;
  case ACT_ASK: Arena_Emote(actor, EMOTE_QUESTION); break;
  case ACT_DOTS: Arena_Emote(actor, EMOTE_ELLIPSIS); Event_WaitFrames(20); break;
  case ACT_WINCE: Arena_Emote(actor, EMOTE_WINCE); break;
  case ACT_ANGER: Arena_Emote(actor, EMOTE_ANGER_VEIN); break;
  case ACT_NOD: Actor_SetAnimationAndWait(actor, ANIM_NOD); break;
  case ACT_SHAKE: Actor_SetAnimationAndWait(actor, ANIM_SHAKE_HEAD); break;
  case ACT_AWAY: Actor_FaceDirection(actor, FACING_NORTH, 0); Event_WaitFrames(30); break;
  case ACT_BACK: Actor_FaceDirection(actor, FACING_SOUTH, 0); Event_WaitFrames(20); break;
  case ACT_TOWARD: Actor_FaceDirection(actor, actor == first ? FACING_EAST : FACING_WEST, 0); Event_WaitFrames(20); break;
  case ACT_NEAR: { /* one step nearer */
    struct Actor *a = Actor_GetById(actor);
    if (actor == ACTOR_MIA) { /* round the others, to her side; Jezera stands at Aja's right */
      s32 side = sFights[fight].formation == 420 ? -24 : 24;
      Actor_WalkToAndWait(actor, sX + side, sZ + 36);
      Actor_WalkToAndWait(actor, sX + side, sZ + 8);
      Actor_FaceDirection(actor, side < 0 ? FACING_EAST : FACING_WEST, 0);
    } else {
      Actor_WalkToAndWait(actor, a->x.fixed >> 16, (a->z.fixed >> 16) + 5);
      Actor_FaceDirection(actor, FACING_SOUTH, 0);
    }
    Event_WaitFrames(10);
    break;
  }
  case ACT_WAIT: Event_WaitFrames(60); break;
  case ACT_SHOCK: /* all of them at once, and whoever stands beside her */
    for (i = ACTOR_PARTY_LEADER; i <= ACTOR_MIA; i++) {
      Actor_Jump(i, 4, 0);
      Actor_ShowEmote(i, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
    }
    Actor_ShowEmote(first, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
    Actor_FaceDirection(first, FACING_EAST, 0);
    Event_WaitFrames(90);
    break;
  }
}
static void Arena_Talk(s32 fight, s32 when) {
  u32 i;
  for (i = 0; i < sizeof(sSaid) / sizeof(sSaid[0]); i++) {
    s32 who = sSaid[i].who;
    if (sSaid[i].formation != sFights[fight].formation || sSaid[i].when != when) continue;
    if (sSaid[i].message < ACT_LAST) {
      Arena_Act(fight, who, sSaid[i].message);
      continue;
    }
    Event_SetMessageId(sSaid[i].message);
    if (who >= ARENA_FIRST) {
      s32 actor = who == ARENA_FIRST ? sFights[fight].first : sFights[fight].second, sprite = sActors[actor - ACTOR_FIRST_PLACED].sprite;
      s32 face = sprite == SPRITE_ALDERWATCH_AJA || sprite == SPRITE_ASH_JENNA || sprite == SPRITE_KEGARE || sprite == SPRITE_SARAH || sprite == SPRITE_JEZERA_UNVEILED ||
                 sprite == SPRITE_HEART || sprite == SPRITE_MYSTERY_SEEN || sprite == SPRITE_MENARDI_ATROPOS || sprite == SPRITE_WRAITH_UNHOODED || sprite == SPRITE_VEYRA ||
                 sprite == SPRITE_MAELIS || sprite == SPRITE_VAELEN || sprite == SPRITE_ACHLYS || sprite == SPRITE_LETHE || sprite == SPRITE_NEMESIS ||
                 sprite == SPRITE_MAKARIA || sprite == SPRITE_KERES || sprite == SPRITE_MELINOE || sprite == SPRITE_ALECTO || sprite == SPRITE_PERSEPHONE || sprite == SPRITE_KAELEN;
      s32 flag = sprite == SPRITE_ASH_JENNA ? FLAG_DARK_ASH_JENNA_SPEAKING : sprite == SPRITE_SARAH ? FLAG_DARK_SARAH_SPEAKING : 0;
      if (flag) GameFlag_Set(flag); /* their faces are asked for by a flag */
      Event_ShowMessageThenWait(actor | SPEAKER_WINDOW_ABOVE | (!face ? 0 : who == ARENA_SECOND ? SPEAKER_PORTRAIT_RIGHT : SPEAKER_PORTRAIT_LEFT), 0, 10); /* never over whoever is beside her */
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
#define ARENA_LINE_X(i) (sLine[i][0])
#define ARENA_LINE_Z(i) (sLine[i][1])
static void Arena_Places(s32 fight) {
  s32 two = sFights[fight].second >= 0, i;
  for (i = ACTOR_PARTY_LEADER; i <= ACTOR_MIA; i++) Arena_Stand(i, sX + ARENA_LINE_X(i), sZ + ARENA_LINE_Z(i), FACING_NORTH);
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
  for (i = ACTOR_MIA; i >= ACTOR_PARTY_LEADER; i--) Actor_WalkTo(i, sX + ARENA_LINE_X(i), sZ + ARENA_LINE_Z(i));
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
  for (i = ACTOR_GARET; i <= ACTOR_MIA; i++) Actor_WalkTo(i, sX + ARENA_LINE_X(0), sZ + ARENA_LINE_Z(0));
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
  {
    s32 i;
    for (i = 0; i < 8; i++)
      gSaveBlock.unusedAfterPrizes[ARENA_SHOWN + i] = 0;
  }
  ARENA_PENDING = 1 + fight;
  Event_SetAfterBattleDestination((s32)&SceneId_AnotherVale, ARENA_RETURN);
  Event_SetDefeatDestination((s32)&SceneId_AnotherVale, ARENA_RETURN);
  Battle_SetType(BATTLE_TYPE_SCRIPTED);
}
/* In the middle of the hall, ??? beside her, whichever way the fight was chosen. */
static void Arena_Sorry(void) {
  Arena_FindPlace(ARENA_PAIR, 0);
  Arena_Dark(1);
  Arena_Places(ARENA_PAIR);
  MapGrid_CenterOnFollowedPoint();
  WaitFrames(1);
  Arena_Dark(0);
  Arena_Talk(ARENA_PAIR, 5);
  ARENA_SORRY = ARENA_SORRY_SAID;
}
static void Arena_Keeper(void) {
  s32 fight;
  Event_Start();
  Arena_Line(MsgArenaAsk);
  fight = Arena_Choose();
  if (fight >= 0) {
    if (Arena_IsSorry(fight)) Arena_Sorry();
    else if (sFights[fight].first >= 0) {
      Arena_FindPlace(fight, 0);
      Arena_Dark(1);
      Arena_Places(fight);
      MapGrid_CenterOnFollowedPoint();
      WaitFrames(1);
      Arena_Dark(0);
      Arena_Talk(fight, Arena_When(fight, 0));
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
  if (Arena_IsSorry(i)) Arena_Sorry();
  else {
    Arena_StepUp();
    Arena_Talk(i, Arena_When(i, 0));
  }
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
    {ANOTHER_VALE_FROM_FILE_SCREEN, CONDITION_ALWAYS, 504, 0, 808, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {ARENA_RETURN, CONDITION_ALWAYS, 492, 0, 772, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const u32 sExits[] = {SCENE_EXITS(AnotherVale), SCENE_EXITS_END};
const struct ActorTemplate sActors[] = {
    {SPRITE_WARRIOR_IN_GOLDEN_HELMET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(440), 0, PIXELS(752), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {SPRITE_MAN_WITH_DARK_HAIR, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(568), 0, PIXELS(752), FACING_SOUTH, TALK_FACING_PARTY, 0},
    {SPRITE_ALDERWATCH_AJA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(200), 0, PIXELS(732), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_ASH_JENNA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(264), 0, PIXELS(732), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_KEGARE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(328), 0, PIXELS(732), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_SARAH, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(264), 0, PIXELS(824), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_JEZERA_UNVEILED, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(328), 0, PIXELS(824), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_WRAITH_UNHOODED, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(808), 0, PIXELS(732), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MENARDI_ATROPOS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(680), 0, PIXELS(824), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_HEART, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(680), 0, PIXELS(732), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MYSTERY_SEEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(744), 0, PIXELS(732), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_VEYRA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(636), 0, PIXELS(300), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_CORVUS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(656), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NERETH_DRESK, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(716), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MAELIS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(364), 0, PIXELS(300), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_VAELEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(420), 0, PIXELS(300), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_ACHLYS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(580), 0, PIXELS(300), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_LETHE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(400), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_NEMESIS, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(340), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_WARRIOR_IN_GOLDEN_HELMET, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(736), 0, PIXELS(824), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MAKARIA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(364), 0, PIXELS(516), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_KERES, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(428), 0, PIXELS(516), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_MELINOE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(568), 0, PIXELS(516), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_ALECTO, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(632), 0, PIXELS(516), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_KAELEN, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(280), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_PERSEPHONE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(596), 0, PIXELS(392), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(496), 0, PIXELS(396), FACING_SOUTH, TALK_FACING_KEEP, 0}, /* five, in the bowl */
    {SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(474), 0, PIXELS(404), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(518), 0, PIXELS(404), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(485), 0, PIXELS(414), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(507), 0, PIXELS(414), FACING_SOUTH, TALK_FACING_KEEP, 0},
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
    {TRIGGER_TALK, ARENA_CAST + 18, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 19, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 20, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 21, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 22, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGER_TALK, ARENA_CAST + 23, CONDITION_ALWAYS, EVENT(Arena_Meet)},
    {TRIGGERS_END},
};
// The keeper and direct challenges share one completion list. It says so
// once, when the last previously unbeaten encounter is won.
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
  /* The hall stays open: anyone may be fought again. */
  Arena_Line(finished ? MsgArenaComplete : line);
}

s32 AnotherVale_Initialize(void) {
  s32 finished = 0;
  s32 pending = ARENA_PENDING, won = gSaveBlock.sequenceResult > 0 && gSaveBlock.sequenceResult != 999, line = 0;
  GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
  GameFlag_Set(FLAG_NYTHERA_CONTAINED); /* Jezera's face is known */
  { s32 i; for (i = 0; i < 5; i++) Actor_SetSpritePriority(ARENA_FIRE + i, 1); } /* over the bowl's rim */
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
    if (sFights[fight].first >= 0 && Arena_HasWords(fight, Arena_When(fight, when))) {
      Event_Start();
      Arena_FindPlace(fight, ARENA_AT_HOME);
      Arena_Places(fight);
      MapGrid_CenterOnFollowedPoint();
      WaitFrames(1);
      Event_StartScreenTransition();
      Event_WaitTransitionFrames();
      Arena_Talk(fight, Arena_When(fight, when));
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
