# Pass 373: headless emulator, Aja capture, map repair

Branch `dev/pass-373-aja-motion` (contains all of `dev/pass-372-map-factory`). Nothing on `main`.

## Done

**Headless emulator** (`tools/ashfall_devkit/runner/headless/`): mGBA 0.10.5's core (libmgba) driven over
stdin by `mgba_host.c`; `make -C tools/ashfall_devkit/runner/headless` builds it (needs git, cmake, zlib,
libpng). `ashfall_runner.py --backend headless` runs any scenario unchanged, in game time (waits and holds
become frames at 60 fps), parallel-safe, no display or ports. Qt stays the default.
CI evidence (map-factory-verify on `d5c720a0`): fab-demo-roundtrip x3 in parallel headless: 3 s, all
passed; Qt x1: 90 s. `test_headless.py` 7/7 on a hand-assembled ROM.

**Battle motion capture** (`tools/qa/battle_motion_capture.py --backend headless`): one core frame per step,
Defend reached by the command name box (rows vary: Summon only with a Djinni on standby; rows remember their
last choice), stalled messages answered. Battle-motion CI now ~10 min instead of ~1 h 45 min and records
attacks (7 of 8 rounds on `f5aa6188`).

**Map repair** (`tools/qa/map_graphics/map_repair.py`): proposes the missing partner of two-part objects
from learned neighbour rules; metatile only, collision never; high/probable/review; `--protect`; explicit
ids; journaled undo; per-proposal before/after sheets. `test_map_repair.py` passes (knocked-out part in
Northroad Refuge found at high confidence and restored exactly). On current custom maps: 0 high,
16 probable (inspected ones are false positives), 4 review. Alderwatch cannot be judged statistically
(each picture appears once).

**Ossuary graphics** (`dac86420`): nothing was missing. `map_editor_ossuaryvault` embeds its own tiles_c
and borrows palette 45 and Set58 sheets A/B/D through its gMaps row (renders cleanly). The graphics guard
now requires exactly the sheets a map embeds; a stray sheet PNG still requires all four. 42 maps, 0 errors.

**Workspace checkpoints** (`tools/qa/workspace_checkpoint.py`, `caad61f6`): `create [--note] [--push]`
snapshots the working tree into a git commit without touching the checkout (manifest: branch, base, unpushed
commits, remote/evidence tips, tools, ROM hashes, next step); pushed to `checkpoint/<branch>`, only new
objects upload. `restore checkpoint/<branch> --fetch` in a fresh clone; `verify`. ROMs, saves, ELFs,
credentials and ignored files are never captured. Live checkpoint: `checkpoint/dev/pass-373-aja-motion`.

**Map expansion** (`tools/ashfall_devkit/map_factory/expand.py`, `d32bc7b4`): `plan|apply|undo` places a
same-map rectangle or a prefab into void cells; bounds never move. Refuses on non-void targets, scene
entrances/actors/waypoints/treasure/script cells in the target (tables found via dispatch; unreadable
tables refuse), fff placeholders, packing patches, new floor touching old floor, trigger collisions. Scene
rows are suggested, not written. Dry run on Kalay Survey Excavation only.

**Map Factory**: blend layers composited in all previews (`73b23a7b`); autotile library kind + `patch` op
for shapes with native borders (`244534d9`; no Vale sample yet: Vale has no clean bordered dirt patch).

## Aja: measured, not fixed

From `evidence/dev/pass-373-aja-motion`:
- No overshoot: stops at 0.715-0.75 of the way, 40-49 px short (Heart: 0.75).
- Approach differs from Heart: Heart arrives in 1 frame; Aja walks ~43-46 frames for most skills.
- Party sprite frames missing during some attacks (Brute Force: Ivan, 1137 frames).
- Return not yet measurable: the capture window ends while the damage message still waits for A, so
  neither Aja nor Heart is seen returning; the "back on her spot" check fails for both.

Next: keep stepping (answering A) after the hit until the enemy is back on its anchor or the next menu
opens; then change Aja's approach in `games/tbs/src/battle/battle/motion.c` toward Heart's and compare
captures. Approved sprites untouched.

## Known CI failures (not from this pass)

- Battle motion `aja-baseline-main`: main plus the diagnostic hooks does not compile (battle.o).
- validate-ashfall-dev: `map_editor_ossuaryvault` lacks palette/tiles PNGs (same on the base branch).
