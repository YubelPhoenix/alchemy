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
| 14, 18 | Source candidate `9605770e`: eight flat details relocated, six isolated copied tree fragments cleared. Run #10: 9/9 scoped native walk lanes and all 21 installed map-word readbacks before/after each lane; screenshots reviewed | Whole-village tree/layering and remaining shoreline, inn and full route review remain open. No author acceptance. |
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

### 2 January follow-up — contact geometry and tree fragments

[Run #9](https://github.com/YubelPhoenix/alchemy/actions/runs/53253344817) on the
approach-helper diagnostic passed ROM build, source gates and both controls.
Both target actors were present, and each approach reached stable normal
collision contact at 14.51 pixels (field busy 0, menu 0). All four targeted
variants stopped before A because their 10/12-pixel threshold could not be
reached. Native direction readback also shows eight held UP frames to turn
from south (0x4000) to north (0xc000); four frames stopped at 0x0000.
These are fixture/interaction failures, not established progression defects.
No Altmiller or Suhalla gameplay script changed.

QA branch [a444dea3](https://github.com/YubelPhoenix/alchemy/commit/a444dea3cfaa9877fe6dc1bc2b25ebd5b2992a3a)
requires completed cardinal facing and aligned live target at contact within
16 pixels before sending A; it rechecks after neutral settlement. All 19
host regressions passed. Native actual conversation entry and completion
remain to be demonstrated.

Nythera isolated review [9605770e](https://github.com/YubelPhoenix/alchemy/commit/9605770e7a27020196935b9e894fd98b32c39efe)
removes six isolated, pixel-matched neighboring-tree fragments copied by the
woodland placement crop. Four grid words use existing clean metatiles at
(1,6), (38,12), (38,40), (39,19); 174 foreground pixels removed (160
visible composite pixels). No tree art, new asset, actor placement, shape,
behavior or map topology replaced. All other composite pixels unchanged
at initial and five sampled animation states. Reachability remains 1,041
cells with exactly 27 reviewed obstructions; the exterior approval check
and both live-map layer regressions pass. The generator now rejects
ambiguous substantial crop-edge components and discards only small
isolated clipped neighbors (tested on its actual four donors and
synthetic cases). Full regeneration deliberately avoided. This is a
source-level repair, not acceptance of every incomplete tree or layer.

[Combined candidate d2b5bb7](https://github.com/YubelPhoenix/alchemy/commit/d2b5bb7e142443aae96933bf98960df95319c804)
contains only the reviewed Nythera map, associated source/tests, watcher,
native probe and diagnostic workflow changes relative to 9f7172f.
[Native run #10](https://github.com/YubelPhoenix/alchemy/actions/runs/53254960764)
queued: actual two talk interactions plus two passing controls, and nine
Nythera diagnostic walk lanes with 21 live map-word readbacks before and
after movement and native screenshots. Natural campaign progression
and author acceptance remain open. Main and Nereth were not changed.

### 2 January — native run #10, actual conversation entry and Nythera map readback

[Run #10](https://github.com/YubelPhoenix/alchemy/actions/runs/53254960764)
on d2b5bb7e142443aae96933bf98960df95319c804 passed every static/build
gate and the native Nythera step; the scene-watch step failed on three
Altmiller *presentation* findings. Evidence [artifact 18449075242](https://github.com/YubelPhoenix/alchemy/actions/runs/53254960764/artifacts/18449075242)
was downloaded, SHA-256
`ff861c92546ea16a123470dc73f43b28ffd695e708d13148d55ceb81fff80a02`.
ROM SHA-256 `00b0f26c19161a9a2f6638c50bbb13b3b5703d504d3992dd33514faad9c1bf12`.
Both previously missed talks entered the actual handler at 14.51 px and
north facing after eight frames, with menu clear.

- Altmiller: FLAG_MET_INVISIBLE_BABI=1, actual script ran through to free
  control at 113.8 simulated seconds. Warning frames at 10.0, 15.4 and
  30.4 s confirm real covering of Garet, Ivan and Mia, respectively.
  No progression failure established. Isolated Altmiller candidate
  [0fc1cdff](https://github.com/YubelPhoenix/alchemy/commit/0fc1cdff87eb93502cfd1e708a4dd00f1c750b6a)
  changes only 22 companion message speaker-window flags to ABOVE in
  that handler, leaving script, text, movement and choices otherwise
  byte-for-byte unchanged. Its source test
  [5be4b4f](https://github.com/YubelPhoenix/alchemy/commit/5be4b4f6ce2f8ace123a1e046ff7ccd5fb071a49)
  rejects the prior code and passes the candidate. Native retest required.
- Suhalla: FLAG_KEGARE_SUHALLA_MET=1, free control at 10.6 s, zero watcher
  findings. Kalay Sarah and ship Kraken controls also passed. No Suhalla
  gameplay change warranted. This does not certify all branches or a
  naturally reached conversation.
- Nythera: nine diagnostic walking lanes each moved 13.51 px on the
  expected constant native ground height, with zero lateral drift and
  no menu/event transition. All 21 metatile IDs read directly from
  native map memory matched the reviewed map before and after each one.
  Viewed all nine before/after screenshot pairs; the sampled artwork
  remains intact and the routes are usable. This verifies that the scoped
  ground-detail/tree-fragment change reached the built game. It is not
  proof of every tree, shoreline, lane, or author visual acceptance.

No main merge or new tracker acceptance. The next source-derived diagnostic
batch extends to Lalivero's wounded-soldier arrival/captain sequence, the
post-Venus farewell, the optional Venus exterior encounter, and the
pre- and post-Mystery gates to Nereth. Those fixtures are not natural
campaign evidence. No approved Nereth content changed.

### 2 January — tracker reconciliation and next exact build

Confirmed main still points to 184d6d30c86e2478da6cc706f546dc23db639587,
with [official build #518](https://github.com/YubelPhoenix/alchemy/actions/runs/53187324068)
and [checker #85](https://github.com/YubelPhoenix/alchemy/actions/runs/53187324018)
successful. The [canonical tracker evidence update](https://github.com/YubelPhoenix/alchemy/commit/8672c8e75d8785799ecf24a0c04c26513f98dad0)
is staged on this evidence branch: four affected rows' known evidence,
historical feature-freeze policy clarified as superseded by the current
stabilization directive, and integration baseline updated to that verified
main only. The 72 assignments, requirements, release states, pass counters,
and historical native-failure records are unchanged. Actual tracker_report
generation and --check passed; [generated STATUS](https://github.com/YubelPhoenix/alchemy/commit/ac6b7eec99b067e61de1b41fbde20b1c329a696e)
differs solely in the main integration checkpoint line. This is not a
main merge or a new working-pass number.

[Native run #11](https://github.com/YubelPhoenix/alchemy/actions/runs/53256112087)
is underway on [36b59f27](https://github.com/YubelPhoenix/alchemy/commit/36b59f27d1a19c8bf9101eac162f8689892c0343).
Exactly three files differ from the run #10 source: the workflow, Altmiller
C file (22 speaker-window flag replacements), and a new permanent source
regression in the existing route suite. All other game sources, including
Nereth, are unchanged. Diagnostic cases include the four prior talk/return
starts, fresh Lalivero captain arrival, post-Venus downfall/farewell,
optional Mystery duel entry (not defeat/victory), and both gate knowledge
branches. Separate physical-input checks start at the open and post-Venus
closed passage and require actual EndlessStair arrival or staying in the
closed ruins respectively. Static map checks bound these to actual source
rows 159 (Field_Map155), 164 (Field_Map159), and 168 (Field_VenusEntrance).
Native outcomes pending; no acceptance or main merge.

After #11 started, the exact four run #10 interaction/control specs were
retained in the existing native scene catalogue on
[c41341bf](https://github.com/YubelPhoenix/alchemy/commit/c41341bf842fc68b0b54ac5c9b584c7572e25209)
(92 existing starts preserved, 96 total; no new allowances). The Altmiller
visual regression remains pending. This is a QA-only follow-up after the
pinned #11 build commit, not a different game source.

### 2 January — run #11 completed; post-Venus visual evidence held

[Run #11](https://github.com/YubelPhoenix/alchemy/actions/runs/53256112087)
completed on exact candidate 36b59f27d1a19c8bf9101eac162f8689892c0343.
ROM build, source gates (including all 23 route tests) and native host
passed. The scene watcher reported eight clean cases of nine, with one
nonzero exit. Downloaded and inspected
[artifact 18449026712](https://github.com/YubelPhoenix/alchemy/actions/runs/53256112087/artifacts/18449026712),
SHA-256 `dcdfbe9d9f919f9f9399e4935825f7789621ad01d234975090c3e4e2c7a73286`;
ROM SHA-256 `2e2b924a35e9279edc85520fc0a6b29385324aa19db77991d73876a102a9a386`.

- Altmiller: zero watcher findings, FLAG_MET_INVISIBLE_BABI=1, free
  control. Reviewed native contact sheet; the companion textbox placement
  repair clears the three prior findings. Exact 22 source replacements
  retain the original dialogue and script order. This is scoped diagnostic
  evidence, not approval of the whole cave/puzzle/quest.
- Suhalla, Kalay Sarah and ship Kraken: clean repeat diagnostic cases.
- Fresh Lalivero captain arrival: zero watcher findings, both wounded
  soldiers and Aja execution flags set.
- Post-Venus downfall/farewell: both Iodem farewell and order-revoked
  flags set and field event ended, but watcher exit 1 (six findings):
  7.4 s party crowding actors 1/2; 16.4 s guards 31/32; 38.6 s textbox
  over Iodem (22); 45.6 s textbox over Mia (3); 78.4/84.6 s Iodem and
  Black Orb prop (25) overlap/crowding. The contact sheet and 18 adjacent
  warning frames show a black field after initial map arrival while the
  text UI remains visible. Do not interpret the coordinate warnings as
  six confirmed visible gameplay defects; item/actor proximity may be
  deliberate choreography, and the black field must be reproduced and
  explained (fixture/render path versus actual field behavior) before
  source repairs or visual acceptance. No Lalivero changes made.
- Venus Mystery: actual battle entry and pending flag; no victory proven.
- Nereth gate (both Mystery outcomes): each required gate flag set,
  correct knowledge flag (0/1), all five expected speakers (core four
  plus actor 24), zero findings under existing gate-specific facing
  allowances; no new allowance. Physical-input probes independently passed:
  open portal behavior 19 led to EndlessStair, busy 0; post-Venus closed
  behavior 0 kept the party in TunnelRuinsGreatStatue, busy 0.
  These are seeded diagnostic starts, not the entire Nereth campaign.

Main, Nereth source and author acceptance remain unchanged. Next: reproduce
the Lalivero black-field capture with source-selected natural or equivalent
field entry and native layer/lighting readback, classify each warning, then
repair only confirmed defects and replay. Continuous Weyard progression,
combat victory, full environmental and recovery coverage remain open.
