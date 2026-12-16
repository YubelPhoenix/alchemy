# Ashfall Round 271 — unified static forge review
Base `ba6d9c2acd` (Round 270). Tool implementation commit `3bea53155e63b983e8e7d7cbd1fe176a3659fa30`. Author-directed content hold remains in force. No game source, accepted map, tracker acceptance, Claude terrain/alignment/cinematic or mandatory campaign changes. No remote writes.

## Reproduced defects and fixes
- Forge QA previously skipped a requested missing disk build and reported `assets` success if Map Factory had no structural errors, even when its actual result failed because of prefab damage or reachability. It now requires the grid and two tables, propagates full failure, preserves damage and reachability, and reports absent builds as unverified. A gate opened only for QA is not a puzzle solution. Composition threshold review is unverified. Legacy structural-only QA remains available when a disk build is not requested; `--maps-only` deliberately excludes global flag ownership and is not a waiver. Exit 2 now denotes incomplete/unverified QA; callers need to handle it.
- Added `tools/ashfall_devkit/forge_review.py`: schema-1 typed manifest, unique check IDs, fixed real tool commands (no arbitrary shell command), per-command timeouts, current results rather than imported pass receipts, separate failures and unverified evidence, and explicit coverage limitations. It invokes Map Factory plus Forge QA, Quest Factory solve, Eventforge check, Battleforge allocate, Worldforge sites, Ashcol audit. A Battleforge zero exit with allocation problems fails; unresolved Ashcol candidates remain unverified, not confirmed defects. Records input SHA256, command, report, exit code, output, and Git HEAD/dirty/diff identities before and after. Detects changed direct inputs. Not a hermetic attestation; ignored dependencies and every transitive resource are not individually fingerprinted. Missing check kind cannot yield full static suite pass. Native, visual, natural and release acceptance never set to passed by this tool.

## Actual executed regression review
`python tools/ashfall_devkit/forge_review.py docs/round271-toolchain/review-suite.json --out /mnt/data/round271/Forge-Review.json --timeout 40`

Clean source before/after `3bea53155e`, no tracked/untracked differences, no changed direct inputs; suite static result **failed**, all six kinds executed. This is intentionally a suite of independent regression samples, NOT proof they are linked into one playable feature.

| Sample | Result | Scope |
|---|---|---|
| Caer Vareth detached R267 with R268 contract | Failed | Both recipe QA and disk check. NPC (15,26) blocked/outside/isolated; QA ownership conflict of one ground footprint cell at tolbi_dome (13,4), distinct from disk drift; 8-cell open-square and 3 aligned fronts flagged. No disk prefab damage/manual edits. Ownership conflict requires artwork review, not confirmed clipping. No architecture edits during hold. |
| Hollow Crown historical puzzle plan | Static pass | Solvable learned → inscription → seal_open, static cast order only. |
| Aja docks event plan | Static pass | Existing Eventforge syntax/beat and endpoint checks; native choreography not proven. |
| Battle allocation | Static pass | 183 enemy rows, 419 formations, no allocation problems. Not AI/balance. |
| Varethia proposed sites | Static pass | Conservative terrain/icon review, not installed or authorized world routes. |
| Alderwatch existing exterior | Unverified | 86 unclassified candidates: 29 probable, 57 heuristic. Not 86 defects; existing author acceptance remains unchanged. |

Initial draft review produced same outcomes but source changed during execution (new test file); rerun from committed clean tree supersedes it. No installed gameplay modified to make a review pass.

## Tests
- Cross-tool batch: 68 passed, 8 alignment tests intentionally deselected, clean exit 0. Includes 13 new parameterized regression cases covering missing disk builds, failure propagation, composition/puzzle status, malformed manifests, Battleforge false-green exits, timeouts, unresolved collision evidence, incomplete suite and source drift. Existing settlement, Assetforge, Dunforge, Quest Factory, Eventforge, Ashcol, Worldforge and Battleforge tests included.
- Separate legacy harbor QA and Campaignforge evidence-register batch: 5 passed, one existing Pillow deprecation warning. 73 unique focused tests across the two batches; not full CI. The narrower 19-test batch overlaps and is not added to this count.
- `python tools/qa/tracker_report.py --check` passes, `git diff --check` clean; exact no changes under `games/` relative to R270. No native build, native acceptance, or full regression claim.

## Remaining modernization / content hold
First unified static review is implemented, not the complete pipeline: add typed generator provenance, shared cross-tool feature identity, actual linked map/scene/quest contracts, Assetforge complete-object and layer review, editor resource registration and raw parity verification, Campaignforge input reliability and bound native evidence. Continue Townforge organic neighborhood architecture, Dunforge exploration, Quest Factory discovery/recovery, Eventforge staging, Ashcol classification, Battleforge native AI/balance and Worldforge reciprocal scene registrations without installing new content. Keep independent owner/flag checks and user visual approval. Coordinate shared tool changes with Claude; his active cinematic/geography/alignment reservations remain protected. Content freeze stays until modernization acceptance.
