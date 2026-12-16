# Nythera drifting fog: proposed native implementation (Claude, December 9, 2026)

> **Implemented December 15 (candidate, not yet run natively)** in `games/tbs/src/scene/nythera_fog.inc`. It keeps this design's
> sprite approach, palette 13, priority 3, depth slot 0, 2 KB and stand-down rules. It replaces the 5 x 4 grid of 64 x 64
> tiles below, whose repetition showed, with twelve independent 128 x 32 banks (at most 24 entries).

This is a design for Ayre to review before any shared rendering code changes. Nothing below is implemented yet.

## Why not a background layer
All four background layers are taken:
- BG0: dialogue and menus.
- BG1: overhead scenery (canopies, roofs, eaves).
- BG2: the Moon Pool's water.
- BG3: base terrain, plus the pool's reflection.

Scrolling any of them would move scenery. The BG palette is also full (14/14 rows).

## Proposal: semi-transparent sprites (OBJ), exactly as Golden Sun's own field weather
The GBA blends semi-transparent OBJs (attr0 OBJ mode 01) with the layers beneath them using BLDALPHA. That gives a
full-screen overlay that touches no BG layer and no BG palette row.

**Vanilla precedent.** Vale's storm rain and the floating motes (`overworld/event_commands/weather.c`) are field
weather built this way:
- semi-transparent 16-colour sprites on basic sprite palette bank 13;
- `BLDCNT_TGT2_ALL` and `BLEND_ALPHA(8,16)`;
- tiles from one `VramCache` entry;
- a field task (`Task_Add`, TASK_PASS_FRAME).

Lamakan's heat gauge (`lamakan_desert.c`) adds the scene-local version: `Task_AddFrame`, `Oam_AddSpriteAtDepth`
every frame, and release on exit.

## Findings for Ayre's checks (from source; each still needs a native measurement)

### Palette: no new palette; use basic bank 13, like the rain
- Field actors are 256-colour sprites (`fullColor`) on the basic sprite palette: a 224-colour cube in OBJ banks
  0–13 (`games/tbs/src/system/memory/basic.png`).
- `PaletteFade` rebuilds and fades banks 0–13 every frame (`overworld/color.c`, COLOR_HALF = 224).
- **Banks 14 and 15 are not available.** Dialogue portraits own them (`PORTRAIT_PALETTE 14`, slot 1 on 15), as do
  the options slider and Lamakan's gauge. A fog palette there would be overwritten whenever a portrait shows, and
  would not fade.
- **Bank 13 already holds a grey ramp:** 181818, 282828, 505050, 606060, 808080, c8c8c8 and e0e0f8. The fog is a
  16-colour sprite on bank 13 that uses those seven shades with ordered dithering. No colour is added, nothing in the
  palette changes, and the fog fades with every palette fade because bank 13 is part of the faded set.
- The preview below uses exactly these colours.

### VRAM: 2 KB, held only in the exterior
- One 64×64 4bpp texture is 64 tiles, 2 KB, or 32 of the 512 64-byte blocks in the 32 KB sprite VRAM cache.
  Repetition is broken up with the OAM H/V flip bits per tile position (no extra memory).
- Claim it in scene init with `VramCache_FindFreeEntry`/`VramCache_Load`. If no 2 KB run is free, start without
  fog; never evict anything.
- Release it on exit.
- Measure natively: the longest free run (`VramCache_GetLongestFreeRun`) while the fog is held, during dialogue with
  both portraits, and while casting Move, Reveal and other field Psynergy in Nythera.

### OAM and draw order: fog can never hide or displace a character
- `Oam_BuildBufferKernel` emits the depth slots from 255 down to 0 and stops at 128 entries.
- **Put the fog in depth slot 0.** It is emitted last, so it has the lowest OAM precedence, and if OAM ever fills,
  fog entries are the ones dropped, never an actor, portrait or glyph.
- Add the fog before the actors in the frame, so that within slot 0 the LIFO chain still emits it after them.
- 20 entries (5 × 4 of 64×64).
- The fog's attr2 priority is 3. Characters (priority from the map cell, below 3 here), portraits and window sprites
  (priority 0) and BG0 all draw above it. BG1 canopies and roofs (priority 1) and the pool water (BG2) draw above it
  too. It lies over BG3 only.
- Measure natively: the peak OAM count during the longest Nythera dialogue with portraits. If fog entries are ever
  dropped there, they leave a rectangular hole. The remedy is to stand the fog down while a message window is open.

### Scanline sprite limit
- The budget is 1210 cycles per line (the field does not set H-blank-free).
- Characters at scale 1 are plain sprites (`sprite_draw.c`: affine only when scaled): a 32 px wide actor costs about
  32 cycles. The fog costs 5 × 64 = 320 cycles per line.
- Twenty actors on one line plus the fog is about 960 cycles, inside the budget. Nythera has 10 characters plus the
  party.
- If a scaled (affine) effect pushes a line over budget, the highest OAM indices drop first: that is the fog, not the
  characters.

### Blending, fades, windows
- **Fades.** `ScreenFade` uses brightness (BLDY) with no second target. A semi-transparent OBJ pixel with no
  second-target pixel under it takes the normal effect, so the fog darkens or brightens with the fade, as the
  vanilla rain does.
- **The map blend program** sets control `0x3C00` (second targets BG3/BG2) and the BLDALPHA breathing levels. Confirm
  natively how it and `ScreenFade` arbitrate BLDCNT on this map. Vanilla rain writes the registers directly instead;
  the scene task can do the same if the map program is overridden.
- **Hardware windows** are used by screen transitions and Reveal's ripple circle (`overworld/transition.c`: WIN0/WIN1
  on, per-line edges). A region whose WININ/WINOUT mask lacks the effects bit would draw semi-transparent OBJs opaque.
  So the task **stands the fog down while WIN0 or WIN1 is on** (REG_DISPCNT bits 13–14). Reveal then reads as cutting
  through the mist, and transitions never show solid fog.

## Revised parameters
- 64×64 4bpp, palette 13, OBJ mode semi-transparent, priority 3, depth slot 0, 20 entries.
- 2 KB VRAM, H/V flips per grid cell.
- EVB 16, EVA 3–6 breathing; drift about 0.25 px/frame, world-anchored.
- Stand down while WIN0/WIN1 is on; start without fog if VRAM is short; release on exit.

## Day/night and lifetime
- Nythera is exempt from the global tint (asserted by `test_local_registration`). The persistent day/night system
  must not write BLDCNT or BLDALPHA in this scene. Please confirm on your side; no change is proposed there.
- Start: in `Northroad_Initialize` for NorthroadMoonlightVillage, load the texture, claim a VRAM cache entry, write
  the palette bank, then `Task_AddFrame(Nythera_FogDraw, TASK_PASS_FRAME − 10)`.
- Stop: on scene exit and warp, `Task_Remove` and `VramCache_ReleaseVram`. Interiors have no fog.

## Budget
- 20 OAM entries in depth slot 0 (always the first dropped).
- 2 KB OBJ VRAM.
- No palette: existing basic bank 13 colours.
- About 20 OAM writes per frame.
- No BG layer, no BG palette row, no shared field lighting code.

## Software preview
`docs/ashfall-nythera-fog-preview.gif` and `ashfall-nythera-fog-compare.png` model this exactly: BG3, then fog
(EVB 16, EVA 3–6), then BG2, BG1 and the residents. The drift in the preview runs at about twice the proposed speed.
It is a model, not native evidence.

## Native checks for Ayre
- [ ] 2 KB of VRAM (a 32-block run) is free in this scene, during dialogue with portraits and during field Psynergy.
- [ ] Peak OAM use with the fog during the longest dialogue (no dropped fog entries).
- [ ] The fog stands down during transitions and Reveal, and darkens with fades.
- [ ] Characters are never under the fog (priority/slot), including Jezera's cutscene.
- [ ] The dialogue box and portrait stay clear.
- [ ] The fog stays world-anchored while walking and has no seams at the 128×64 period.
- [ ] Breathing is subtle.
- [ ] The task and VRAM are released on exit, a return restores the fog, and save/reload works.
- [ ] Day/night writes nothing in this scene.
