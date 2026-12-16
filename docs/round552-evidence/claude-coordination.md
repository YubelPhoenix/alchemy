# R552 preflight — coordination, no new gameplay acceptance

Working production round remains R551 (`ffdc94a7d2794eee6d83c33d53d4d7d7127d23e5`). The author interrupted Eldermere preflight with Claude's revised Varethia/duel coordination. No Eldermere map edits were installed. Keep the next substantive round R552; the preflight is not a completed content round.

## Claude handoff (2026-12-15)

- Hold Nythera candidate 3 timing/integration. Candidate 4 will implement Jezera's first-arrival red screen flash, convincing recoil, actual persistent nonlethal HP damage (proposed ~10% max HP, floor 1), apology and ascent. Preserve the approved appearance, fog, framing, three-dimensional stairs and ownership. Verify timing, damage, HP persistence and repeat arrival only against the revised candidate. Do not edit Claude's maps.
- Hold the Varethia west beach patch (R548 isolated review). Claude will revise the shoreline to preserve the nine previously radius-4-clear positions. Coordinates `(7828,4140)`, `(7828,4144)`, `(7828,4148)`, `(7820,4152)`, `(7828,4152)`, `(7820,4156)`, `(7828,4156)`, `(7764,4452)`, `(7764,4456)`. These are a subset of 40 land-to-open-water changes, not all affected positions. 65 other land-to-foam positions remained walkable under the examined foot predicate. Legacy diagnostic save at `(7828,4140)` SHA-256 `b4c153aa159f9bda1d4e641386842b4f4ba05e3e356a41ff4f13a78a95a36133`; preserve exact bytes for native retest. Check all affected sites, east/west coast, sailing/landing/walking/reboarding, open water/reefs, port and Save/Continue. No production geography edits.
- Varethia draft 2 author visually happy, static only. Eight river paths drain to sea, seven road-crossing bridges, looped roads, denser forests; final river mouths/shoreline collision review and native integration pending. Kingsfall Mountains approved. Keep Port Veylan, dock, three registered beach points and reciprocal access. Revised proposed sites:

| Site | Icon x,z | Return x,z | Reported icon/return obstacle clearance px |
|---|---|---|---|
| Port Veylan | 7896,3948 | 7912,3928 | protected / 12 |
| Eldermere | 8000,4144 | 8040,4144 | 58 / 26 |
| Caer Vareth | 8840,3972 | 8840,3932 | 44 / 36 |
| Dunrath Citadel | 8520,4068 | 8520,4028 | 54 / 23 |
| Hollow Crown | 9280,4576 | 9240,4576 | 37 / 43 |
| Sepulcher of Kings | 8448,4616 | 8448,4656 | 36 / 39 |

Five inland sites have 40 px center-to-return separation and at least 36 px icon/23 px return clearance, adequate for the **hypothetical** 24 px Manhattan contact radius in R281's regional planning model. Not actual trigger acceptance. `WorldMap_UpdateAreaContacts` compares Manhattan distance against combined scaled leader/icon radii. Verify final icon dimensions, metadata, scaled reach, four-pixel route margin, transparent edges, connected approaches/returns, no immediate trigger on return. Hard actor constraint: `ACTOR_FIRST_PLACED=8`, `CONTACT_LAST_ACTOR=65`, current Port Veylan ordinary actor ID=65. All 58 ordinary slots allocated. Five new icons require a reviewed safe regional actor reuse/streaming or equivalent registration/contact design; do not extend fixed arrays or overwrite existing actors. Claude owns geography and icon registration. See R479 Worldforge handoff.

## Duel

Heart is female, player-facing `??? Heart`. Author approved a mutually earned draw, Heart leaves first, Ash Jenna left alone, no outside witness or intervention. First physical confrontation after optional Altin argument. Player-only scene near Suhalla Gate after medicine incident/briefing, before Lalivero. Approved revised lines: `Enough. Isaac is mine / to break.` and `You will not look at me!` Other dialogue subject to author approval. No sliced/cut effects in native footage, convincing attacks, proper aerial arcs/weight/recoil, HUD-free, persistent positions. Claude owns all choreography/assets/formation 421 migration. Preserve production formation 419 Gaol battle and all ordinary battles. Isolated R213 runtime `0d97924a76` is still absent in recovered Git objects; recover original independent bundle, do not recreate or claim delivered.

Suggested one-time trigger: `SuhallaGate_LeaveForWorldMap()` east exit 5 (`SUHALLA_GATE_CHECKPOINT_TO_WORLD_MAP_EAST`) after `FLAG_SUHALLA_GATE_ATTACK_SEEN` and existing warning restrictions; independent of `FLAG_DARK_ASH_GATE_FOUGHT`. Actual event/return integration, native checks and exact final trigger remain Claude's work. Reserved `0xBDB` (3035) in `tools/ashfall_qa/flag_registry.json` as `FLAG_HEART_ASH_SPECTATOR_DUEL_DONE`, owner Claude, state reserved. No header definition/runtime effect yet. Change to registered and define symbol atomically with integration. Registry checked against production and isolated beach tree; supplied R544 forge, beach, Nythera candidate 2 patches have no hexadecimal claim. Detached latest Claude source not available; reconcile before activation. Allocator's first suggestion `0xA10` was rejected because flags.h explicitly reserves it. Do not reuse that bit; notify Claude, avoid unrelated allocator edits while she owns shared upgrades.

## Capital and forge roadmap

Claude will produce separate Caer Vareth candidate; preserve R550 arcade, nine doors, three stairs, residents, interiors, quests, atmosphere and legacy column-save correction. Ayre must not overlap capital architecture. Claude's broader organic Townforge upgrade: land first, clustered/staggered homes, meaningful NPC positions/facing/routines, variable winding paths, meaningful density and per-viewport negative-space/repetition analysis against vanilla. Do not confuse filling barren land with structural quality. Composition checker advisory; author final artistic authority. All prior comprehensive forge capability/engineering directives still active; no prolonged tooling freeze. Claude's current order: Varethia coast, beach fix, Jezera attack, then Caer Vareth; duel remains hers.

## Transfer

Exact R550 source transfer `Ashfall-R544-R550-Source-Delta.bundle` verified with R544 prerequisite; binary patch `Ashfall-R544-R550-Source.patch` applied to independent R544 Git index, result tree `63c287ef7ff4b60da09ee0c71960de9181b307c9` exactly matches R550. Seven historical whitespace warnings in generated reports; do not change bytes when matching tree. Neither is standalone history or includes isolated spectator runtime. Separate `Ashfall-Duel-Flag-Reservation.patch` applies to R550's identical registry blob, or copy reserved record after checking detached source. No remote CI/main merge/push.

## Next

Resume R552 existing content from latest coordinated R551 source. Eldermere already has three functional stairs, 32 px farm terrace, fields, six reciprocal doors/services, both persistent petition outcomes. Static map preview reviewed only. Improve substantive organic layout with meaningful irregular building/yard/route relationships and role-based NPC placement, preferably without unnecessary manual rework if upgraded Townforge is imminent. Protect all local quest/stair/door routes, save compatibility and reserved geography. Native fixed-camera sweep, traversal, collision, Save/Continue, quest regression. Do not claim R552 complete. If an unrelated existing gameplay defect is more useful, choose from actual tracker, not invented tasks. Continue balanced rotation; author handles natural mandatory playthroughs.
