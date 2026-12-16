# The forges: status and handoff (Dec 8)

Branch `claude/forges-start`, cut from `claude/aqueduct-gallery` (16f4c1cd3c). It adds only tools, tests and this
document. Nothing under `games/` changes, no ROM is built, and nothing here has native acceptance. Main is not
touched. The 62 assignments and all earlier evidence stand.

Rule for every forge: a forge **proposes**. It writes maps, C snippets or JSON for a person to review. A result
counts only after a native run with ROM/ELF hashes recorded, and only Raven accepts content. Dialogue is Raven's:
no forge writes new lines on its own.

| Forge | What it makes | State | Owner of next step |
|---|---|---|---|
| Worldforge | continents: terrain, rivers, coasts, passes, encounters | candidates frozen at d831b98306; beaches WIP | Claude, with Ayre/GPT on ships |
| Dunforge | dungeon floors from native art (hall brush), mechanism states | all three styles pass | Claude |
| Townforge | towns: terraces, houses, harbours | two-level terraces; animated water on mixed tilesets | Claude |
| Assetforge | props in rooms | **new, slice 1** | open |
| Battleforge | enemies, formations, zones | **new, slice 1** | open; needs GPT's simulator |
| Eventforge | cutscenes and scripted events | **new, slice 1** | open |

## Worldforge (`tools/ashfall_devkit/worldforge/`)
Done: Namaris and Varethia candidates (Angara native quilting, repair, passes, coast, shelf, detail, neutral
encounters). Ayre asked to keep both exactly as of d831b98306; Varethia's river mouths and island stay unchanged.

Left:
1. Namaris beaches to Ayre's standard: usable beaches, connected approaches, boarding and landing both ways,
   the ship staying where it was moored, native checks. WIP on `claude/worldforge-beaches` (a2683ff9e4,
   static mirror of `NavalPilot_BeachLane`). Overlaps GPT's maritime tools: agree the split with Ayre first.

## Dunforge (`map_factory/dunforge.py`, `hallbrush.py`, `statepack.py`)
Done: floor plans; hall brush learning native pictures by walk layout; collision exact to the plan (validated);
mechanism states packed into GaolStrip tables and replayed exactly (statepack); Sunken Aqueduct gallery in game.

`python3 hallbrush.py validate STYLE`: seams must stay under 10 % (the native maps' own 90th percentile).

| Style | Seams before | Seams now (Dec 8, 5 seeds) | Result |
|---|---|---|---|
| Sol Sanctum | 4.1–6.0 % | 1.2–2.0 % | pass |
| Mercury Lighthouse | 5.9–8.7 % | 1.3–2.2 % | pass |
| Altin Mines | 12.2–15.4 % | 7.9–9.7 % | **pass** |

All plans: 0 cells off the plan, 0 unreached, no warnings.

What changed in `hallbrush.py`:
- **Wider candidates** (`EXTRA_LEVELS`): a cell is also offered the next narrower layout windows, weighted down.
- **Native continuation** (`_continue`): a cell may take the picture that follows a neighbour's in the source
  map, when its 3x3 layout matches the plan.
- **Native blocks** (`_blocks`): 3x3 and 2x2 patches swapped for native blocks with the same layouts.
- **Altin set-pieces** (`MINE_MAPS`): woodwork (rails, ladders, crates, beams) and lamp light are kept out of
  brush pictures. They had been spread over floors as if they were ground.

Altin note: the metric is strict on Altin because its source maps are mostly black outside. On drawn joins
alone, the native maps exceed the threshold 30 % (floor) and 40 % (wall) of the time; the brush now does
better than that. Left by eye: a few rail posts and dark notches along south walls, and stray corner pieces
(hand touch-up).

Rebuilding: the Aqueduct gallery output committed earlier is unchanged; rebuilding it with this brush would
redraw its pictures (same collision and states), so do so only deliberately.

Doorways (Dec 8): `hallbrush.doorways(model)` finds native north-wall doorways in a style's own maps: stair
arches, gates and mine-shaft frames, with a lintel at least 3 cells tall. The counts are Sol Sanctum 4, Altin 6
and Mercury 21. Mercury's list may include event spots shaped like doors: look before relying on a piece.
`op_hall` takes `"doors": [{"exit": id, "piece": n}]`. Each door is pinned whole into a north wall above plan
floor, and a second door goes far from the first. The door cells carry the exit id and are reserved;
`b.hall[...]['doors']` gives each door's cells and the pixel where the party arrives. Static checks pass in all
three styles: 0 off-plan, 0 unreached. Test: `test_native_doorways_become_exits`.

Multi-floor (Dec 8): hall dungeons in `dunforge.py` use native doorways unless the dungeon's `hall` block sets
`"stairs": false`:
- Floors after the first are entered through a doorway (exit 1) in the entry room's north wall.
- Every floor but the last is left through a doorway (exit 2) in the way-down room.
- The first floor keeps its way in from the south edge.
- Entrances are the cells below the doors, facing south, so the scene tables link both ways.

`specs/dungeon_sanctum_demo.json`: report passed with no problems.

Ladders (Dec 8, experimental, off by default): `doorways(model, ladders=True)` and the op_hall option
`"ladders": true|"only"` also take an exit one cell wide and two tall set in a north wall. In Altin this finds
one piece only (map_083 at 8,4), and it is a two-row mine doorway, not a ladder. Placed, it draws its posts
without the lintel. **Not usable yet.** Altin's real ladders climb cliff faces between heights, which is the
terrace climb (`op_terrace` ladders, MB_CLIMB), not a wall exit. Next: harvest those ladders as terrace-climb
pieces.

Not yet: native runs.

Mechanisms (Dec 8, `map_factory/mechanism.py`): the Aqueduct's switch pattern, written once. A step is a trigger
cell, the steps it needs, the strip it applies, its flag and its messages. `check` refuses circles, unknown
steps, unwritten messages and undefined flags. `c` writes the step events, trigger rows and the re-apply on
scene entry, so a saved game reloads the room as left. `solve` writes the puzzles block for `quest/solve.py`.
`specs/aqueduct/gallery_mechanism.json` and `regulator_mechanism.json` regenerate the logic gaol.c has by hand.
4 tests. Native mechanisms (Move/Pound pillars, Frost, Growth) are still per-puzzle scene code, as in
`dunforge.py`'s Move puzzle.

Left: 1. ~~Altin seams~~ done. 2. ~~Doorways and multi-floor stairs~~ done; ladders experimental (see above). 3. ~~Switch/gauge/wheel
mechanisms~~ done (mechanism.py); native Psynergy puzzles per design. 3b. Set-pieces and puzzles (switch, wheel, gauge,
push block) placed as pinned native pieces with their states through statepack. 4. Props (Assetforge).

## Townforge (`map_factory/townforge.py`)
Done: north/south terraces that climb in game (32 px), walls blocking off-stair edges, terrace doors (CI run
47612476003 as reported in Pass 435).

Dec 8 review of the open items:
- **Two levels: done.** Set `"terrace": {"levels": 2, "lower": 4}`. The middle band stands `lower` above the
  harbor, behind its own retaining wall with stairs at the cross streets, and the north band stands `height`
  above that. In the 48x58 demo, all 7 entrances are reached across both stairs.
  Test: `test_two_levels_step_up_from_the_harbor`.
- **Water animation on mixed tilesets: already done Dec 5** (`2446a71e61`, `composite.anim_script`, tested). The
  README line saying it did not run was stale and is corrected.
- **East/west terraces: in the op, not the generator.** `op_terrace` supports `side: east|west` with stairs
  (SLOPE_X) and ladders (`test_elevation.py`). The town layout still raises bands north to south only; an east or
  west district needs a layout change.
- **Props and chests:** through Assetforge (below).

## Assetforge (`map_factory/assetforge.py`), new
Slice 1:
- `harvest MAP...` finds prop candidates: islands of blocked cells inside native rooms (by the game's movement
  model) with floor all round, plus the top a tall object draws over the floor north of it. `--sheet` makes a
  contact sheet, `--tsv` library lines.
- `furnish()` places props on a built hall. Each prop sits on open floor with a ring of floor round it. Reserved
  cells are never covered. Before each placement, the remaining floor must still be one connected region.
- `library_props(style)` uses the props a person approved, as `prefab` lines tagged `prop` in
  `prefabs/<style>.tsv`.

Evidence (static): Mercury, seeds 0 and 1, 6 props placed each, 0 cells reached off the floor, 0 floor cells
unreached (`hallbrush.contained`). 4 unit tests.

Honest limits:
- The island rule finds **candidates, not props**. In Altin and Mercury it also returns blocked rail pieces,
  wall stubs and water ornaments. Sol Sanctum yields none, because its rooms have no free-standing objects.
  A person must review the sheet and copy the real props into the library.
- The placed Mercury candidates read as plain blocks; they are not yet good decoration.

Curated Dec 8, by eye from each style's contact sheet:
- `mercury_lighthouse`: 4 props (stone ornaments, a block) of 17 candidates.
- `altin_mines`: 9 boulders of 100 candidates.
- `sol_sanctum`: none, because its rooms have no free-standing objects; its decoration is built into the walls.

`furnish` uses the curated props by default. Mercury seed 1: 7 props placed, 0 off the floor, 0 unreached.

Chests (Dec 8):
- A spec takes `"chests": [{"at": [x, y], "id": 100..239}]`. mapfab sets the cell's trigger subject and writes
  `treasure_spot` lines into the map's marker list; that is what `Field_PlaceTreasureSpots` reads to place the
  chest sprite.
- `chest_sites` puts chests against a north wall, never where they would cut the floor in two.
- `chest_c` writes the `flags.h` defines from free flags in Claude's range (0xd00–0xebf) and the scene's
  `EXAMINE_CHEST` rows. It insists on one item per chest, because contents are a design choice.
- Mercury seed 1: 2 chests, 0 cells cut off by them.
- Not compiled natively yet.

Next:
1. ~~Curate prop libraries per style~~ done for the three dungeon styles; towns next.
2. Wall-mounted props (torches, banners, alcove statues against a north wall).
3. Walk-over decals.
4. ~~Chests~~ done (static); tie them into Quest Factory.
5. Measure seams round placed props.

## Battleforge (`tools/ashfall_devkit/battleforge/`), new
Slice 1 reads the game's own C: `enemies.c` (183 rows; rows 0–163 vanilla, the sentinel row left out),
`formations.c` (412) and `encounter_zones.c` (124).

| Command | What it does |
|---|---|
| `allocate` | Lists Ashfall formations and enemy rows and the next free ids (formation 412, enemy row 183). Checks claims, slot limits and member rows. **0 problems today.** |
| `curve` | Native stat growth fitted over 151 vanilla regular enemies. |
| `propose BASE LEVEL --role regular\|elite\|boss` | A new enemy row scaled along that curve from a native one, as C. |
| `formation` | Writes a formation as C. Refuses more than 6 enemies or 5 kinds. |
| `estimate ROW --party FIXTURE.json` | Rounds to fell an enemy and the share of party HP it takes a round, from plain attacks only. |

6 unit tests.

Honest limits:
- `estimate` is a rough first look, not balance. It leaves out Psynergy, Djinn, elements and AI.
- Party fixtures must come from a native readback (GPT's `runner/battle_readback.py`).
- Fights are accepted only through GPT's combat simulator (calibrated against mGBA) and a native battle.
- Vanilla enemy names are only partly known (`enemy_ids.h` names about 70).

Next:
1. A post-Hydros party fixture from a native readback.
2. Connect `estimate` to GPT's simulator.
3. Zone generation within the claimed formation ranges.
4. Aqueduct guardian candidates to show Raven: hydraulics-themed and fair for the post-Hydros four.
5. TLA's multi-action AI and boss scripts as references (upstream pin, see upstream-reference.md).

## Eventforge (`tools/ashfall_devkit/scene/eventforge.py`), new
Slice 1 turns a beat list (JSON) into one event function in the game's event layer: wait, say, face (direction
or toward an actor), emote, walk, animation, jump, song, camera pan and camera back. Events are always wrapped
in `Event_Start` and `Event_End`; the game's `Event_End` gives control back and returns the camera to the leader.
An optional flag makes an event run once.

`check` fails closed:
- every actor a beat uses must be declared
- facings, emotes and animations are read from the game's headers
- messages must exist in `text/en.po`, so dialogue stays Raven's
- flags must exist in `flags.h`
- walk targets must be on walkable cells of the given map (QA collision model)

It also prints a beat sheet with estimated timing. Example: `scene/examples/eventforge_gallery_demo.json`
(existing messages only, not wired into any scene). 8 unit tests.

Honest limits:
- Generated C is **not yet compiled in the game**. The calls and argument shapes match existing scenes, but
  the first use must build and run natively.
- Added Dec 8: yes/no branches (`ask` with `yes`/`no` beat lists, nested up to 3) and parallel walks
  (`together`). Not covered yet: screen transitions, starting battles,
  NPC positions before the event.

Next:
1. Compile and run the demo in a scene.
2. ~~Branches~~ and ~~simultaneous movement~~ done (Dec 8).
3. Feed generated events through `scene_gen.py` so new scenes get them.

## Tests
```
python3 -m pytest -q tools/ashfall_devkit/battleforge/test_battleforge.py \
  tools/ashfall_devkit/scene/test_eventforge.py tools/ashfall_devkit/map_factory/test_assetforge.py
```
15 passed (Dec 8).
