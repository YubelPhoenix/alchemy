# scene_gen.py: scene generator v1 (host tool, local)
    python3 scene_gen.py plan  CONFIG.json REPO     # unified diff only
    python3 scene_gen.py apply CONFIG.json REPO     # use an isolated clone; all-or-nothing

Adds NEW scenes to an existing native scene family (e.g. Northroad) that REUSE the approved map of an existing scene (`reuse_map_of`): no new art, no new overlay.
Append-only: gScenes rows at the END of scenes.s (saved scene IDs never shift; tested), `extern char SceneId_X;`, entrance/exit/actor/trigger tables, the four dispatch lines,
the no-encounter flag, and dialogue messages (contiguous en.po IDs, 27x3 wrapped; reuses quest_gen's allocator). Never edits an existing table, row or message (tested).
Fail-closed checks: unique names; reuse_map_of exists AND belongs to the family's scene code (a map from another overlay would load without its code); exit targets exist;
reciprocity between generated scenes (target entrance exists + a way back, `one_way` opts out); integer coordinates; known sprites/messages.
Exit doors are the SOURCE map's exit regions, so keep the exit ids the source scene uses. A truly new map (new art/collision) is NOT generated: that stays with the map editor export.

Evidence on Pass 245 (this is the disposable-map example): `examples/proving_ground.json` -> 18 unit tests, native compile OK (no new overlay; link OK; scene_null_table_lint 0 errors),
and `runner/scenarios/disposable_map_roundtrip.json` PASSES on the diagnostic emulator: Hall exit 1 -> Yard entrance 1 (arrived at 152,216), Yard exit 1 -> Hall entrance 1 (136,184),
generated NPC speaks its generated message. Start state is a diagnostic patched save; the walking is ordinary key input.
Not covered: new art, music assignment, save/reload of a generated scene, scenes in families with a different dispatch shape.

### Opt-in static staging review (Round 269)
Add `staging: {"positions": {"ACTOR_PARTY_LEADER": [8,8]}, "clearance_px": 8, "speaker_safe_rects": {"0": [0,0,96,96]}}` to an event. Position and rectangle coordinates are world pixels; speaker rectangle keys are zero-based beat labels (e.g. `0.yes.1`). A rectangle must be authored from the intended camera and textbox staging, not inferred to be visible. Check refuses ambiguous beats, invalid walk speeds, obstructed sampled straight-line routes, overlapping stationary/parallel actor paths, unknown starts and missing speaker reviews. Branch-specific positions are carried to following beats. Supply a map for collision. This conservative opt-in contract does not simulate sprite extents, native scripted pathfinding, timing, camera or textbox rendering; all still need mGBA footage. Older plans without staging retain the old endpoint-only review.

### Actor-follow camera and settled-shot review (Round 278)

`{"camera":{"follow":"ACTOR_NAME"}}` emits the existing native `FieldCamera_FollowActor(actor, 1)` call. `say` and `ask` optionally specify `window` (`auto`, `above`, `below`, `bottom`) and `portrait` (`auto`, `left`, `right`), using the existing speaker flag bits. Existing plans retain their output when these options are absent.

For an opt-in strict shot review, retain the R269 `staging` contract and add:

```json
{"shots":{"initial_camera":"leader","actor_bounds":{"ACTOR_PARTY_LEADER":[-8,-24,8,2]},"beats":{"0":{"visible":["ACTOR_PARTY_LEADER"],"window":"bottom","safe_rect":[-100,-64,100,32],"occluders":[]}}}}
```

`actor_bounds` are **authored** projected extents relative to an actor's world anchor (include any known elevation correction). `safe_rect` and `occluders` are authored in pixels relative to the intended settled camera target. Each dialogue beat needs a matching window review and all speakers are automatically required; named additional visible actors must also fit fully without overlaps. Non-dialogue reviews use `window: "none"`. A camera-follow target moves with the modeled actor. Branch positions, targets and speeds persist independently. `shots` command exports geometry, branch-specific modeled movement/wait/face frames and explicit unmodeled timing. `check` and `c` reject missing or failed shot reviews. This is a conservative planning contract, NOT automatic native projection, camera settling, clamping, sprite bounds measurement, occlusion discovery, text-box placement or native playback. Moving shot coverage, templates, actual sprite extent derivation, engine timing and native verification remain pending. The legacy non-shot timeline remains approximate. See `docs/round278-evidence/Shot-Fixture.json` and `Rejected-Fixture.json` for reproducible detached examples.

### Swept movement shots (Round 324)
Set `shots.require_motion: true` and add a `swept: true` shot for every `walk` or `together` beat, including both branches. All moving actors must be included in `visible`. Each actor's authored full sprite rectangle is swept over its straight start/end segment; independent camera-target extrema conservatively bound the relative position while a followed actor moves. World-space envelopes are checked for overlap without assuming equal actor speeds; camera-relative envelopes are checked against the authored safe rectangle and occluders. The receipt contains start/end camera anchors and world envelopes. This can reject safe diagonals or movements separated in time; use reviewed waypoints rather than loosening bounds. It does not derive actual sprite/portrait extents, camera lag or pan behavior, textbox or choice-menu geometry, or world-depth occlusion. All of these still need native review. Existing settled-only plans are unchanged. See `docs/round324-evidence/Event.json` for a branching demonstration; it targets the detached R323 map, not a production scene.

### Native cinematic reviewer (Round 386)

`eventforge.py native --plan PLAN --scenario SCENARIO --route ROUTE --rom ROM --elf ELF --save ORIGINAL_DIAGNOSTIC_SAVE --actors ACTOR_BINDINGS_JSON --out NEW_DIR --first FRAME --last FRAME --stride 1 --trace NARRATIVEFORGE_TRACE_JSON`

Single-session English TBS diagnostic replay only. The original seed save is copied, never written in place. The command validates route structure, exact ROM/ELF/start save identities and all recorded RGB shot checkpoints, then samples read-only camera/actor coordinates and facing, native sprite attributes and OAM, and live window pool rectangles. `--trace` optionally checks a current Narrativeforge ordered match and the input hashes of its plan, catalogue and scene source. Actor name-to-ID mapping is explicit; validate against the scene headers. Samples and each 240x160 PNG are fingerprinted. Motion sums are sampled distances, not exact timing or route lengths. Ordinary linear dialogue IDs are inferred from the unique typing printer and FieldWork cursor, or the completed handle after the cursor advances; not a universal message oracle. All candidate samples within the observed ordered intervals are reviewed. Missing/duplicate OAM matches remain unresolved, rectangular overlap between actors is advisory (transparent padding), and sprite rectangle vs live window overlap is a review finding, not pixel occlusion proof. Geometry success does not establish correct rendering, actor identity in ambiguous sprites, artistic staging, emotional delivery, other routes, continuous coverage or naturally earned play. No game memory writes. Branching/choice, other layouts, animation and movement beat alignment, true occlusion and full cinematic acceptance remain open. See `docs/ashfall-round386-native-cinematic.md` for the real Tolbi run and retained initial failures.

### R388 scene-map binding and artistic disposition
A plan may declare `scene: "SceneId_Tolbi"` alongside its `map`; `check` and `c` reject mismatches against source gScenes/gMaps. Native replay also validates any declared map against its scenario's scene (old incorrectly labeled Tolbi plans now fail). `eventforge.py acceptance RECEIPT DISPOSITION` requires all eight explicit, frame-hash-bound editorial criteria and blocks unresolved geometry or failed/unknown reviews. This is a fail-closed review gate, not automatic visual quality inference. R388 corrects one real stair departure; sampled elevation and selected RGB frame review do not establish unsampled pixel visibility or artistic acceptance.

### Native cinematic review contracts (R390)

Optional `native_visible` lists the principal actors required for every sampled dialogue beat. Intersecting hardware sprite rectangles require visual review; these padded rectangles do not prove opaque pixel occlusion. `native_background` maps selected nearby actor names to native IDs, and `native_clearance_px` defines a world-space proximity threshold during observed dialogue. This is a sampled proximity check, not an exhaustive screen-space or movement audit. `native_motion` maps actor names to `resource`, `walk_animations`, `min_distinct_poses`, and optional `min_cycle_frames` (default 60). The reviewer checks sustained translation, actual gait animation and frame-base diversity; short routes cannot establish a full cycle and sparse/missing evidence remains unresolved. The cinematic acceptance gate refuses a rejected or unresolved motion contract and flags background proximity. Author acceptance, pixel visibility, timing and complete native coverage remain separate.

### Opaque OBJ masks and explicit production scene binding (R391)

`eventforge.py native ... --obj-pixels` decodes actual sampled hardware OAM and tiled OBJ VRAM, including 4/8bpp, 1D/2D mapping, flip bits and affine 8.8 matrices. The decoder uses palette index zero as transparency and rejects unmodeled object modes, mosaic, forced blank, missing/ambiguous hardware identities and empty required masks. A disjoint mask result discharges only the padded-principal-rectangle warning, never dialogue-window overlap or identity uncertainty. Actual opaque intersection and offscreen opaque clipping remain review findings. This is not a PPU compositor: BG priorities, windows, effects, shadow sprites, other objects, timing and unsampled frames are not proven by disjoint masks. Native/editorial acceptance remains separate. `check EVENT --scene SceneId_... --require-scene-binding` binds a production plan to its actual resource and refuses missing or conflicting bindings; detached authoring previews retain the legacy mode. Use the same flag with `c` or `shots` for production authoring. R391 retains 44 historical direction-specific plans unchanged for provenance, and includes detached correct-map candidates and results under `docs/round391-evidence/`. Ten fail the actual-map movement model. Do not integrate candidates until the corresponding live scene and native movement have been reviewed.

### Replay-bound native staging intervals (R415)
For explicit entrance, approach, movement, or dialogue-phase coverage, a diagnostic plan may declare `native_stage_intervals: [{"id":"approach","first":802,"last":935,"actors":["ACTOR_PARTY_LEADER","ACTOR_OTHER"],"max_gap":4}]`. The frame bounds are authored against the exact Campaignforge recorded route, not inferred from dialogue or a universal scene clock. Include the named actors in the explicit actor mapping. `check` validates the interval contract and does not change generated game C. `native --obj-pixels` must capture every interval; endpoints are included automatically. Missing or sparse samples (maximum allowed gap four frames), missing/empty actor masks, or missing pair evidence cannot pass. All available pair intersections are reported even when a third actor is ambiguous. Clipped opaque pixels and any positive intersection are review candidates, not proof of final rendered occlusion. The acceptance gate recomputes the interval results from the receipt, rejecting mismatched or unresolved aggregates; the original message, motion and manual visual checks remain separate. This does not infer a complete entrance/departure contract or require intervals retroactively on old plans. R415 Xian east evidence demonstrates why dialogue-only success is insufficient: overlap is detected during approach even though all seven sampled dialogue beats are candidates. No BG compositing, unsampled-frame clearance, natural playthrough or artistic signoff is claimed.

## Movement and continuity

The engine's `Actor_WalkToAndWait` is right only for a target under 181 pixels away (`field/field/actor_motion.c`): from 181 to 255 the squared 16.16 distance overflows and the actor is put on its target in one frame; from 256 it stands still until the 600-frame wait gives up. It also carries its speed through a corner, swinging some 4 pixels wide, and starts the walking animation over at every call, so cutting a long walk into short ones cures the teleport and leaves a hitch at each cut.

Give every new plan `"movement": "routed"`. Its scene file includes `eventforge_walk.h`, and consecutive walks of one actor become one route. `check` and `c` refuse a walk of 181 pixels or more in a plan without it, and note any walk whose start the plan does not give (`"positions": {"ACTOR_X": [x, z]}`).

`eventforge.py native` now samples every frame and judges the whole event (`native_continuity.py`): its exit code and the `acceptance` gate both fail on a teleport, a height or sprite jump, an actor that appears or disappears in view, a camera cut, sliding, marking time or a stalled walk, between walks as well as in them. Gaps, or a capture that does not hold the event from before its start to after its end, stay unresolved. Declare a deliberate cut in `native_cuts` with its reason.

### R636: native film continuity (Another Vale)

`eventforge.py flight-continuity --rom ROM --route R635_OR_LATER_COMBAT_SUMMARY --host MGBA_HOST --work EXTERNAL_WORK --output EXTERNAL_JSON --first FRAME --last FRAME [--grey]`

This specialized read-only reviewer supplements ordinary field actor checks for the custom affine film renderer. The route must identify the exact ROM and contain the ordinary-controller Psynergy/Attack replay. It matches actual OAM against the published double buffer, identifies the exact authored camera frame from a ground scanline, and matches each visible candidate house's cells and affine scale against its stable world-space item ID across possible LODs. All camera frames must be present in order, and ambiguous identity, omitted/duplicated geometry or unexpectedly uniform frames are review findings. Only a native uniform framebuffer at the authored full-fade endpoint (including 31/32 black fade quantization) can explain an omitted cell. The receipt includes consecutive framebuffer hashes and RGB-change measurements using Visualforge's pixel metric; large RGB changes are inspection leads, not automatic artistic failures. Exit 0 means the sampled shot passed this scoped diagnostic; 1 means review findings; 2 means missing/ambiguous evidence. This does not prove actual opaque PPU visibility, hardware timing, narrative pacing, sound or overall artistic quality. Do not apply it to unrelated renderers. Preserve the exact source/assets and native build receipt with any evidence.

### Emergency Weyard production staging admission

Use `eventforge.py check PLAN --require-production-staging` (and the same
option with `c`) for every new or reworked moving cutscene. The strict mode
requires the actual scene/map binding, routed movement, an anchor for every
declared actor, an explicit 8–32 pixel actor clearance, and the full staging
check rather than endpoints alone. The staging model now checks both flag
branches as well as choices; opaque event calls cannot silently establish a
position. Include nearby stationary characters in the applicable cast.
The official build also runs source-bound static regressions for the Bilibin
town, Bilibin Cave and Imil departure routes, including clearance from map walls
and other actors. This is a scoped early warning. An ordinary compiled event
without a plan still needs an explicit source-bound or native review; no static
check is a substitute for full native footage of approach, dialogue, departure,
and the after-battle path. Do not advance native acceptance on compilation.
