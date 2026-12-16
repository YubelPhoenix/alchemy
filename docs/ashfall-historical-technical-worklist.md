# Golden Sun: Ashfall — Master Task List for GPT
Branch `dev/pass-214` @ `31db393858` (CI green). Do NOT modify `main`. Preserve all established narrative canon.
Report every claim with an evidence level: static / host / native compile / diagnostic emulator / natural / hardware. Patched saves, teleports and memory writes never count as natural.
Each task: commit SHA + CI run + what changed + what you chose NOT to do and why. Do not begin a comprehensive dialogue rewrite.

## A. Do first (static/host, no emulator)
1. **Flag registry.** `tools/ashfall_qa/flag_registry.json` has empty `allocations`. Register the 145 new flags (see `flag_reconcile.csv`) with name+owner. 55 sit outside the zone 0xa0d–0xee1 (e.g. `FLAG_DARK_*` 0x884–0x8b9): extend zone or move each, and state which. Moving changes saves: run `tools/qa/save_compat_check.py`. Done when `alloc_manifest.py check .` and `flag_registry.py check .` pass.
2. **45 `existing_unnamed` flags.** Give each a status (named / reviewed-keep / retired) and the scene that sets it. Name 0x9a6 (used by number, no name in flags.h).
3. **Flag usage list.** Claude verified 6 "read but never set" flags are set indirectly (Alderwatch_Reward, Alderwatch_Account, Altin_FoodDeliver, Survey winch config, Vault fight setup). Verify the rest (`FLAG_DARK_SARAH_*_FOUGHT` etc.) and list any truly never set. Decide for 8 "set but never read" flags (e.g. `FLAG_DARK_WATCHER_VAULT`, `FLAG_DARK_RIFT_BEACON_SEEN`): planned reactive hooks or dead?
4. **NULL-capable entrance/exit getters** (engine code): fix `scene-dispatch.inc`, `northroad_dispatch.inc`, `survey_cavern.c` so none can return NULL; empty terminator is NOT enough (`Scene_ApplyEntrance` reads position/camera from the fallback entry) — give a valid fallback. Extend `scene_null_table_lint.py` to cover entrance/exit getters.
5. **Tracked .pyc.** `tools/__pycache__/dark_story_rewrite.cpython-313.pyc` is tracked and dirties the tree; untrack it and add to .gitignore.

## B. Content use of Claude's worklists (`Ashfall-Static-Worklists.zip`)
6. `structure.csv`: ~75% of actor rows still match upstream, and no scene is structurally identical. Pick the 3 highest-value scenes where an existing Ashfall flag could make an NPC react (start from `scene_summary.csv`; vanilla non-reacting: lacquer_rooms_b, tolbi_games, log_rooms_b, colosseum match scenes, world_map, cottage_rooms_c). Propose, don't rewrite.
7. 2,426 still-vanilla dialogue IDs are UNRESOLVED (not "unused"). Resolve their scene/actor using the game (emulator) or the event/script tables.
8. Resolve Djinn 01638 discrepancy (unchanged since earlier audit).

## C. Playthrough and acceptance (emulator/natural)
9. Natural Alderwatch → Bilibin route; recorded menu / Psynergy / battle / native-save routes; Survey Cavern, testimony branches, decline/revisit, save-reload. (User does the first natural playthrough.)
10. Content acceptance: Alderwatch, Survey Cavern, Northern Waystation. Quest persistence across save/reload.
11. **Map editor export acceptance (end-to-end):** with a throwaway test map, export via the editor onto a copy of the tree, build, load in emulator. Static layer already passes in CI (`export_preflight`: null-table lint, scene-table lint, flag registry; capacity is checked after build). Needs emulator evidence for the gate.
12. Save compatibility: confirm old saves resume at the restart point on a different build stamp; never assume emulator save states are compatible across ROMs.

## D. Quality and polish
13. Combat analysis: static encounter/enemy report vs base game, then balance pass.
14. Audio and environmental animation (need design decisions first).
15. Resource budget: ROM is 30% of 32 MiB (about 22.4 MiB free, so ROM isn't the constraint). Also report message-ID, scene-table, sprite/palette and RAM budgets (`tools/qa/resource_budget.py` only covers ROM and flag zone).
16. Pass 220 linked-field audit (`tools/qa/map_graphics/audit_linked_map_graphics.py`) is manual: rerun on each new ROM+ELF. Legacy findings (shared tilesets with high indices, Alderwatch palette padding, 47 legacy rows using banks 14/15) are reported, not changed.

## E. Tier 4
17. Checkpoints, release/BPS patch, Lost Age portability.

## Already done (do not redo)
GitHub sync + CI build; official ROM dialogue crosswalk; allocation manifest tooling; save-compat static checks; replay/emulator safeguards; bootstrap verifier; resource-budget and flag-reconcile tools; Pass 220 guard in dev CI.

## Notes
- Official CI runs `dark_story_rewrite.py` and adds a UTC build stamp, so official ROMs are not byte-reproducible; dev builds are.
- Private dev catalogue is materialized: use `verify_effective_catalogue.py`, not `dark_story_rewrite.py`.
