# Pass 395 — backlog reconciliation and completion priorities

Base: exact Pass394 `8fa2b657d5ae119f4ba5516eb1789efd003b340d`. This is a non-substantive reconciliation, not a gameplay delivery. No game code, assets, approved dialogue or canon edited. The rolling allocation stays 30/25/15/10/10/10. No assignment closed or last-known-pass advanced.

## Findings

Initial audit: 55 assignments open; 15 manifests, 204 open items, 72 warnings and no structural errors. Of the 204, 122 were generic unrecorded fields, 19 were specific open fields, 36 visual findings, 21 pending tests and six failed test records. An unrecorded field is not proof of missing implementation: inspect the source before estimating the actual work. Conversely, a field being documented does not establish visual/native acceptance. Unrecovered assets are real blockers even where represented by placeholders.

Inspected the actual Alderwatch and Northern Waystation overlays, services, scene tables, world-map registration and encounter routing. Recorded nine previously undocumented fields for each (18 total), including entrance/exit relationships, quest dependencies, rewards, encounter handling and narrative consequences. Left architecture, native persistence, environmental animation, collision, visual findings and natural tests open. The count falls to 186 as a documentation correction, not 18 completed gameplay requirements. Remaining generic placeholders: 104. Historical failure records are retained.

Attempted existing `waystation_rest.json` on exact Pass394 ROM/ELF using the Qt backend and a copy of the original save. Native boot and exterior start assertion succeeded (scene 225 entrance 1, coins 80, HP 17, PP 4). Execution interrupted before the refuge arrival assertion; report status incomplete, not evidence that the route is broken and not a passed service test. Preserve report and screenshot. Headless backend still requires genuine Claude bundle and offline executable/dependencies. ROM, ELF and original save hashes unchanged.

## Completion-first order

* Finish Waystation as a bounded existing settlement: repeat current-ROM exterior->refuge rest and return, firewood acceptance/delivery/reward/repeat/save/reload, both supply allocation choices, NPC responses, four-map visual/collision and natural world entry. Reuse earlier scenarios and source-reviewed fields; do not extend it with new quests.
* Alderwatch: eight-map walkthrough and door/collision/architecture repairs, both existing quests and services, Aja actual victory/retry and aftermath. Coordinate motion with Claude; separate that dependency from all other village checks. No new map expansion.
* Mandatory opening: finish Vale rescue and Sol Sanctum canonical-party progression; then Vault and Bilibin battle-to-reward/aftermath, including failure, full-bag recovery and persistence. Use ROM-bound natural checkpoints rather than repeated diagnostic starts.
* Parallel allocation: one existing optional dungeon (Survey Cavern), one overdue consequential character sequence (???), and combat/equipment verification. Do not start another unfinished settlement or dungeon. Rotate substantial deliverables according to existing allocations; do not change tracker dates just to suppress warnings.
* Recover three missing location asset sets (Observatory, Hollow Roots, Forbidden Sanctum) and inspect unknown historical entries. Do not invent replacements or reset their last substantive dates. Claude handles genuine integration, headless/campaign runner, and Aja engine motion; the rest of the implementation need not wait for those deliverables.

Use the existing tracker and manifests as the only authority. Group implementation and acceptance by coherent playable route; document explicit blockers and failed attempts; close a gate only with its required evidence. Do not consider this reconciliation a completed milestone. No main changes.
