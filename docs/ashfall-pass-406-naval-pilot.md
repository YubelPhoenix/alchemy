# Pass 406 — bounded native naval pilot

Base: Pass 405 `507a82208a` (integrated Pass 404 `902645ff31`). Experimental branch only. No campaign unlock or changes to other workstreams.

## Reference and implementation
- TLA reference assembly: `recon/tla/raw/overlays/resource_64b_overlay.s`. Boarding checks ownership/proximity, sets render and ownership state, moves the leader toward the ship, and waits. Landing probes a point ahead and its surroundings, checks collision, updates parked coordinates and restores control. Some called helpers remain opaque. Do not copy opcode numbers across engines.
- Native TBS ship asset 161; diagnostic mode 3. Fixed east Kalay coast land (5352,2222), water (5376,2222). A boards within 2 pixels of land point, A disembarks within 4 pixels of water point; land and water clearance checked. Bounds x5300..5416/z2212..2304. 25-point hull check; no debug collision bypass. Allocate replacement sprite before release, restore Isaac metadata on land. No change of party identity. Direct symmetric 8-way fixed-point steps, no acceleration or camera-yaw implementation.
- Both walking and world contact handling suppressed afloat. Menus/save intentionally blocked, no acquisition flag, no parked ship persistence. Transitions instantaneous. No natural campaign entry, other landing sites, hardware or independent emulator acceptance.
- Default macro `ASHFALL_NAVAL_PILOT` is 0; never distribute opt-in build as a campaign ROM.

## Evidence
- Baseline ROM SHA256: `6c74537ed59f8090f12675ed6d9ddf26b3d0eb06818b2ad3d53b08558d97de86`.
- Native collision readback: 2304 samples, zero mismatches, including overlapping layers. Diagnostic starting save, read-only loaded collision buffers.
- Host regression: 7/7 tests (`PYTHONPATH=tools/ashfall_devkit/runner python -m unittest tools.ashfall_devkit.runner.test_naval_terrain tools.qa.test_pass405_naval_reference -v`).
- Initial expanded pilot failed return through narrow channel after opposing diagonal steps; native trigonometry rounding left a two-Q16-unit offset. Replaced with exactly symmetric step table. Failure report retained.
- Final opt-in SHA256 `4629f840824e9875696f1852ed56ef6add70239b4110ecd1d319b4b672b34938`. 24 observations passed: board, shore block, south/west, menu block, away landing block, all eight direction legs, return, land, three additional board/land cycles, walking. Diagnostic starting save, ordinary key inputs, read-only bus. Screenshot evidence and JSON in separate evidence zip.
- World overlay 29,736/32,768 bytes (3,032 free; baseline 3,056 free). Battle overlay 812 bytes free, unchanged.

## Reproduction
Build normally with restored compiler/toolchain using existing build-local.sh. For isolated pilot only, temporarily change the macro to 1 in `games/tbs/include/ashfall_naval_pilot.h`, rebuild, and run:

```
ASHFALL_MGBA_HOST=/path/to/mgba_host python tools/ashfall_devkit/runner/naval_pilot_readback.py --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --base-save /path/to/compatible.sav --out /path/to/new-evidence-dir
```

Run `naval_readback.py` with the same arguments on default baseline to reproduce collision sample. Restore macro to 0 and rebuild before committing or distributing. Do not distribute diagnostic save, ROM or ELF.

## Next
Native boarding/landing animation, parked ship rendering, allocation failure handling, save ownership and reconstruction, menu and reload acceptance, camera/movement polish, trigger regression and multiple natural landing points before adding original islands. Keep Kalay–Tolbi voyage and mandatory campaign unchanged.
