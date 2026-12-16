/* Nythera's drifting fog: twelve long, low banks, each with its own place, size of loop and speed, so no tile, seam or
 * grid repeats across the screen. A bank is two semi-transparent 64 x 32 sprites side by side. Scene-local: it borrows
 * nothing from the weather effects.
 *
 * - Under everything that matters. Priority 3 in the last depth slot: only the ground plane (BG3) is behind it. People,
 *   portraits, windows, crowns, roofs and the Moon Pool's water are drawn in front, and if OAM ever fills, these are the
 *   entries dropped.
 * - No palette of its own: the greys already in basic sprite palette 13, as the rain uses, so it fades with the room.
 * - 2 KB of sprite VRAM. Without a free run the village simply has no fog.
 * - It stands down while a hardware window is on (screen transitions, Reveal), where its blending could be masked.
 * - The blend weights are the map's own blend script (fab_moonlightvillage/blend.tsv).
 * The scene manager removes every task, and the sequence manager empties the VRAM cache, when the party leaves. */
#define FOG_BANKS 12
#define FOG_W 128
#define FOG_HALF 64
#define FOG_H 32
#define FOG_HALF_BYTES (FOG_HALF * FOG_H / 2)
#define FOG_BYTES (2 * FOG_HALF_BYTES)
#define FOG_AHEAD 0x4000 /* keeps the sums positive: no room is this wide */
#define FOG_WINDOWS_ON 0x6000 /* DISPCNT: WIN0 or WIN1 */

/* nythera_fog_bank.c: the finished picture, kept in the main image (rom_tail_02). */
extern const u32 gNytheraFogBank[FOG_BYTES / 4];
/* Each bank's start x and z, the width and depth of the box it wraps in, and its drift in sixteenths of a pixel a
 * frame. The boxes all differ, so the arrangement does not come round again while anyone is watching. */
static const u16 sFogDrift[FOG_BANKS][5] = {
    {0, 0, 384, 208, 2}, {149, 61, 464, 262, 3}, {298, 122, 432, 226, 4}, {67, 200, 400, 280, 5},
    {216, 31, 480, 244, 2}, {365, 92, 448, 208, 3}, {134, 170, 416, 262, 4}, {283, 1, 384, 226, 5},
    {52, 62, 464, 280, 2}, {201, 140, 432, 244, 3}, {350, 201, 400, 208, 4}, {119, 32, 480, 262, 5},
};
static struct MenuSprite sFogSprites[2 * FOG_BANKS] = {{(struct MenuSprite *)-1}};
static s32 sFogEntry = -1;

/* Task, every frame: each bank drifts east at its own pace and wraps in a box a little larger than the screen. */
static void Nythera_DrawFog(void) {
  struct MapGridScrollWork *grid = gMapGridWork[0];
  struct MenuSprite *sprite = sFogSprites;
  s32 cameraX, cameraZ, tile, i, half;
  if (sFogEntry < 0 || gVramCacheEntries[sFogEntry].size != FOG_BYTES || (REG_DISPCNT & FOG_WINDOWS_ON))
    return;
  cameraX = grid->viewX >> 16;
  cameraZ = grid->viewY >> 16;
  tile = gVramCacheEntries[sFogEntry].offset >> 5;
  for (i = 0; i < FOG_BANKS; i++) {
    const u16 *bank = sFogDrift[i];
    s32 x = (bank[0] + (gFrameCount * bank[4] >> 4) - cameraX + FOG_AHEAD) % bank[2] - FOG_W;
    s32 z = (u32)(bank[1] - cameraZ + FOG_AHEAD) % bank[3] - FOG_H;
    s32 mirrored = i & 1;
    if (z >= 160)
      continue;
    for (half = 0; half < 2; half++, x += FOG_HALF) {
      if (x <= -FOG_HALF || x >= 240)
        continue;
      sprite->next = NULL;
      /* 64 x 32, semi-transparent. A mirrored bank also swaps its halves; every other pair is flipped. */
      sprite->oam.word.attr01 = (z & 0xff) | 0x4400 | (((x & 0x1ff) | 0xc000 | mirrored << 12 | (i & 2) << 12) << 16);
      sprite->oam.word.attr23 = 0xdc00 | (tile + (half ^ mirrored) * (FOG_HALF_BYTES / 32));
      Oam_AddSpriteAtDepth(sprite, 0);
      sprite++;
    }
  }
}

static void Nythera_StartFog(void) {
  s32 entry = VramCache_FindFreeEntry();
  sFogEntry = -1;
  if (entry >= VRAM_CACHE_ENTRY_COUNT)
    return;
  /* With no room the entry stays free and its size 0; the returned tile cannot tell, since 0 is also a good one. */
  VramCache_Load(entry, FOG_BYTES, gNytheraFogBank);
  if (gVramCacheEntries[entry].size != FOG_BYTES)
    return;
  sFogEntry = entry;
  Task_AddFrame(Nythera_DrawFog, TASK_PASS_FRAME - 10);
}
