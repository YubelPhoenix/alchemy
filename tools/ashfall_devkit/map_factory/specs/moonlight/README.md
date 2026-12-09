# Moonlit pond: first Ashfall Garoh art and rendering port

Source: pinned upstream `d2b512611d2aeab7a6ab097ba8372799513cb9f7`,
`games/tla/src/scene/garoh.c` (`scGarohInitPath`, `scGarohWavePathLayer`,
`scGarohCrossLowerTwilightLine`, `scGarohCrossUpperTwilightLine`, `scGarohInitVillage`).
The local TLA asset donor is `games/tla/src/map/map_055`, path scene, source
5x5 rectangle (9,7), with the corresponding BG2 and BG1 metatiles.

## Ready to assemble
- `pond/`: TBS-compatible composite tile sheets, palette, 75 three-plane
  metatiles and rewritten animation script. Keep the moon on BG2, and the
  foreground bank/ordinary terrain on BG1/BG3. Do not copy Garoh's scene exits
  or progression flags. The nighttime palette is baked into this prefab;
  never apply a second nighttime tint to it. Repack the surrounding village's
  art with the same palette treatment, preserving chosen window/lamp colors.
- `games/tbs/src/scene/common/moonlight.h`: opt-in scene-local lighting and
  ripple routines. No existing scene is modified. For a day-palette approach,
  use `Moonlight_SetLighting` with dusk/night stages and 120-frame transitions;
  supply authored highlight indices. A permanently dark map may bake a completed
  fade with `Moonlight_KeepLighting`; the pond prefab itself is already dark.
- `Moonlight_Start` registers frame/VBlank tasks; `Moonlight_Stop` removes both
  and stops DMA0 before the owner gives the hardware to other effects. The
  consuming overlay must register imports and call Stop before exiting, Reveal,
  menus or any other DMA0 effect; restart only after that effect releases DMA0.
  The scene/field guard and Reveal-active guard are secondary safeguards, not
  substitutes for lifecycle wiring. Do not run a second DMA0 effect in this scene.
- The color tone `(5,6,12)` is provisional, darker than Garoh's optional purple
  tint. Nine native moon shades are retained. The art import uses the original
  animation sheet and timing; the preview uses the initial animation frame and
  animates only BG2 scanline offsets.

Regenerate with `python tools/ashfall_devkit/map_factory/tla_moonlight.py --out DIR`.
The host tests compare all 300 imported 8x8 tile placements against the source,
all 32768 RGB555 colors against the selected tint formula, and sampled scanline
positions against the game's sine table. The overlay helper compiles to a
Thumb ARM7TDMI object using Clang, but is not ROM-linked or emulator-tested.

## Remaining village work
Choose an actual connected world-grid site (Varethia is provisional), design a
new layout around the pond, join the banks to surrounding terrain, assign
impassable water/cliffs, connect reciprocal entrances and place the imported
hooded sprites. Wire scene lifecycle hooks, native testing of Reveal/menu/save,
ensure no DMA0 conflict or frame-rate drop, and test leaving and returning to
normal daylight. No new scene/message/flag/formation IDs have been allocated.
Dedicated native-soundbank music and narrative purpose remain to be designed.
