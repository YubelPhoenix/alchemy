/// @file
/// The prologue's full-screen shots: the flight over burning Vale, the people
/// of ash, the pond, the Wise One over the village, the fires going out, and
/// the way up through the rain.
///
/// A separate ROM object that changes nothing of the engine. Like the title
/// intro it ends the field's tasks and owns the display until it is closed.
/// Main-loop code builds the next frame in EWRAM; one VBlank task shows it.
/// The per-line effects go through DMA 0, which the VBlank handler stops and
/// the task starts again each frame.
///
/// Sprites are the tight limit: 1210 cycles of drawing a line. Film_Upright
/// counts them, and draws what is far away from half and quarter size copies.

#include "field_internal.h"
#include "farcall/sound.h"
#include "frame.h"
#include "keystate.h"
#include "map_grid_scroll.h"
#include "songs.h"
#include "audio_engine_symbols.h"
#include "system/io_reg.h"
#include "another_vale_film.h"
#include "another_vale_film_data.inc"
#include "another_vale_skip_data.inc"
#include "another_vale_watch_dialogue.inc"
#include "another_vale_watch_fire.inc"

#define IO16(a) (*(volatile u16 *)(0x04000000 + (a)))
#define IO32(a) (*(volatile u32 *)(0x04000000 + (a)))
#define VRAM_AT(a) (0x06000000 + (a))
#define OBJ_AT(tile) (0x06010000 + (tile) * 32)
#define LINE_WORDS 13 /* 0x04000020 to 0x04000053: BG2's transform to BLDALPHA */
#define LINES 161
#define EMPTY_TILE 1023
#define DOT_TILE 1022
#define UPLOADS 4
#define SPRITE_CYCLES 1210
#define WHITE 0x7fff

struct FilmObj {
  u16 a0, a1, a2, pad;
};
struct FilmUpload {
  const void *from;
  u32 to, bytes;
};
struct FilmDot {
  s16 x, y, vx, vy;
};
struct FilmItem {
  s16 x, y, kind, flip;
};
struct FilmNear {
  s32 z;
  s16 x, id;
  u8 kind, flip;
};
struct Film {
  u32 line[2][LINES][LINE_WORDS];
  u32 scroll[2][LINES][2];
  u32 cloudAlpha[2][LINES];
  struct FilmObj oam[2][128];
  u16 pal[2][512];
  u16 base[512]; /* this shot's colours before any fade */
  struct FilmUpload up[UPLOADS];
  struct FilmDot dot[64];
  struct FilmNear near[64];
  s32 recip[LINES];
  s32 cost[20];
  u32 random;
  s32 owner[2], kindIn[2], fresh[2]; /* the two full-size house slots */
  s16 objs, affines, uploads;
  u16 display;
  s16 flightHaze, fogFar, fogStep;
  u8 back, ready, effect, live, paused;
  u32 watchTiles[80 * 8]; /* Eventforge window tiles, one slot per changing cell. */
  u32 skipTileBackup[sizeof(sFilmSkipTiles) / 4];
  u32 skipMapBackup[512];
};
/* The map's cells, free once the film has the display: the scene is loaded
 * again, or a battle begun, after it. */
#define F ((struct Film *)0x02010000)
STATIC_ASSERT(sizeof(struct Film) <= 0x10000);
enum { EFFECT_NONE, EFFECT_GROUND, EFFECT_WATER, EFFECT_TURN, EFFECT_CLOUD_ALPHA };

#define COPY(name, to) Film_Copy(name, to, name##_End - name)
#define SIN(a) (((const s16 *)Film_sintab)[(a) & 1023]) /* 1024 a turn, 1.14 */

static void Film_Copy(const void *from, u32 to, u32 bytes) {
  Dma_Set(from, (void *)to, DMA_COPY_WORDS((bytes + 3) >> 2), REG_DMA3);
}

static void Film_Queue(const void *from, u32 to, u32 bytes) {
  if (F->uploads < UPLOADS) {
    struct FilmUpload *u = &F->up[F->uploads++];
    u->from = from;
    u->to = to;
    u->bytes = bytes;
  }
}

/// The VBlank task: shows the frame the main loop finished, if it did.
static void Film_VBlank(void) {
  s32 i, front;

  if (F->paused)
    return;
  if (F->ready) {
    for (i = 0; i < F->uploads; i++)
      Film_Copy(F->up[i].from, F->up[i].to, F->up[i].bytes);
    F->uploads = 0;
    F->back ^= 1;
    F->ready = 0;
    F->live = 1;
  }
  if (!F->live)
    return;
  front = F->back ^ 1;
  /* Whole screen, whatever a transition before the film left behind. */
  IO16(0) = F->display;
  IO16(0x4c) = 0;
  Film_Copy(F->pal[front], 0x05000000, 1024);
  Film_Copy(F->oam[front], 0x07000000, 1024);
  if (F->effect == EFFECT_GROUND) {
    u32 *line = F->line[front][0];
    for (i = 0; i < LINE_WORDS; i++)
      IO32(0x20 + i * 4) = line[i];
    IO32(0xb0) = (u32)(line + LINE_WORDS);
    IO32(0xb4) = 0x04000020;
    IO32(0xb8) = LINE_WORDS | 0xa6600000;
  } else if (F->effect == EFFECT_CLOUD_ALPHA) {
    u32 *line = F->cloudAlpha[front];
    IO32(0x50) = line[0];
    IO32(0xb0) = (u32)(line + 1);
    IO32(0xb4) = 0x04000050;
    IO32(0xb8) = 1 | 0xa6600000;
  } else if (F->effect == EFFECT_TURN) {
    for (i = 0; i < 4; i++)
      IO32(0x20 + i * 4) = F->line[front][0][i];
  } else if (F->effect == EFFECT_WATER) {
    u32 *line = F->scroll[front][0];
    IO32(0x14) = line[0];
    IO32(0x18) = line[1];
    IO32(0xb0) = (u32)(line + 2);
    IO32(0xb4) = 0x04000014;
    IO32(0xb8) = 2 | 0xa6600000;
  }
}

/// `count` colours of the way from `a` to `b`, k of 32.
static void Film_Mix(u16 *to, const u16 *a, const u16 *b, s32 count, s32 k) {
  u32 j = 32 - k;

  while (--count >= 0) {
    u32 x = *a++, y = *b++;
    u32 rb = ((x & 0x7c1f) * j + (y & 0x7c1f) * k) >> 5;
    u32 g = ((x & 0x3e0) * j + (y & 0x3e0) * k) >> 5;
    *to++ = (rb & 0x7c1f) | (g & 0x3e0);
  }
}

static void Film_MixTo(u16 *to, const u16 *a, s32 colour, s32 count, s32 k) {
  u32 j = 32 - k;
  u32 rbk = (colour & 0x7c1f) * k, gk = (colour & 0x3e0) * k;

  while (--count >= 0) {
    u32 x = *a++;
    *to++ = ((((x & 0x7c1f) * j + rbk) >> 5) & 0x7c1f) |
            ((((x & 0x3e0) * j + gk) >> 5) & 0x3e0);
  }
}

static void Film_Colours(const u8 *from, const u8 *end, s32 at) {
  const u16 *p = (const u16 *)from;
  while ((const u8 *)p < end)
    F->base[at++] = *p++;
}
#define COLOURS(name, at) Film_Colours(name, name##_End, at)

static s32 Film_Random(void) {
  F->random = F->random * 1103515245 + 12345;
  return F->random >> 16 & 0x7fff;
}

static void Film_HideSprites(void) {
  struct FilmObj *o = F->oam[F->back];
  s32 i;
  for (i = 0; i < 128; i++)
    o[i].a0 = 0x200;
  F->objs = F->affines = 0;
}

static struct FilmObj *Film_Sprite(s32 a0, s32 a1, s32 a2) {
  struct FilmObj *o;
  if (F->objs >= 128)
    return NULL;
  o = &F->oam[F->back][F->objs++];
  o->a0 = a0;
  o->a1 = a1;
  o->a2 = a2;
  return o;
}

/* The film owns the display and has no field windows. Do not exit the
 * shot just to ask a question: keep its frame counters, sprites, palette,
 * queued uploads and line tables intact. Temporarily borrow BG0 tiles and
 * one map block while the film VBlank task is paused. The native sound
 * drivers continue running; cancelling never retriggers a sound cue. */
static s32 Film_AskSkip(void) {
  static const u16 palette[32] = {
    0, 0x0c63, 0x7fff, 0x4a73, 0x18a5, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0x0c63, 0x03ff, 0x4a73, 0x18a5, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0
  };
  u16 display = IO16(0), bg0 = IO16(8), blend = IO16(0x50);
  u16 alpha = IO16(0x52), bright = IO16(0x54);
  struct BgScroll scroll = gBgScroll[0];
  s32 yes = 0;

  F->paused = 1;
  WaitFrames(1);
  REG_DMA0CNT_H = 0;
  IO16(0) = 0x80; /* forced blank while borrowing VRAM */
  Film_Copy((const void *)VRAM_AT(0), (u32)F->skipTileBackup, sizeof(sFilmSkipTiles));
  Film_Copy((const void *)VRAM_AT(0xf800), (u32)F->skipMapBackup, sizeof(F->skipMapBackup));
  Film_Copy(sFilmSkipTiles, VRAM_AT(0), sizeof(sFilmSkipTiles));
  Film_Copy(sFilmSkipMapNo, VRAM_AT(0xf800), sizeof(sFilmSkipMapNo));
  Film_Copy(palette, 0x05000000, sizeof(palette));
  IO16(8) = 31 << 8;
  IO16(0x50) = 0;
  gBgScroll[0].x = gBgScroll[0].y = 0;
  WaitFrames(1);
  IO16(0) = DISPCNT_BG0_ON;
  while (gKeysHeld & (KEY_START | KEY_A | KEY_B))
    WaitFrames(1);
  for (;;) {
    WaitFrames(1);
    if (gKeysPressed & (KEY_B | KEY_START)) {
      yes = 0;
      break;
    }
    if (gKeysPressed & KEY_A)
      break;
    if (gKeysPressed & (KEY_LEFT | KEY_RIGHT)) {
      yes = !yes;
      Film_Copy(yes ? sFilmSkipMapYes : sFilmSkipMapNo, VRAM_AT(0xf800), sizeof(sFilmSkipMapNo));
    }
  }
  IO16(0) = 0x80;
  Film_Copy(F->skipTileBackup, VRAM_AT(0), sizeof(sFilmSkipTiles));
  Film_Copy(F->skipMapBackup, VRAM_AT(0xf800), sizeof(F->skipMapBackup));
  IO16(8) = bg0;
  IO16(0x50) = blend;
  IO16(0x52) = alpha;
  IO16(0x54) = bright;
  gBgScroll[0] = scroll;
  F->paused = 0;
  WaitFrames(1); /* restore the same front buffer and line effect */
  IO16(0) = display;
  return yes;
}

/// Ends the building of a frame: fades it k of 32 towards `colour`, and waits
/// for it to show. Returns 1 only when the player confirms a skip.
static s32 Film_Show(s32 colour, s32 k) {
  if (k > 0)
    Film_MixTo(F->pal[F->back], F->base, colour, 512, k > 32 ? 32 : k);
  else
    Film_Copy(F->base, (u32)F->pal[F->back], 1024);
  F->ready = 1;
  WaitFrames(1);
  return (gKeysPressed & KEY_START) ? Film_AskSkip() : 0;
}

/// How far a fade at the start (`in` frames) and the end (`out`) has to go.
static s32 Film_Fade(s32 frame, s32 frames, s32 in, s32 out) {
  if (frame < in)
    return 32 - frame * 32 / in;
  if (frame >= frames - out)
    return (frame - (frames - out) + 1) * 32 / out;
  return 0;
}

/// Between shots: nothing on screen but the backdrop, and no line effect.
static void Film_Blank(s32 colour) {
  s32 i;

  F->live = 0;
  F->ready = 0;
  F->effect = EFFECT_NONE;
  F->uploads = 0;
  WaitFrames(1);
  IO16(0) = DISPCNT_OBJ_1D_MAP;
  *(volatile u16 *)0x05000000 = colour;
  IO16(0x50) = 0;
  for (i = 0; i < 512; i++)
    F->base[i] = 0;
  for (i = 0; i < 4; i++)
    gBgScroll[i].x = gBgScroll[i].y = 0;
  for (i = 0; i < 8; i++) {
    ((volatile u32 *)OBJ_AT(EMPTY_TILE))[i] = 0;
    ((volatile u32 *)OBJ_AT(DOT_TILE))[i] = 0;
  }
  F->random = 1;
}

/// A picture of whole tiles, 30 by `rows`.
static void Film_PictureMap(u32 map, s32 rows, s32 empty) {
  volatile u16 *m = (volatile u16 *)map;
  s32 i;
  for (i = 0; i < 1024; i++)
    m[i] = (i & 31) < 30 && i >> 5 < rows ? (i >> 5) * 30 + (i & 31) : empty;
}

static void Film_Dots(s32 count, s32 fall) {
  s32 i;
  for (i = 0; i < count; i++) {
    F->dot[i].x = Film_Random() % (240 * 16);
    F->dot[i].y = Film_Random() % (160 * 16);
    F->dot[i].vx = fall ? -14 : 4 + Film_Random() % 10;
    F->dot[i].vy = fall ? 90 : -6 - Film_Random() % 14;
  }
}

/// The embers or the rain: OBJ tile DOT_TILE in palette `bank`.
static void Film_MoveDots(s32 count, s32 move, s32 bank) {
  struct FilmDot *d = F->dot;
  while (--count >= 0) {
    if (move) {
      d->x += d->vx;
      d->y += d->vy;
      if (d->y < 0)
        d->y += 160 * 16;
      if (d->y >= 160 * 16)
        d->y -= 160 * 16;
      if (d->x < 0)
        d->x += 240 * 16;
      if (d->x >= 240 * 16)
        d->x -= 240 * 16;
    }
    Film_Sprite(d->y >> 4, d->x >> 4, DOT_TILE | bank << 12);
    d++;
  }
}

static void Film_EmberTile(void) { ((volatile u32 *)OBJ_AT(DOT_TILE))[2] = 0x1100; }

/// One 256x128 cloud bank, feathered by scanline alpha rather than holes.
static void Film_VeilMap(u32 to, const u16 *tiles, s32 first, s32 palette) {
  volatile u16 *map = (volatile u16 *)to;
  s32 i;
  for (i = 0; i < 1024; i++)
    map[i] = ((i < 512 ? tiles[i] : 0) + first) | palette << 12;
}

/* ---- down through burning cloud ------------------------------------------ */

/// 0 to `size` over frames `from` to `to`, slow at both ends.
static s32 Film_Ease(s32 frame, s32 from, s32 to, s32 size) {
  s32 t = frame <= from ? 0 : frame >= to ? 256 : (frame - from) * 256 / (to - from);
  t = t * t / 256 * (768 - 2 * t) / 256;
  return t * size >> 8;
}

static s32 Film_Clouds(void) {
  const u16 *from = (const u16 *)Film_c2sky_map;
  volatile u16 *map = (volatile u16 *)VRAM_AT(0xe000);
  s32 bankTiles = (Film_c2bank_til_End - Film_c2bank_til) / 32;
  s32 f, i, y;

  Film_Blank(0);
  F->display = DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON | DISPCNT_BG1_ON | DISPCNT_BG2_ON | DISPCNT_BG3_ON |
               DISPCNT_OBJ_ON;
  COPY(Film_c2sky_til, VRAM_AT(0));
  COPY(Film_c2peak_til, VRAM_AT(0x6c00));
  COPY(Film_c2bank_til, VRAM_AT(0x9000));
  COPY(Film_veil_til, VRAM_AT(0x9000 + bankTiles * 32));
  for (i = 0; i < 1024; i++)
    map[i] = (i < 27 * 32 ? from[i] : 0) | 12 << 12;
  map = (volatile u16 *)VRAM_AT(0xe800);
  from = (const u16 *)Film_c2bank_map;
  for (i = 0; i < 1024; i++)
    map[i] = ((i < 12 * 32 ? from[i] : 0) + 128) | 14 << 12;
  map = (volatile u16 *)VRAM_AT(0xf000);
  from = (const u16 *)Film_c2peak_map;
  for (i = 0; i < 2048; i++) {
    y = i >> 5;
    map[i] = ((y < 21 && (i & 31) < 23 ? from[y * 23 + (i & 31)] : 0) + 352) | 13 << 12;
  }
  Film_VeilMap(VRAM_AT(0xd800), (const u16 *)Film_veil_map, 128 + bankTiles, 15);
  COLOURS(Film_c2sky_pal, 192);
  COLOURS(Film_c2peak_pal, 208);
  COLOURS(Film_c2bank_pal, 224);
  COLOURS(Film_veil_pal, 240);
  F->base[256 + 1] = 0x1a9f;
  Film_EmberTile();
  Film_Dots(34, 0);
  IO16(0xe) = 3 | 28 << 8;
  IO16(0xc) = 2 | 1 << 2 | 30 << 8 | 2 << 14;
  IO16(0xa) = 1 | 2 << 2 | 29 << 8;
  IO16(8) = 2 << 2 | 27 << 8;
  IO16(0x50) = 0x2e41;
  IO16(0x52) = 0x1000;
  F->effect = EFFECT_CLOUD_ALPHA;
  for (f = 0; f < 300; f++) {
    static const s16 sweep[3][4] = {{0, 100, 30, 12}, {100, 190, 130, 14}, {190, 262, 130, 13}};
    s32 alpha = 0, cloudY = -128;

    gBgScroll[3].y = Film_Ease(f, 0, 300, 56);
    gBgScroll[2].x = -30;
    gBgScroll[2].y = Film_Ease(f, 60, 290, 134) - 170;
    gBgScroll[1].x = f / 5;
    gBgScroll[1].y = Film_Ease(f, 70, 300, 90) - 160;
    for (i = 0; i < 3; i++) {
      const s16 *s = sweep[i];
      if (f >= s[0] && f < s[1]) {
        y = s[2] - (f - s[0]) * (s[2] + 128) / (s[1] - s[0]);
        cloudY = y;
        gBgScroll[0].y = -y;
        alpha = i == 0 || f - s[0] > 12 ? s[3] : (f - s[0]) * s[3] / 12;
      }
    }
    gBgScroll[0].x = f;
    /* The texture wraps in BG memory, but opacity is zero outside its
     * actual screen interval. Feather both ends without stippled pixels. */
    for (i = 0; i < LINES; i++) {
      s32 q = i - cloudY, edge = q < 64 ? q : 127 - q;
      s32 a = edge <= 0 ? 0 : edge >= 30 ? alpha : (edge * alpha + 15) / 30;
      F->cloudAlpha[F->back][i] = 0x2e41 | a << 16 | (16 - a) << 24;
    }
    Film_HideSprites();
    Film_MoveDots(34, 1, 0);
    if (Film_Show(0, Film_Fade(f, 300, 24, 18)))
      return 1;
  }
  return 0;
}

/* ---- the perspective ground, and what stands on it ---------------------- */

#define GROUND_TOP 290 /* the map row the ground picture begins at */
#define GROUND_X_OFFSET 272 /* centered native 480-pixel terrain */
#define HORIZON 40
#define SKY_ROWS 192
#define SKY_EMPTY_TILE (SKY_ROWS * 4)
#define FOG_NEAR 260
#define FOG_FAR 1560
#define GROUND_WIDTH 480
#define GROUND_HEIGHT 1024

static s32 Film_DepthFog(s32 z) {
  s32 fog = ((z - FOG_NEAR) * F->fogStep + 2048) >> 12;
  if (z >= F->fogFar)
    return 16;
  fog = fog < 0 ? 0 : fog > 16 ? 16 : fog;
  return fog + ((16 - fog) * F->flightHaze + 8) / 16;
}

static void Film_Ground(const s32 *cam) {
  u32 *line = F->line[F->back][HORIZON + 1];
  s32 cx = cam[0] + (GROUND_X_OFFSET << 8);
  s32 cy = cam[1] - (GROUND_TOP << 8);
  s32 sn = cam[2], cs = cam[3], height = cam[4];
  s32 *recip = F->recip + 1;
  s32 j;

  for (j = 1; j < 160 - HORIZON; j++) {
    s32 scale = (height * *recip++) >> 14; /* map pixels to a screen pixel */
    s32 z = scale * 130;
    s32 pa = (cs * scale) >> 14, pc = (sn * scale) >> 14;
    s32 fog = Film_DepthFog(z >> 8);
    z >>= 4;
    line[0] = pa & 0xffff;
    line[1] = pc & 0xffff;
    line[2] = cx + ((sn * z) >> 10) - 120 * pa;
    line[3] = cy - ((cs * z) >> 10) - 120 * pc;
    line[12] = 0x2144 | (16 - fog) << 16 | fog << 24; /* BG0 sky + backdrop */
    line += LINE_WORDS;
  }
}

/// What can be seen of the houses and trees, the nearest first.
static s32 Film_Project(const s32 *cam) {
  const struct FilmItem *item = (const struct FilmItem *)Film_items;
  s32 left = *(const s32 *)Film_nitems;
  s32 sn = cam[2] >> 2, cs = cam[3] >> 2, count = 0, id;
  struct FilmNear *near = F->near;

  for (id = 0; id < left; id++, item++) {
    s32 dx = ((item->x << 8) - cam[0]) >> 4, dy = ((item->y << 8) - cam[1]) >> 4;
    s32 z = (sn * dx - cs * dy) >> 16, x, at;

    /* Legacy cut-outs include trees outside the exported ground rectangle.
     * Those cannot have ground contact now that the terrain no longer wraps. */
    if (item->x < 0 || item->x >= GROUND_WIDTH || item->y < GROUND_TOP ||
        item->y >= GROUND_TOP + GROUND_HEIGHT)
      continue;
    if (z < 56 || z > (item->kind < 4 ? 1500 : 800) || count >= 64 || Film_DepthFog(z) >= 15)
      continue;
    x = (cs * dx + sn * dy) >> 16;
    if (x > z * 2 || x < -z * 2)
      continue;
    for (at = count++; at > 0 && near[at - 1].z > z; at--)
      near[at] = near[at - 1];
    near[at].z = z;
    near[at].x = x;
    near[at].id = id;
    near[at].kind = item->kind;
    near[at].flip = item->flip;
  }
  return count;
}

/* OBJ tiles: 0 and 256 the two nearest houses, 512 the four houses at half
 * size, 768 at a quarter, 832 the trees, 960 the trees at half size. */
static void Film_LoadHouses(s32 frame, s32 burning) {
  static const u8 *const fire[4] = {Film_h0_fire, Film_h1_fire, Film_h2_fire, Film_h3_fire};
  static const u8 *const grey[4] = {Film_h0_grey, Film_h1_grey, Film_h2_grey, Film_h3_grey};
  s32 flame = (frame >> 2) % 6, slot, kind, bytes;

  for (slot = 0; slot < 2; slot++) {
    kind = F->kindIn[slot];
    if (kind < 0 || !(F->fresh[slot] || (burning && (frame & 3) == slot)))
      continue;
    bytes = kind == 3 ? 4096 : 8192;
    Film_Queue(burning ? fire[kind] + flame * bytes : grey[kind], OBJ_AT(slot * 256), bytes);
    F->fresh[slot] = 0;
    return;
  }
  if (burning && (frame & 3) == 2)
    Film_Queue(Film_l64_fire + flame * 8192, OBJ_AT(512), 8192);
  if (burning && (frame & 3) == 3)
    Film_Queue(Film_l32_fire + flame * 2048, OBJ_AT(768), 2048);
}

static void Film_Upright(s32 count, s32 height, s32 fog, s32 burning) {
  static const u8 *const firePal[4] = {Film_h0_pal, Film_h1_pal, Film_h2_pal, Film_h3_pal};
  static const u8 *const greyPal[4] = {Film_h0_gpal, Film_h1_gpal, Film_h2_gpal, Film_h3_gpal};
  struct FilmNear *near = F->near;
  s32 cost[20], bank = 0, i, n, keep[2], pass, total = count;

  for (i = 0; i < 20; i++)
    F->cost[i] = 0;
  for (i = 0; i < F->objs; i++) { /* the embers or the rain */
    n = (F->oam[F->back][i].a0 & 255) >> 3;
    if (n < 20)
      F->cost[n] += 8;
    if (n < 19)
      F->cost[n + 1] += 8;
  }
  keep[0] = keep[1] = 0;
  for (i = 0; i < count; i++)
    if (near[i].kind < 4 && near[i].z < 270)
      for (n = 0; n < 2; n++)
        if (F->owner[n] == near[i].id)
          keep[n] = 1;

  /* Reserve the scanline budget for the six authored buildings first.
   * Moving particles and discretionary trees must never evict a roof. */
  for (pass = 0; pass < 2; pass++) {
  near = F->near;
  for (count = total; --count >= 0 && F->affines < 31; near++) {
    s32 z = near->z, kind = near->kind, house = kind < 4;
    s32 k = 130 * 256 / z; /* its size, 8.8 */
    s32 sx = 120 + ((near->x * k + 128) >> 8);
    s32 sy = HORIZON + ((height * k + 32768) >> 16);
    s32 half = house ? (kind == 3 ? 32 : 64) : 16, tall = house ? 128 : 64;
    s32 slot = -1, level, cells, two, c, full, seen, y[4];
    struct FilmObj *a;

    if ((pass == 0) != house)
      continue;
    if (sx + (half * k >> 8) < 0 || sx - (half * k >> 8) > 240 || sy - (tall * k >> 8) > 160)
      continue;
    if (house && z < 270) {
      for (n = 0; n < 2; n++)
        if (F->owner[n] == near->id)
          slot = n;
      if (slot >= 0) {
        if (F->fresh[slot])
          slot = -1;
      } else {
        for (n = 0; n < 2; n++)
          if (!keep[n]) {
            F->owner[n] = near->id;
            F->kindIn[n] = kind;
            F->fresh[n] = keep[n] = 1;
            break;
          }
      }
    }
    /* Use one cell for each house whenever its projection fits. The
     * full-res four-cell houses otherwise exhaust a shared scanline and
     * make the distant roofs blink as camera and sprite bounds move. */
    level = house ? (slot >= 0 && k > 150 ? 0 : k > 72 ? 1 : 2) : (k > 140 ? 0 : 1);
    for (;; level++) { /* smaller copies until the lines have room */
      s32 kk = k << level, twice = kk > 256;
      s32 width = house ? (level == 2 ? 32 : 64) : level ? 16 : 32;
      s32 boxHalf = (house ? width / 2 : width) << twice;
      s32 pixels = ((house ? width / 2 : width) * kk >> 8) + 1;
      s32 cycles = 10 + 2 * (width << twice);

      if (level > (house ? 2 : 1))
        break;
      if (kk > 620)
        continue;
      if (kk > 500) /* the hardware's limit is twice: a little smaller, not gone */
        kk = 500;
      two = house && !level && kind != 3;
      cells = house && !level ? (two ? 4 : 2) : 1;
      full = seen = 0;
      for (i = 0; i < 20; i++)
        cost[i] = F->cost[i];
      for (c = 0; c < cells; c++) {
        s32 row = two ? c >> 1 : c;
        s32 up = house ? (level == 0 ? (row ? 32 : 96) : level == 1 ? 32 : 16) : level ? 16 : 32;
        s32 at = sy - ((up * kk + 128) >> 8);
        s32 x = sx + (two ? (((c & 1) != near->flip ? 32 : -32) * kk >> 8) : 0);
        s32 wide = (width / 2 * kk >> 8) + 1, from, to;

        y[c] = 999;
        if (at - pixels >= 160 || at + pixels <= 0 || x - wide >= 240 || x + wide <= 0)
          continue;
        y[c] = at;
        seen++;
        from = at - boxHalf;
        to = at + boxHalf - 1;
        from = from < 0 ? 0 : from >> 3;
        to = to > 159 ? 19 : to >> 3;
        for (i = from; i <= to; i++)
          if ((cost[i] += cycles) > SPRITE_CYCLES)
            full = 1;
      }
      if (full)
        continue;
      if (!seen)
        break;
      for (i = 0; i < 20; i++)
        F->cost[i] = cost[i];
      { /* draw it */
        s32 pa = 65536 / kk, colours, haze;
        s32 boxWide = (width / 2) << twice;

        if (two || cells == 2)
          pa = pa * 62 >> 6; /* a little larger: no seam between the cells */
        haze = Film_DepthFog(z);
        if (house) {
          if (bank > 7)
            break;
          colours = bank++;
          Film_MixTo(F->base + 256 + colours * 16,
                     (const u16 *)(burning ? firePal[kind] : greyPal[kind]), fog, 16, haze * 2);
        } else {
          colours = haze * 6 >> 4;
          colours = 8 + (colours > 5 ? 5 : colours);
        }
        a = &F->oam[F->back][F->affines * 4];
        a[0].pad = near->flip ? -pa : pa;
        a[1].pad = a[2].pad = 0;
        a[3].pad = pa;
        for (c = 0; c < cells; c++) {
          s32 x = sx, tile, shape = 0, size;
          if (y[c] == 999)
            continue;
          if (two)
            x += (((c & 1) != near->flip ? 32 : -32) * kk + 128) >> 8;
          if (house) {
            tile = level == 0 ? slot * 256 + c * 64 : level == 1 ? 512 + kind * 64 : 768 + kind * 16;
            size = level == 2 ? 2 : 3;
          } else {
            shape = 0x8000;
            tile = level ? 960 + (kind - 4) * 8 : 832 + (kind - 4) * 64;
            size = level ? 2 : 3;
          }
          Film_Sprite(((y[c] - boxHalf) & 255) | 0x100 | (twice ? 0x200 : 0) | shape,
                      ((x - boxWide) & 511) | F->affines << 9 | size << 14,
                      tile | 1 << 10 | colours << 12);
        }
        F->affines++;
      }
      break;
    }
  }
  }
  /* A house near the edge can need its full-resolution tiles on the very
   * first visible frame. Prefetch projected houses into otherwise unused
   * slots only after all visible houses have had their opportunity. */
  for (i = 0; i < total; i++) {
    near = &F->near[i];
    if (near->kind >= 4 || near->z >= 270 ||
        F->owner[0] == near->id || F->owner[1] == near->id)
      continue;
    for (n = 0; n < 2; n++) {
      if (!keep[n]) {
        F->owner[n] = near->id;
        F->kindIn[n] = near->kind;
        F->fresh[n] = keep[n] = 1;
        break;
      }
    }
  }
}

static void Film_LoadGround(s32 grey, s32 fog) {
  s32 i, j, b;
  volatile u16 *map;

  if (grey) {
    COPY(Film_grey_til, VRAM_AT(0));
    COPY(Film_grey_map, VRAM_AT(0x4000));
    COPY(Film_flight_skyg_til, VRAM_AT(0x8000));
    COPY(Film_l64_grey, OBJ_AT(512));
    COPY(Film_l32_grey, OBJ_AT(768));
    COPY(Film_treeg, OBJ_AT(832));
    COPY(Film_treegl, OBJ_AT(960));
    COLOURS(Film_grey_pal, 0);
    COLOURS(Film_flight_skyg_pal, 128);
  } else {
    COPY(Film_fire_til, VRAM_AT(0));
    COPY(Film_fire_map, VRAM_AT(0x4000));
    COPY(Film_flight_sky_til, VRAM_AT(0x8000));
    Film_Copy(Film_l64_fire, OBJ_AT(512), 8192);
    Film_Copy(Film_l32_fire, OBJ_AT(768), 2048);
    COPY(Film_tree, OBJ_AT(832));
    COPY(Film_treel, OBJ_AT(960));
    COLOURS(Film_fire_pal, 0);
    COLOURS(Film_flight_sky_pal, 128);
  }
  F->base[0] = fog;
  for (i = 0; i < 6; i++)
    Film_MixTo(F->base + 256 + 128 + i * 16, (const u16 *)(grey ? Film_treeg_pal : Film_tree_pal), fog, 16, i * 32 / 5);
  F->flightHaze = 0;
  F->fogFar = FOG_FAR;
  F->fogStep = (16 << 12) / (FOG_FAR - FOG_NEAR);
  for (i = 0; i < 8; i++)
    ((volatile u32 *)VRAM_AT(0x8000 + SKY_EMPTY_TILE * 32))[i] = 0;
  map = (volatile u16 *)VRAM_AT(0xf800);
  /* The 4bpp flight sky uses eight local palette banks; the ground
   * palettes end below index 128. Keep the title's separate sky unchanged. */
  {
    const u16 *skyMap = (const u16 *)(grey ? Film_flight_skyg_map : Film_flight_sky_map);
    for (i = 0; i < 1024; i++)
      map[i] = i < SKY_EMPTY_TILE ? skyMap[i] : SKY_EMPTY_TILE | 0xf000;
  }
  IO16(8) = 3 | 2 << 2 | 31 << 8;
  /* Do not wrap the authored terrain into duplicate villages. */
  IO16(0xc) = 2 | 8 << 8 | 3 << 14;
  for (i = 1; i < LINES; i++)
    F->recip[i] = (1 << 14) / i;
  for (b = 0; b < 2; b++)
    for (i = 0; i < LINES; i++) {
      for (j = 0; j < LINE_WORDS; j++)
        F->line[b][i][j] = 0;
      F->line[b][i][0] = 0x100;
      F->line[b][i][1] = 0x1000000;
      F->line[b][i][12] = 0x2144 | 16 << 24;
    }
  F->owner[0] = F->owner[1] = F->kindIn[0] = F->kindIn[1] = -1;
  F->fresh[0] = F->fresh[1] = 0;
}

static s32 Film_Flight(s32 grey) {
  const s32 *cam = (const s32 *)(grey ? Film_camE : Film_camA);
  s32 frames = (grey ? Film_camE_End - Film_camE : Film_camA_End - Film_camA) / 24;
  s32 fog = grey ? 0x41f0 : 0x14ab, f;

  Film_Blank(grey ? WHITE : 0);
  F->display = DISPCNT_MODE_1 | DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON | DISPCNT_BG2_ON |
               DISPCNT_OBJ_ON;
  Film_LoadGround(grey, fog);
  if (grey) {
    volatile u32 *t = (volatile u32 *)OBJ_AT(DOT_TILE);
    t[0] = t[1] = 0x100;
    t[2] = t[3] = 0x10;
    t[4] = t[5] = 1;
  } else {
    Film_EmberTile();
  }
  F->base[256 + 225] = grey ? 0x6f5a : 0x1a9f;
  Film_Dots(44, grey);
  F->effect = EFFECT_GROUND;
  for (f = 0; f < frames; f++, cam += 6) {
    /* Finite native flare; no continuous noise-channel wind. */
    if (!grey && f == 24)
      Sound_PlaySongFar(SE_FLAME_FLARE);
    gBgScroll[0].x = f >> 2;
    if (grey) {
      /* As the camera rises, the world is progressively absorbed by the
       * textured cloud layer behind BG2. No wrapped foreground cut-outs. */
      F->flightHaze = Film_Ease(f, 160, 540, 16);
      gBgScroll[0].y = 32 - Film_Ease(f, 0, frames - 1, 32);
    }
    /* Keep the north edge of the finite map under atmospheric haze. The
     * reciprocal is calculated once per frame, not once per scanline. */
    {
      s32 limit = (cam[1] >> 8) - GROUND_TOP - 48;
      F->fogFar = limit < 360 ? 360 : limit > FOG_FAR ? FOG_FAR : limit;
      F->fogStep = (16 << 12) / (F->fogFar - FOG_NEAR);
    }
    Film_HideSprites();
    Film_Ground(cam);
    Film_LoadHouses(f, !grey);
    if (F->flightHaze < 15)
      Film_Upright(Film_Project(cam), cam[4], fog, !grey);
    Film_MoveDots(grey ? 44 : 30, 1, 14);
    if (Film_Show(grey ? WHITE : 0, Film_Fade(f, frames, grey ? 24 : 40, grey ? 120 : 36)))
      return 1;
  }
  return 0;
}

/* ---- the people of ash --------------------------------------------------- */

static s32 Film_People(void) {
  const s16 *folk = (const s16 *)Film_folk; /* x, y, the frame each one goes */
  s32 f, i, x, shown[6];

  Film_Blank(0);
  F->display = DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON | DISPCNT_OBJ_ON;
  COPY(Film_ash_til, VRAM_AT(0));
  Film_PictureMap(VRAM_AT(0xf800), 20, 0);
  COPY(Film_jen_til, OBJ_AT(0));
  COPY(Film_fir_til, OBJ_AT(128));
  for (i = 0; i < 6; i++) {
    Film_Copy(Film_folk_til + i * 20 * 2048, OBJ_AT(256 + i * 64), 2048);
    shown[i] = 0;
  }
  COLOURS(Film_ash_pal, 0);
  COLOURS(Film_jen_pal, 256);
  COLOURS(Film_folk_pal, 272);
  COLOURS(Film_fir_pal, 288);
  F->base[304 + 1] = 0x1a9f;
  Film_EmberTile();
  Film_Dots(20, 0);
  IO16(8) = 1 | 1 << 7 | 31 << 8;
  for (f = 0; f < 660; f++) {
    s32 walks = f < 352;

    Film_HideSprites();
    Film_MoveDots(20, 1, 3);
    Film_Sprite(64, 176 | 0xc000, 128 | 2 << 12); /* the fir is before her */
    x = walks ? 232 - f * 2 / 5 : 91;
    Film_Sprite(78, (x & 511) | 0x8000, (walks ? 1 + (f / 12) % 6 : 7) * 16 | 1 << 10);
    for (i = 0; i < 6; i++) {
      s32 gone = f - folk[i * 3 + 2] * 2, step = gone < 0 ? 0 : gone / 8;
      if (gone >= 152)
        continue;
      if (step != shown[i] && F->uploads < 2) {
        shown[i] = step;
        Film_Queue(Film_folk_til + (i * 20 + step) * 2048, OBJ_AT(256 + i * 64), 2048);
      }
      Film_Sprite((folk[i * 3 + 1] - 32) & 255, ((folk[i * 3] - 32) & 511) | 0xc000,
                  (256 + i * 64) | 1 << 12 | 1 << 10);
    }
    if (Film_Show(0, Film_Fade(f, 660, 40, 40)))
      return 1;
  }
  return 0;
}

/* ---- the pond ------------------------------------------------------------ */

#define POND_HIM_X 99

static void Film_Reflection(s32 eyeOpen) {
  volatile u16 *map = (volatile u16 *)VRAM_AT(0xf800);
  s32 i;
  for (i = 0; i < 16; i++)
    map[(i >> 2) * 32 + (i & 3)] = (672 + eyeOpen * 16 + i) | 15 << 12;
}

static s32 Film_Pond(void) {
  volatile u16 *map;
  s32 f, i, y;

  Film_Blank(0);
  F->display = DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON | DISPCNT_BG1_ON | DISPCNT_BG2_ON | DISPCNT_OBJ_ON;
  COPY(Film_pond_til, VRAM_AT(0));
  COPY(Film_wat_til, VRAM_AT(0xa000));
  COPY(Film_ref_til, VRAM_AT(0xa000 + 416 * 32));
  for (i = 0; i < 16; i++)
    ((volatile u32 *)VRAM_AT(0xe000))[i] = 0;
  Film_PictureMap(VRAM_AT(0xe800), 20, 0);
  map = (volatile u16 *)VRAM_AT(0xf000);
  for (i = 0; i < 1024; i++) {
    y = (i >> 5) % 26;
    map[i] = (256 + (y > 12 ? 25 - y : y) * 32 + (i & 31)) | 14 << 12 | (y > 12 ? 0x800 : 0);
  }
  map = (volatile u16 *)VRAM_AT(0xf800);
  for (i = 0; i < 1024; i++)
    map[i] = 768;
  Film_Reflection(0);
  COPY(Film_jen_til, OBJ_AT(0));
  COLOURS(Film_pond_pal, 0);
  COLOURS(Film_wat_pal, 224);
  Film_MixTo(F->base + 225, F->base + 225, 0x2108, 15, 20);
  COLOURS(Film_ref_pal, 240);
  COLOURS(Film_jen_pal, 256);
  F->base[304 + 1] = 0x1a9f;
  Film_EmberTile();
  Film_Dots(24, 0);
  IO16(8) = 1 << 7 | 29 << 8;
  IO16(0xa) = 2 | 2 << 2 | 30 << 8;
  IO16(0xc) = 1 | 2 << 2 | 31 << 8;
  IO16(0x50) = 0x0244;
  IO16(0x52) = 0x1000;
  F->effect = EFFECT_WATER;
  for (f = 0; f < 540; f++) {
    u32 *line = F->scroll[F->back][0];
    s32 still = f; /* the water continues flowing beneath the reflection */
    s32 alpha = f < 192 ? 0 : f > 312 ? 12 : (f - 192) * 12 / 120;

    for (y = 0; y < 160; y++) {
      s32 wave = 0, ring = 0;
      if (y < 100) {
        s32 d = (f - 104) * 5 / 4 - (y > 62 ? y - 62 : 62 - y) * 3 / 2;
        wave = SIN(y * 57 + f * 8) >> 14;
        if (f > 104 && f < 264 && d > -16 && d < 16)
          ring = (SIN(d * 90) * (264 - f) >> 13) / 60;
      }
      *line++ = (still / 4 + wave * 2 + ring * 2) & 511;
      *line++ = ((16 - POND_HIM_X + wave + ring) & 511) | (-46 & 511) << 16;
    }
    Film_HideSprites();
    Film_MoveDots(24, f < 224, 3);
    /* Same anchor as native ash route: (268,764), ground height 16.
     * This is a settled close-up, not a stationary sprite sliding north. */
    Film_Sprite(77, 178 | 0x8000, 0);
    if (Film_Show(0, Film_Fade(f, 540, 28, 14)))
      return 1;
    IO16(0x52) = alpha | (16 - alpha) << 8;
    if (f == 372)
      Film_Reflection(1);
  }
  return 0;
}

/* ---- the Wise One over the village --------------------------------------- */

static void Film_SkyTransform(s32 centre, s32 angle) {
  s32 sn = SIN(angle >> 4), cs = SIN((angle >> 4) + 256);
  s32 pa = cs >> 7, pc = sn >> 7; /* the sky picture is drawn twice its size */
  u32 *line = F->line[F->back][0];

  line[0] = (pa & 0xffff) | (-pc & 0xffff) << 16;
  line[1] = (pc & 0xffff) | (pa & 0xffff) << 16;
  line[2] = (128 << 8) - 120 * pa + centre * pc;
  line[3] = (128 << 8) - 120 * pc - centre * pa;
}

/* Each palette group belongs to the actual roof region in fgB_til.
 * These positions are in picture coordinates, not arbitrary screen points. */
static const u8 sFilmRoofX[3][12] = {
    {152, 169, 186, 162, 179, 155, 172, 189, 165, 182, 158, 175},
    {96, 113, 105, 97, 114, 106, 98, 115, 107, 99, 116, 108},
    {41, 58, 52, 46, 63, 57, 51, 45, 62, 56, 50, 44},
};
static const u8 sFilmRoofY[3][12] = {
    {24, 19, 26, 26, 19, 19, 20, 27, 24, 21, 24, 19},
    {29, 23, 27, 30, 24, 29, 29, 23, 27, 29, 23, 26},
    {24, 21, 21, 21, 28, 21, 21, 22, 28, 21, 23, 24},
};
static const u8 sFilmHouseFirst[3] = {1, 29, 57};

static s32 Film_HouseCooling(s32 frame, s32 house, s32 out) {
  s32 start = 90 + house * 76;
  return out ? Film_Ease(frame, start, start + 52, 32) : 0;
}

/* The local fire rhythm is shared by the roof and the sparks, but not
 * synchronized between buildings. Never re-light a cooled house. */
static void Film_HouseLight(const u16 *warm, const u16 *cold, s32 frame, s32 house, s32 cooling) {
  s32 first = sFilmHouseFirst[house], i;
  s32 wave = SIN(frame * 19 + house * 341) + SIN(frame * 37 + house * 127);
  s32 pulse = 5 + (wave >> 13);
  Film_Mix(F->base + first, warm + first, cold + first, 28, cooling);
  for (i = first; i < first + 28; i++) {
    u16 c = F->base[i];
    s32 r = c & 31, g = (c >> 5) & 31, b = c >> 10;
    if (r >= 18 && r >= g + 4 && g >= b + 3 && cooling < 32) {
      s32 k = pulse * (32 - cooling) >> 5;
      Film_MixTo(F->base + i, &c, 0x1b7f, 1, k);
    }
  }
}

/* Sparks start on burning roofs and travel upwards. Age controls the
 * visible lifetime: no resetting a live spark at an unrelated position. */
static void Film_RoofSparks(s32 frame, s32 centre, s32 scroll, s32 out) {
  s32 house, i;
  for (house = 0; house < 3; house++) {
    for (i = 0; i < 12; i++) {
      s32 offset = i * 7 + house * 19;
      s32 age = (frame + offset) % 96;
      s32 birth = frame - age;
      s32 heat = Film_HouseCooling(birth, house, out);
      s32 life = 48 + (i * 13 + house * 7) % 38;
      s32 x, y, pull;
      if (age >= life || heat >= 32 || (heat && i * 32 / 12 < heat))
        continue;
      x = sFilmRoofX[house][i];
      y = sFilmRoofY[house][i] - scroll - age * (2 + i % 3) / 4;
      /* As the camera rises, the sparks bend toward the observer rather
       * than teleporting around him. They cannot reach his sprite. */
      pull = out ? 0 : Film_Ease(frame, 80, 260, 128);
      x += ((120 - x) * pull * age) >> 15;
      x += SIN(age * 13 + offset * 9) >> 12;
      if (x >= 0 && x < 240 && y >= 0 && y < 160 &&
          !(x >= 103 && x <= 136 && y >= centre - 18 && y <= centre + 18))
        Film_Sprite(y, x, DOT_TILE | 1 << 12);
    }
  }
}

/* Free VRAM gaps in this shot only: the foreground ends at 0x9600,
 * its map starts at 0xa000, the sky map is at 0xa800 and its tiles at
 * 0xc000. BG1 uses charblock 2 and screenblock 23. Its visible colors
 * are 248..255, beyond the sky's last palette entry (247). */
#define WATCH_STONE_TILE 64
#define WATCH_STONE_PALETTE 2
#define WATCH_STONE_X 96
#define WATCH_STONE_BOTTOM 78
#define WATCH_TEXT_TILES 0x9600
#define WATCH_TEXT_MAP 0xb800
#define WATCH_TEXT_FRAME 240
#define WATCH_TEXT_MIN_FRAMES 24
#define WATCH_PAGE_COUNT (sizeof(sWatchPages) / sizeof(sWatchPages[0]))

static void Film_WatchPage(s32 page) {
  const struct WatchPage *p = &sWatchPages[page];
  s32 i;
  for (i = 0; i < p->bytes / 4; i++)
    F->watchTiles[i] = p->tiles[i];
  Film_Queue(F->watchTiles, VRAM_AT(WATCH_TEXT_TILES), p->bytes);
  Film_Queue(p->map, VRAM_AT(WATCH_TEXT_MAP), 2048);
  /* Mask every OBJ inside the authored window, even at transparent trim.
   * Outside the rectangle all roof flames and sparks continue to animate. */
  REG_WIN0H = p->winH;
  REG_WIN0V = p->winV;
  REG_WININ = WININ_WIN0_ALL & ~WININ_WIN0_OBJ;
  REG_WINOUT = WINOUT_WIN01_ALL;
}

/* The original glyph voice family; advancing a page never starts an
 * unrelated loop. Only the typed glyphs trigger finite native sounds. */
static void Film_WatchType(s32 page, s32 *glyph, s32 age, s32 *voiceGap) {
  const struct WatchPage *p = &sWatchPages[page];
  s32 speed = gSaveBlock.messageSpeed, steps = speed == 2 ? 10 : 1;
  s32 changed = 0, sound = 0;
  if (speed == 0 && age % 5 != 0)
    return;
  while (steps-- > 0 && *glyph < p->count) {
    const struct WatchGlyph *g = &p->glyphs[(*glyph)++];
    s32 i, j;
    for (i = 0; i < g->count; i++) {
      const struct WatchTilePatch *patch = &p->patches[g->first + i];
      for (j = 0; j < 8; j++)
        F->watchTiles[patch->slot * 8 + j] = patch->words[j];
      changed = 1;
    }
    if (g->code && (*voiceGap)-- <= 0) {
      sound = p->voice + (g->code & 3);
      *voiceGap = speed == 0 ? 1 : speed == 2 ? 10 : 3;
    }
  }
  if (changed)
    Film_Queue(F->watchTiles, VRAM_AT(WATCH_TEXT_TILES), p->bytes);
  if (sound && gSaveBlock.speech)
    Sound_PlaySongFar(sound);
}

/* Atmosphereforge anchors are in picture space, so fire never drifts
 * away from its own roof. Each roof group cools independently. */
static void Film_WatchFire(s32 frame, s32 motionFrame, s32 scroll, s32 out, s32 textOpen) {
  s32 i, group;
  for (group = 0; group < 3; group++) {
    s32 cooling = Film_HouseCooling(frame, group, out);
    Film_MixTo(F->base + 256 + (3 + group) * 16, sWatchFirePalette, 0x14a5, 16, cooling);
  }
  for (i = 0; i < sizeof(sWatchFireAnchors) / sizeof(sWatchFireAnchors[0]); i++) {
    const u8 *a = sWatchFireAnchors[i];
    s32 y = a[1] - scroll - 12;
    s32 pose = ((motionFrame + a[3]) / WATCH_FIRE_TICKS) % WATCH_FIRE_FRAMES;
    if (Film_HouseCooling(frame, a[2], out) >= 28 || y < -16 || y >= 160)
      continue;
    Film_Sprite(y & 255, (a[0] - 8) | 0x4000,
                WATCH_FIRE_TILE + pose * 4 | (3 + a[2]) << 12 | (textOpen ? 1 << 10 : 0));
  }
}

/// `out`: the second half, when the fires go out and he leaves.
static s32 Film_Sky(s32 out) {
  static const s8 bob[16] = {0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, -1, -1, -2, -1, -1};
  static const u8 eyes[] = {0, 1, 2, 3}; /* closed, half, open, looking down */
  const u16 *warm = (const u16 *)Film_fgB_palA, *cold = (const u16 *)Film_fgB_palB;
  const u16 *skyWarm = (const u16 *)Film_sw_palA, *skyCold = (const u16 *)Film_sw_palB;
  const u16 *him = (const u16 *)Film_wo_pal;
  s32 colours = (Film_fgB_palA_End - Film_fgB_palA) / 2;
  s32 frames = out ? 600 : 360, angle = 0, f, i, b;
  s32 page = -1, pageAge = 0, dialogueFrames = 0, glyph = 0, voiceGap = 0;

  Film_Blank(out ? WHITE : 0);
  F->display = DISPCNT_MODE_1 | DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON | DISPCNT_BG2_ON | DISPCNT_OBJ_ON;
  COPY(Film_fgB_til, VRAM_AT(0));
  for (i = 0; i < 16; i++)
    ((volatile u32 *)VRAM_AT(0xb000))[i] = 0;
  COPY(Film_sw_map, VRAM_AT(0xa800));
  COPY(Film_sw_til, VRAM_AT(0xc000));
  Film_PictureMap(VRAM_AT(0xa000), 20, 0xb000 / 64);
  COPY(Film_wo_til, OBJ_AT(0));
  COPY(Film_watch_stone_til, OBJ_AT(WATCH_STONE_TILE));
  Film_Copy(sWatchFireTiles, OBJ_AT(WATCH_FIRE_TILE), sizeof(sWatchFireTiles));
  Film_EmberTile();
  IO16(8) = 1 << 7 | 20 << 8;
  IO16(10) = 2 << 2 | 23 << 8;
  IO16(0xc) = 2 | 3 << 2 | 1 << 7 | 21 << 8 | 1 << 14;
  for (i = 0; i < colours; i++)
    F->base[i] = warm[i];
  for (i = 1; i < 48; i++)
    F->base[200 + i] = skyWarm[i];
  F->base[272 + 1] = 0x1a9f;
  Film_Copy(him, (u32)(F->base + 256), 32);
  /* Match the default field-window colors; no engine palette change. */
  F->base[248] = 0;
  F->base[249] = WHITE;
  F->base[250] = 0x5294;
  F->base[251] = 0x294a;
  F->base[252] = RGB(0, 12, 16);
  F->base[253] = RGB(0, 10, 12);
  F->base[254] = RGB(0, 9, 10);
  F->base[255] = RGB(0, 14, 20);
  for (b = 0; b < 2; b++)
    for (i = 0; i < LINES * LINE_WORDS; i++)
      ((u32 *)F->line[b])[i] = 0;
  F->effect = EFFECT_TURN;
  for (f = 0; f < frames;) {
    s32 motionFrame = f + dialogueFrames;
    s32 tilt = out ? 256 : Film_Ease(f, 50, 210, 256);
    s32 centre = 58 - 76 + (76 * tilt >> 8);
    s32 scroll = -4 - (76 * tilt >> 8); /* signed picture offset; hardware register is u16 */
    s32 pose = 2, k, cooling;

    if (!out && f == WATCH_TEXT_FRAME && page < 0) {
      page = 0;
      Film_WatchPage(page);
    }

    /* The low swell belongs to the camera reveal, not an attack by him.
     * Fade the finite effect before the eye enters; the native melody continues. */
    if (!out && f == 50)
      Sound_PlaySongFar(SE_RUMBLE);
    if (!out && f == 150)
      Sound_PlaySongFar(SONG_FADE_OUT_ACTION_SE);
    gBgScroll[0].y = scroll;
    /* A restrained drift rather than a rapidly spinning vortex. */
    angle += out ? 12 - Film_Ease(f, 90, 420, 10) : Film_Ease(f, 80, 260, 12);
    Film_SkyTransform(centre, angle);
    Film_HideSprites();
    for (i = 0; i < 3; i++)
      Film_HouseLight(warm, cold, motionFrame, i, Film_HouseCooling(f, i, out));
    cooling = out ? Film_Ease(f, 110, 340, 32) : 0;
    Film_Mix(F->base + 85, warm + 85, cold + 85, colours - 85, cooling);
    Film_Mix(F->base + 201, skyWarm + 1, skyCold + 1, 47, cooling);
    F->base[273] = cooling >= 32 ? 0x14a5 : 0x1a9f;
    if (out)
      pose = f < 320 ? 2 : f < 420 ? 3 : f < 432 ? 1 : 0;
    else
      pose = f < WATCH_TEXT_FRAME ? 2 : 3;
    {
      /* The camera reveals an already present observer at his native size.
       * After closing his eye, he physically leaves above the frame. */
      s32 rise = out ? Film_Ease(f, 450, 555, 100) : 0;
      s32 top = centre - 16 + bob[f >> 3 & 15] - rise;
      if (!out)
        top = centre - 16 + bob[motionFrame >> 3 & 15];
      if (top > -32)
        Film_Sprite(top & 255, 104 | 0x8000, eyes[pose] * 16 | 1 << 10);
    }
    /* Upright native pond landmark, anchored to the ground picture. The
     * dialogue BG wins over this object while it is open; otherwise
     * it sits in front of the opaque ground. */
    Film_Mix(F->base + 256 + WATCH_STONE_PALETTE * 16,
             (const u16 *)Film_watch_stone_palA, (const u16 *)Film_watch_stone_palB,
             16, cooling);
    Film_Sprite((WATCH_STONE_BOTTOM - 64 - scroll) & 255,
                (WATCH_STONE_X - 32) | 0xc000,
                WATCH_STONE_TILE |
                    ((!out && page >= 0 && page < WATCH_PAGE_COUNT) ? 1 << 10 : 0) |
                    WATCH_STONE_PALETTE << 12);
    Film_WatchFire(f, motionFrame, scroll, out, !out && page >= 0 && page < WATCH_PAGE_COUNT);
    Film_RoofSparks(motionFrame, centre, scroll, out);
    k = out ? Film_Fade(f, frames, 40, 44) : Film_Fade(f, frames, 16, 18);
    /* The Watch exits to a black field reload; only the aftermath opens white. */
    if (Film_Show((out && f < 300) ? WHITE : 0, k))
      return 1;
    if (!out && f == WATCH_TEXT_FRAME && page >= 0 && page < WATCH_PAGE_COUNT) {
      /* Publish the text after VBlank; hold the camera, not the live sky.
       * START still uses the film's exact-frame confirmation path. */
      IO16(8) = 1 | 1 << 7 | 20 << 8;
      IO16(0) = F->display |= DISPCNT_BG1_ON | DISPCNT_WIN0_ON;
      dialogueFrames++;
      pageAge++;
      if (glyph < sWatchPages[page].count)
        Film_WatchType(page, &glyph, pageAge, &voiceGap);
      else if (pageAge >= WATCH_TEXT_MIN_FRAMES && (gKeysPressed & (KEY_A | KEY_B))) {
        pageAge = 0;
        glyph = voiceGap = 0;
        page++;
        if (page < WATCH_PAGE_COUNT)
          Film_WatchPage(page);
        else {
          IO16(0) = F->display &= ~(DISPCNT_BG1_ON | DISPCNT_WIN0_ON);
          IO16(8) = 1 << 7 | 20 << 8;
          f++;
        }
      }
    } else {
      f++;
    }
  }
  return 0;
}

/* ---- the title, and the same door unburnt --------------------------------- */

#define ENDING_SKY_VRAM 0xa000
#define ENDING_SKY_FIRST 256
#define ENDING_SKY_ROWS 20
#define ENDING_MAP 0xf000
#define ENDING_SKY_MAP 0xf800
#define ENDING_RAIN_COUNT 56
#define ENDING_NEAR_TILE 1021

/* Native-style rain has two depths. Both travel down-left, with a bright
 * head and a dimmer tail. The same particles survive the title/door cut. */
static void Film_EndingRainInit(void) {
  static const u32 farTile[8] = {0, 0x10000, 0x10000, 0x1000, 0x2000, 0, 0, 0};
  static const u32 nearTile[8] = {0x1000000, 0x100000, 0x100000, 0x10000,
                                 0x2000, 0x2000, 0x200, 0x20};
  s32 i;
  Film_Copy(farTile, OBJ_AT(DOT_TILE), 32);
  Film_Copy(nearTile, OBJ_AT(ENDING_NEAR_TILE), 32);
  Film_Dots(ENDING_RAIN_COUNT, 1);
  for (i = 0; i < ENDING_RAIN_COUNT; i++) {
    F->dot[i].vx = i < 36 ? -18 - i % 5 : -30 - i % 7;
    F->dot[i].vy = i < 36 ? 65 + i % 11 : 108 + i % 17;
  }
  F->base[257] = 0x5ab3;
  F->base[258] = 0x779c;
}

static void Film_EndingRain(s32 count) {
  s32 i;
  for (i = 0; i < ENDING_RAIN_COUNT; i++) {
    struct FilmDot *d = &F->dot[i];
    d->x += d->vx;
    d->y += d->vy;
    if (d->y >= 160 * 16)
      d->y -= 160 * 16;
    if (d->x < 0)
      d->x += 240 * 16;
    if (i < count)
      Film_Sprite(d->y >> 4, d->x >> 4, i < 36 ? DOT_TILE : ENDING_NEAR_TILE);
  }
}

/* The storm layer remains loaded while the logo is exchanged for the door.
 * Only 160 rows are needed here. Door pixels end below 0xa000, the sky
 * ends at 0xf000, and the two screen maps occupy the final 4 KB of BG VRAM. */
static void Film_EndingSky(void) {
  volatile u16 *map = (volatile u16 *)VRAM_AT(ENDING_SKY_MAP);
  s32 i;
  Film_Copy(Film_skyg_til, VRAM_AT(ENDING_SKY_VRAM), ENDING_SKY_ROWS * 32 * 32);
  for (i = 0; i < 1024; i++)
    map[i] = (ENDING_SKY_FIRST + i % (ENDING_SKY_ROWS * 32)) | 15 << 12;
  Film_MixTo(F->base + 240, (const u16 *)Film_skyg_pal, WHITE, 16, 17);
  F->base[0] = 0x5ef7;
  IO16(0xa) = 2 | 2 << 2 | 31 << 8;
}

static void Film_EndingBlend(s32 alpha) {
  IO16(0x50) = 1 | 1 << 6 | 1 << 9; /* BG0 over BG1, not the rain OBJ */
  IO16(0x52) = alpha | (16 - alpha) << 8;
}

static s32 Film_Title(void) {
  const u16 *tiles = (const u16 *)Film_logo_map;
  volatile u16 *map = (volatile u16 *)VRAM_AT(ENDING_MAP);
  s32 f, i, alpha;

  Film_Blank(WHITE);
  F->display = DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON | DISPCNT_BG1_ON | DISPCNT_OBJ_ON;
  COPY(Film_logo_til, VRAM_AT(0));
  for (i = 0; i < 1024; i++)
    map[i] = (i & 31) < 30 && i < 640 ? tiles[(i >> 5) * 30 + (i & 31)] : 0;
  COLOURS(Film_logo_pal, 0);
  Film_EndingSky();
  Film_EndingRainInit();
  IO16(8) = 1 | 1 << 7 | 30 << 8;
  Film_EndingBlend(0);
  for (f = 0; f < 330; f++) {
    /* Begin the native score on the first visible title fade, not on black. */
    if (f == 24)
      Sound_PlaySongFar(MUS_TITLE_AFTER_PROLOGUE | SONG_FLAG_FADE_IN);
    /* Rain clears before the logo emerges. Keep the sky resident and
     * advance invisible drops so the later Vale storm resumes naturally. */
    alpha = Film_Ease(f, 24, 104, 16) - Film_Ease(f, 246, 326, 16);
    Film_EndingBlend(alpha);
    gBgScroll[1].x = f / 28;
    Film_HideSprites();
    Film_EndingRain(ENDING_RAIN_COUNT - Film_Ease(f, 0, 24, ENDING_RAIN_COUNT));
    /* End on black for the cut to Isaac, not a second view of Vale. */
    if (Film_Show(f >= 294 ? 0 : WHITE,
                  f >= 294 ? Film_Ease(f, 294, 329, 32) :
                             32 - Film_Ease(f, 0, 42, 32)))
      return 1;
  }
  return 0;
}

static s32 Film_Door(void) {
  s32 colours = (Film_door_palA_End - Film_door_palA) / 2, f, k;

  /* Title ended with BG0 fully transparent. Hide it while exchanging the
   * picture, keeping the storm BG1 and rain objects live. No white cut. */
  Film_EndingBlend(0);
  IO16(0) = F->display = DISPCNT_OBJ_1D_MAP | DISPCNT_BG1_ON | DISPCNT_OBJ_ON;
  WaitFrames(1);
  COPY(Film_door_til, VRAM_AT(0));
  Film_PictureMap(VRAM_AT(ENDING_MAP), 20, 0);
  F->display = DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON | DISPCNT_BG1_ON | DISPCNT_OBJ_ON;
  for (f = 0; f < 330; f++) {
    k = Film_Ease(f, 30, 160, 32);
    Film_Mix(F->base, (const u16 *)Film_door_palA, (const u16 *)Film_door_palB, colours, k);
    Film_EndingBlend(Film_Ease(f, 0, 76, 16));
    gBgScroll[1].x = (330 + f) / 28;
    Film_HideSprites();
    Film_EndingRain(Film_Ease(f, 0, 76, ENDING_RAIN_COUNT));
    if (f == 230)
      Sound_PlaySongFar(SE_THUNDER);
    if ((f >= 224 && f < 228) || (f >= 234 && f < 246)) {
      k = f < 228 ? 12 : 16 - (f - 234);
      if (Film_Show(WHITE, k))
        return 1;
    } else if (Film_Show(0, Film_Ease(f, 286, 329, 32))) {
      return 1;
    }
  }
  return 0;
}

/* -------------------------------------------------------------------------- */

void AnotherValeFilm_Open(void) {
  u32 *clear = (u32 *)F;
  s32 i;

  WaitFrames(1);
  VramCache_Reset();
  WaitFrames(1);
  Task_ResetAll();
  gOamCopyEnabled = 0;
  IO16(0) = DISPCNT_OBJ_1D_MAP;
  for (i = 0; i < sizeof(struct Film) / 4; i++)
    clear[i] = 0;
  for (i = 0; i < 128; i++)
    ((volatile u16 *)0x07000000)[i * 4] = 0x200;
  Task_Add(Film_VBlank, TASK_PASS_VBLANK);
}

s32 AnotherValeFilm_Play(s32 shot) {
  switch (shot) {
  case FILM_FLIGHT:
    return Film_Flight(0);
  case FILM_PEOPLE:
    return Film_People();
  case FILM_POND:
    return Film_Pond();
  case FILM_WATCH:
    return Film_Sky(0);
  case FILM_FIRES:
    return Film_Sky(1);
  case FILM_CLOUDS:
    return Film_Clouds();
  case FILM_RISE:
    return Film_Flight(1);
  case FILM_TITLE:
    return Film_Title();
  default:
    return Film_Door();
  }
}

void AnotherValeFilm_Close(s32 colour) {
  s32 i;

  Film_Blank(colour);
  WaitFrames(1);
  Task_Remove(Film_VBlank);
  for (i = 0; i < 512; i++)
    ((volatile u16 *)0x05000000)[i] = colour;
  /* The field counts on empty tiles where its windows have none. */
  for (i = 0; i < 0x18000 / 4; i++)
    ((volatile u32 *)0x06000000)[i] = 0;
  Window_LoadGraphics();
  for (i = 0; i < 128; i++)
    ((volatile u16 *)0x07000000)[i * 4] = 0x200;
  gOamCopyEnabled = 1;
}
