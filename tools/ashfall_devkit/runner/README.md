# Ashfall scenario runner (Claude, local; evidence = diagnostic emulator)

    python3 ashfall_runner.py scenarios/waystation_rest.json --rom <tbs-en.gba>  [--elf ..] [--appimage <mGBA squashfs-root>]

Env defaults: ASHFALL_ROM, ASHFALL_ELF (next to the ROM), ASHFALL_MGBA (extracted mGBA 0.10.5 AppImage), ASHFALL_BASE_SAVE (original.sav, included).
Each run writes `runs/<name>/report.json` + screenshots. Exit 0 only if every assertion holds. Reports identify the exact ROM, ELF, canonical scenario JSON and runner source by SHA-256.

## Evidence labelling (every report states it)
* start = **DIAGNOSTIC**: a patched save (scene, position, flags, coins, injury). Never natural progression. Scenario files list exactly what was patched.
* steps = ordinary controller key presses (X11 XTest into mGBA) with read-only GDB memory reads for assertions. Nothing in `steps` writes memory.
* The generated diagnostic copy receives the current linked ROM build stamp and matching summary checksum. A stale stamp otherwise routes Continue to the last sanctum. Input saves, native reloads and the ROM itself are never restamped.
* Not hardware. The boot inputs (START/A to Continue) are recorded in `boot_inputs`.

## Reuses GPT's infrastructure
`save_patch.py` is GPT's file unchanged. `qt_driver.py` is the superset of GPT's (adds a private network namespace per session so mGBA's fixed GDB port 2345 never collides, free display allocation, orphan reaping); API-compatible (`Session/Gdb/Monitor`). The runner also gives the mGBA window keyboard focus (no window manager in Xvfb; without it keys are silently dropped).

## Step types
press/hold, wait, shot, note, walk_to (greedy ordinary-key walker, ends early on a scene change, `expect_scene`), until (bounded press loop), free (clear an open dialogue by probing movement), expect (assertions: scene, coins, hp/pp "max", flags, x/z ranges, near). `requires_symbols` refuses a ROM that lacks the scenario's build (e.g. MsgHerbRunOffer) so a wrong ROM cannot give misleading results.

## Results on Pass 245 (ROM sha256 in each report.json; all emulator runs, diagnostic start, ordinary key inputs)
| scenario | ROM | result |
|---|---|---|
| waystation_rest: exterior -> refuge -> hearthkeeper -> paid rest (80->72, HP/PP restored) -> outside | Pass 245 baseline | PASS |
| alderwatch_herb_run: shop -> offer -> accept (herb given, 0xa6a) -> hall -> elder receives herb (0xa6b) | Pass 245 + quest_gen herb_run (local clone) | PASS |
| alderwatch_reward_and_save: reward once (+50, 0xa6c), repeat talk no 2nd reward, NATIVE save (Pause menu), power-cycle, Continue, state persisted | quest ROM | PASS |
| alderwatch_decline: No on the offer -> nothing given, no flags | quest ROM | PASS |
| alderwatch_full_bag: full bag -> bag-full message, accepted flag NOT set (flag only after a confirmed give) | quest ROM | PASS |
| alderwatch_missing_item: elder without a herb -> not delivered | quest ROM | PASS |
| alderwatch_established_shop: established supply-keeper shop opens/closes, coins unchanged (no generated content) | Pass 245 baseline | PASS |
| disposable_map_roundtrip: generated Hall <-> Yard, reciprocal exits, NPC dialogue | Pass 245 + scene_gen proving_ground | PASS |

`run_all.sh QUEST_ROM BASELINE_ROM` runs everything. The generated herb quest is disposable test content (local clone, never pushed) and must not replace approved campaign content.

## Dialogue-open detector (read-only)
`gFieldWork->messageWindow` (+0x1f8) read 0 while an NPC talk was visibly open, so it is NOT what NPC talk uses. The working signal is FLAG_FIELD_HANDLING_REQUESTS (0x104; Event_Start sets, Event_End clears) OR the message window (flags +22 / duration +26 both zero = closed, per Window_IsClosed). `free` presses A only while this reads open; never blind-presses.
## Active field dialogue voice (read-only)
`expect: {"talk_actor": 9, "dialogue": "open", "voice_sound": 268}` checks the exact requested NPC and first native voice-blip sound selected by an active English field message. A closed or unavailable message window returns `null`, not a guessed value. This does not certify audio output, volume, speaker pitch, or scripted cutscenes without a talk request. The runner is muted by design. Use actual audible playtesting separately.

## Native save route (verified)
START -> Pause menu -> "Save your quest" -> file 1 -> confirm prompt (default No; LEFT = Yes) -> "Your game was saved". `native_save` drives it and reads the cartridge file back; `reload` power-cycles with that file and Continues.

## Known limits
* Fixture facts: original.sav's party already carries a herb (missing-item clears Isaac's inventory); full-bag fills only Isaac's 15 slots (other members with space would make it fail, which is informative).
* Alderwatch fixture sets FLAG_ALDERWATCH_AJA_INTRO_DONE (0xa11) so the scripted Aja encounter does not fire; the Aja fight is NOT covered.
* Walker is greedy: scenarios use waypoints around furniture/NPCs (see the hall: stand at (152,122), face LEFT for the elder).
* Not covered: natural-start scenarios, the Aja fight, music assignment and overlay budget of generated scenes, full-party inventory for the full-bag case.

## Exact item reward assertions
`expect: {"item_count": {"0xba": 1}}` checks the total quantity of the item across all eight unit inventories, including reserve characters, using the native packed item ID and stack quantity. This is read-only. It distinguishes a reward flag from an item actually being granted and detects duplicate rewards. `survey-winch-cache-persistence.json` also checks facing before the repeat interaction. Its collection and repeat assertions passed in Pass 284; its native save step did not complete, so persistence remains unverified.

## Controlled battle checkpoint (Pass 323)
`{"battle_checkpoint":"round-1"}` records live formation, party and enemy HP/PP, levels, attack/defense/agility, playback phase and a screenshot from the current native battle. It uses read-only GDB and bounds-checked native offsets. Use explicit command selection and check the boss's actual HP between rounds instead of blind repeated confirmations. Host tests establish decoding and rejection of malformed/stale data, not live validity or victory. Do not equate phase alone to a specific menu state; inspect the screenshot before selecting commands.

### Interrupted-run evidence (Pass 334)
`report.json` is atomically updated before and after each scenario step. A
`status: running` report with `current_step` identifies an interrupted run,
not a successful test. `last_completed.state` contains the last observed
scene, native frame counter (if exported), coordinates and party leader
statistics. The current step is not proven until its assertions finish.
The report is also written before emulator teardown. GDB TCP_NODELAY reduces
small-packet transport latency; it does not change game memory or inputs.

### Unpatched startup and bounded-loop evidence (Pass 335)
`start.mode: natural` requires a fresh output directory, explicit `boot_inputs`
(1–120 ordinary controller keys), and the expected first field `scene`. No
cartridge save is supplied and no diagnostic flags or inventory fields are
accepted. `scenarios/natural-opening.json` reaches Isaac's opening bedroom.
`natural-storm-exit.json` is an extended, not yet accepted route. Existing-save
mode uses the same explicit boot sequence but copies the supplied cartridge
byte for byte without changing its build stamp; this is legacy compatibility
verification, not proof of natural provenance. A wrong destination scene is a
failure rather than a silently accepted sanctum redirect. Every bounded
`until` loop journals its most recent observed frame/scene and unmet conditions
before issuing the next key. Partial records are never successful acceptance.

### Coherent flag and navigation assertions (Pass 336)
`expect` and `until` capture requested persistent flags with scene, position
and frame while the CPU is halted; adjacent flag bytes share one read.
The report preserves the actual observed values, not just expected values.
Other conditions (inventory, active puzzle and dialogue) still use their own
read-only probes. `walk_to` now fails if its budget expires outside the
requested tolerance, or if it changes scene without an explicit matching
`expect_scene`. If that scene differs from the start, reaching the specified
scene is the objective. Existing scenarios relying on permissive walking
may need retesting; do not silently loosen their assertions.

### Hash-bound emulator checkpoints (Pass 337)
Use `{"checkpoint":"opening","conditions":{"scene":"SceneId_CottageRoomsB","flags":{"0x834":1}}}` to save the native mGBA state into `opening.checkpoint/` with a cartridge copy and a manifest. The scene and requested conditions must hold before and after the emulator's Shift+F1 save-state operation. A stale slot file is removed first. The manifest identifies the exact ROM/ELF, state and cartridge hashes, source scenario and evidence classification, and prior checkpoint manifest when applicable. It is not a cryptographic attestation of natural gameplay provenance.

Resume in a **fresh output directory** with `"start":{"mode":"checkpoint","manifest":"/path/to/opening.checkpoint/manifest.json"}`. The runner validates the hashes, copies the cartridge into a new emulator session, restores slot 1 using F1, and verifies the recorded conditions. A checkpoint may only be resumed on its exact ROM and ELF. Move all three checkpoint files together and adjust the manifest path in the next scenario after relocating a package. Do not reuse a checkpoint from a changed ROM. Savestate restore is explicitly classified separately from uninterrupted natural play and from native in-game saves; provenance is recorded, not independently guaranteed. No arbitrary memory writes are used.

Pass 337 demonstrated the complete bedroom-to-storm exterior opening as successive mGBA sessions originating from a fresh cartridge. The full campaign route and official main acceptance remain outstanding.

### Pass 457 dialogue menu guard
Use `{"free": true, "reject_menu": true}` when advancing an expected field interaction. It reads native FLAG_MENU_OPEN (0x106) and records a screenshot and state before failing rather than repeatedly pressing A in the wrong menu. This is opt-in to preserve older scenarios. A three-frame direction tap can leave the actor partway through turning; longer direction input plus actual position and facing readbacks are needed before A.

### Pass 457 recovery: unpatched campaign-chain runner
`python campaign_chain.py chains/opening-prefix.json --rom ROM --elf ELF --out NEW_DIR`
starts from a blank cartridge and verifies the exact scenario, runner, ROM and
ELF hashes. Each nonfinal segment must end in a native in-game save with an
explicit readback of its handoff flags. Only that byte-exact cartridge file is
supplied to the next existing-save segment. Diagnostic starts, restamps,
emulator savestate handoffs, stale output and unexpected Continue scenes are
rejected. All failed/incomplete reports remain in their original directories.
The opening prefix ran successfully on the recovered revised candidate; the
storm save attempt (`chains/storm-native-save.json`) failed before a native
save was established. No two-segment save chain or full campaign is accepted.

### Pass 457 regional voyage acceptance (Worldforge handoff)
`python naval_region_acceptance.py --rom ROM --elf ELF --base-save FIXTURE --plan REVIEWED_ROUTE.json --out NEW_DIR`
accepts a diagnostic start at a registered dock, then controller-only board,
sail, land, inland walk and native Save/Continue operations. Pin all three
artifact hashes; use `data/naval-region-mainland-control.json` as the tested
schema and mainland positive control, not a Namaris route. Each movement leg
specifies a cardinal key, frame count and verified destination. Optional
`expected_flags` maps canonical lowercase ship flag hex IDs to 0/1; include
beach flag and all 24 packed mooring bits when accepting a beach landing.
Every step records actual scene, coordinate, mode, flags and a screenshot.
Continue must preserve exact cartridge position, movement mode and ship flags.
The last voyage must include a landing, actual inland movement and an ashore
save. No terrain generated or modified, no guessed destination. This fixture
seeds ownership/authorization, so it is not natural ship acquisition evidence.
The current beach implementation is Varethia-specific; Namaris requires its
approved terrain, reviewed route and matching landing support before this
harness can certify an actual visit. Do not copy mainland coordinates into a
Namaris plan. The prior 0.249-pixel walking mismatch is retained as a failed
report; final walking tolerance is one pixel, with minimum actual movement and
cardinal direction checks. Sailing and landing remain exact.
