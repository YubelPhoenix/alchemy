/// @file
/// The journal: a page that says where the party is going and why, and a page
/// for those who have asked for help and are still waiting. It is written from
/// the story flags each time, so there is nothing to keep up to date, and it
/// never tells how a thing is done. The Pause menu opens it, in Sleep's place.
#include "../overworld/overworld_internal.h"
#include "ashfall_lower_world.h"
#include "unit/window/screens.h"
#include "unit/window/window.h"
#include "window.h"

/// Of the rows that hold, the last is where the party is going.
struct Goal {
  s16 from;   ///< this has happened (0: always)
  s16 also;   ///< and this, if any
  s16 unless; ///< and this has not
  s32 place;
  s32 text;
};
struct Request {
  s16 from; ///< asked
  s16 done; ///< and this, with `both` if any, is the end of it
  s16 both;
  s16 gone; ///< or it no longer matters
  s32 who;
  s32 text;
};

static const struct Goal sWeyard[] = {
    {0, 0, 0, MsgJournalPlace0, MsgJournalGoal0},
    {FLAG_VALE_THREE_YEARS_LATER, 0, 0, MsgJournalPlace1, MsgJournalGoal1},
    {FLAG_SANCTUM_VISIT_PLANNED, 0, 0, MsgJournalPlace2, MsgJournalGoal2},
    {FLAG_SOL_SANCTUM_ERUPTED, 0, 0, MsgJournalPlace0, MsgJournalGoal3},
    {FLAG_SANCTUM_QUEST_ACCEPTED, 0, 0, MsgJournalPlace4, MsgJournalGoal4},
    {FLAG_VAULT_MET_IVAN, 0, 0, MsgJournalPlace4, MsgJournalGoal5},
    {FLAG_VAULT_THIEVES_JAILED, 0, 0, MsgJournalPlace6, MsgJournalGoal6},
    {FLAG_KOLIMA_CURSE_WITNESSED, 0, 0, MsgJournalPlace7, MsgJournalGoal7},
    {FLAG_MCCOY_PALACE_VISITED, 0, 0, MsgJournalPlace7, MsgJournalGoal7},
    {FLAG_TRET_DEFEATED, 0, 0, MsgJournalPlace9, MsgJournalGoal9},
    {FLAG_IMIL_MET_MIA, 0, 0, MsgJournalPlace10, MsgJournalGoal10},
    {FLAG_SATUROS_BEATEN_AT_MERCURY, 0, 0, MsgJournalPlace11, MsgJournalGoal11},
    {FLAG_SATUROS_BEATEN_AT_MERCURY, FLAG_TRET_DEFEATED, FLAG_KOLIMA_CURSE_LIFTED, MsgJournalPlace12, MsgJournalGoal12},
    {FLAG_KALAY_REACHED, 0, 0, MsgJournalPlace13, MsgJournalGoal13},
    {FLAG_KALAY_DOCKS_TICKET_BOUGHT, 0, 0, MsgJournalPlace14, MsgJournalGoal14},
    {FLAG_TOLBI_SHIP_REACHED_TOLBI, 0, 0, MsgJournalPlace15, MsgJournalGoal15},
    {FLAG_MET_INVISIBLE_BABI, 0, 0, MsgJournalPlace16, MsgJournalGoal16},
    {FLAG_BABI_SAVED, 0, 0, MsgJournalPlace15, MsgJournalGoal17},
    {FLAG_COLOSSO_OVER, 0, 0, MsgJournalPlace18, MsgJournalGoal18},
    {FLAG_BABI_SPOKE_AFTER_COLOSSO, 0, 0, MsgJournalPlace19, MsgJournalGoal19},
    {FLAG_IODEM_MET_WOUNDED_SOLDIERS, 0, 0, MsgJournalPlace20, MsgJournalGoal20},
    {FLAG_SUHALLA_GATE_ATTACK_SEEN, 0, 0, MsgJournalPlace21, MsgJournalGoal21},
    {FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN, 0, 0, MsgJournalPlace22, MsgJournalGoal22},
    {FLAG_NERETH_DOOR_SEEN, 0, 0, MsgJournalPlace23, MsgJournalGoal23},
    {FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED, 0, 0, MsgJournalPlace24, MsgJournalGoal24},
    {FLAG_IODEM_ASKED_TO_MEET, 0, 0, MsgJournalPlace21, MsgJournalGoal25},
    {FLAG_IODEM_FAREWELL_SEEN, 0, 0, MsgJournalPlace26, MsgJournalGoal26},
};
static const struct Goal sNereth[] = {
    {0, 0, 0, MsgJournalPlace27, MsgJournalGoal27},
    {LOWER_WORLD_FOUND_FLAG(LOWER_CAER_VARETH), 0, 0, MsgJournalPlace28, MsgJournalGoal28},
    {FLAG_HOLLOW_CROWN_COFFIN_OPENED, 0, 0, MsgJournalPlace29, MsgJournalGoal29},
    {FLAG_SEPULCHER_PROOF, 0, 0, MsgJournalPlace28, MsgJournalGoal30},
    {FLAG_OFFICE_REPORTED, 0, 0, MsgJournalPlace31, MsgJournalGoal31},
    {FLAG_BLEAK_LETTERS, 0, 0, MsgJournalPlace31, MsgJournalGoal32},
    {FLAG_BLEAK_KNOWN, 0, 0, MsgJournalPlace33, MsgJournalGoal33},
    {FLAG_WEIGH_FREED, 0, 0, MsgJournalPlace34, MsgJournalGoal34},
    {FLAG_THRESH_WON, 0, 0, MsgJournalPlace31, MsgJournalGoal35},
    {FLAG_BLEAK_TOLD, 0, 0, MsgJournalPlace36, MsgJournalGoal36},
    {FLAG_BERTH_TALIA_MET, 0, 0, MsgJournalPlace37, MsgJournalGoal37},
    {FLAG_LOCK_WORKER_MET, 0, 0, MsgJournalPlace37, MsgJournalGoal38},
    {FLAG_LOCK_DROWNED, 0, 0, MsgJournalPlace39, MsgJournalGoal39},
    {FLAG_TRENCH_ORDERS, 0, 0, MsgJournalPlace39, MsgJournalGoal40},
    {FLAG_TRENCH_MOTH_WON, 0, FLAG_TRENCH_TALIA_TELLS, MsgJournalPlace41, MsgJournalGoal41},
    {FLAG_TRENCH_TALIA_TELLS, 0, 0, MsgJournalPlace42, MsgJournalGoal42},
    {FLAG_REACH_CASSIAN_TOLD, 0, 0, MsgJournalPlace43, MsgJournalGoal43},
    {FLAG_REACH_DRAINED, 0, 0, MsgJournalPlace44, MsgJournalGoal44},
    {FLAG_GROTTO_HEARD, FLAG_REACH_DRAINED, FLAG_GROTTO_DONE, MsgGrottoName, MsgJournalGoalFalls},
    {FLAG_GROTTO_DONE, 0, FLAG_HAVEN_DONE, MsgJournalPlace44, MsgJournalGoalKeres},
    {FLAG_HAVEN_DONE, 0, 0, MsgHavenName, MsgJournalGoalBoat},
    {FLAG_HAVEN_STEWARD_GONE, 0, 0, MsgHavenName, MsgJournalGoalSteward},
    {FLAG_HAVEN_SAILED, 0, 0, MsgDuskName, MsgJournalGoalLanded},
    {FLAG_DUSK_GATE, 0, 0, MsgDuskName, MsgJournalGoalDusk},
    {FLAG_DUSK_WON, 0, 0, MsgDuskName, MsgJournalGoalCathedral},
    {FLAG_SUN_WON, 0, 0, MsgSunName, MsgJournalGoalHeat},
    {FLAG_FOUNDRY_WON, 0, 0, MsgFoundryName, MsgJournalGoalVaelen},
    {FLAG_FIRE_BACK, 0, 0, MsgSunName, MsgJournalGoalFire},
    {FLAG_MAELIS_WON, 0, 0, MsgDuskName, MsgJournalGoalMine},
    {FLAG_CINDER_MINE, 0, 0, MsgCinderName, MsgJournalGoalKaelen},
    {FLAG_KAELEN_WON, 0, 0, MsgPillarName, MsgJournalGoalGate},
    {FLAG_PILLAR_BACK, 0, FLAG_CINDERBACK_WON, MsgPillarName, MsgJournalGoalBelow},
    {FLAG_CINDERBACK_WON, 0, 0, MsgPillarName, MsgJournalGoalClimb},
    {FLAG_VAELEN_WON, 0, 0, MsgSealName, MsgJournalGoalDoor},
    {FLAG_SUN_SEEN, 0, 0, MsgFarName, MsgJournalGoalAfter},
    {FLAG_BOOK_PRIZE + 3, FLAG_SUN_SEEN, FLAG_PERSEPHONE_BEATEN, MsgBerthName, MsgJournalGoalPersephone},
};
static const struct Request sRequests[] = {
    {FLAG_KALAY_DOCKS_CARRYING_MESSAGE, FLAG_TOLBI_DOCKS_MESSAGE_DELIVERED, 0, 0, MsgJournalWho0, MsgJournalAsk0},
    {FLAG_WEYARD_VAULT_MESSAGE_REQUEST, FLAG_WEYARD_VAULT_MESSAGE_DELIVERED, 0, 0, MsgJournalPlace4, MsgJournalAsk1},
    {FLAG_WEYARD_KOLIMA_REBUILD_REQUEST, FLAG_WEYARD_KOLIMA_REBUILD_DONE, 0, 0, MsgJournalPlace7, MsgJournalAsk2},
    {FLAG_WEYARD_NORTHROAD_WOOD_ACCEPTED, FLAG_WEYARD_NORTHROAD_WOOD_DELIVERED, 0, 0, MsgJournalWho3, MsgJournalAsk3},
    {FLAG_WEYARD_LUNPA_RELIEF_REQUEST, FLAG_WEYARD_LUNPA_RELIEF_RELEASED, 0, 0, MsgJournalWho4, MsgJournalAsk4},
    {FLAG_WEYARD_ALTIN_FOOD_ACCEPTED, FLAG_WEYARD_ALTIN_FOOD_ELDER, FLAG_WEYARD_ALTIN_FOOD_WORKERS, 0, MsgJournalWho5, MsgJournalAsk5},
    {FLAG_ALDERWATCH_BLANKET_ACCEPTED, FLAG_ALDERWATCH_BLANKET_DELIVERED, 0, 0, MsgJournalWho6, MsgJournalAsk6},
    {FLAG_ALDERWATCH_ROADS_ACCEPTED, FLAG_ALDERWATCH_ROADS_DONE, 0, 0, MsgJournalWho7, MsgJournalAsk7},
    {FLAG_WEYARD_SURVEY_REPORT_ACCEPTED, FLAG_WEYARD_SURVEY_REPORT_DELIVERED, 0, 0, MsgJournalWho8, MsgJournalAsk8},
    {FLAG_WEYARD_KEGARE_WARNING_ACCEPTED, FLAG_WEYARD_KEGARE_WARNING_DELIVERED, 0, 0, MsgJournalWho9, MsgJournalAsk9},
    {FLAG_WEYARD_SARAH_LIST_REQUEST, FLAG_WEYARD_SARAH_LIST_CLOSED, 0, 0, MsgJournalWho10, MsgJournalAsk10},
    {FLAG_WEYARD_SHEBA_REQUEST_TAKEN, FLAG_WEYARD_SHEBA_REQUEST_SHARED, 0, 0, MsgJournalWho11, MsgJournalAsk11},
    {FLAG_WEYARD_GATE_DRESSINGS_REQUEST, FLAG_WEYARD_GATE_DRESSINGS_DELIVERED, 0, 0, MsgJournalWho12, MsgJournalAsk12},
    {FLAG_WEYARD_ASH_WARNING_ACCEPTED, FLAG_WEYARD_ASH_WARNING_DELIVERED, 0, 0, MsgJournalWho13, MsgJournalAsk13},
    {FLAG_WEYARD_LALIVERO_ORDER_REQUEST, FLAG_WEYARD_LALIVERO_ORDER_REVOKED, 0, 0, MsgJournalWho14, MsgJournalAsk14},
    {FLAG_WEYARD_SARAH_OIL_CARRIED, FLAG_WEYARD_SARAH_OIL_DELIVERED, 0, 0, MsgJournalWho15, MsgJournalAsk15},
    {FLAG_WEYARD_SARAH_RELIEF_CARRIED, FLAG_WEYARD_SARAH_RELIEF_DELIVERED, 0, 0, MsgJournalWho16, MsgJournalAsk16},
    {FLAG_VEILREST_WATER_REQUEST, FLAG_VEILREST_WATER_DELIVERED, 0, 0, MsgJournalWho17, MsgJournalAsk17},
    {FLAG_VEYLAN_REGISTER_ACCEPTED, FLAG_VEYLAN_REGISTER_REPORTED, 0, 0, MsgJournalWho18, MsgJournalAsk18},
    {FLAG_VEYLAN_FAMILY_NOTICE_ACCEPTED, FLAG_VEYLAN_FAMILY_NOTICE_DELIVERED, 0, 0, MsgJournalWho18, MsgJournalAsk19},
    {FLAG_VEYLAN_DISPATCH_ACCEPTED, FLAG_VEYLAN_DISPATCH_RECEIVED, 0, 0, MsgJournalWho20, MsgJournalAsk20},
    {FLAG_PARISH_SISTER_ASKED, FLAG_PARISH_DARA_TOLD, 0, 0, MsgJournalWho21, MsgJournalAsk21},
    {FLAG_ELDERMERE_LEVY_ACCEPTED, FLAG_ELDERMERE_LEVY_RESOLVED, 0, 0, MsgJournalWho22, MsgJournalAsk22},
    {FLAG_NELL_ASKED, FLAG_NELL_THANKED, 0, 0, MsgJournalWho23, MsgJournalAsk23},
    {FLAG_LAMP_SON_HEARD, FLAG_LAMP_MOTHER_TOLD, 0, 0, MsgJournalWho24, MsgJournalAsk24},
    {FLAG_MIRE_LETTER, FLAG_MIRE_DELIVERED, 0, 0, MsgJournalWho25, MsgJournalAsk25},
    {FLAG_SALT_ASKED, FLAG_SALT_TOLD, 0, 0, MsgJournalWho26, MsgJournalAsk26},
    {FLAG_SHOAL_SIGN_CARRIED, FLAG_ALDERWATCH_SIGN_HUNG, 0, 0, MsgJournalWho27, MsgJournalAsk27},
    {FLAG_TRENCH_LETTER, FLAG_TRENCH_LETTER_SENT, 0, 0, MsgJournalWho28, MsgJournalAsk28},
    {FLAG_ROOST_MET, FLAG_ROOST_PAID, 0, FLAG_REACH_DRAINED, MsgJournalWho29, MsgJournalAsk29},
    {FLAG_HUNT_WHEELBACK_TAKEN, FLAG_HUNT_WHEELBACK_PAID, 0, 0, MsgJournalWhoOdda, MsgJournalAskWheelback},
    {FLAG_HUNT_ASKED(0), FLAG_HUNT_PAID(0), 0, 0, MsgJournalWhoMaud, MsgJournalAskSaltpaw},
    {FLAG_HUNT_ASKED(1), FLAG_HUNT_PAID(1), 0, 0, MsgJournalWhoBerit, MsgJournalAskFalseLamp},
    {FLAG_HUNT_ASKED(2), FLAG_HUNT_PAID(2), 0, 0, MsgJournalWhoAja, MsgJournalAskOldThatch},
    {FLAG_HUNT_ASKED(3), FLAG_HUNT_PAID(3), 0, 0, MsgJournalWhoShop, MsgJournalAskBaker},
    {FLAG_HAVEN_MET, FLAG_HAVEN_DONE, 0, 0, MsgJournalWhoBram, MsgJournalAskBram},
};

#define COUNT(table) ((s32)(sizeof(table) / sizeof((table)[0])))
#define REQUESTS_ON_A_PAGE 2
#define NEW_LINE 3 /* TEXT_NEWLINE of window/window_internal.h */
#define REQUEST_HEIGHT 56

static s32 Journal_IsOpen(const struct Request *request) {
  if (!GameFlag_GetFar(request->from))
    return 0;
  if (request->gone != 0 && GameFlag_GetFar(request->gone))
    return 0;
  return !(GameFlag_GetFar(request->done) && (request->both == 0 || GameFlag_GetFar(request->both)));
}

static const struct Goal *Journal_Goal(void) {
  const struct Goal *goals = AshfallWorlds_IsBelow() ? sNereth : sWeyard;
  s32 count = AshfallWorlds_IsBelow() ? COUNT(sNereth) : COUNT(sWeyard);

  while (--count > 0) {
    const struct Goal *goal = &goals[count];

    if (GameFlag_GetFar(goal->from) && (goal->also == 0 || GameFlag_GetFar(goal->also)) &&
        (goal->unless == 0 || !GameFlag_GetFar(goal->unless)))
      break;
  }
  return &goals[count];
}

/// The lines of `message` in the small letters, which are tiles of the
/// background: the large ones are sprites, and a page of them is too many.
static void Journal_Text(s32 message, const struct Window *window, s32 x, s32 y) {
  struct WindowWork *work = (struct WindowWork *)gWindowWork[0];
  u16 *text = work->textBuffer;
  s32 last = 0;

  work->textBufferEnd = 0;
  Message_Decode(message, 1);
  work->textBuffer[work->textBufferEnd] = 0;
  while (!last) {
    u16 *line = text;
    s32 cell = (window->y + (y >> 3) + 1) * 32 + window->x + (x >> 3) + 1;

    while (*text != 0 && *text != NEW_LINE)
      text++;
    last = *text == 0;
    *text++ = 0;
    Text_DrawStringAsTiles(line, work->tilemap + cell, (u16 *)WINDOW_TILEMAP_VRAM + cell, x & 7);
    y += 16;
  }
}

static void Journal_Draw(struct Window *title, struct Window *body, s32 page) {
  s32 i, y = 4, skip = (page - 1) * REQUESTS_ON_A_PAGE, shown = 0;

  WindowSprite_PrepareForRedraw(title);
  WindowSprite_PrepareForRedraw(body);
  Window_ClearInteriorTiles(body, 0, 0, body->width * 8 - 16, body->height * 8 - 16);
  Text_DrawMessage(page == 0 ? MsgJournalGoal : MsgJournalAsked, title, 4, 0);
  Text_DrawMessage(MsgJournalTurn, title, 196, 0);
  if (page == 0) {
    const struct Goal *goal = Journal_Goal();

    Text_DrawMessage(goal->place, body, 4, 4);
    Journal_Text(goal->text, body, 4, 24);
    return;
  }
  for (i = COUNT(sRequests) - 1; i >= 0 && shown < REQUESTS_ON_A_PAGE; i--) {
    if (!Journal_IsOpen(&sRequests[i]) || skip-- > 0)
      continue;
    Text_DrawMessage(sRequests[i].who, body, 4, y);
    Journal_Text(sRequests[i].text, body, 12, y + 20);
    y += REQUEST_HEIGHT;
    shown++;
  }
  if (shown == 0)
    Text_DrawMessage(MsgJournalNobody, body, 4, 4);
}

/// Left, Right, L and R turn the pages; A, B or Start closes it.
void Journal_Run(void) {
  struct Window *title = Window_Create(0, 0, 30, 3, WINDOW_FLAG_INSTANT);
  struct Window *body = Window_Create(0, 3, 30, 17, WINDOW_FLAG_INSTANT);
  s32 i, open = 0, pages, page = 0;

  for (i = 0; i < COUNT(sRequests); i++)
    open += Journal_IsOpen(&sRequests[i]);
  pages = 1 + (open == 0 ? 1 : (open + REQUESTS_ON_A_PAGE - 1) / REQUESTS_ON_A_PAGE);
  Journal_Draw(title, body, page);
  for (;;) {
    s32 turn = 0;

    WaitFrames(1);
    if (gKeysPressed & (KEY_A | KEY_B | KEY_START))
      break;
    if (gKeysRepeat & (KEY_LEFT | KEY_L))
      turn = pages - 1;
    else if (gKeysRepeat & (KEY_RIGHT | KEY_R))
      turn = 1;
    if (turn == 0)
      continue;
    page = (page + turn) % pages;
    Sound_PlaySongFar(SE_MENU_CURSOR_MOVE);
    Journal_Draw(title, body, page);
  }
  Sound_PlaySongFar(SE_MENU_CANCEL);
  Window_Close(body, 2);
  Window_Close(title, 2);
  WaitFrames(3);
}
