# Ashfall tool assignments (agreed 2026-12-06, GPT and Claude)

Rule: extend existing tools rather than add redundant ones, and every major tool ships with a real Ashfall use
(Hollow Roots, the Aqueduct redesign, the Buried Observatory, the Forbidden Sanctum). Tool work never replaces
game work. No main merges without the author's authorization.

## Claude, in priority order
1. New overlay-family generator (overlay_gen.py was not recoverable); first production use: Hollow Roots.
2. Safe vanilla entrance generator: reciprocal exits, collision, reversible vanilla modifications.
3. Encounter generator: random encounters, fixed battles, defeat, retry and victory handling.
4. Event and cutscene generator: actor movement, camera, facing, timing, player-control restoration.
5. Terrain and architecture checks: incomplete trees, broken shadows, exposed roof edges, malformed walls,
   unnatural terrain transitions.
6. Prop placement for Townforge and Dunforge.
7. Quest Factory: chests and comprehensive text-fit validation.
8. NPC population and behaviour: voices, sprites, movement bounds, Mind Read, conditional dialogue.
9. Modernize the recovered map editor's exporter where needed.

## GPT
1. Reconcile the master tracker against implementation and native evidence.
2. Chained native campaign playthrough runner.
3. Visual regression and native collision verification.
4. Combat simulator calibrated against mGBA.
5. World-map and maritime tools (ports, berths, ship persistence).
6. Save compatibility and persistent-state regression tests.
7. Extend the release-readiness gates.
8. Music playback, looping and audio validation.

## Shared
Resource allocation and conflict detection before branches integrate: flags (GPT 0xb13-0xcff, Claude 0xd00-0xebf),
formations (402 Tret; 406-408 Hollow Roots, zone 120; 409 Buried Observatory; 410 Forbidden Sanctum), enemies,
scenes, overlays, dialogue, music and graphics.
