# Pass 230 — source ownership and usage review

## Verified checkpoint

Baseline 31db3938589c26fcf1fcf882f1aaf7f8ed31c673; registry implementation commit 870032196fe148bcdfb8cb438c1259f4cdebc3fb.
Private CI run 47162194911 (job 144452456493) completed successfully:
https://github.com/YubelPhoenix/alchemy/actions/runs/47162194911

Evidence: static and host plus native compile. 48 pytest cases, 5 flag scanner tests, allocation check 0 errors and 0 warnings, 145 registered entries, 1181 named flags, 44 remaining numeric literals, 45 tracked legacy records, 11908 messages, 7707 story contracts. Native compilation, dialogue decode and overlay checks completed successfully. No emulator or hardware claim.

All 145 Ashfall-added definitions retain their existing bit. 90 are inside 0xa0d–0xee1; 55 are individually grandfathered by exact name/value. No new range opened. Registered ownership is distinct from a reservation. Existing numeric flag 0x9a6 now has a neutral name, retaining its number and clear operation; unknown original semantics are not invented. All 45 legacy records reviewed for disposition: 44 reviewed-keep and 1 named. Some clear-only/read-only engine flag setters remain unresolved; reviewed-keep means preserve, not proven unused or fully traced. No retired bits reclaimed. Full save_compat_check.py old/new ELF comparison remains unavailable; its host test suite passed in CI, not a real two-build comparison.

## Indirect state

* Alderwatch: Alderwatch_Reward receives blanket/roads done bits, then writes them before payment; Alderwatch_Account receives the river/path account bits and sets the passed flag. Scout sets the ridge directly.
* Altin: Altin_FoodDeliver accepts a flag argument; elder and worker delivery call sites supply their respective persistent bits.
* Survey: SurveyWinch_Release/Operate use the config's releasedFlag/openedFlag. SurveyGolem_Initialize uses the config's beatenFlag and SurveyGolem_RequestBattle uses pendingFlag. Native examine logic sets treasure flags after collection.
* Sarah: vault.c:1018–1019, tolbi.c:526–527 and lalivero.c:1430–1432 each pass their regional fought bit to SARAH_AFTERMATH_BY in include/sarah_fight.h. The macro sets foughtFlag in the non-defeat branch. Kalay's FLAG_DARK_SARAH_FOUGHT is directly set in kalay.c:662. This is a static setter trace, not acceptance of return routing.
* FLAG_WEYARD_SURVEY_CHEST: kalay.c:412 uses it as the condition of the Psy Crystal chest; Field_ExamineCell in overworld/overworld/triggers.c sets the condition on successful collection. The native table is a real indirect setter, not a direct GameFlag_Set(FLAG_...) match. Reachability must be verified independently.
* FLAG_DARK_WATCHER_VAULT and FLAG_DARK_RIFT_BEACON_SEEN are live trigger conditions, not unused hooks: vault.c:1511/1558 and umbral_rift.c:1107. The watcher corridor and statue flags are likewise step trigger conditions in sol_sanctum_corridor.c:107 and sol_sanctum_statue.c:1808. FLAG_DARK_RIFT_RITUAL_SEEN is a trigger condition at umbral_rift.c:1025. GameFlag_IsConditionActive and Scene_FindTrigger consume these condition fields; the direct scanner missed them. Do not retire or reuse them.
* The exact flag_reconcile.csv was not present in the supplied worklist archive or accessible file search. The complete ten/eight membership cannot be verified from the supplied summary. No additional flags declared dead.

## Three proposed NPC reactions (no content changes)

1. Vault interiors, log_rooms_b.c: 17/17 actor rows unchanged, 28/44 mapped messages still vanilla. ACTOR_BOY (existing thief discussion), conditional on FLAG_DARK_SARAH_VAULT_FOUGHT: optional local conversation about the unusual challenger on the road, preserving the existing choice and mayor's thief warning. Confirm the witness plausibility before writing.
2. Tolbi Games, tolbi_games.c: 34/34 actors unchanged, 41/44 mapped vanilla messages. ACTOR_TOLBI_SPRING_SOLDIER, existing scalper dialogue, conditional on FLAG_WEYARD_SARAH_LIST_VERIFIED: a warning about fraudulent passenger lists. Preserve both native game rules and attendants.
3. Suhalla interiors, timber_rooms_a.c: 27/27 actor rows unchanged, 43/46 mapped rewritten messages. ACTOR_FATHER_WHO_WANTS_TO_HELP (post-audience wounded-soldier dialogue), conditional on FLAG_WEYARD_GATE_DRESSINGS_DELIVERED: acknowledge the relief supplies reaching the checkpoint, without asserting an unwitnessed injury outcome or altering healer/inn access.

## Engine-safety decision

Deferred entrance/exit fallbacks, as permitted by task: Scene_ApplyEntrance reads the first entry's position and camera even when no entrance matches. An unknown scene has no proven safe coordinates. Returning another map's entry or a terminator-only table would conceal the error and risk a softlock. Need scene-ID validation and a documented fail-closed recovery path, with native and natural route testing, before changing this engine path or enforcing an entrance/exit lint gate. Survey's delegated helpers can also return NULL; their trigger fallback deserves explicit treatment. No maps, dialogue, story, battles or approved art changed.
