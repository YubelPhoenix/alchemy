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

## Integration plan (see `specs/demo_plan.json`)

`owner`: explicit collaboration flag-range owner (`gpt` or `claude`) when integrating a quest.
`maps`: spec paths; `scenes`: a scene_gen config whose scenes may say `"map": "<spec id>"`; `quest`: a quest_gen
config (may name the new scenes' trigger tables, `s<Scene>Triggers`, actor 8 = the first actor). Scene coordinates are
pixels: cell centre = cell * 16 + 8. `build` prints `triggers` (door cells) to place entrances and paths.

## Adding a library

`view` a source, write rects into `prefabs/<name>.tsv` (`kind name source x y w h tags mask base note`), then
`prefabs <name> --sheet s.png` and look: left is what will be stamped, right its collision (green walk, red block,
purple trigger, yellow search spot, blue elevation). Terrains are best as several 1x1 samples of plain ground.

## Limits (now)

Generated ground is flat at height 0 (no cliffs or ledges generated; prefabs keep their own relief). Paths are plain
terrain fills (no edge autotiling yet). Terrains sample one source map. No overworld, no new graphics resources,
no puzzles beyond shared search spots. Scenes go into an existing overlay family through scene_gen.
