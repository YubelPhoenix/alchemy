# Ashfall — Pass 459 · Round 268 toolchain repairs

Base: `c22cd4ba3b` (R267). Author explicitly authorized upgrades to every tool. Work on `gpt/round268-toolchain-review`, no main merge/push, no edits under `games/`, no tracker status changes. Existing coordination and reserved gameplay areas remain protected. This is the first toolchain repair batch, not a complete rewrite of all forges.

## Implemented and verified

- Map Factory: opt-in strict enclosed-settlement contract. Single main gate BFS, every door return and actor anchor must be reachable and standable, perimeter openings must be explicitly declared and mapped to the stated trigger. Separate composition review thresholds for excessive clear spans and aligned fronts. Existing state-dependent legacy specs retain multi-start behavior. Synthetic fixture regression demonstrates old false pass versus new failure on a disconnected settlement.
- Forge QA: exposes detailed settlement reachability and composition reports, validates starting and return anchors, uses declared main entry. Townforge: skip invalid harbor NPC placement for inland settlements (boardwalk row is outside the map). No claim of organic district generator completed.
- Assetforge: reject duplicate, overlapping or out-of-rectangle footprint cells before placement; optional reviewed upper-layer art coverage and exact native collision/overhead check. This validates an authored donor contract; automated whole-object segmentation and pixel contamination detection remain future work.
- GS Map Editor: candidate patch to opt in to preserving explicit block indices while retaining still-valid existing placeholders. Reproduced R267 exact 128×128 grid import: all 16,384 records compiled byte-identically, 0 differing bytes versus 14 before. Compiled grid SHA256 `efed87b718bb7ca76b346445a46b0e31c2379037095d3936b04bc8ad4dba1e5a`. Legacy default unchanged. Patch against previously adapted v0.7.1, not upstream release. No composite source registration or fresh ROM.
- Campaignforge evidence register: standalone existing saves no longer classified as natural; reject diagnostic markers; chain index rechecks archived live segment report hashes, build/scenario and reported save lineage. Resumed or incomplete archives require independent review. This is a conservative evidence classification, not a substitute for native save verification or author approval.

## Actual map reproduction

`python tools/ashfall_devkit/map_factory/mapfab.py check docs/round268-toolchain/capital-review.json --out /tmp/r267-final/map`

Expected exit 1. Old R267 contract passed. Strict contract reports 898 reachable cells, all nine door returns and all intended edge exits reachable, one invalid actor anchor (15,26); no undeclared open edges. Composition review flags three aligned fronts and largest non-wall square 8 against threshold 5 (different metric from R267's art/ownership-based 6). No source installation. Preserve these negative findings.

## Tests

`python -m pytest -q tools/ashfall_devkit/runner/test_evidence_register.py tools/ashfall_devkit/map_factory/test_settlement_review.py tools/ashfall_devkit/map_factory/test_assetforge.py` — 17 passed.

`python -m pytest -q tools/ashfall_devkit/map_factory/test_forge.py -k 'test_seed_changes_layout or test_variety_and_qa or test_village_and_stucco_towns_generate_and_pass_qa'` — 3 passed, 12 deselected, existing Pillow deprecation warning.

Editor actual detached compiler test: `python docs/round268-toolchain/editor_check.py <patched editor root> <R267 map directory> <staging directory>` — exact grid parity, report included. Apply the patch atop the existing legacy adapter; no upstream integration or full editor suite claim.

## Remaining staged upgrades

- Townforge: authored neighborhood blocks, irregular streets, functional lots, elevation variety; validate against accepted Alderwatch reference without rewriting it.
- Map Factory / editor: integrated resource registration, safe palette isolation, terrain donor seams, visual/layer coverage, all legacy exceptions. Assetforge: complete-object donor detection, priority and adjacent contamination review. Ashcol: classify with native cardinal/diagonal probes and retain unresolved cases; avoid auto-repair based on heuristic findings.
- Dunforge: room purpose, loops/shortcuts, distinct landmarks, puzzle-state progression, native geometry.
- Eventforge: visible actors, camera/textbox occlusion and route/footprint checks; coordinate Claude's cinematic B/C work.
- Quest Factory: clue discoverability, wrong-order feedback, recovery, inventory and persistent outcomes. Battleforge: representative progression parties, meaningful AI, telegraphs, and victory/defeat/retry. Do not edit imported alignment without coordination.
- Worldforge: unique site identities, reciprocal gates, return offsets, markers, route integrity, collision and persistence; coordinate Claude's reserved geography. Campaignforge: strengthen native input sequencing and reproducible save/route evidence; user still owns mandatory natural playthroughs.
- Cross-forge integration: enforce shared contracts through plan → build → review → native evidence; do not infer acceptance from a green static check. Review existing maps in batches and do not silently reopen accepted locations. Full regression suite and native gameplay verification remain outstanding.
