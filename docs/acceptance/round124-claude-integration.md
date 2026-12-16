# Round 124 integration: Claude's reconciliation (2026-12-10)

Branch `claude/integration-round124`, built on `gpt/integration-round124` (`7bfd2c811c`, GPT Pass 459 Round 124,
278 commits on `dev/integration` `688a071e72`). Draft PR #23 into `main`. **Not merged: main needs the author's
explicit authorization after native testing.**

## What was merged, and how
Every branch came in as a merge, never replayed, so both histories and authorship stay. Commits already in
Round 124 (PRs #19 and #20 whole, plus 9 equivalent commits) add no content again.

| Branch | Result |
|---|---|
| `dev/claude-generators` (PR #22) | No content change. GPT adopted it in Round 117. |
| `claude/tla-reference` | Clean. `docs/upstream-reference.md`, `tools/ashfall_devkit/upstream_ref.py`. |
| `claude/dungeon-designs` | Clean. `docs/dungeon-designs/` (Sunken Aqueduct design). |
| `claude/tla-qol` | No content change; already equivalent in Round 124. |
| `claude/forges-start` | `map_factory/mechanism.py`, 6 hunks. The forges-start side extends Round 124's in each: steps per scene, manual battle and reward steps. Single-scene output is unchanged. Also brings the Aqueduct gallery exit-cell floor art and CI test dependencies. |
| `claude/campaignforge` | `runner/field_battle.py`, 6 hunks. Round 124 had already reconciled the headless field battles; its `game_wait` is Campaignforge's `pause`. Round 124's code kept, plus both comments. Bench, routes and replay, checkpoint library and evidence register come in intact. The new workflow `campaignforge-bench.yml` runs only on pushes to `claude/campaignforge` or by hand, never on main, with a 90-minute limit. |
| `claude/acceptance` | Per the author: Round 124's newer native evidence wins. `first-ten.md` gains "Verification is not acceptance" and "Retained failure history". `next-ten.md` keeps Round 124's text, which already records the earlier failures. Adds `tools/acceptance/board.py`. |
| `claude/battle-bank` | Per the author: formations and debug presets go after Round 124's 16 new maps at the end of `rom_tail_02`, so no map moves. About 13.3 KB is freed in `rom_main_07`, which had 304 B left. |

Not merged, pending the author: `dev/actions-storage-maintenance`, and PR #21 (docs into main).

## Author review: "Empyror's light" (confirmed by the author, 2026-12-10)
The classification change from PR #19 (`6e0a88c522`, already in Round 124) is kept provisionally. No dialogue text
changed in this integration.

- **Original** (2026-11-12, `7d6e675673`): `MsgMysteryEnraged`, one message: "You've earned a glimpse / of the
  Empyror's light."
- **Revised** (2026-12-03, `234950936b`): two messages with a "???" speaker tag. `MsgMysteryEnraged` (10732):
  "???: You've earned a / glimpse"; `MsgMysteryEnragedContinuation` (11898): "???: of the Empyror's / light."
  The battle shows them in turn (`boss_ai.c`, `PartyJoin_SayKeyLine`).
- **Classification:**
  - Before, on `dev/integration`: `pending_author_review`, noted "Claude proposed approved ambiguity… pending explicit author confirmation".
  - Now: `allowed`, noted "Authorized by the author 2026-12-07 as intentional foreshadowing; the only player-facing use of 'Empyror'".
- **Decision:** the author confirmed the authorization on 2026-12-10; the `allowed` classification and the current
  two-message wording stand. GPT has been informed.

## Validation
- **tools/qa:** 875 passed, 25 failed. **The same 25 fail on Round 124 alone, so this integration adds none.**
  - 3 more tests pass (`test_battle_bank_layout`).
  - Two tests marked as expected failures now pass.
  - No validator was disabled, weakened or rewritten.
- **Tracker:** `docs/ashfall-master-tracker.json` still holds all 62 entries. The acceptance board reads 62 assignments, 2 accepted (Sol Sanctum, Vault) and 41 open agreed items.
- **devkit suites:** worldforge, quest, scene, battleforge, runner, acceptance and Map Factory (results in PR #23).
- **Not available here:** compilers for the GBA build and ROMs. The native build and gameplay are GPT's checks below.

### The 25 inherited QA failures
- **Host-C harness (9):** the test compiles extracted scene C against harness stub declarations that are older
  than the current source (for example `Actor_WalkToAndWait`, `SARAH_SCENE_SPEAKER_FLAGS`, a missing
  `blackmere_ration_strips.inc`), or the harness aborts on an assertion.
- **Snapshot guards (16):** the test pins an earlier pass's file contents, hashes or counts, and Round 124 has
  since changed those files. Examples: the Blackmere source snapshot, `@file` headers, maze hashes, message
  keys 13130 vs 13154, the flags header, formation count 124 vs 125.

Each needs the guard's owner to either update the pinned expectation to the reviewed current state, or find a real
regression. Neither group was caused by this integration.

| Test | Group |
|---|---|
| `test_manifest_continuity.py::ManifestContinuity::test_arrival_sarah_and_survey` | host-C harness |
| `test_pass295_continuity.py::Pass295::test_wraith_victory_and_request` | host-C harness |
| `test_pass296_gaol.py::Pass296::test_gate_logic` | host-C harness |
| `test_pass296_gaol.py::Pass296::test_story_callbacks` | host-C harness |
| `test_pass303_altin.py::AltinRemnants::test_victory_matrix_and_request` | host-C harness |
| `test_pass319_archive.py::Pass319::test_archive` | host-C harness |
| `test_pass330_routes.py::Pass330::test_archive_repeat` | host-C harness |
| `test_pass350_continuity.py::Pass350::test_sarah_evidence_orders` | host-C harness |
| `test_pass366_parish_homes.py::Pass366::test_independent_sarah_report` | host-C harness |
| `test_pass451_harmel_sarah.py::Pass451::test_exact_stair_correction` | snapshot guard |
| `test_pass457_archive.py::Archive::test_record_reward_all_flags_and_full_bag` | snapshot guard |
| `test_pass457_maze_courts.py::test_maze_court_behavior_and_shapes` | snapshot guard |
| `test_pass457_maze_staging.py::test_echo_step_moves_only_two_cells_without_art_or_collision_changes` | snapshot guard |
| `test_pass459_lighthouse_combat.py::test_formation_members_and_reservations` | snapshot guard |
| `test_pass459_lighthouse_combat.py::test_placement_and_unchanged_encounter_rates` | snapshot guard |
| `test_pass459_round107_mournhollow.py::test_scoped_grid_and_assets` | snapshot guard |
| `test_pass459_round75.py::test_visitor_position_not_in_any_fixed_approach_or_farewell_lane` | snapshot guard |
| `test_pass459_round79_nexus.py::test_archive_tactics_only_two_existing_records_changed` | snapshot guard |
| `test_pass459_round79_nexus.py::test_existing_gate_and_save_flags_unchanged` | snapshot guard |
| `test_pass459_round93_wraith.py::test_duel_gates_and_rewards_are_unchanged` | snapshot guard |
| `test_round110_gaol_visibility.py::test_exact_owned_runtime_scope` | snapshot guard |
| `test_round88_parish_hall.py::test_scene_and_exterior_untouched` | snapshot guard |
| `test_round90_parish_exterior.py::test_reachability_and_protected_assets` | snapshot guard |
| `test_round91_parish_shelter.py::test_unchanged_scene_and_assets` | snapshot guard |
| `test_round95_survey_excavation.py::test_quest_and_sprite_metadata_unchanged` | snapshot guard |

## Native checks still required (GPT)
1. Build all editions (`make compare-editions`, or the project's Ashfall build) and a full tbs-en ROM.
2. **ROM layout (battle bank):**
   - From the linker map: `gFormations`, `gBattleFormation_LevelMatchedEnemies` and `gDebug_PartyPresets` sit after `fab_nythera_receiver` in `rom_tail_02`.
   - Section alignment is intact.
   - `rom_tail_03` moved by the same size and nothing else moved.
   - The final ROM end is within the cart size.
   - `rom_main_07` free space has grown by about 13.3 KB.
3. Battles start from formations, including Hollow Roots 406–408. Debug party presets load. Save/Continue keeps formation ids.
4. The Aqueduct gallery exit cells (floor art), and the scene manager change from `claude/tla-qol`, already equivalent in Round 124.
5. A Campaignforge headless field battle (Ossuary guardian) on the merged runner.
6. The two validator groups above: update, or report regressions.

## Storage policy: earned Goma saves moved to ci-fixtures
The storage gate in `validate-ashfall-dev.yml` (Actions run 48681352182, and Round 124 too) refused nine tracked
`.sav` files in `docs/acceptance/library/`, added in Pass 459 (`715d251f94`, `751c2fcbb9`, `d2d5974dc8`,
`e27c266553`).
- **Moved:** they now live on `ci-fixtures` in `acceptance-library/` (`941d9005f8`, a fast-forward), with `SHA256SUMS` and a provenance README. Their bytes are unchanged, and they verify against the hashes in the evidence files.
- **References updated:** the two path references (`earned-checkpoints.json`, Round 39 evidence) point to `ci-fixtures:acceptance-library/…`, with a `fixture_note`. Every sha256, lineage segment, ROM and ELF hash is unchanged.
- **Unchanged:** the name-only references (Round 40/41 evidence, the tracker's next step) keep the names. The storage validator is unchanged.
- **Fetch them with:** `git fetch --depth 1 origin ci-fixtures && git archive FETCH_HEAD acceptance-library | tar -x`.

## CI run 48683510832: Content Validation, 28 failures
Three failures beyond the 25 recorded above: a Pillow API (`get_flattened_data`, Pillow ≥ 12.1, while CI installs
apt `python3-pil`) and two `tools/dark_story` dialogue checks that the earlier local run didn't include.

**Fixed in `49170f111d` (12):**
- **The Pillow case:** falls back to `getdata()`, as `viewer.pixels()` already does.
- **The 11 host-C harnesses:** the 9 above plus the 2 dialogue checks. They were brought up to the engine's real definitions and GPT's evidenced Pass 459 changes, with every assertion kept exact:
  - Speaker framing (Rounds 63/104/111).
  - The Lalivero camera (Round 111).
  - The Wraith ritual staging (Round 93) and the Kikuichimonji reward (Round 67).
  - Gaol window mode 0x41 for exactly its nine messages (Round 109).
  - The `ACTOR_FIRST_PLACED` rename.
  - Scene-local `.inc` includes.

**Remaining (16): the snapshot guards.** Each round guard checks that its own round left certain files unchanged,
by comparing the *current* tree with a pinned commit. Later Pass 459 rounds changed those files deliberately, so the
guards fail on history, not on a defect. All 16 already failed on Round 124 alone. They are not changed here. They
need a decision (see PR #23).
