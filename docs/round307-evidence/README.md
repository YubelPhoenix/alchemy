# R307 — complete layered boundary and static simulation optimization

Tool-only round; frozen `games` tree `6035e1b89aa7836903e2976dcd7ac11c5a0f9f29`. Base R306 `df03f98d1c`. No gameplay installation, native movement, author acceptance or main merge.

## Reproduction
From repo root, the checked-in Town-Input.json contains the exact new frame profile and reviewed native strips; `Benchmark-Spec.json` is Townforge seed 300 at 36x36. `Landscape-Plan.json` references that recipe by its SHA-256. `Landscape-Spec.json` is Environmentforge seed 305's generated output. `Landscape-Review.json` includes the actual generation/placement and parity contract.

```
python -m pytest -q tools/ashfall_devkit/map_factory/test_layered_boundary.py tools/ashfall_devkit/map_factory/test_shoreline_clusters.py tools/ashfall_devkit/map_factory/test_projected_footprint.py tools/ashfall_devkit/map_factory/test_terrain_contract.py tools/qa/collision/tests/test_collision.py tools/ashfall_devkit/test_environment_landscape.py tools/ashfall_devkit/test_visualforge.py
python tools/ashfall_devkit/map_factory/mapfab.py build docs/round307-evidence/Landscape-Spec.json --out /tmp/r307-build --preview /tmp/r307-preview.png --provenance /tmp/r307-prov
python tools/ashfall_devkit/map_factory/mapfab.py check docs/round307-evidence/Landscape-Spec.json --out /tmp/r307-build
```
The last command is a known failure reproduced on the actual disk output: exact_palette_trial requires a fresh collector and refuses existing fixed rows. Do not remove the refusal without validating deterministic placement and preservation of existing palette/tiles and locked art. Fresh build and preview pixel parity did pass; check did not.

Actual static diagnostic results:
- 36x32 failed 12 seeds with required full boundary margin; 36x36 seed 300 fit all 7 buildings, 4 NPC anchors, 3 original landscaping lots, 52 communal walking cells. No counts or density thresholds relaxed. Complete 3-row north/south native Alderwatch timber frame, one-column side walls, one declared side exit, 275 solid cells. Frame fingerprint covers actual strips, exact source data and upper artwork. Forge QA frame undamaged and water edge count 0. No geography change.
- Environmentforge added 8 reviewed objects, 828 -> 820 reachable cells, all 1296 height records and ground pixels preserved, zero unplanned upper artwork changes. Final 13/14 palette rows, 362/1024 tiles, max channel error 0. Density 14.5% < 20%; largest open square 8, 48 unresolved prefab-owned cells, zero isolated non-prefab cells. Ashcol 64 static candidates, 366 planned cardinal/diagonal approaches (not run natively), zero unplanned. No automatic visual approval.
- Visualforge: same crop before/after furnishing (full 3-row border excluded): 109 -> 56 low-variety windows of 780, dominant tile 22.16% -> 21.08%; Alderwatch comparable full-border-excluded crop 0/930 and 8.57%. R306 one-cell excluded crop 40/780 and 20.39%; differing boundary/crop/layout, not direct same-map improvement. The new fixture remains visually too sparse. Ambiguous new native large tree donors were not used.
- Profiling R306 fresh Builder on pre-change tool source 93.54 s, after direct height query 14.63 s under cProfile, 6.39x for individual local profiled runs (not controlled means). Most baseline time was in terrain.point generating diagnostic probes for a scalar height read. Direct height query uses same cell/shape/height computation and fallback. Test suite compares ground heights and 36 cardinal native-source model walks against legacy diagnostic query on three real maps. R306 render exactly matches archived PNG pixels; full QA completed, 64 directional shore cells undamaged, 63 abrupt remaining water edges. No native emulator test.
- Final focused test receipt 105 passed, 3130 existing Pillow deprecation warnings. Initial test failure was an incorrectly selected valid wall donor; fixed rejection fixture to use the actual south gate. Full CI outstanding.

Next: integrated dungeon benchmark and deterministic fixed-palette replay repair, before final integration gates. Content freeze continues.
