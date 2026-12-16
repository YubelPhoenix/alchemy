# Map Factory (`tools/ashfall_devkit/map_factory`)

Spec in, native map folder out, registered and playable after one transaction. Python 3.10+ and Pillow;
`tools/out/ags-graphics` (built by `make bootstrap`/`make tools`) adds encoded ROM sizes. Every command prints one JSON
object. Evidence from these tools is STATIC; gameplay acceptance comes from the runner (`tools/ashfall_devkit/runner`)
or CI (`.github/workflows/map-factory-verify.yml`, runs on any `dev/*map-factory*` branch).

```
python3 mapfab.py sources [--group]                      maps, sizes, and which share a tileset
python3 mapfab.py view SOURCE --rect x,y,w,h --png P     source region with a labelled cell grid (pick prefab rects)
python3 mapfab.py suggest SOURCE                         candidate structure rects (a hint)
python3 mapfab.py prefabs LIB [--tag T] [--sheet P]      library contents; sheet = each prefab as stamped + its collision
python3 mapfab.py build SPEC [--out D] [--only SECTION] [--preview P] [--overlay P] [--scale N]
python3 mapfab.py check SPEC [--out D] [--json F]        rebuild-and-compare, reachability, composition, ROM bytes
python3 mapfab.py repair SPEC [--out D] [--apply]        restore damaged prefab cells only (journaled)
python3 integrate.py plan|apply PLAN.json                maps + scene_gen scenes + quest_gen quest, all or nothing
python3 integrate.py rollback out/mapfab_journal/integrate-<id>-<t>.json [--force]
python3 test_mapfab.py
```

## The model, in four rules

1. **One tileset per map.** A generated map borrows the palette and tile sheets of one native map row (its
   `gMaps` row reuses those resources: one new resource, the map itself, about 3 KB). A library (`prefabs/<name>.tsv`)
   may only mix maps that share that tileset; `sources --group` lists them.
2. **Screen rects, ground collision.** Golden Sun draws raised ground `height/16` cells north of the collision that
   describes it (Vale's house doors are drawn 10 rows above their door triggers). A prefab's `base` (or `auto`) is the
   height it stands on; its collision is read from the shifted rows and rebased to 0, the generated map's ground.
3. **Prefabs are references.** A library line names a source rect, never copies it; masks (`<terrain>` or `ground`)
   and `exclude=dx:dy:w:h` tags drop cells. Source-scene trigger ids never leak: `door: N` gives the prefab's
   southernmost trigger exit id N, `triggers: {"old": new}` keeps others, the rest become ground. Shared search
   spots (jar, barrel, box, grave, books, well) stay.
4. **Sections are independent.** Each op draws from its own seed stream and is clipped to its section's rect
   (sections may not overlap). Change a section's `seed` or ops and rebuild with `--only` to rewrite just that rect;
   metatile/shape tables are append-only once on disk, so no other cell is renumbered.

## Spec (see `specs/demo_yard.json`)

`id`, `label` (map label `Field_Fab<label>`, folder `fab_<id>`), `library`, `size` [w, h] cells (each side 2..64),
`seed`, `sections` [{`name`, `rect`?, `seed`?, `ops`}], `entrances` [{`id`, `x`, `y`} cells], `npcs`/`targets`
[{`x`, `y`}], `intended_unreachable`, `full_table` (copy the primary's whole metatile table for map-editor work).

Ops: `fill` {terrain, rect?} · `place` {prefab, at, door?, triggers?} · `tile` {prefab, rect?} ·
`frame` {prefab, thickness?, gaps?, gap_terrain?} · `path` {terrain, points, width?, wobble?, bend?} ·
`scatter` {tags|prefabs, count, rect?, spacing?, cluster 0..1} · `clear` {rect} · `exit` {id, rect} ·
`event` {behavior, at} · `patch` {autotile, rects} (a shape with native borders: library kind `autotile` is a
3x3 sample, corners and edges round a centre; pick one with `view` where a dirt plaza, pool or carpet has
finished edges on all sides).

Elevation (`specs/forge_demo/terrace_goma.json`, tests `test_elevation.py`): a section's `elevation` raises its ground;
`terrace` {height, base?, side south|north|east|west, edge_y | edge_x, x0/x1 | y0/y1, cliff?, caps?, stairs?,
treads?, ladders?} closes a raised section on any side, between `height` and a lower `base` (stack sections with
rising bases for several levels). South faces draw the cliff prefab on the rows the drop shows; north faces are hidden
in Golden Sun's view and only change collision; east/west faces draw the cliff prefab beside the edge. Stairs ramp
(SLOPE_Y south/north, SLOPE_X east/west); `ladders` put a climb cell (253) on each side of the edge, upper at
`height`, lower at `base`, as map_020 does, and the static reach model climbs between two ladder cells.
`waterfall` {x, top, bottom, falls?, pool?, river?, river_rows?, channel?, crossings?} draws falling water down a face
into its pool, all impassable except the listed crossings. Library `goma` (map_020) has the faces, ladder and water.
`stash` {at, cells} keeps collision out of reach (climb, wall, floor or [behavior, height]) for a Psynergy event to
copy: quest_gen puzzles `growth_vine` (a sprout grows a vine over a face, cells take the stashed climb attributes) and
`frost_pillar` (a puddle freezes into a pillar, cells open) are written like Alpine Crossing's own events, restored on
entry, and keyed to the quest's flag; `pillar_plate` (Move) as before.

**Freestanding furniture:** `overlay` {prefab, at, layers:[2], solid_base:true} uses only transparent native object art,
keeps the target floor, and blocks its bottom row. Rejects overlapping upper art, occupied/non-flat ground and off-section
placement. Optional `palette_scale:[r,g,b]` (integer percentages 1–100) applies a localized, GBA-quantized colour variant
only to composite furniture; the native donor's palette and pixels remain unchanged. No source triggers are imported.

## Integration plan (see `specs/demo_plan.json`)

`owner`: explicit collaboration flag-range owner (`gpt` or `claude`) when integrating a quest.
`maps`: spec paths; `scenes`: a scene_gen config whose scenes may say `"map": "<spec id>"`; `quest`: a quest_gen
config (may name the new scenes' trigger tables, `s<Scene>Triggers`, actor 8 = the first actor). Scene coordinates are
pixels: cell centre = cell * 16 + 8. `build` prints `triggers` (door cells) to place entrances and paths.

## Adding a library

`view` a source, write rects into `prefabs/<name>.tsv` (`kind name source x y w h tags mask base note`), then
`prefabs <name> --sheet s.png` and look: left is what will be stamped, right its collision (green walk, red block,
purple trigger, yellow search spot, blue elevation). Terrains are best as several 1x1 samples of plain ground.

## Generators: Townforge and Dunforge

```
python3 townforge.py preview specs/town_harbor_demo.json --png P [--seed N]       exterior, sections outlined
python3 townforge.py town    specs/town_harbor_demo.json --out DIR [--seed N]     exterior + interiors + plan
python3 dunforge.py  preview specs/dungeon_gaol_demo.json --png P --floor N
python3 dunforge.py  dungeon specs/dungeon_gaol_demo.json --out DIR               floors + plan + quest + report
python3 townforge.py combine TOWN.json DUNGEON.json --out DIR                    one plan when they lead into each other
python3 townforge.py tour DIR --town ID --dungeon ID --out SCENARIO.json         runner scenario (after integrate apply)
python3 forge_qa.py DIR/*.json [--built games/tbs/src/map] [--json F]            quality checks (exit 1 on a failure)
python3 harvest.py MAP... --tsv F --sheet P      buildings found by their doorways (candidates: look at the sheet)
python3 harvest.py rooms MAP --tsv F --sheet P   furnished rooms of an interior map
python3 forge_panel.py   (Windows: forge-panel.bat)   browser panel: preview, generate, QA, rebuild a district, plan diff
python3 test_forge.py
```

Both write ordinary specs and plans: everything above stays editable by hand, `mapfab.py build --only <section>`
regenerates one district (townforge's sections are its bands: `north`, `middle`, `harbor`, `water`), and a spec's
`locked` rectangles are copied from disk on every rebuild, so hand-made corners survive a new seed.

- **Composite tilesets** (`"composite": true`, composite.py): the map gets its own palette and sheets holding just
  the 8x8 tiles its cells use, from any native maps (Kalay's houses beside the Tolbi Docks pier). Limits are hard
  errors with numbers: 1024 tiles (sheets A and B, character base 1 on every layer), 14 palette rows. Each source
  row contributes only the colours its tiles draw and rows are packed together; if they still overflow, colours one
  to four GBA steps apart share a slot, and `colour_merge_steps` in the report says how far it went. Animated
  tiles (water) keep running: each source's tileset animation is rewritten for the composite's own slots
  (`composite.anim_script`, frames in sheet D; `test_composite_animation_rewritten`).
- **Textures** (library kind `texture`): painted ground laid by position, so a cobble bond repeats exactly and
  several hand-painted patches under one name mix block by block.
- **Halls** (bordered `autotile` with `border=N,hcol=,vrow=,floor=x:y`; op `slice`): rooms and corridors given as
  floor rectangles get walls N cells thick cut from a finished native room, by where the nearest floor lies.
- **Townforge**: bands of buildings facing their streets, cross streets, a plaza feature, waterfront boardwalk,
  piers and moorings, scattered vegetation and clutter, NPCs on the streets with role lines; every doorway gets a
  numbered exit, a street entrance and a furnished interior chosen by the building's kind (inn, shop, house).
  Building choice is least-used-first and never the same design twice running.
- **Dunforge**: rooms joined along a spanning tree plus `loops` extra links; roles from the graph (entry, key in a
  dead end off the boss path, boss farthest on the last floor, treasure, furnished archive/cells/storage); floors
  chain by exits; the progression is a quest_gen config (keeper, prisoner with the key, warden battle with an
  existing formation, reward) and `report` proves it solvable on the collision model.
- **Libraries**: `harbor` (composite: Kalay map_093 and Tolbi Docks map_106), `harbor_interior` (Kalay interiors,
  map_094), `gaol` (Ashfall's Gaol Ward and Archive art).

## Natural caves and native set-pieces (`cavern.py`, Hollow Roots)

`cavern` {mask, maps?, pins?, repair?, ring?} draws a natural cave over the section the way Golden Sun builds Goma Cave
(TBS map_021), read layer by layer: layer 0 one repeating cobble block, layer 1 the walls (black outside, empty over
floor, native face/rim/corner pieces between), layer 2 shores and orbs. The mask marks `.` floor, `!` floor the repair
pass must keep (doorways, puzzle spots), `#` rock it must not open, `~` water; anything else is outside. Wall pieces are
chosen from the inside/outside layout round each cell (three columns, four rows north to two south), the mirrored map
only as a fallback; a second pass re-picks each piece to make the most joins the game itself makes. Torch, doorway,
shore and border pieces are never brush pieces. `repair` (default on) nudges the floor toward layouts the game has.
`pins` copy native rectangles: {from, rect, at}; `only: "water"` brings just water and shores (the brush draws this
cave's walls round them); `layers: [1, 2]` copies wall/prop layers only (the map keeps its ground and phase);
`snap: true` slides a face set-piece (a stair doorway) up or down its column to meet the face the brush drew.
`overlay` {prefab, at, layers? [2]} lays only some layers of a prefab over the map (props a source draws on an upper
layer by itself: Tret Tree vines on layer 2, Goma Cave rock piles on layer 1, never over a wall piece). Mixing tilesets
needs `"composite": true` (floor 1 mixes Goma Cave and Tret Tree).

```
python3 cavern.py check SPEC [--png P]     build in memory; flags torch glow, water on walkable cells, seam holes
python3 cavern.py selftest MAP              how much of a native cave the model redraws from its own layout
```

`cavern` also takes `rooms`, ready-made shapes drawn into the mask first: `arena` {at, r} (round, its centre the
guardian spot), `treasure` {at, dir} (a necked alcove, its end the chest spot), `hidden` {at, dir, keep_at} (solid rock
until a `reveal_hollow` or `force_topple` puzzle copies the open alcove drawn at `keep_at` over it; spots `<name>_cells`
and `<name>_open_from` are that puzzle's fields) and `outcrop` {at, w, h} (rock standing in the floor). Their spots are
left on the builder (`b.spots`) for events (`specs/forge_demo/cave_rooms_demo.json`).

`bridge` {west, span, east | north, span, south, at, length} lays a bridge of any length from end and span prefabs,
each with its own collision (library `goma_bridge`: Goma Cave's plank bridge; `specs/forge_demo/bridge_demo.json`).

Puzzles are quest_gen kinds (`../quest/quest_gen.py`): `pillar_plate` (Move), `growth_vine`, `frost_pillar`,
`reveal_hollow` (Reveal uncovers a hollow, kept once found), `force_topple` (Force knocks an actor over; the cells it
spans become passable), `flag_cells` (a state set on another floor shown on entry, such as drained water), and
`requires` to chain one puzzle to another's flag. `python3 ../quest/solve.py PLAN.json` checks a dungeon can be
finished: built floors, links between them, cells blocked at the start, puzzles that open or close cells on any floor;
it lists puzzles never reachable (`specs/hollow_roots/hr_solve.json`).

Builds also warn about wall joins the source map never makes and cells drawn from loose matches: a polish measure.
Hollow Roots: `specs/hollow_roots/hr_f1.json` (cave, built from `hr_f1_mask.py`), `hr_f2.json`/`hr_f3.json` (Tret Tree
rooms, `hr_f23_build.py`); libraries `hollow_roots` (floor 1, composite) and `hollow_roots_in` (floors 2-3).

## Limits (now)

- Caves have one floor level. Raised ledges inside a cave need Goma Cave's plateau pieces (TBS map_022, map_024), which
  the brush does not read cleanly yet; borrowing the outdoor terrace kit's earth cliff inside a cave was tried and looks
  wrong (wrong palette and style).
- Cave styles: Goma Cave's pond room (map_021, polished) and its other rooms (map_022 with map_024, library
  `goma_cave2`, rougher: north faces show cuts; `specs/forge_demo/cavern2_demo.json`). Another style needs its outside
  words, empty piece, torch and doorway pieces and wall band set first (`OUT_WORDS`, `EMPTY_WORDS`, `DOORS`,
  `ORB_WORDS`, `BAN_FEATURES`, `BAND` in `cavern.py`). The Tret Tree is
  read through its collision (`SHIFT`), but its generated rooms are patchy; Hollow Roots uses its native rooms.
- A hidden alcove's open copy sits in a spare corner of the map: keep it where the camera does not show it.

Generated ground is flat at height 0 except where `terrace` ops raise it (any side, several levels with `base`;
Townforge `"terrace": {"levels": 2, "lower": n}` steps a town up twice). Dungeon puzzles are quest progressions (talk, key flag, battle), not Move/Lift
pillar mechanics: those need scene code per puzzle. Chests: a spec's `"chests": [{"at", "id"}]` sets the cell's
trigger subject and the map's treasure spot list; the scene's EXAMINE_CHEST rows and flags come from
`assetforge.chest_c` (what a chest holds is the designer's choice). The Lost Age's maps are still assembly in recon/, so TLA assets cannot be harvested yet; composite.py takes
any source that exposes `d['art']`, `d['palette']` and `d['mt']`, which is the hook a TLA reader would fill.
Scenes go into an existing overlay family through scene_gen.

### Composite maps with native layer blending (experimental)

For a composite map that needs its primary map's original background-layer effect, add `"composite_blend": "primary"` to the map specification. The builder checks that the primary has a valid native blend script and exports it as `blend.tsv`, with the corresponding assembly offset. The static preview uses the same primary script's first-wait state; animation still uses the composite's remapped tiles. The setting is opt-in: removing it disables the composite blend and removes stale `blend.tsv` from the generated output. Non-composite maps continue to inherit their primary blend as before.

**Review the whole map, not just water.** GBA blending affects entire background layers (and can interact with actors), not individual tiles. Mixed-set props on the same layer as a ripple effect may become translucent; for example, the Hollow Roots Floor 1 review shows that the Goma BG1 effect dims imported vines. No automatic relocation of props is performed. Inspect any affected artwork and verify the full blend cycle, animation and actor visibility in native gameplay before accepting the map. This option does not change collision or tile indices and does not integrate a scene. `test_composite_blend.py` covers the static export, default-off behavior and invalid requests.


## Native halls (`hallbrush.py`, Dunforge)

`hall` {maps, mask | plan} draws a built dungeon the way Golden Sun draws its own: every cell takes the three-layer
picture of a native cell whose walk layout (three columns, four rows north to two south) matches, backing off to
smaller windows, then pictures are re-chosen for joins the game makes. Cells off the walk mask become walls (picture
unchanged), so the built collision walks exactly the plan (`hallbrush.contained` checks it with the QA simulator).
A dungeon gets native halls with `"hall": {"maps": [...], "tileset": "map_009"}` (specs/dungeon_sanctum_demo.json);
its rooms then keep only their NPCs (furnishing from native libraries is the Assetforge step) and its Move puzzle is
off. The plan has three classes: floor (the mask), a wall band round it at the style's own native thickness (north face
height, side and south widths, learned from the source maps) and void beyond; floor is read from the game's
movement model (QA simulator), not from one layer. Plan cells get flat floor collision, everything else is wall.

`python3 hallbrush.py validate [STYLE...] [--seeds N]` builds Dunforge plans as real maps and checks each: nothing
off the plan walkable, every plan cell reached, every cell pictured, visible seams at most the native maps' own
share (10%, the threshold being their 90th-percentile join). Dec 8, five seeds each:
- Sol Sanctum (map_009, map_012; library sol_sanctum): **passes** (seams 4.1-6.0%).
- Mercury Lighthouse (map_054-058; library mercury_lighthouse): **passes** (seams 5.9-8.7%).
- Altin mines (map_077-087; library altin_mines): sealed and walkable, but **fails** on seams (13.6-17.3%);
  not for use yet.

```
python3 hallbrush.py demo map_009 map_012 --png P [--seed N]     a Dunforge plan in that style (static preview)
python3 hallbrush.py selftest MAP                                redraw a native map from its own walk mask
```

### Opt-in neighborhood and donor contracts (R272)

- Townforge `layout: "organic"` supports flat, inland, unlocked sites with one to three residential/commercial districts, each with a requested `count` of 1–12 buildings (default 3). It plans connected side lanes to complete reserved lots, different facade depths, and resident anchors beside lanes. Unfit building counts fail instead of silently dropping a building. Legacy `bands` remains the default. Waterfronts and locked regeneration remain unsupported in organic modes; use explicit spaces rather than the legacy plaza option. Select `organic_terrace` for the two-tier inland mode below. The strict settlement contract flags incomplete physical boundaries, excessive empty squares and low occupancy; these are design-review thresholds, not visual acceptance. No automatic boundary art is invented. Legacy library foliage and terrain are not magically corrected by this planner.
- Map Factory `place` accepts `whole_prefab: true` to refuse a rectangle clipped by its section/map (including elevated art above the map) or overlapping reserved/solid ground. It does not certify donor art, and existing recipes are unchanged unless opted in.
- `python assetforge.py review-donor PROP.json` reads a native source rectangle (`source`, `origin`, `w`, `h`, `cells`, `overhead`), reports actual native blocked and visible footprints, possible adjacent upper-layer contacts, and a SHA-256 of source cell/shape/metatile/pixel/palette evidence. Adjacent art can be unrelated; inspect the native donor before recording `reviewed_donor: {"sha256": "...", "edge_contacts": [...]}`. A digest is not visual approval. `furnish(..., require_review=True)` verifies the recorded source and contacts before stamping and excludes pre-existing upper artwork, solid cells and reserved cells; `protect_existing=True` enables only that placement protection. Native donor elevations and ambiguous ground-only artwork still require separate review. Legacy callers retain previous placement behavior. Harvest deduplication now distinguishes local metatile table definitions and tilesets rather than comparing indices alone.

### Opt-in terrain donor and perimeter contracts (R273)

`python3 mapfab.py review-terrain LIB NAME` reports nonflat/special source cells, upper-layer context,
transparent or unresolved ground and strong palette-resolved aligned repeat seams for texture blocks.
A report includes a SHA256 over the sampled ground art and associated source metadata. This is a
heuristic, not a proof of semantic completeness; grass, path edges and deliberate patterns still
need visual inspection. Row-offset phases, weighted single-cell adjacency and native animation
are not covered by the seam comparison.

Add `"terrain_review": {}` to a map spec to include this review for sampled fills and paths.
`{"strict":true,"reviewed":{"ground":"<sha256>","cobble":"<sha256>"}}` requires a matching
fingerprint for every sampled terrain. A reviewed digest acknowledges findings, not gameplay
approval. Do not copy a digest without inspecting the donor. Mixed texture dimensions are rejected
in review mode. Legacy specs and default library files remain unchanged.

`boundary` {terrain, reviewed_sha256} applies a wall-tagged donor along the full flat map's
perimeter except the cells in `settlement_review.edge_exits`. It refuses reserved/occupied cells,
existing overhead art, stale fingerprints and unresolved/transparent ground. Use it after paths
and before explicit `exit` operations. The donor still needs a visible physical boundary and
appropriate edge transitions: a solid collision tile alone is insufficient. Verify the scene's
reciprocal exit and native movement independently. This is not a coastline or cliff generator.

### Two-tier organic neighborhoods and public lots (R274)

Select `layout: "organic_terrace"` with inland districts tagged `tier: "upper"` or
`"lower"` (at least one of each). Supply `terrace: {height: 4, edge_y: 23,
cliff: "cliff", stairs: "stairs", treads: [1,2], columns: [9,27]}` for a library
containing compatible native cliff/stair donors. The planner makes separate
connected lane networks, protects the cliff's screen band and reserves both
stair throats. Old `bands` and flat `organic` modes remain supported. The
new mode is limited to one south-facing retaining wall and a single raised tier;
waterfronts, locked-regeneration and complete elevated perimeter art are not supported.
Legacy foliage scatter is deliberately withheld for the raised layout pending
height-aware Assetforge protection. This is not a finished-town generator.

Both organic modes accept `spaces`, e.g. `{district: "market", kind: "courtyard",
size: [6,6], feature: "reviewed_well", terrain: "cobble", solid_cells:
[[0,0],[1,0],[0,1],[1,1]]}`. A lot reserves the full prefab and a one-cell walking
ring before buildings are planned; an explicit lane connects it to the district.
`solid_cells` are authored collision replacements relative to the feature, not
inferred collision; every copied foreign scene trigger must be covered or the
planner refuses the feature. This does not port an event or establish donor
visual quality. The emitted `settlement_review.required_walk_cells` is checked
from the main entry, and any blocked/disconnected ring cell fails validation.
The optional Round 273 `terrain_review` contract passes through to Map Factory.
See `docs/round274-evidence/Terrace-Input.json` for a detached diagnostic with a
garden and well. The example deliberately fails perimeter and density checks.

### Reviewed outdoor furnishing (opt-in)

`assetforge.py discover-overlay MAP X Y` proposes a native upper-layer object rectangle by following visible indexed pixels across metatile boundaries. It is not approval; neighboring art can merge and disconnected fragments can be missed. Inspect the entire donor, including all upper layers. `assetforge.py review-outdoor PROP.json` records its visible upper-art coverage, original collision observations, explicit recipient solid/overhead footprint and digest. The review requires `source`, `origin`, `w`, `h`, `cells` (explicit solid art cells), `overhead` (remaining visible cells). After reviewing, pin the digest and acknowledged `edge_contacts` under `reviewed_outdoor`. Crops touching the donor map edge are refused.

Map Factory `furnish_outdoor` takes `rect` (ground-coordinate zone), `elevation` (even shape-table height), `count`, `props` (reviewed donor objects), optional `reserved`. It must follow all geometry operations. A complete placement requires flat unoccupied ground and a one-cell approach ring on that tier, plus an unobstructed projected upper-layer rectangle. It preserves recipient ground and shapes and changes behavior only at the explicit solid base. It rejects insufficient placement count rather than silently dropping objects. This is a conservative static planning contract; Forge QA explicitly requires native rendering/actor/route review. See `docs/round275-evidence/Fixture-Spec.json` for a reproducible detached two-tier example. This mode does not replace legacy indoor furnishing.

### Dunforge authored architecture (Round 276, diagnostic only)

`docs/round276-evidence/Architecture-Fixture.json` demonstrates the optional
`architecture` array, one plan per floor, currently with `puzzle:false` and
slice-wall libraries (not native hall doors). Each chamber has a unique `id`,
`role`, union of `rects`, and `anchor`; optional `points` reserve clue, reward
or encounter positions for later scene/quest/battle authoring. Links specify
`between` chamber IDs and their own corridor rectangles. Corridor footprints
must meet only their two endpoints and must not intersect or touch other
corridors. Nonfinal floors designate a `down` chamber. `closed` on a link is
an optional diagnostic cut (rectangle list), not an installed gate.

Dunforge validates the geometry, all planned interior cells, independent
bidirectional corridor travel, occupied actor approaches, and the distance
benefit and accessibility of individual and jointly closed shortcuts with
Map Factory and the existing terrain simulator. Forge QA rechecks the
contract against the rendered floor spec; a clean static review remains
`review-required`. The integration and combine tools refuse these diagnostic
plans. This mode does not automatically generate irregular shapes, furnish
chambers, install shortcut flags, or implement interest-point interactions;
those require reviewed Assetforge, Quest Factory, Eventforge and Battleforge
work. Legacy generated layouts and Move puzzle code retain their old mode.

### Hallbrush performance (Round 291)

The learned `Model` interns the four sampled artwork edges for every donor
cell. Non-native seam costs are cached by ordered artwork-edge IDs (maximum
65,536 entries per model); native coordinate adjacency is evaluated first and
never inferred from matching pixels. Treat learned artwork as immutable for
that model's lifetime. Each `draw` also reuses candidate rankings for identical
widest layout windows, scoped to that draw, and avoids evaluating replacement
blocks when no nonnegative seam cost could improve the current patch. The
candidate pool, rarity cost, iteration order, native adjacency bonus, pin
semantics and seam acceptance thresholds are unchanged. Pins are copied once
and never modified in the caller's dictionary.

For performance comparisons, use identical source revisions, donor maps,
plans, seeds, Python hash seeds and settings; compare selected source cells,
backoff levels and decoded render pixels, not just seam statistics. Report
cold model construction separately from drawing. This optimization does not
establish native gameplay or author acceptance.

### Composite resource contracts

A composite recipe may declare `resource_budget`, e.g.
`{"max_palette_rows":13,"max_tiles":900,"max_channel_error":0,"max_animation_frames":400}`.
Limits are optional individually, but at least one must be supplied. The builder refuses a candidate
before writing it if its selected limit is exceeded or source tile/palette references are unresolved.
Color error is maximum absolute RGB channel displacement after authored palette scaling; it is not a
perceptual or native lighting metric. The report counts free rows and writable slots inside allocated
rows; fixed imported rows are conservatively not counted as writable. Capacity does not guarantee that
an arbitrary new donor can fit. Environmentforge accepts the same contract in a landscape plan,
retains any stricter base requirements, and rejects failing seed attempts without exporting a recipe.
Forge Director checks that generation and fresh disk-build receipts preserve the declared limits.
These are static allocation checks, not native or artistic acceptance.

### Layered native perimeter (opt-in, flat organic settlements)

`layered_boundary` takes `profile` (`source`, `rect: [x,y,w,h]`, `north`, `south`, `repeat: [interior-column,interior-row]`, all relative to the source rect except its origin) and `reviewed_sha256` from `boundary_profile.review(profile)`. It repeats a reviewed horizontal column, the original corner strips, and a reviewed side row. The strips must have flat `MB_WALL` source records and visible, resolved upper-layer art with safe metadata. It supports a one-column side wall, north/south thicknesses, and declared side-edge exit triggers only; it is not a coastline, elevated terrain or arbitrary gate builder. Townforge's flat organic input accepts the same object without `op` and reserves the full thickness before generating lots. Forge QA checks surviving art and metadata; frame cells are excluded from interior density. This is a static donor contract, not semantic or native approval. See `docs/round307-evidence/Town-Input.json` and `Landscape-Spec.json` for detached diagnostics.

### Land-first settlement candidates (R562, Claude)

`python3 townforge.py settlement specs/settlements/eldermere_candidate.json --out /tmp/eldermere --best 12 --map`
selects a detached candidate using the land-first generator. Use `--seed N` for a specific site;
all candidates must pass movement and foreground-layer checks. Candidate output cannot target `games/`.
The exported map files, previews and plan are **static**, not a production registration or a native test.
The existing `town`, `preview`, `combine` and `tour` commands retain their existing behavior.
Existing-town replacement still requires an explicit mapping of stable scene/door/actor IDs, quest and
service preservation, legacy save migration and native reciprocal-route verification. Do not copy a
detached export directly into a production map. Streams/bridges, additional art kits and integration
remain open; the current Eldermere example has five doors, not the existing six interiors.
