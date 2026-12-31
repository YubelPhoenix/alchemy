/// @file
/// Party talks (Ashfall; the author, 29 December 2026, after the skits of the
/// Tales games). When the four have something to say to one another its title
/// comes up at the bottom left of the field for a few seconds, once, and Select
/// plays it: then, or later, until the story has moved past it. The map goes dark,
/// their portraits come in from the sides, and whoever is speaking stands
/// forward. docs/party-talks.md says how one is written. In the ROM tail.
#include "../overworld/overworld_internal.h"
#include "affine.h"
#include "ashfall_lower_world.h"
#include "graphics/render_input.h"
#include "unit/window/screens.h"
#include "unit/window/window.h"
#include "window.h"

extern struct ActorSystemWork *gActorSystemWork;

enum { FACES = 4, NOBODY = 0xff };
/// What a face does as its line begins.
enum { STILL, BOUNCE, SHAKE, LEAN, DROOP, TALL };
enum { TALK_SERIOUS, TALK_LIGHT, TALK_ROAD };
/// A message, who says it (the party's own unit ids) and how. With no message:
/// `who` comes in and says nothing, or with NOBODY everybody waits `act` frames.
struct TalkLine {
  s32 message;
  u8 who, act;
};
struct Talk {
  s32 title;
  u8 id; ///< its own for good, below 48: FLAG_TALK_TOLD's place
  u8 kind;
  u8 cast[FACES]; ///< from left to right; NOBODY for the rest
  s16 from;       ///< the flag that brings it
  s16 gone;       ///< and the one that takes it away again; 0 for none
  s16 seen;
  const struct TalkLine *lines;
};

static const struct TalkLine sLinna[] = {
    {0, MIA, 0},
    {0, NOBODY, 60},
    {MsgTalkLinna1, GARET, STILL},
    {MsgTalkLinna2, MIA, STILL},
    {MsgTalkLinna3, IVAN, STILL},
    {MsgTalkLinna4, MIA, LEAN},
    {MsgTalkLinna5, IVAN, DROOP},
    {0, NOBODY, 90},
    {MsgTalkLinna6, GARET, STILL},
    {MsgTalkLinna7, ISAAC, STILL},
    {MsgTalkLinna8, IVAN, STILL},
    {0, NOBODY, 40},
    {MsgTalkLinna9, GARET, STILL},
    {MsgTalkLinna10, ISAAC, LEAN},
    {0, NOBODY, 0},
};
static const struct TalkLine sBoots[] = {
    {MsgTalkBoots1, IVAN, TALL},
    {MsgTalkBoots2, GARET, STILL},
    {MsgTalkBoots3, MIA, STILL},
    {MsgTalkBoots4, GARET, BOUNCE},
    {MsgTalkBoots5, IVAN, LEAN},
    {MsgTalkBoots6, GARET, BOUNCE},
    {MsgTalkBoots7, MIA, STILL},
    {MsgTalkBoots8, GARET, SHAKE},
    {0, NOBODY, 60},
    {MsgTalkBoots9, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sSun[] = {
    {MsgTalkSun1, MIA, STILL},
    {MsgTalkSun2, IVAN, STILL},
    {MsgTalkSun3, GARET, STILL},
    {MsgTalkSun4, MIA, STILL},
    {MsgTalkSun5, GARET, BOUNCE},
    {0, NOBODY, 40},
    {MsgTalkSun6, IVAN, DROOP},
    {0, ISAAC, 0},
    {0, NOBODY, 30},
    {MsgTalkSun7, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sMap[] = {
    {MsgTalkMap1, GARET, STILL},
    {MsgTalkMap2, IVAN, STILL},
    {MsgTalkMap3, GARET, BOUNCE},
    {MsgTalkMap4, MIA, LEAN},
    {0, NOBODY, 45},
    {MsgTalkMap5, GARET, DROOP},
    {MsgTalkMap6, ISAAC, LEAN},
    {0, NOBODY, 0},
};
static const struct TalkLine sHuts[] = {
    {MsgTalkHuts1, GARET, SHAKE},
    {MsgTalkHuts2, IVAN, STILL},
    {MsgTalkHuts3, GARET, LEAN},
    {MsgTalkHuts4, MIA, STILL},
    {0, NOBODY, 40},
    {MsgTalkHuts5, GARET, STILL},
    {MsgTalkHuts6, MIA, DROOP},
    {0, NOBODY, 60},
    {MsgTalkHuts7, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sRoad[] = {
    {MsgTalkRoad1, GARET, STILL},
    {MsgTalkRoad2, ISAAC, STILL},
    {MsgTalkRoad3, GARET, DROOP},
    {0, NOBODY, 50},
    {MsgTalkRoad4, GARET, STILL},
    {MsgTalkRoad5, ISAAC, STILL},
    {0, NOBODY, 60},
    {MsgTalkRoad6, GARET, STILL},
    {MsgTalkRoad7, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sRead[] = {
    {MsgTalkRead1, GARET, SHAKE},
    {MsgTalkRead2, IVAN, STILL},
    {MsgTalkRead3, GARET, LEAN},
    {MsgTalkRead4, IVAN, STILL},
    {MsgTalkRead5, GARET, STILL},
    {MsgTalkRead6, IVAN, STILL},
    {0, NOBODY, 40},
    {MsgTalkRead7, GARET, TALL},
    {MsgTalkRead8, IVAN, STILL},
    {MsgTalkRead9, ISAAC, BOUNCE},
    {0, NOBODY, 0},
};
static const struct TalkLine sTrees[] = {
    {0, GARET, 0},
    {0, NOBODY, 60},
    {MsgTalkTrees1, GARET, STILL},
    {MsgTalkTrees2, IVAN, STILL},
    {MsgTalkTrees3, GARET, DROOP},
    {0, NOBODY, 50},
    {MsgTalkTrees4, IVAN, STILL},
    {MsgTalkTrees5, GARET, STILL},
    {MsgTalkTrees6, IVAN, STILL},
    {0, NOBODY, 60},
    {MsgTalkTrees7, ISAAC, STILL},
    {MsgTalkTrees8, GARET, STILL},
    {MsgTalkTrees9, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sImil[] = {
    {MsgTalkImil1, MIA, STILL},
    {MsgTalkImil2, IVAN, STILL},
    {MsgTalkImil3, MIA, DROOP},
    {MsgTalkImil4, GARET, STILL},
    {MsgTalkImil5, MIA, STILL},
    {MsgTalkImil6, ISAAC, STILL},
    {0, NOBODY, 50},
    {MsgTalkImil7, MIA, STILL},
    {0, NOBODY, 50},
    {MsgTalkImil8, MIA, STILL},
    {MsgTalkImil9, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sHeat[] = {
    {MsgTalkHeat1, GARET, STILL},
    {MsgTalkHeat2, MIA, STILL},
    {MsgTalkHeat3, IVAN, STILL},
    {MsgTalkHeat4, MIA, STILL},
    {MsgTalkHeat5, GARET, LEAN},
    {MsgTalkHeat6, MIA, STILL},
    {0, NOBODY, 40},
    {MsgTalkHeat7, GARET, BOUNCE},
    {MsgTalkHeat8, MIA, DROOP},
    {MsgTalkHeat9, ISAAC, LEAN},
    {0, NOBODY, 0},
};
static const struct TalkLine sColosso[] = {
    {0, ISAAC, 0},
    {0, NOBODY, 50},
    {MsgTalkColosso1, GARET, STILL},
    {MsgTalkColosso2, ISAAC, STILL},
    {MsgTalkColosso3, IVAN, STILL},
    {MsgTalkColosso4, GARET, STILL},
    {MsgTalkColosso5, ISAAC, STILL},
    {0, NOBODY, 50},
    {MsgTalkColosso6, MIA, STILL},
    {MsgTalkColosso7, ISAAC, STILL},
    {0, NOBODY, 40},
    {MsgTalkColosso8, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sHeart[] = {
    {0, ISAAC, 0},
    {0, NOBODY, 70},
    {MsgTalkHeart1, GARET, STILL},
    {MsgTalkHeart2, ISAAC, STILL},
    {0, NOBODY, 40},
    {MsgTalkHeart3, IVAN, STILL},
    {MsgTalkHeart4, ISAAC, STILL},
    {MsgTalkHeart5, GARET, STILL},
    {MsgTalkHeart6, ISAAC, STILL},
    {MsgTalkHeart7, IVAN, DROOP},
    {0, NOBODY, 60},
    {MsgTalkHeart8, ISAAC, STILL},
    {0, NOBODY, 50},
    {MsgTalkHeart9, MIA, STILL},
    {0, NOBODY, 60},
    {MsgTalkHeart10, MIA, STILL},
    {MsgTalkHeart11, MIA, DROOP},
    {0, NOBODY, 90},
    {MsgTalkHeart12, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sShoe[] = {
    {MsgTalkShoe1, GARET, LEAN},
    {MsgTalkShoe2, IVAN, STILL},
    {MsgTalkShoe3, GARET, BOUNCE},
    {MsgTalkShoe4, MIA, STILL},
    {MsgTalkShoe5, GARET, SHAKE},
    {0, NOBODY, 40},
    {MsgTalkShoe6, ISAAC, STILL},
    {MsgTalkShoe7, MIA, STILL},
    {MsgTalkShoe8, ISAAC, DROOP},
    {0, NOBODY, 0},
};
static const struct TalkLine sSixty[] = {
    {0, MIA, 0},
    {0, NOBODY, 60},
    {MsgTalkSixty1, MIA, STILL},
    {MsgTalkSixty2, IVAN, STILL},
    {MsgTalkSixty3, MIA, STILL},
    {0, NOBODY, 40},
    {MsgTalkSixty4, GARET, STILL},
    {MsgTalkSixty5, IVAN, STILL},
    {MsgTalkSixty6, GARET, STILL},
    {0, NOBODY, 40},
    {MsgTalkSixty7, IVAN, DROOP},
    {MsgTalkSixty8, MIA, STILL},
    {0, NOBODY, 60},
    {MsgTalkSixty9, ISAAC, STILL},
    {0, NOBODY, 0},
};
static const struct TalkLine sSnow[] = {
    {MsgTalkSnow1, GARET, STILL},
    {MsgTalkSnow2, IVAN, STILL},
    {MsgTalkSnow3, GARET, STILL},
    {MsgTalkSnow4, MIA, STILL},
    {MsgTalkSnow5, GARET, DROOP},
    {MsgTalkSnow6, IVAN, LEAN},
    {MsgTalkSnow7, GARET, BOUNCE},
    {MsgTalkSnow8, ISAAC, STILL},
    {0, NOBODY, 50},
    {MsgTalkSnow9, GARET, SHAKE},
    {0, NOBODY, 0},
};
static const struct TalkLine sLamp[] = {
    {MsgTalkLamp1, MIA, STILL},
    {MsgTalkLamp2, IVAN, STILL},
    {MsgTalkLamp3, GARET, STILL},
    {MsgTalkLamp4, IVAN, LEAN},
    {MsgTalkLamp5, GARET, STILL},
    {0, NOBODY, 40},
    {MsgTalkLamp6, MIA, STILL},
    {MsgTalkLamp7, ISAAC, STILL},
    {MsgTalkLamp8, GARET, BOUNCE},
    {0, NOBODY, 0},
};
static const struct TalkLine sMia[] = {
    {MsgTalkMia1, MIA, STILL},
    {MsgTalkMia2, ISAAC, STILL},
    {0, NOBODY, 40},
    {MsgTalkMia3, MIA, STILL},
    {MsgTalkMia4, MIA, STILL},
    {MsgTalkMia5, ISAAC, STILL},
    {0, NOBODY, 60},
    {MsgTalkMia6, MIA, STILL},
    {0, NOBODY, 0},
};
/// The oldest first: of those waiting the last is offered. A new one takes the
/// next id, wherever it is put.
static const struct Talk sTalks[] = {
    {MsgTalkRoad, 0, TALK_ROAD, {GARET, ISAAC, NOBODY, NOBODY}, FLAG_SANCTUM_QUEST_ACCEPTED, FLAG_VAULT_MET_IVAN, FLAG_TALK_ROAD, sRoad},
    {MsgTalkRead, 1, TALK_LIGHT, {IVAN, GARET, ISAAC, NOBODY}, FLAG_GOMA_CAVE_IVAN_JOINED, FLAG_MIA_JOINED_PARTY, FLAG_TALK_READ, sRead},
    {MsgTalkTrees, 2, TALK_SERIOUS, {IVAN, GARET, ISAAC, NOBODY}, FLAG_TRET_DEFEATED, FLAG_SATUROS_BEATEN_AT_MERCURY, FLAG_TALK_TREES, sTrees},
    {MsgTalkImil, 3, TALK_ROAD, {IVAN, MIA, GARET, ISAAC}, FLAG_SATUROS_BEATEN_AT_MERCURY, FLAG_KALAY_REACHED, FLAG_TALK_IMIL, sImil},
    {MsgTalkHeat, 4, TALK_LIGHT, {IVAN, MIA, GARET, ISAAC}, FLAG_LAMAKAN_CAMP, FLAG_KALAY_REACHED, FLAG_TALK_HEAT, sHeat},
    {MsgTalkColosso, 5, TALK_SERIOUS, {GARET, ISAAC, IVAN, MIA}, FLAG_WON_COLOSSO, FLAG_IODEM_MET_WOUNDED_SOLDIERS, FLAG_TALK_COLOSSO, sColosso},
    {MsgTalkHeart, 6, TALK_SERIOUS, {IVAN, GARET, MIA, ISAAC}, FLAG_DARK_HEART_MET, FLAG_NERETH_DOOR_SEEN, FLAG_TALK_HEART, sHeart}, /* before anybody knows who Matthew is */
    {MsgTalkSun, 7, TALK_ROAD, {IVAN, MIA, GARET, ISAAC}, FLAG_LOWER_WORLD_PARTY_BELOW, FLAG_THRESH_WON, FLAG_TALK_SUN, sSun},
    {MsgTalkMap, 8, TALK_LIGHT, {IVAN, GARET, MIA, ISAAC}, LOWER_WORLD_FOUND_FLAG(LOWER_ELDERMERE), FLAG_LOCK_DROWNED, FLAG_TALK_MAP, sMap},
    {MsgTalkBoots, 9, TALK_LIGHT, {IVAN, GARET, ISAAC, MIA}, FLAG_REACH_TAMSIN_MET, FLAG_REACH_DRAINED, FLAG_TALK_BOOTS, sBoots},
    {MsgTalkLamp, 15, TALK_ROAD, {MIA, IVAN, GARET, ISAAC}, FLAG_THRESH_WON, FLAG_DUSK_GATE, FLAG_TALK_LAMP, sLamp},
    {MsgTalkHuts, 10, TALK_SERIOUS, {IVAN, GARET, MIA, ISAAC}, FLAG_ROOST_PAID, FLAG_REACH_DRAINED, FLAG_TALK_HUTS, sHuts},
    {MsgTalkLinna, 11, TALK_SERIOUS, {IVAN, MIA, GARET, ISAAC}, FLAG_LINNA_DEAD, 0, FLAG_TALK_LINNA, sLinna},
    {MsgTalkMia, 16, TALK_SERIOUS, {MIA, ISAAC, NOBODY, NOBODY}, FLAG_INFIRM_KEGARE, FLAG_DUSK_GATE, FLAG_TALK_MIA, sMia},
    {MsgTalkShoe, 12, TALK_LIGHT, {IVAN, GARET, MIA, ISAAC}, FLAG_GROTTO_DONE, FLAG_HAVEN_STEWARD_GONE, FLAG_TALK_SHOE, sShoe},
    {MsgTalkSnow, 14, TALK_LIGHT, {GARET, IVAN, MIA, ISAAC}, FLAG_DUSK_GATE, FLAG_FOUNDRY_WON, FLAG_TALK_SNOW, sSnow},
    {MsgTalkSixty, 13, TALK_SERIOUS, {MIA, IVAN, GARET, ISAAC}, FLAG_FIRE_NAMES, FLAG_VAELEN_CAME, FLAG_TALK_SIXTY, sSixty},
};
#define TALKS ((s32)(sizeof(sTalks) / sizeof(sTalks[0])))

/// What the field keeps between frames.
struct Waiting {
  struct Window *window;
  u16 calm; ///< frames with nothing going on, or that the title has been up
  s16 shown; ///< which title the window has, plus one
};
#define WAITING ((struct Waiting *)gFieldWork->waitingTalk)
#define CALM_FRAMES 50
#define PROMPT_FRAMES 330
#define PROMPT_READ 100 ///< up for so long, it has been told, and isn't shown again

static s32 Talk_Waits(const struct Talk *talk) {
  s32 i;

  if (talk->seen == FLAG_TALK_TREES &&
      (!GameFlag_GetFar(FLAG_LAUREL_EXPLAINED_WATER) ||
       GameFlag_GetFar(FLAG_KOLIMA_CURSE_LIFTED)))
    return 0;
  if (!GameFlag_GetFar(talk->from) || GameFlag_GetFar(talk->seen) || (talk->gone != 0 && GameFlag_GetFar(talk->gone)))
    return 0;
  for (i = 0; i < FACES; i++)
    if (talk->cast[i] != NOBODY && !GameFlag_GetFar(talk->cast[i])) /* the first flags are who is in the party */
      return 0;
  return 1;
}

/// The one that came last of those waiting, before `before`; or -1.
static s32 Talk_Next(s32 before) {
  s32 i;

  for (i = before - 1; i >= 0; i--)
    if (Talk_Waits(&sTalks[i]))
      return i;
  return -1;
}

static void Talk_HidePrompt(void) {
  struct Waiting *waiting = WAITING;

  waiting->calm = 0;
  if (waiting->shown != 0) {
    waiting->shown = 0;
    if (waiting->window != 0 && waiting->window->flags != 0)
      Window_Close(waiting->window, 2);
    waiting->window = 0;
  }
}

/// A round mark in the colour of its kind: blue, yellow or green.
static void Talk_Mark(s32 kind, struct Window *window, s32 x, s32 y) {
  static const u32 round[8] = {0x00011100, 0x00122210, 0x01222221, 0x01222221, 0x01222221, 0x00122210, 0x00011100, 0};
  static const u8 colour[] = {8, 4, 5}; /* in the first of the sprites' palettes; 15 is white */
  struct WindowSprite *sprite;
  u32 tiles[32];
  s32 row, i, slot = VramCache_FindFreeEntry();

  for (i = 0; i < 32; i++)
    tiles[i] = 0;
  for (row = 0; row < 8; row++)
    for (i = 0; i < 32; i += 4) {
      s32 dot = round[row] >> i & 15;

      tiles[row] |= (dot == 1 ? 15 : dot == 2 ? colour[kind] : 0) << i;
    }
  VramCache_Load(slot, 128, tiles);
  sprite = WindowSprite_Create(slot, OUTPUT_SIZE_16X16, window, x, y);
  if (sprite != 0)
    sprite->oam.palette = 0;
}

/// Each frame that the leader is the player's.
void Talk_Watch(void) {
  struct Waiting *waiting = WAITING;
  s32 which, x = 0, y = 0;
  u32 width, height;

  if (Field_CountRequests() != 0)
    return; /* Talk_Interrupt has a look at it */
  if (gFieldWork->busy || gFieldWork->revealActive || GameFlag_GetFar(FLAG_MENU_OPEN) || gScreenFadeFrames || gScreenFadeTargetLevel) {
    if (waiting->shown != 0)
      Talk_HidePrompt();
    waiting->calm = 0;
    return;
  }
  waiting->calm++;
  if (waiting->shown != 0) {
    if (waiting->calm == PROMPT_READ)
      GameFlag_SetFar(FLAG_TALK_TOLD + sTalks[waiting->shown - 1].id);
    else if (waiting->calm > PROMPT_FRAMES)
      Talk_HidePrompt();
    return;
  }
  if (waiting->calm <= CALM_FRAMES)
    return;
  waiting->calm = 0;
  for (which = Talk_Next(TALKS); which >= 0; which = Talk_Next(which))
    if (!GameFlag_GetFar(FLAG_TALK_TOLD + sTalks[which].id))
      break;
  if (which < 0)
    return;
  Text_GetMessageSize(sTalks[which].title, &x, &y, &width, &height);
  waiting->window = Window_Create(0, 17, width + 4, 3, WINDOW_FLAG_INSTANT);
  if (waiting->window == 0)
    return;
  Text_DrawMessageAsTiles(MsgTalkSelect, waiting->window, 0, 0);
  Talk_Mark(sTalks[which].kind, waiting->window, 17, 0);
  Text_DrawMessageAsTiles(sTalks[which].title, waiting->window, 28, 0);
  waiting->shown = which + 1;
}

struct Face {
  struct WindowSprite *sprite;
  u16 colours[16];
  s16 x, wantedX; ///< of its middle
  s16 lift;       ///< pixels
  s16 size, wantedSize; ///< 8.8
  s16 light, wantedLight; ///< of 32
  u8 act, clock, here;
};
struct Stage {
  struct Face faces[FACES];
  s16 dark, wantedDark;
};
#define STAGE ((struct Stage *)gHeapSlots[HEAP_SLOT_SETTINGS_MENU])
#define SIZE_AT_REST 0x160
#define SIZE_SPEAKING 0x1b0
#define LIGHT_AT_REST 17
#define LIGHT_SPEAKING 32
#define FACES_Y 66

/// The palettes the four take: the portraits' own two, and two of the field's,
/// whose sprites are not drawn meanwhile.
static s32 Face_Palette(s32 place) { return 15 - place; }

static s32 Ease(s32 now, s32 wanted, s32 part) {
  s32 step = (wanted - now) / part;

  if (step == 0 && now != wanted)
    step = wanted > now ? 1 : -1;
  return now + step;
}

static void Stage_Task(void) {
  struct Stage *stage = STAGE;
  s32 i, c;

  stage->dark = Ease(stage->dark, stage->wantedDark, 6);
  REG_BLDCNT = BLDCNT_EFFECT_DARKEN | 0x2e; /* every layer but the windows' and the sprites */
  REG_BLDY = stage->dark;
  for (i = 0; i < FACES; i++) {
    struct Face *face = &stage->faces[i];
    struct AffineTransform shape;
    s32 x, y = FACES_Y, size;

    if (face->sprite == 0 || !face->here)
      continue;
    face->x = Ease(face->x, face->wantedX, 5);
    face->size = Ease(face->size, face->wantedSize, 4);
    c = Ease(face->light, face->wantedLight, 4);
    if (c != face->light || face->clock == 0) {
      s32 k;

      face->light = c;
      for (k = 1; k < 16; k++) {
        u16 colour = face->colours[k];

        OBJ_PLTT_COLOR(Face_Palette(i), k) = ((colour & 31) * c >> 5) | ((colour >> 5 & 31) * c >> 5) << 5 | ((colour >> 10 & 31) * c >> 5) << 10;
      }
    }
    if (face->clock < 200)
      face->clock++;
    x = face->x;
    size = face->size;
    switch (face->act) {
    case BOUNCE: /* twice */
      if (face->clock < 32)
        y -= (face->clock & 15) * (16 - (face->clock & 15)) / 6;
      break;
    case SHAKE:
      if (face->clock < 28)
        x += face->clock & 2 ? 3 : -3;
      break;
    case LEAN:
      y += face->clock < 12 ? face->clock / 2 : 6;
      size += face->clock < 12 ? face->clock * 3 : 36;
      break;
    case DROOP:
      y += face->clock < 40 ? face->clock / 5 : 8;
      break;
    case TALL:
      if (face->clock < 24)
        y -= 6;
      break;
    }
    shape.scaleX = shape.scaleY = size;
    shape.angle = 0;
    face->sprite->oam.matrix = OamMatrix_AllocFromTransform(&shape);
    face->sprite->oam.affineMode = 3;
    face->sprite->oam.x = x - 32;
    face->sprite->oam.y = y - 32;
    face->sprite->sentinel = 0xfc;
  }
}

/// Where each who is here stands: evenly across, in the order of the cast.
static void Stage_Spread(void) {
  struct Stage *stage = STAGE;
  s32 i, here = 0, at = 0;

  for (i = 0; i < FACES; i++)
    here += stage->faces[i].here;
  for (i = 0; i < FACES; i++)
    if (stage->faces[i].here)
      stage->faces[i].wantedX = 120 - (here - 1) * 28 + at++ * 56;
}

/// Loads a portrait and lets it in from the nearer side.
static void Face_Enter(struct Window *holder, s32 place, s32 who) {
  struct Face *face = &STAGE->faces[place];
  s32 slot = 0, tile, k;

  if (face->here)
    return;
  Icon_LoadWithPalette(Portrait_GetForSpeaker(who), 0, &slot, &tile, Face_Palette(place), 0);
  for (k = 0; k < 16; k++)
    face->colours[k] = OBJ_PLTT_COLOR(Face_Palette(place), k);
  face->x = place < 2 ? -40 : 280;
  face->size = face->wantedSize = SIZE_AT_REST;
  face->light = face->wantedLight = LIGHT_AT_REST;
  face->sprite = WindowSprite_Create(slot, OUTPUT_SIZE_32X32, holder, 240, 0);
  if (face->sprite == 0)
    return;
  face->sprite->oam.palette = Face_Palette(place);
  face->here = 1;
  Stage_Spread();
}

static void Stage_Speaker(s32 place, s32 act) {
  s32 i;

  for (i = 0; i < FACES; i++) {
    struct Face *face = &STAGE->faces[i];

    face->wantedSize = i == place ? SIZE_SPEAKING : SIZE_AT_REST;
    face->wantedLight = i == place ? LIGHT_SPEAKING : LIGHT_AT_REST;
    if (i == place) {
      face->act = act;
      face->clock = 0;
    } else if (face->act != DROOP)
      face->act = STILL;
  }
}

static void Talk_Say(s32 who, s32 message) {
  struct Window *window;
  s32 x = 0, y = 0;
  u32 width, height;

  Text_GetMessageSize(message, &x, &y, &width, &height);
  window = Message_OpenWindow(message, (30 - (s32)width) / 2, 19 - height, 1 | (gSaveBlock.speech != 0 ? Speaker_GetVoiceFar(who) << 16 : 0));
  if (window == 0)
    return;
  while (!TextPrinter_AllFinished())
    WaitFrames(1);
  Window_Close(window, 1);
  while (!Window_IsClosed(window))
    WaitFrames(1);
  WaitFrames(3); /* its printer lets go of the window, which the next one takes */
}

static void Talk_Run(const struct Talk *talk) {
  struct ActorSystemWork *actors = gActorSystemWork;
  const struct TalkLine *line;
  struct Window *holder;
  u16 blend = REG_BLDCNT;
  s32 i, x = 0, y = 0, keptSuspended = actors->suspended;
  u32 width, height;

  AllocHeapSlotEwram(HEAP_SLOT_SETTINGS_MENU, sizeof(struct Stage));
  Iwram_ClearWords(STAGE, sizeof(struct Stage));
  STAGE->wantedDark = 10;
  actors->suspended = 1;
  WaitFrames(2);
  Text_GetMessageSize(talk->title, &x, &y, &width, &height);
  holder = Window_Create(0, 0, width + 2, 3, WINDOW_FLAG_INSTANT);
  Talk_Mark(talk->kind, holder, 0, 0);
  Text_DrawMessageAsTiles(talk->title, holder, 11, 0);
  Task_Add(Stage_Task, TASK_PASS_FRAME);
  WaitFrames(20);
  for (line = talk->lines; line->message != 0 || line->who != NOBODY || line->act != 0; line++) {
    if (line->who == NOBODY) {
      Stage_Speaker(-1, STILL);
      WaitFrames(line->act);
      continue;
    }
    for (i = 0; i < FACES; i++)
      if (talk->cast[i] == line->who)
        break;
    if (!STAGE->faces[i].here) {
      Face_Enter(holder, i, line->who);
      WaitFrames(talk->kind == TALK_LIGHT ? 10 : 22);
    }
    Stage_Speaker(i, line->act);
    if (line->message != 0)
      Talk_Say(line->who, line->message);
    if (gKeysHeld & KEY_START)
      break; /* enough of it */
  }
  Stage_Speaker(-1, STILL);
  for (i = 0; i < FACES; i++)
    STAGE->faces[i].wantedX = STAGE->faces[i].wantedX < 120 ? -48 : 288;
  STAGE->wantedDark = 0;
  WaitFrames(24);
  Task_Remove(Stage_Task);
  Window_Close(holder, 2);
  WaitFrames(2);
  FreeHeapSlot(HEAP_SLOT_SETTINGS_MENU);
  Palette_LoadBasicSpriteColors();
  REG_BLDY = 0;
  REG_BLDCNT = blend;
  actors->suspended = keptSuspended;
}

/// Several are waiting: which of them, or -1 for none after all.
static s32 Talk_Choose(void) {
  struct Window *window;
  struct WindowSprite *hand;
  s32 found[6], count = 0, at = 0, i, slot, x = 0, y = 0;
  u32 width, height, most = 0;

  for (i = Talk_Next(TALKS); i >= 0 && count < 6; i = Talk_Next(i)) {
    found[count++] = i;
    Text_GetMessageSize(sTalks[i].title, &x, &y, &width, &height);
    if (width > most)
      most = width;
  }
  if (count < 2)
    return count ? found[0] : -1;
  window = Window_Create(1, 18 - count * 2, most + 1, count * 2 + 1, WINDOW_FLAG_INSTANT);
  for (i = 0; i < count; i++) {
    Talk_Mark(sTalks[found[i]].kind, window, 2, i * 16);
    Text_DrawMessageAsTiles(sTalks[found[i]].title, window, 13, i * 16);
  }
  slot = VramCache_FindFreeEntry();
  VramCache_Load(slot, 128, gPointingHandTiles);
  hand = WindowSprite_Create(slot, OUTPUT_SIZE_16X16, window, -18, 0);
  for (;;) {
    if (hand != 0)
      hand->oam.y = hand->y + at * 16;
    WaitFrames(1);
    if (gKeysPressed & (KEY_A | KEY_SELECT))
      break;
    if (gKeysPressed & (KEY_B | KEY_START)) {
      at = -1;
      break;
    }
    if (gKeysRepeat & KEY_UP)
      at = at == 0 ? count - 1 : at - 1;
    else if (gKeysRepeat & KEY_DOWN)
      at = at == count - 1 ? 0 : at + 1;
    else
      continue;
    Sound_PlaySongFar(SE_MENU_CURSOR_MOVE);
  }
  Sound_PlaySongFar(at < 0 ? SE_MENU_CANCEL : SE_MENU_CONFIRM);
  Window_Close(window, 2);
  WaitFrames(3);
  return at < 0 ? -1 : found[at];
}

#define SELECTED 2 ///< FieldWork.fieldMenu, from Field_CheckConfiguredKeys
/// Something is asked of the field: the title goes, unless it is Select.
void Talk_Interrupt(void) {
  if (gFieldWork->fieldMenu != SELECTED)
    Talk_HidePrompt();
}

/// The field menu is asked for. With Select, and a talk that waits, whether its
/// title is still up or not, that is played instead: 1.
s32 Talk_Play(void) {
  s32 which;

  Talk_HidePrompt();
  if (gFieldWork->fieldMenu != SELECTED || Talk_Next(TALKS) < 0)
    return 0;
  Sound_PlaySongFar(SE_MENU_CONFIRM);
  WorldMap_Freeze();
  GameFlag_SetFar(FLAG_MENU_OPEN);
  which = Talk_Choose();
  if (which >= 0) {
    GameFlag_SetFar(sTalks[which].seen);
    GameFlag_SetFar(FLAG_TALK_TOLD + sTalks[which].id);
    Talk_Run(&sTalks[which]);
  }
  WorldMap_Unfreeze();
  GameFlag_ClearFar(FLAG_MENU_OPEN);
  gFieldWork->fieldMenu = 0;
  return 1;
}
