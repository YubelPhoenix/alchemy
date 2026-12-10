# Nythera drifting fog: proposed native implementation (Claude, December 9, 2026)

This is a design for Ayre to review before any shared rendering code changes. Nothing below is implemented yet.

## Why not a background layer
All four background layers are taken:
- BG0: dialogue and menus.
- BG1: overhead scenery (canopies, roofs, eaves).
- BG2: the Moon Pool's water.
- BG3: base terrain, plus the pool's reflection.

Scrolling any of them would move scenery. The BG palette is also full (14/14 rows).

## Proposal: semi-transparent sprites (OBJ), not a BG
The GBA blends semi-transparent OBJs (attr0 OBJ mode 01) with the layers beneath them using BLDALPHA. That gives a
full-screen overlay that touches no BG layer and no BG palette row.

**Precedent.** Lamakan's heat gauge (`lamakan_desert.c`, HeatGauge_Start/Draw) already does every step:
- a scene task (`Task_AddFrame`);
- OBJ tiles through `VramCache_FindFreeEntry`/`VramCache_Load`;
- an OBJ palette bank written with DMA;
- its sprites submitted every frame with `Oam_AddSpriteAtDepth`.

**Sprites:**
- 64×64, 4bpp, attr0 mode semi-transparent (0x0400), attr1 size 64×64.
- attr2 OAM priority 3 (0x0C00), plus one OBJ palette bank.
- 5 columns × 4 rows = 20 OAM entries cover 240×160 with a 64 px margin for drift.

**Texture:**
- One seamless 128×64 low-frequency texture, two 64×64 halves, alternating by column: 128 tiles, 4 KB of OBJ VRAM.
- Colours 1–15 only, graded from near-black to pale blue-grey. Colour 0 (transparent) is never used, so there are
  no hard edges anywhere.
- Density comes from brightness, not from transparency.

**Blend** (per-map program, `blend.tsv`; no shared code):
- `control 0x3C00`: effect none, second targets BG3 + BG2, plus OBJ/backdrop as the 0x3000 opcode implies.
  Semi-transparent OBJ pixels always alpha-blend, so no first target is needed and no other layer is affected.
- `level` = BLDALPHA with EVB 16 (scene at full) and EVA 3–6 (fog). This is additive: dark fog adds nothing, and
  pale fog lifts the scene softly.
- Breathing is done by the blend program itself: `level 0x1003 90`, `0x1004 90`, `0x1005 90`, `0x1006 120`,
  `0x1005 90`, `0x1004 90`, `jump 0`.

**Drift:**
- World-anchored, so walking doesn't drag the fog: sprite offset = −((camera x + drift x) mod 128),
  −((camera z + drift z) mod 64).
- Drift is about 0.25 px/frame across and 0.08 px/frame down, from a 16.16 accumulator.
- There is no per-frame DMA. The texture is static; only 20 OAM attribute pairs are written each frame.

## Why priority 3 satisfies the visual rules
OBJ priority 3 draws above BG3 and below BG2, BG1 and BG0:

| Element | Layer | Result |
|---|---|---|
| Canopies, roofs | BG1, priority 1 | stay crisp above the fog; actor occlusion unchanged |
| Pool water | BG2 | in front; the fog drifts over the reflection under the water, mist on the pool |
| Dialogue, menus | BG0, priority 0 | always above the fog |
| Portraits, cursors | OBJ, priority 0 | always above the fog |
| Characters | OBJ, priority below 3 | drawn above the fog, unobscured |

Characters take their OAM priority from the map cell (`actor_camera.c`). On this map that is below 3, so an
OBJ-versus-OBJ priority comparison always puts characters above the fog. To be safe with any cell that gives
priority 3, submit the fog in the depth slot that the OAM builder emits last. Please confirm which slot that is;
the heat gauge uses 255.

## Day/night and lifetime
- Nythera is exempt from the global tint (asserted by `test_local_registration`). The persistent day/night system
  must not write BLDCNT or BLDALPHA in this scene. Please confirm on your side; no change is proposed there.
- Start: in `Northroad_Initialize` for NorthroadMoonlightVillage, load the texture, claim a VRAM cache entry, write
  the palette bank, then `Task_AddFrame(Nythera_FogDraw, TASK_PASS_FRAME − 10)`.
- Stop: on scene exit and warp, `Task_Remove` and `VramCache_ReleaseVram`. Interiors have no fog.

## Budget
- 20 OAM entries.
- 4 KB OBJ VRAM.
- 1 OBJ palette bank (choose one this scene doesn't use; Lamakan's 14 is free here unless a resident sprite uses it).
- About 20 OAM writes per frame.
- No BG layer, no BG palette row, no shared field lighting code.

## Software preview
`docs/ashfall-nythera-fog-preview.gif` and `ashfall-nythera-fog-compare.png` model this exactly: BG3, then fog
(EVB 16, EVA 3–6), then BG2, BG1 and the residents. The drift in the preview runs at about twice the proposed speed.
It is a model, not native evidence.

## Native checks for Ayre
- [ ] The chosen OBJ palette bank and 4 KB of VRAM are free in this scene.
- [ ] Characters are never under the fog (priority/slot), including Jezera's cutscene.
- [ ] The dialogue box and portrait stay clear.
- [ ] The fog stays world-anchored while walking and has no seams at the 128×64 period.
- [ ] Breathing is subtle.
- [ ] The task and VRAM are released on exit, a return restores the fog, and save/reload works.
- [ ] Day/night writes nothing in this scene.
