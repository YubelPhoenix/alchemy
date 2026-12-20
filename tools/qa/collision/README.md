# Ashfall collision toolkit (`tools/qa/collision`)

Extends the existing map tooling (`tools/qa/map_graphics`: `viewer.Project` artwork renderer + `terrain.py` native terrain model) — nothing is re-implemented. Dependencies: **Python 3.10+ and Pillow only** (the editor is a local browser page, so it works on Windows). The emulator tools additionally need the repo's runner (`tools/ashfall_devkit/runner`) and an mGBA build.
Every report states its **evidence level**: STATIC (host model) · EMULATOR (diagnostic start, ordinary key presses, live actor coordinates) · never "natural" unless the run began from a new game. A static pass is not gameplay approval; a timeout is not a pass.

```
python3 tools/qa/collision/ashcol.py <command> ...        (Windows: py -3 tools\qa\collision\ashcol.py ...  or double-click ashcol-editor.bat)
```
MAP = `alderwatch/exterior`, `alderwatch/inn`, … or the registry label `Field_Alderwatch_Exterior`.

| Need | Command |
|---|---|
| **Visual collision editor** (green walkable, red blocked, purple event, yellow special, blue elevation, grey outside; opacity + layer toggles; cell inspector; cell/brush + rectangle paint; undo/redo; staged edits; before/after dry-run; export) | `ashcol.py serve [MAP]` or `ashcol-editor.bat MAP` |
| Overlay PNG over the real artwork (optionally outline audit suspects) | `ashcol.py overlay MAP --out o.png --scale 3 --crop 20,14,32,26 --flag` |
| Artwork-vs-collision audit (ranked: confirmed > probable > heuristic) | `ashcol.py audit MAP --known known_defects.json --png a.png --json a.json [--strict-exit]` |
| Cell inspector (behavior, shape, native edges E/S/W/N) | `ashcol.py inspect MAP 26 18` |
| Collision-only edit (behavior/shape token only; art/palette bits untouched; journaled; atomic) | `ashcol.py edit MAP --set "26,18=walk" --set "24-26,5=block" [--apply] [--before-after pfx]` · `ashcol.py undo MAP` |
| Native reachability (entrances, exits/event cells, NPC interaction cells, scripted NPC waypoints, unreviewed open areas) | `ashcol.py reach MAP --config reach/exterior.json --png r.png --json r.json` |
| mGBA traversal (live coordinates, predicted vs observed, checkpointed, resumable, timeouts never pass) | `ashcol.py traverse --plan plans/alderwatch_well_east.json --rom out/tbs-en/tbs-en.gba [--resume] [--dry-run]` |
| Plan generators: audit triage / full edge sweep | `ashcol.py plan MAP --out p.json --scene SceneId_X [--min-class probable] \| --sweep x0,z0,x1,z1` |
| Native textbox previewer / linter (27 cols × 3 rows, glyph metrics from `text.tsv`, PNG preview) | `ashcol.py textbox --ctx 'MsgAlderwatch.*' [--ids 11970-11985] --png t.png [--strict]` |
| Permanent acceptance gate (independent statuses) | `ashcol.py accept --config accept_alderwatch.json --json gate.json` |
| Tests | `python3 tools/qa/collision/tests/test_collision.py` (also wired into `validate-ashfall-dev.yml`) |

Set `ASHFALL_ROOT` (or `--root`) if you run outside the checkout; `ASHFALL_MGBA` (AppImage root), `ASHFALL_ROM`, `ASHFALL_BASE_SAVE` for the emulator tools.

## Safety rules (enforced in code)
* Heuristics never edit maps. Only `edit`/the editor's Export write, and only the *behavior* (and optional *shape*) token of listed cells in `map.txt`; the commit verifies that every other token, the metatile plane and the packing-patch metadata are unchanged, writes via temp-file + `os.replace`, and journals to `out/collision_journal/<map>/` for `undo` (refuses if the file changed since).
* `known_defects.json`: a cell is **confirmed** only when an entry carries `evidence`. Everything else is *probable* or *heuristic*.
* Diagnostic starts (patched saves) are labelled as such in every report and can never satisfy `natural_traversal`.

## Workflow for a new map / new defect
1. `audit MAP --png a.png` → look at orange (probable) / yellow (heuristic) outlines.
2. `plan MAP --scene SceneId_X --out triage.json` → `traverse --plan triage.json` observes whether each suspect really blocks (status `observed`).
3. Fix in the editor (or `edit --apply`), add a `known_defects.json` entry with evidence and a `plans/*.json` regression probe (`expect: pass` before→after).
4. `accept --config …` must show no `failed`; `unverified` gates are open work, not approval.

## Known limits
* The movement model is terrain-only (pinned five-probe rule, cardinal edges). No actor-vs-actor/solid NPC collision, jumping, event-driven map changes — use `dynamic_blocked` in the reach config for known dynamic obstacles; the emulator wins any disagreement (`model_agrees:false` is reported and coloured magenta).
* Artwork heuristics (H1–H7) are statistical; expect false positives (trees/walls that reuse ground-like tiles). They rank candidates; they do not decide.
* The traversal walker is the runner's greedy key walker: if it cannot position at a probe's start cell the probe stays `unverified` (never silently passes).
* Emulator tools run where the runner runs (Linux + X11 mGBA AppImage); static tools run anywhere Python+Pillow do.

## Pass 276 evidence hardening
Explicit diagonal probes (NE/NW/SE/SW) use simultaneous D-pad key events. Cardinal reachability remains a separate static model. The textbox strict gate rejects empty selections.
Traversal reports preserve unrounded native actor coordinates for cell classification. A stationary source cell after repeated input is necessary to infer blocking; overshoot, active dialogue or uncertain movement is unverified. Resume is restricted to the same plan, map source, ROM, ELF and fixture hashes. `accept --rom ROM --elf ELF` can validate a configured `traversal_reports`/`traversal_plans` pair against the exact candidate and its probe inventory. The resulting `diagnostic_regression` status describes only those probes; comprehensive emulator and natural traversal acceptance remain unimplemented and cannot be granted by this report.

## Pass 277 doorway and interaction diagnostics
`python tools/qa/collision/doorways.py --out DIR` generates seven source-derived round-trip scenarios, one per Alderwatch interior. Both actual scene transitions, the native spawn/return coordinates, dialogue/control state, and a valid non-event departure direction are asserted. Each scenario begins from an independent diagnostic exterior fixture, not a continuous trip from the gate. Run the generated JSON with `tools/ashfall_devkit/runner/ashfall_runner.py` and matched ROM/ELF/AppImage/save arguments. Preserve failed attempts and the matching plan revision.

`python tools/qa/collision/npc_inventory.py --out npc.json` identifies talkable actors by native trigger IDs (excluding the story-only Aja actor) and proposes terrain-reachable approach positions. Occupied actor start/waypoint cells are excluded; dynamic collision and actual talk are still unverified. The runner supports a `talk_actor` condition, read from `FieldWork.talk` during the native request. An open textbox alone does not establish that the intended NPC was contacted.

Set `"navigation":"terrain-route"` in a traversal plan to use strict cardinal host-model routes between probes, avoiding event cells. The route is compressed into turn/end waypoints; every waypoint must be reached through ordinary keys. NPC motion and engine sliding can still prevent arrival. Positioning and movement share the per-probe deadline; each checkpoint records incomplete coverage atomically. No host route or diagnostic result approves natural progression.

## Pass 281 dialogue presentation
`python tools/qa/collision/dialogue_audit.py --json dialogue-review.json` inventories the entire English catalogue without rewriting it. Plain messages ending in standard end controls receive per-page glyph-width, native window-width, and word-spacing checks; special-control entries and entries without standard end controls are counted separately for contextual review. `--spacing-policy legacy` models the previous renderer; `capped` models the Pass 281 English word-spacing correction. The preview is schematic, not a native screen capture. A character/pixel budget finding is a project-policy finding, not necessarily native clipping.

The textbox strict command returns 1 for hard rule violations or an empty selection and 2 for open presentation review or pages without a plain-prose model. The acceptance gate treats 2 as unverified. For native acceptance, capture each relevant page after text finishes printing, including the final line, then verify the entire dialogue advances and closes. Test portraits, dynamic names, special controls, Mind Read, shop prompts and battle messages in their actual contexts. Never use a successful interaction or a static layout report as complete visual approval. Preserve dialogue wording, IDs, control semantics, and intentionally authored pauses; do not mass-rewrite the catalogue.

## Detached design gate (Pass 325)
Run `python tools/qa/collision/detached.py GRID.json --entrance 'entrance objective' --json report.json` after every detached layout edit. The packed ground behavior must match the design mask; all open cells and declared approaches must be cardinally reachable. The conservative diagonal model disallows cutting blocked corners, and lists tight diagonal candidates and open perimeter cells for review. It does not infer actual engine collision, dynamic actors, or exits; native registration still requires ordinary controller probes and reciprocal entrance/exit tests. Never turn decorative heuristics into native collision edits automatically. Unit tests: `python tools/qa/collision/tests/test_detached.py`.

### Approach-based triage (Round 269)
`ashcol.py plan MAP --scene SCENE --min-class heuristic --max 1000 --all-approaches --out PLAN.json` keeps each candidate's available cardinal and diagonal approaches and explicitly records candidates with no anchor. `traverse` runs the plan with its normal exact-build diagnostic identity. `ashcol.py reconcile MAP --plan PLAN.json --report traverse_report.json --rom ROM --elf ELF --save ORIGINAL_SAVE --json REVIEW.json` refuses stale plan, grid, ROM, ELF or fixture hashes and mismatched probe metadata. It groups observations by target (entered/blocked/mixed/unverified), shows complete or partial directional coverage and model disagreements, and retains independent review for every cell. Static or inconclusive evidence does not clear a finding; native movement alone cannot establish whether the artwork is correct. Plan cap is still a selection limit, not a count of the entire audit.

### R282 movement guards

`ashcol.py traverse --backend headless --plan PLAN --rom ROM --elf ELF --out DIR` uses the existing Campaignforge core backend (set `ASHFALL_BASE_SAVE` and, if needed, `ASHFALL_MGBA_HOST`). Qt remains the default. Traversal is layer-0, diagnostic only. Optional per-probe `monitor_actors: [8, 9]`, `actor_clearance_px: 16` and `target_y_range: [0, 0]` declare monitored native actor IDs, a conservative X/Z interference radius and the allowed destination height. These are authored diagnostic contracts, not derived hitbox geometry. Samples retain live X/Y/Z, scene, facing and dialogue/event state; interrupted or invalid actor movement and possible monitored actor interference remain inconclusive. A stable stop requires stable height too. An entered cell at the wrong declared height fails. Decisive new probes require a captured screenshot with file hash; the acceptance gate checks that hash if present. Historical reports are not rewritten. Dynamic actor coverage is not automatic and geometry, terrain, rendering and natural progression remain independent gates.

## Source-bound entry-state traversal (Gaol detention)

The optional plan field `"entry_state": "gaol-detention-entry"` models the actual GaolDetention entry restore. It parses the native copy rectangles from gaol_detention.inc and requires the exact restore order in gaol.c. The latch, rescue, and battle-pending flags must be explicitly set/cleared in the diagnostic start; pending must be cleared. It applies full packed cell copies to the in-memory model only, including behavior and shape. No game source or save is changed by this model. The native runner still handles controller motion; live scene/flags are checked before/after positioning and probes. A changed state is not a passing probe. Source hashes, flag state, and copy rectangles enter the report/resume identity. Other maps retain their previous behavior. This is not a general live event simulator or natural progression certificate.

Regression plans: `plans/gaol_detention_rescue_open.json`, `plans/gaol_detention_rescue_closed_north.json`, `plans/gaol_detention_rescue_closed_south.json`. Run with a matched ROM and ELF, diagnostic base save and headless mGBA, for example:

```sh
python tools/qa/collision/ashcol.py traverse --plan tools/qa/collision/plans/gaol_detention_rescue_open.json --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --out /tmp/gaol-open
```

Host tests: `python tools/qa/collision/tests/test_entry_state.py`. The profile fails closed on unknown restore code, unsupported map/scene, ambiguous flags, or invalid copy rectangles. It does not remove existing terrain barriers, account for dynamic actors, or authorize production content acceptance.
