#ifndef ASHFALL_MOONLIGHT_H
#define ASHFALL_MOONLIGHT_H

/* Opt-in scene helper, not a global weather change. The map must put only the
 * reflection on BG2 (layer 1); ordinary terrain, shores and roofs on BG3/BG1.
 * Do not enable beside any other DMA0 scanline effect. TBS's Lemurian ship
 * provides the double-buffer/DMA pattern. No new ROM or save IDs required. */
#include "types.h"
#include "field_work.h"
#include "unit/field/field.h"
#include "unit/runtime/runtime.h"
#include "unit/overworld/overworld.h"
#include "map_grid_scroll.h"
#include "speaker.h"
#include "save_block.h"
#include "system/task.h"
#include "system/io_reg.h"
#include "lib/fixed_math.h"
#include "moonlight_math.h"

struct MoonlightAccent { u16 index; u16 rgb555; };
enum MoonlightStage { MOONLIGHT_DAY, MOONLIGHT_DUSK, MOONLIGHT_NIGHT };

/* Override selected BG colors AFTER constructing the palette target, so lit
 * windows and moon highlights survive the darkness. Source remains unchanged
 * during a reversible entrance fade. Only indices 0..223 are map colors. */
static s32 Moonlight_SetLighting(enum MoonlightStage stage, s32 frames,
                                const struct MoonlightAccent *accents,
                                s32 count) {
  struct PaletteFade *fade = gPaletteFadeWork;
  s32 i;
  if (!fade || stage < MOONLIGHT_DAY || stage > MOONLIGHT_NIGHT ||
      frames < 1 || frames > 120 || count < 0 || count > 224 ||
      (count && !accents)) return 0;
  for (i = 0; i < count; ++i)
    if (accents[i].index >= 224 || accents[i].rgb555 > 0x7fff) return 0;
  PaletteFade_SetTarget(stage == MOONLIGHT_DUSK ? PALETTE_TINT_WARM :
                        stage == MOONLIGHT_NIGHT ?
                        PALETTE_TINT_CUSTOM | (5 | (6 << 5) | (12 << 10)) :
                        PALETTE_TINT_NONE, PALETTES_BG);
  for (i = 0; i < count; ++i) {
    u16 c = accents[i].rgb555;
    u16 *dst = fade->target + accents[i].index * 3;
    dst[0] = c & 0x7c00;
    dst[1] = (c & 0x03e0) << 5;
    dst[2] = (c & 0x001f) << 10;
  }
  PaletteFade_StartInterpolation(frames);
  return 1;
}

/* On an always-night map only, call once after the fade completes. Subsequent
 * engine fades (e.g. Reveal) can return to this map-local night palette.
 * Never call on the reversible twilight approach. New scenes load their
 * own palette; OBJ colors and the reserved interface colors are untouched. */
static s32 Moonlight_KeepLighting(void) {
  struct PaletteFade *fade = gPaletteFadeWork;
  s32 i;
  if (!fade || fade->duration != 0) return 0;
  for (i = 0; i < 224; ++i) {
    u16 *c = fade->current + i * 3;
    fade->palette[i] = (c[0] & 0x7c00) | ((c[1] >> 5) & 0x03e0) |
                       ((c[2] >> 10) & 31);
  }
  return 1;
}

static u16 sMoonlightLines[2][MOONLIGHT_DMA_LINES] __attribute__((aligned(4)));
static volatile u8 sMoonlightPage, sMoonlightReady;
static u8 sMoonlightActive;
static u16 sMoonlightTick;
static s16 sMoonlightScene;
static struct FieldWork *sMoonlightOwner;

static s32 Moonlight_CanRun(void) {
  return sMoonlightActive && gSaveBlock.sceneId == sMoonlightScene &&
         gFieldWork && gFieldWork == sMoonlightOwner &&
         gFieldWork->mode == ACTOR_SYSTEM_MAP && !gFieldWork->exit &&
         !gFieldWork->revealActive && gMapGridWork[0];
}

static void Moonlight_BuildPage(void) {
  struct MapGridScrollWork *grid;
  u8 page;
  if (!Moonlight_CanRun()) { sMoonlightReady = 0; return; }
  grid = (struct MapGridScrollWork *)gMapGridWork[0];
  page = sMoonlightPage ^ 1;
  Moonlight_BuildOffsets(sMoonlightLines[page], gBgScroll[2].x,
                        grid->layers[1].y >> 16, sMoonlightTick++, Trig_Sin);
  /* Publish only a complete page; VBlank can interrupt this task. */
  __asm__ volatile("" ::: "memory");
  sMoonlightPage = page;
  sMoonlightReady = 1;
}

static void Moonlight_ArmDma(void) {
  volatile u16 *dma = REG_DMA0;
  u16 *lines;
  if (!Moonlight_CanRun() || !sMoonlightReady || (dma[5] & DMA_ENABLE)) return;
  lines = sMoonlightLines[sMoonlightPage];
  REG_BG2HOFS = lines[0];
  REG_DMA0SAD = (u32)(lines + 1);
  REG_DMA0DAD = (u32)&REG_BG2HOFS;
  REG_DMA0CNT = DMA_HBLANK_HALFWORD_PER_LINE;
}

/* Scene initialization calls this only when the reflection layer is present.
 * If the task table is full, leave the pond static rather than half-enabled. */
static s32 Moonlight_Start(void) {
  if (!gFieldWork || gFieldWork->mode != ACTOR_SYSTEM_MAP) return 0;
  /* Task_Add updates an existing registration. Always reinitialize: the
   * scene manager can reuse the same heap address after returning. */
  sMoonlightActive = sMoonlightReady = sMoonlightPage = 0;
  sMoonlightTick = 0;
  sMoonlightScene = gSaveBlock.sceneId;
  sMoonlightOwner = gFieldWork;
  if (Task_Add(Moonlight_BuildPage, TASK_PASS_FRAME) < 0) return 0;
  if (Task_Add(Moonlight_ArmDma, TASK_PASS_VBLANK) < 0) {
    Task_Remove(Moonlight_BuildPage);
    return 0;
  }
  sMoonlightActive = 1;
  return 1;
}

/* Call before the owning scene exits, before Reveal/menu effect acquisition,
 * and before changing BG2. The scene may restart it on Reveal end. The core
 * VBlank handler also clears DMA0 before each pass. Do not stop a different
 * scene's DMA: the owning scene must call this before handover. */
static void Moonlight_Stop(void) {
  if (!sMoonlightActive || sMoonlightOwner != gFieldWork ||
      sMoonlightScene != gSaveBlock.sceneId) return;
  sMoonlightActive = sMoonlightReady = 0;
  Task_Remove(Moonlight_BuildPage);
  Task_Remove(Moonlight_ArmDma);
  REG_DMA0CNT_H &= ~DMA_START_TIMING_DRQ_REPEAT;
  REG_DMA0CNT_H &= ~DMA_ENABLE;
  (void)REG_DMA0CNT_H;
  REG_BG2HOFS = gBgScroll[2].x;
}
#endif
