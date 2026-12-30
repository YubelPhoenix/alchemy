/// @file
/// The enemy book: every enemy the party has beaten (the game has always kept
/// a flag for each), with its picture as in battle, its HP, what it is weak
/// to, what hardly hurts it and the moves it knows. The Pause menu opens it.
#include "../overworld/overworld_internal.h"
#include "affine.h"
#include "enemy_ids.h"
#include "graphics/resource.h"
#include "graphics/render_input.h"
#include "preset_table.h"
#include "unit/window/screens.h"
#include "unit/window/window.h"
#include "window.h"

extern u8 *gEnemyUnits;
extern const u8 gFont_GlyphWidths[];
s32 BattleUnit_Set(s32 unitId, s32 enemyId, s32 suffix);
s32 BattleSprite_GetSprite(s32 index);
s32 BattleSprite_GetPalette(s32 index);

#define BEATEN_FLAG(id) ((id) < 256 ? 0x600 + (id) : (id) - 256 + FLAG_ENEMY_WIDE_BEATEN) /* ENEMY_DEFEATED_FLAG of battle/battle_internal.h */
#define ENEMY_UNIT 0x80
#define NO_LETTER 99 ///< past the last of the letters that tell two of a kind apart
#define FLEES 498    ///< the ability of the small ones that run away
#define MOVES_SHOWN 4
#define ROWS 7       ///< names on the screen at once: the letters are 128 tiles in all
#define KNOWN (ENEMY_ID_FIRST + ENEMY_ROW_LAST + 1)
#define MOVES 8
#define PICTURE_X 183
#define PICTURE_Y 74
#define PICTURE_CACHE 5 ///< a sprite frame cache slot that the field leaves alone

#define LARGEST 33000   ///< bytes; every sheet but one is smaller
#define FIRST_POSES 28000 ///< bytes that hold every sheet's first pose
#define TOO_LARGE 512   ///< and that is the Royal Sentinel's

/// A row of the list of the enemies' packed sheets (resource/animdata.s).
struct BookSheet {
  u16 resource, sprite;
};
extern const struct BookSheet gSpriteFrameCache_Sources[];
extern struct ActorSystemWork *gActorSystemWork;

struct Book {
  u16 ids[KNOWN];
  s32 count;
  s32 known, total; ///< of those that count
  struct Sprite *picture[2];
  u8 *frames;
  s32 room; ///< bytes for the picture's frames
};
static struct Book *sBookOf(void) { return (struct Book *)gHeapSlots[HEAP_SLOT_SETTINGS_MENU]; }
#define BOOK sBookOf()

/// Makes enemy `id` in the first battle unit, as a battle would: its name, and
/// its HP with whatever keeps it in step with the party.
static struct Unit *Book_Meet(s32 id) {
  BattleUnit_Set(ENEMY_UNIT, id, NO_LETTER);
  return (struct Unit *)gEnemyUnits;
}

/// `line` in the small letters, at a pixel of the window's inside.
static void Book_Line(u16 *line, const struct Window *window, s32 x, s32 y) {
  struct WindowWork *work = (struct WindowWork *)gWindowWork[0];
  s32 cell = (window->y + (y >> 3) + 1) * 32 + window->x + (x >> 3) + 1;

  Text_DrawStringAsTiles(line, work->tilemap + cell, (u16 *)WINDOW_TILEMAP_VRAM + cell, x & 7);
}

static void Book_Small(const u8 *text, const struct Window *window, s32 x, s32 y) {
  s32 i = 0;
  u16 line[32];

  while (text[i] != 0 && i < 31) {
    line[i] = text[i];
    i++;
  }
  line[i] = 0;
  Book_Line(line, window, x, y);
}

/// A move's name; some are whole sentences, which go on under themselves.
static void Book_Move(s32 message, const struct Window *window, s32 y) {
  struct WindowWork *work = (struct WindowWork *)gWindowWork[0];
  u16 *line = work->textBuffer, *space = 0;
  s32 i, width = 0, room = window->width * 8 - 18;

  work->textBufferEnd = 0;
  Message_Decode(message, 1);
  work->textBuffer[work->textBufferEnd] = 0;
  for (i = 0; line[i] != 0; i++) {
    if (line[i] < ' ')
      line[i] = ' ';
    if (line[i] == ' ')
      space = &line[i];
    width += gFont_GlyphWidths[(line[i] & 0xff) - ' '];
    if (width > room && space != 0) {
      *space = 0;
      Book_Line(line, window, 0, y);
      line = space + 1;
      y += 8;
      break;
    }
  }
  Book_Line(line, window, 0, y);
}

#include "enemy_book_counted.inc"

/// The enemies beaten, in the order of the enemies' table. Of those that stand
/// one after another under one name and one picture only the last is listed.
/// And how many there are to beat, with those that can be missed for good left
/// out of both numbers (tools/ashfall_devkit/watch/monsterpedia.py).
static void Book_Gather(void) {
  struct Book *book = BOOK;
  u8 last[16];
  s32 id, i, sprite, lastSprite = -1, beaten = 0, counts = 0;

  last[0] = 0;
  for (id = ENEMY_ID_FIRST; id < KNOWN; id++) {
    const u8 *name = Book_Meet(id)->name;
    s32 isBeaten = GameFlag_GetFar(BEATEN_FLAG(id)) != 0, isCounted = sCounted[id >> 3] >> (id & 7) & 1;

    if (name[0] == 0 || !(isBeaten || isCounted))
      continue;
    sprite = BattleSprite_GetSprite(id);
    for (i = 0; i < 15 && name[i] == last[i] && name[i] != 0; i++)
      ;
    if (!(i > 0 && name[i] == last[i] && sprite == lastSprite)) {
      book->total += counts;
      book->known += counts && beaten;
      beaten = counts = 0;
    }
    if (isBeaten) {
      if (!beaten)
        book->count++;
      book->ids[book->count - 1] = id;
    }
    beaten |= isBeaten;
    counts |= isCounted;
    for (i = 0; i < 15; i++)
      last[i] = name[i];
    lastSprite = sprite;
  }
  book->total += counts;
  book->known += counts && beaten;
}

static u8 *Book_Number(u8 *to, s32 value) {
  if (value >= 100)
    *to++ = '0' + value / 100;
  if (value >= 10)
    *to++ = '0' + value / 10 % 10;
  *to++ = '0' + value % 10;
  return to;
}

/// "93 of 200", under the list.
static void Book_DrawCount(struct Window *list) {
  u8 text[16], *to = Book_Number(text, BOOK->known);

  *to++ = ' ';
  *to++ = 'o';
  *to++ = 'f';
  *to++ = ' ';
  *Book_Number(to, BOOK->total) = 0;
  Book_Small(text, list, 8, 128);
}

/// A quarter, a half, three quarters, all: something for each, once.
static void Book_GivePrizes(s32 known, s32 total) {
  static const struct {
    s32 item;
    s32 message;
  } prizes[] = {{ITEM_WATER_OF_LIFE, MsgBookQuarter}, {ITEM_CLERICS_RING, MsgBookHalf}, {ITEM_HYPER_BOOTS, MsgBookThreeQuarters}, {ITEM_TRACKERS_BAND, MsgBookAll}};
  s32 i;

  for (i = 0; i < 4; i++) {
    if (known * 4 < total * (i + 1) || GameFlag_GetFar(FLAG_BOOK_PRIZE + i))
      continue;
    FieldMessage_ShowFar(prizes[i].message, FIELD_MESSAGE_ZOOM);
    if (PartyInventory_GiveItemFar(prizes[i].item, 0) == -1) {
      FieldMessage_ShowFar(MsgBookNoRoom, FIELD_MESSAGE_ZOOM);
      return;
    }
    GameFlag_SetFar(FLAG_BOOK_PRIZE + i);
  }
}

static void Book_DropPicture(void) {
  s32 i;

  for (i = 0; i < 2; i++)
    if (BOOK->picture[i] != 0) {
      BOOK->picture[i]->retainCacheEntry = 0; /* or its tiles stay taken */
      Sprite_Destroy(BOOK->picture[i]);
      BOOK->picture[i] = 0;
    }
}

/// The next `count` bits, the lowest first.
static s32 Book_Bits(const u8 *from, s32 *at, s32 count) {
  const u8 *byte = from + (*at >> 3);
  s32 value = (byte[0] | byte[1] << 8 | byte[2] << 16) >> (*at & 7);

  *at += count;
  return value & ((1 << count) - 1);
}

/// Decodes the tagged LZ `from` into `to` as Decompress_TaggedLz does, but no
/// more than `room` bytes of it: a sheet begins with its first poses.
static void Book_Unpack(const u8 *from, u8 *to, s32 room) {
  u8 *start = to, *end = to + room;
  s32 at = 0;

#define BITS(count) Book_Bits(from, &at, count)
  if (*from++ != 0) {
    for (;;) {
      s32 flags = *from++ | 0x100;

      for (; !(flags & 0x10000); flags <<= 1) {
        s32 back, length;

        if (!(flags & 0x80)) {
          if (to == end)
            return;
          *to++ = *from++;
          continue;
        }
        back = (from[0] & 0xf0) << 4 | from[1];
        length = from[0] & 15;
        from += 2;
        if (length == 0) {
          if (back == 0)
            return;
          length = *from++ + 16;
        }
        for (; length >= 0; length--) {
          if (to == end)
            return;
          *to = to[-back];
          to++;
        }
      }
    }
  }
  for (;;) {
    s32 length, back, far = to - start - 33;

    if (BITS(1)) {
      if (to == end)
        return;
      *to++ = BITS(8);
      continue;
    }
    for (length = 2; length < 6 && BITS(1); length++)
      ;
    if (length == 6) {
      if (!BITS(1))
        length += BITS(1);
      else if ((length = BITS(2)) != 0)
        length += 7;
      else if ((length = BITS(7)) != 0)
        length += 10;
      else
        return;
    }
    if (BITS(1))
      back = BITS(5);
    else {
      s32 width = 12;

      if (far >= 0 && far < 2048)
        for (width = 0; far >> width; width++)
          ;
      back = 32 + BITS(width);
    }
    for (; length > 0; length--) {
      if (to == end)
        return;
      *to = to[-back - 1];
      to++;
    }
  }
#undef BITS
}

/// The whole sheet of `sprite` when there is room for it, which moves; or its
/// first poses, which stands still.
static struct Sprite *Book_Load(s32 sprite, s32 palette, s32 whole) {
  struct SpriteFrameCache *cache = &gActorSystemWork->frameCaches[PICTURE_CACHE];
  const struct BookSheet *sheet;
  struct Sprite *made;
  s32 number = sprite;

  if (whole) {
    if (SpriteFrameCache_Load(PICTURE_CACHE, (u32 *)BOOK->frames, sprite, palette))
      number |= PICTURE_CACHE << 12;
  } else {
    for (sheet = gSpriteFrameCache_Sources; sheet->sprite != 0; sheet++)
      if (sheet->sprite == sprite) {
        u32 *offset = (u32 *)BOOK->frames;

        Book_Unpack(Resource_GetTableEntry(sheet->resource), BOOK->frames, FIRST_POSES);
        for (; *offset != 0; offset++)
          *offset += (u32)BOOK->frames;
        if (palette != 0) { /* another's colours, as SpriteFrameCache_Load gives them */
          const u8 *colours = (const u8 *)gSpriteColorTables[palette > 5 ? 0 : palette - 1];
          u8 *pixel;

          for (pixel = (u8 *)(offset + 1); pixel < BOOK->frames + FIRST_POSES; pixel++)
            if (*pixel <= 0xdf)
              *pixel = colours[*pixel];
        }
        number |= PICTURE_CACHE << 12;
        cache->tag = number;
        cache->frames = BOOK->frames;
        break;
      }
  }
  made = Sprite_Create(number);
  if (made == 0)
    return 0;
  made->flags = 0;
  made->retainCacheEntry = 1;
  Sprite_StartAnim(made, 1);
  if (!whole)
    made->entries[0]->step = 0;
  return made;
}

static void Book_ShowPicture(s32 id) {
  struct Book *book = BOOK;
  s32 sprite = BattleSprite_GetSprite(id), palette = BattleSprite_GetPalette(id);

  Book_DropPicture();
  if (sprite == 0)
    return;
  if (sprite == SPRITE_KRAKEN || sprite == SPRITE_FUSION_DRAGON) { /* two halves, one after the other in the same room */
    book->picture[0] = Book_Load(sprite, palette, 0);
    WaitFrames(3);
    book->picture[1] = Book_Load(SPRITE_RIGHT_HALF(sprite), palette, 0);
  } else
    book->picture[0] = Book_Load(sprite, palette, sprite != TOO_LARGE && book->room > LARGEST);
}

/// Task: keeps the picture in its window.
static void Book_Task(void) {
  struct SpritePlacement placement;
  struct SpriteScale scale;
  s32 i;

  for (i = 0; i < 2; i++) {
    struct Sprite *sprite = BOOK->picture[i];

    if (sprite == 0)
      continue;
    sprite->image.priority = 0;
    scale.x = scale.y = sprite->scale;
    placement.x = PICTURE_X << 16;
    placement.height = 0x01e20000;
    placement.y = (PICTURE_Y << 16) + 0x01e20000;
    placement.groundHeight = 0;
    Actor_ApplyProjectedPlacementFar(sprite, &placement, &scale, FACING_SOUTHEAST);
  }
}

static void Book_DrawList(struct Window *list, s32 top) {
  s32 i;

  Window_ClearInteriorTiles(list, 0, 0, list->width * 8 - 16, list->height * 8 - 16);
  for (i = 0; i < ROWS && top + i < BOOK->count; i++)
    Book_Small(Book_Meet(BOOK->ids[top + i])->name, list, 8, i * 16 + 8);
  Book_DrawCount(list);
}

static void Book_DrawElement(struct Window *facts, s32 message, s32 element, s32 y) {
  Text_DrawMessageAsTiles(message, facts, 0, y);
  Text_DrawMessageAsTiles(element < 0 ? MsgBookNothing : MsgBookVenus + element, facts, 48, y);
}

/// One number for a move's name: some of the original moves are several, all called
/// the same, and one line is enough for them.
static u32 Book_NameSum(s32 message) {
  struct WindowWork *work = (struct WindowWork *)gWindowWork[0];
  u32 sum = 0;
  s32 i;

  work->textBufferEnd = 0;
  Message_Decode(message, 1);
  for (i = 0; i < work->textBufferEnd; i++)
    sum = sum * 33 + work->textBuffer[i];
  return sum;
}

/// `page` 0 is its HP and elements, 1 its first four moves, 2 the others.
/// Returns 0, drawing nothing, for a page that it does not have.
static s32 Book_DrawFacts(struct Window *facts, s32 id, s32 page) {
  struct Unit *unit = Book_Meet(id);
  const struct EnemyDefinition *enemy = (const struct EnemyDefinition *)Enemy_GetDefinitionFar(id);
  s32 i, j, count = 0, weak = 0, strong = 0;
  s16 moves[MOVES];
  u32 names[MOVES];

  for (i = 0; i < MOVES; i++) {
    s32 ability = enemy->abilities[i] & 0x3ff;
    u32 name;

    if (ability <= 2 || ability == FLEES)
      continue;
    name = Book_NameSum(MsgAbilityName + ability);
    for (j = 0; j < count && names[j] != name; j++)
      ;
    if (j == count) {
      names[count] = name;
      moves[count++] = ability;
    }
  }
  if (page == 2 && count <= MOVES_SHOWN)
    return 0;
  Window_ClearInteriorTiles(facts, 0, 0, facts->width * 8 - 16, facts->height * 8 - 16);
  if (page == 0) {
    for (i = 1; i < 4; i++) {
      if (unit->baseElement[i].resistance < unit->baseElement[weak].resistance)
        weak = i;
      if (unit->baseElement[i].resistance > unit->baseElement[strong].resistance)
        strong = i;
    }
    if (unit->baseElement[weak].resistance == unit->baseElement[strong].resistance)
      weak = strong = -1;
    MessageArgument_Push(unit->hpMax, MESSAGE_ARGUMENT_NUMBER);
    Text_DrawMessageAsTiles(MsgBookHp, facts, 0, 0);
    Book_DrawElement(facts, MsgBookWeak, weak, 16);
    Book_DrawElement(facts, MsgBookStrong, strong, 32);
    Text_DrawMessageAsTiles(MsgBookMoves, facts, 0, 48);
    return 1;
  }
  for (i = (page - 1) * MOVES_SHOWN; i < count && i < page * MOVES_SHOWN; i++)
    Book_Move(MsgAbilityName + moves[i], facts, (i % MOVES_SHOWN) * 16);
  if (count == 0)
    Text_DrawMessageAsTiles(MsgBookOnlyAttacks, facts, 0, 0);
  return 1;
}

void EnemyBook_Run(void) {
  struct Window *list, *picture, *facts;
  struct WindowSprite *hand;
  struct Book *book;
  s32 at = 0, top = 0, page = 0, slot, draw = 3, known, total;

  book = AllocHeapSlotEwram(HEAP_SLOT_SETTINGS_MENU, sizeof(struct Book));
  Iwram_ClearWords(book, sizeof(struct Book));
  gEnemyUnits = AllocHeapSlotEwram(HEAP_SLOT_ENEMY_UNITS, sizeof(struct Unit));
  Book_Gather();
  if (book->count == 0) {
    FreeHeapSlot(HEAP_SLOT_ENEMY_UNITS);
    FreeHeapSlot(HEAP_SLOT_SETTINGS_MENU);
    FieldMessage_ShowFar(MsgBookEmpty, FIELD_MESSAGE_ZOOM);
    return;
  }
  book->room = Heap_GetRemainingEwram() - 0x100;
  book->frames = AllocEwram(book->room);
  list = Window_Create(0, 0, 15, 20, WINDOW_FLAG_INSTANT);
  picture = Window_Create(15, 0, 15, 10, WINDOW_FLAG_INSTANT);
  facts = Window_Create(15, 10, 15, 10, WINDOW_FLAG_INSTANT);
  slot = VramCache_FindFreeEntry();
  VramCache_Load(slot, 128, gPointingHandTiles);
  hand = WindowSprite_Create(slot, OUTPUT_SIZE_16X16, list, -12, 4);
  Task_Add(Book_Task, TASK_PASS_FRAME);
  for (;;) {
    s32 was = at;

    if (draw & 2)
      Book_DrawList(list, top);
    if (draw & 1) {
      if (!Book_DrawFacts(facts, book->ids[at], page)) {
        page = 0;
        Book_DrawFacts(facts, book->ids[at], page);
      }
      if (draw != 1)
        Book_ShowPicture(book->ids[at]);
    }
    draw = 0;
    if (hand != 0)
      hand->oam.y = hand->y + (at - top) * 16;
    WaitFrames(1);
    if (gKeysPressed & (KEY_B | KEY_START))
      break;
    if (gKeysPressed & KEY_A) {
      page = page == 2 ? 0 : page + 1;
      draw = 1;
      Sound_PlaySongFar(SE_MENU_CONFIRM);
      continue;
    }
    if (gKeysRepeat & KEY_UP)
      at--;
    else if (gKeysRepeat & KEY_DOWN)
      at++;
    else if (gKeysRepeat & (KEY_LEFT | KEY_L))
      at = at < ROWS ? 0 : at - ROWS;
    else if (gKeysRepeat & (KEY_RIGHT | KEY_R))
      at = at + ROWS >= book->count ? book->count - 1 : at + ROWS;
    if (at == was)
      continue;
    at = at < 0 ? book->count - 1 : at >= book->count ? 0 : at;
    Sound_PlaySongFar(SE_MENU_CURSOR_MOVE);
    page = 0;
    draw = 5;
    if (at < top || at >= top + ROWS) {
      top = at < top ? at : at - ROWS + 1;
      draw = 7;
    }
  }
  Sound_PlaySongFar(SE_MENU_CANCEL);
  Task_Remove(Book_Task);
  Book_DropPicture();
  Window_Close(facts, 2);
  Window_Close(picture, 2);
  Window_Close(list, 2);
  WaitFrames(3);
  known = book->known;
  total = book->total;
  FreeHeapSlot(HEAP_SLOT_ENEMY_UNITS);
  FreeHeapSlot(HEAP_SLOT_SETTINGS_MENU);
  Book_GivePrizes(known, total);
}
