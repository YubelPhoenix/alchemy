# Weyard native release evidence — 1 January 2027 (ET)

Evidence consolidation only. No author acceptance, no new game content, no changes to main.
Main: 184d6d30c86e2478da6cc706f546dc23db639587. Official build [#518](https://github.com/YubelPhoenix/alchemy/actions/runs/53187324068) and playthrough checker #85 passed. Candidate fa7129fa47938bb9626b8df99c365876de3929a3 is seven commits ahead of main and has no push-triggered official run of its own.

## Native evidence

* [17-scene run](https://github.com/YubelPhoenix/alchemy/actions/runs/53221373084), [artifact](https://github.com/YubelPhoenix/alchemy/actions/runs/53221373084/artifacts/18434032254): job 164812622374 failed at native checks. Ten zero-exit starts: both Cave Ash scenes, Imil Mia intro, Tret aftermath, six Mia road starts (81–86). Seven nonzero: Aerie 23–27, Bilibin Ash town, Vault thieves victory. The later diagnostic branch reports Bilibin now clean; Vault and Aerie still need review.
* Later audit history is in the [diagnostic-branch worklist](https://github.com/YubelPhoenix/alchemy/blob/a205841110c6cc49c1431e8f7914cf1a03b0894d/docs/weyard-prerelease-emergency-audit.md). It records five successful input-driven Nythera PP lane probes and permanent Reveal acquisition readback. These are narrow diagnostic results only; Djinn recovery and full campaign traversal remain open.
* [Latest ten-scene run #7](https://github.com/YubelPhoenix/alchemy/actions/runs/53231311296) tested a205841110c6cc49c1431e8f7914cf1a03b0894d. Job 164844858548 passed story, collision and route checks, compiled successfully, and built native mGBA 0.10.5. Native playback failed (2 zero exits, 8 nonzero). [Evidence artifact](https://github.com/YubelPhoenix/alchemy/actions/runs/53231311296/artifacts/18437733915), SHA256 d0f41ecd484df13d4a1025b4c9114f57e0e4c6542ea68d128d66375fa3803c38; expires after two days. The following triage is from actual job logs, not independent inspection of all screenshots.

| Case | Evidence | Next verification |
|---|---|---|
| Hama Reveal | Flag set, Reveal absent before / ID 144 permanently present afterward; one speaker overlap; control returned | Inspect exact 190.4s warning, retain acquisition check |
| Lamakan Ash glimpse | Flag set and control returned; speaker covered | Inspect warning frames and retest visual correction |
| Kalay Sarah aftermath | Flag set, pending cleared, zero findings | Retain synthetic victory-return test; natural battle/retry remains open |
| Ship Kraken aftermath | Flag set and control returned, zero findings | Retain diagnostic test; natural battle/retry remains open |
| Tolbi docks landfall | Both flags set and control returned; abrupt height and crowding warnings | Inspect exact before/after frames; no terrain waiver |
| Tolbi soldiers | Event did not start; flag absent | Repair fixture/interaction and require actual completion |
| Altmiller | Busy at timeout, flag absent | Determine required input or event wait before diagnosing softlock |
| Lunpa | 14 findings, progression flag set, still busy at timeout | Inspect warnings individually and distinguish deliberate animation/choice from defects |
| Suhalla Kegare road | Busy at timeout, flag absent | Determine required input or event wait before diagnosing softlock |
| Suhalla Gate Ash aftermath | Completion flag set and control returned; facing warning | Inspect and retest staging |

## Release gates

Keep all author acceptance and natural-play requirements open. Preserve screenshots, ROM/source provenance and per-scene completion readback. Do not advance main until verified repairs pass applicable official gates. Next priority: distinguish diagnostic-input failures from actual stalls, retain verified diagnostic starts, inspect visual warnings, and expand coverage through Lalivero, Venus and the Nereth transition. Then perform the protected Nereth regression. No map, story, combat, music, or release changes are made by this evidence record.

The current main STATUS.md is stale (R654/December 21); regenerate from the authoritative tracker only after reconciling requirements and their evidence. Do not equate a source test or a green compile with author acceptance.
