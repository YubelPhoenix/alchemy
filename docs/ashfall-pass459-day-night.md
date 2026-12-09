# Pass 459 — Day/night prototype

Approved direction: day/night cycle and dedicated nighttime battle variants. Reference only: pinned upstream `d2b512611d2aeab7a6ab097ba8372799513cb9f7`, `games/tla/src/field/field_tile_animation.c` lines 690–755 (Kibombo region hardware tint). Garoh's local lighting/reflection is handled separately by the existing moonlight helpers. No upstream merge.

## Implementation
- Opt-in compile switch `ASHFALL_DAY_NIGHT=1`. Default off until native verification. No change to public/campaign behavior in default build.
- 108,000 active field ticks per cycle (30 nominal minutes). Daylight start at phase 9000. Dawn and dusk 9000 ticks each. Brightness 0–6, BG1–3 only; no OBJ or BG0 darkening. Clock advances only in the normal player-control loop with no pending request, busy state, Reveal, menu, or screen fade.
- Tagged 32-bit clock at SaveBlock offset 8, previously unused. Save size and all existing offsets retained. New game already clears this word by DMA; invalid/legacy value normalizes to daylight. Existing save serialization writes the whole block. Native round-trip remains to be demonstrated.
- Five authored 128-color RGB555 palettes for grassland, forest, desert, beach and snowfield, selected only for world-map normal battles. Day art and bitmap indices unchanged. Transitional levels interpolate the authored palette. Custom boss/summon backdrops, dungeons and scripted fights are excluded. Palette payload 1280 bytes plus code, not yet linked or measured in ROM. Ship-deck variant generated for preview only; not selected in current prototype.
- Reproduce visuals: `python tools/ashfall_devkit/battleforge/night_backdrops.py --check --preview night-preview.png`.

## Acceptance still open
- Native mGBA 0.10.5: dawn/dusk, new and legacy saves, reload/time continuity, world map menus/freeze/unfreeze, battle entry and summon restore, defeat, scene changes and sailing. Check fade handoff/BLDCNT ownership and all map/camera states. Default switch remains off until these pass.
- Town/field lighting and protected cutscene override policies, permanently-dark village/region registration, inn behavior, nocturnal encounter design, dedicated ocean background and native verification. Do not silently enable town effects or alter mandatory story events.
- ARM syntax checked using temporary declarations derived from the exact English message catalogue; the new math/save access compiled to ARM object. Full object build not verified (existing GCC-style inline assembly rejected by clang; normal text-tool build lacks libutf8proc dev dependency). No new ROM or emulator screenshot from this pass.
