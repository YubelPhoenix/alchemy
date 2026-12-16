# Pass 456 tracker audit (Claude)

Baseline: exact Pass 456, `09c07b1dacd371bfaf7483778aee5c5a53b4774d` (tree `45734299…`), with the Pass 455/456 evidence archives. Nothing is accepted; all 62 assignments stay open. No canon, geography or protected dialogue changed. Not merged into main.

## Method
Every row was checked against the git history of Passes 405–456 (commit subjects and diffs), the pass log, the native reports and exit codes in both evidence archives, the location manifests and the Pass 455 continuation handoff. Each row now has an `audit` block: classification, separate implementation / evidence / text dates, the finding behind any date difference, dependencies, unresolved native failures and the next step.

## Checkpoint defect (confirmed, fixed)
`master_tracker.py checkpoint` read only `summary.txt` and `verdict.md`. Pass 456 evidence has neither, so its CHECKPOINT.md said "none given or none failed" while 7 of 19 native runs failed (Altmiller retry, Aqueduct regulator completion, Babi first opening, Gaol decline ×2, Nyunpa trial, revised Aqueduct regulator). Pass 455 hid one (Tolbi seasick). The archived Pass 455 checkpoint also named the Pass 454 commit: it was generated before committing. Now `native_results.py` reads report.json, `.exit` codes and the report index; a report without an exit code is "incomplete", not passed; the checkpoint records whether the tree was clean and whether evidence was given at all.

## Findings
- Missing assignments: maritime gates E1–E7 existed only in handoff prose (last status Pass 429). Added as `maritime-e1`…`e7` (supplementary, not among the 55).
- Pass log: Passes 399–400, 406–424 and 428 were missing; reconstructed from commit subjects and marked `reconstructed`. Pass 430 has no commit (numbering skip). Passes 425–429 now name the maritime rows they implemented.
- Inaccurate dates corrected with evidence (`date_corrections`): heart 436→449 (Heart mugshot restored, a51e57000c), sprites unknown→449, integration unknown→445 (a5fec6ee15, b444ea5063), map-editor unknown→445, continuity 373→404 (review findings through Pass 404), tracker 378→456 (this audit).
- Superficial resets (date kept, implementation recorded separately): sol 443 and bilibin 443 (dialogue only; implementation 393/388), vault 452 (dialogue; 390), lamakan 426 (rerun; 379), legacy-audit 456 (catalogue registry edit; 378).
- Recent evidence on old work: Pass 456 reran aqueduct, gaol, goma, mercury, fuchin, babi, altmiller and tret diagnostics without source changes; correctly not counted as implementation, now visible as `last_evidence_pass`.
- Recovered requirements: Observatory, Hollow Roots and Forbidden Sanctum are reserved for genuine Claude recovery (handoffs Pass 445–448), untouched since Pass 384. Continuity review not updated for Passes 405–456. Aja has no entry in the canon document (human review).
- Completed but unrecorded: Map Factory / Townforge / Dunforge give disposable export → build → headless native play (map-editor, now partial). Toolkit integration Pass 435/445 (integration).
- Overlaps: Crossbone Isle work (Passes 448–455) is recorded under rift though it is an existing optional area (side-areas); maritime work was listed in the native row's next step (now its own rows); the dialogue row carries every pending native capture of revised IDs.
- Stale requirements: aqueduct keeps retesting a design the user rejected (Pass 376) — now waits on a design decision; formations' "reconcile main" needs authorization that does not exist; integration's "genuine objects absent locally" predates the Pass 435/445 integration.
- Classification: 22 experimentally verified, 30 partial, 1 implemented unverified (wraith), 4 not started (ending, release, E4, E5), 5 requiring historical reconciliation (observatory, hollow-roots, forbidden-sanctum, abilities, side-areas). None complete.

## Location manifests (15)
Open items / failed diagnostics recorded: waystation 5/0, veilrest 7/0, alderwatch 8/1, mournhollow 9/0, survey 9/0, ossuary 10/4, side-areas 14/0, aqueduct 15/2 (added), gaol 15/2 (added), blackmere 16/0, parish 16/0, observatory 17, hollow-roots 17, forbidden-sanctum 17, rift 24/2. No location has a natural test passed. Blackmere, parish and gaol still have unanswered gameplay/narrative fields that source could settle.

## Roadmap for GPT
Live ranking: `python3 tools/qa/master_tracker.py roadmap`. 22 rows are at the 20-pass block, so discretionary expansion is blocked until they move.
1. Native failures on mandatory rows (diagnose scenario versus source first): babi first opening, fuchin Nyunpa trial, altmiller retry, tolbi seasick actor, gaol decline facing/timing.
2. Mandatory campaign rows 60–97 passes without implementation: tret balance, lamakan guard battle, mercury natural channels, goma re-entry, bilibin one-route, vale escape chain, vault Move/thieves, sol canonical party.
3. Maritime E1 (legitimate acquisition, Lalivero overlap): it gates E2, E3, E5, E7 and, with generator work, E4.
4. Cheap reconciliation: abilities and side-areas inventories from source; wraith review; continuity review of Passes 405–456.
5. Locations closest to acceptance: waystation, veilrest, alderwatch (natural arrival plus visual findings).
6. Decisions for the author: Aqueduct redesign; Aja canon entry; whether Map Factory supersedes the original map editor.
Claude owns: Observatory/Hollow Roots/Forbidden Sanctum recovery and the generator backlog (elevation, mixed tilesets, Dunforge puzzles, Townforge settlements, collision QA, bar redraw). GPT should not duplicate those.

## Control system
`tools/qa/pass_gate.py pre|post|dashboard`, `docs/ashfall-canon-registry.json` and the policy section "Development control system". Regression tests: `tools/qa/test_pass_gate.py` (one per defect above).
