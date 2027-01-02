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


## 2 January follow-up — original author notes take precedence

Sources: [author's 42 notes](https://github.com/YubelPhoenix/alchemy/blob/9f7172f11f391301f47c7cd88a57101d3037c86e/docs/author-notes-vale-to-mia.md), [emergency audit](https://github.com/YubelPhoenix/alchemy/blob/9f7172f11f391301f47c7cd88a57101d3037c86e/docs/weyard-prerelease-emergency-audit.md), [Kolima dialogue review](https://github.com/YubelPhoenix/alchemy/blob/9f7172f11f391301f47c7cd88a57101d3037c86e/docs/weyard-lines-vale-to-mercury.md). This overlay is a triage aid, not a replacement for the master tracker or author's words. Each note remains open for full verification unless the author accepts it. "Source" means the worklist documents repairs or static checks; it does not independently demonstrate the full requested outcome.

| Author notes | Evidence status | Remaining gate |
|---|---|---|
| 1, 10, 24, 28, 31, 41 | Source fixes reported (day/night policy) | Actual exterior/interior transitions, Hammet, dawn departure, Barricade asset, all Kolima sections, Goma and Mercury. |
| 2, 3, 5, 29, 35, 36 | Source repairs reported; wording, chronology, and response quality remain open | Read actual dialogue in story order; verify Vault thieves, Laurel hint and Tree skit eligibility. |
| 4 | Source correction reported | Replay Sarah's victory and check Isaac's facing. |
| 6, 12, 13 | Static: all nine Alderwatch collision gates passed | Walk exterior, flat terrain and all doors in mGBA; no blanket visual acceptance. |
| 7 | Open: no specific native receipt identified | Inspect armor shopkeeper/counter. |
| 8, 9 | Source reflow and nominal well-clearance route reported | Read the boxes and watch the complete departure past the moving NPC. |
| 11 | Source correction reported | Felix visible before first speech; inspect actual entrance timing. |
| 14, 18 | #14: eight flat foreground details relocated in isolated source candidate `45365593`; #18 remains open | Inspect native traversal near moon pool and ground scuffs, and all incomplete/layered trees. No native acceptance. |
| 15, 17 | Source: meeting-house resident count and sunlight explanation corrected | Inspect all residents and actual dialogue; verify continuity with Jezera's later appearances. |
| 16, 19, 20 | Source visual/map repairs; ten Nythera collision gates passed | Inspect meeting house, inn traversal, and facility stone rims/water, without changing puzzle topology. |
| 21 | Partial native proof: five Nythera lane probes demonstrated 96-pixel PP recovery and no idle regeneration | Every other new dungeon, actual route, Djinn recovery, shared-engine regression and author review remain open. |
| 22 | Author's checklist records one pool corner seen; other shoreline open | Inspect all water edges and layer seams. |
| 23 | Partial native proof: Ivan's Reveal absent at Hama lesson start, permanently learned at its finish | Verify earned early-game/Goma acquisition sequence; diagnostic fixture is not entire campaign proof. |
| 25 | Source repairs reported | Native Goma party/NPC exits and dialogue. |
| 26 | Native diagnostic: Bilibin Ash gait samples and revised lane/box checks passed | Whole scene's questions, companion participation, other directions and natural arrival still open. |
| 27 | Source reason for Jezera following the girl in red and sunlight/cloak answer | Isaac's reaction and natural encounter readback. |
| 30 | Source: 86 pre-Tret IDs reviewed, eleven edited, layout validation passed | Native message rendering and author wording review. |
| 32 | Open: no specific portrait receipt identified | Read Whirlwind prompt and inspect Isaac's portrait. |
| 33, 34 | Combat tuning reported in source | Measure damage across early levels and representative encounters; avoid speculative balance changes. |
| 37 | Both Bilibin Cave diagnostic starts had zero watcher findings | Inspect gait, buildup, character participation, post-battle timing, natural win/retry. |
| 38 | Source escort routing and acknowledgement corrected | Watch Sarah recognize Isaac and enter shelter in sequence. |
| 39 | Source exterior refuge changes and four collision gates passed | Native exterior/interior scale, warmth, coherence and traversal. |
| 40 | Imil introduction diagnostic had zero watcher findings on a scoped replay | Confirm complete Mia departure and all kinship lines; no author acceptance. |
| 42 | Source corrected to kin who grew up together, as the author notes | Read actual old-couple post-departure text. |

Coverage: notes 1–42 appear exactly once in the table. No author acceptance promoted.

### Altmiller and Suhalla: classify as unverified diagnostic failures

File and handler comparison across 86e984e7 (December 21), 184d6d30 (main) and 9f7172f (QA candidate) finds the Altmiller initial-meeting handler unchanged across all three, and the Suhalla custom Kegare exchange modified since December 21 but identical on main and candidate. Both entire files have identical blobs on main and candidate. The source flag definition names 0x104 FLAG_FIELD_HANDLING_REQUESTS: it is not an event identity, so a busy timeout alone cannot prove either cutscene started or permanently hangs. Altmiller's expected meeting flag is set at handler entry; its absence is a particularly important indication that the intended handler was not observed.

[Controlled retest #8](https://github.com/YubelPhoenix/alchemy/actions/runs/53252059605) runs on [workflow-only commit 8c54644](https://github.com/YubelPhoenix/alchemy/commit/8c54644ed4e17c0c8623d77fd96537bd2d9d0dbf) derived from 9f7172f. It retains both original failed fixture setups and two known passing controls; each failed case has a comparison with 0.5 seconds neutral settling between directional input and interaction. Record key-boundary and initial/final busy, window, speaker, position and completion flags. No gameplay change. At writing, the native result is pending. Treat author-reported issues as the release priority, and do not alter original gameplay solely to make a diagnostic pass.

### 2 January follow-up — native screenshot diagnosis and verified source candidate
Run #8 completed: source checks, ROM build and native host passed. Two controls
passed; Altmiller and Suhalla each returned nonzero in both input variants.
**The actual screenshots show the field menu opening and repeatedly selecting
Cure in the Psynergy menu.** The expected event was not entered; no softlock is
established. The 0.5-second settle did not repair the missed interaction.
Artifact 18447147132 was downloaded and inspected. Its hash and source ROM
hash are retained in the [detailed evidence receipt](https://github.com/YubelPhoenix/alchemy/blob/453655930c0c8ea7497ca99549ceb0405e4869e8/docs/qa/nythera-ground-layer-and-weyard-run8-2027-01-02.md).
No gameplay modification to either area.

[QA commit c1123e94](https://github.com/YubelPhoenix/alchemy/commit/c1123e94cedfda97861dd535958599bed44a98c7)
adds an opt-in field-talk guard using the actual FLAG_MENU_OPEN and a
live actor-position approach. The two new host regressions and all 17
prior tests pass. Diagnostic retest retains both control cases and the
same scenario seeds, but moves toward the actor instead of sending four
blind movement frames. Native outcome pending.

Nythera review branch `weyard-nythera-ground-layer-review` at `45365593`:
source-only correction for seven scuffs and one moon-pool bank patch on
foreground, with an added regression (fails incoming map, passes repaired
map). Existing composite art matches pixel for pixel at initial and
five sampled animation states. Exterior terrain report unchanged at
1,041 reachable and 27 author-reviewed blocked cells, with no new waiver.
Native traversal and incomplete-tree review are still required.
Main unchanged; no tracker acceptance promoted.
