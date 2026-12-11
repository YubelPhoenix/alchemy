# Pass 459 — Round 8 completion verification

HOLD. 0/62 accepted, target 10/62 unmet. 68 registered original maps, 1332 evidence records. All previous 1307 records unchanged. No game-source/dialogue/map changes. No scope expansion.

Round8 native reports 1308–1332: 6 passed, 19 failed. Both earned Kraden branches through guard warning, patrol evasion, Sol Entrance, west stairs, Sol Sanctum introduction, native resave/Continue. All six source save hashes independently matched; no patches/restamping. Failed route probes retained.

Earned saves (primary ROM/ELF unchanged):
- unrescued: `round8/sol-entry-west-stair/native-save-14.sav` SHA256 `e701ccdf9d817c8237ba763bdfed3ed780ae36e44b2065eac643120f5fa78896`.
- rescued: `round8/sol-entry-west-stair-rescued/native-save-14.sav` SHA256 `c08b349990b925def841c097553e900fe0ee4add37bcbc50c881d2e09817c5cf`.

See earned-chain.json for six independently matched source and output hashes. Static route planning misidentified doors and overconstrained paths; guard waits 1.5/2.5/3.5 failed; 0.25 passed. Western stairs and normal doorway work. No collision/flags patched. Reuse passing scenarios. Failed attempts are retained, not credited as acceptance.

Host: prior composite 61/98, three more original nodes pass targeted retest, latest composite 64/98, 34 unresolved. Eight affected tests pass; no full current suite or remote CI. Restrict exact-source extraction to intended warning, escort, and relief functions, not unrelated adjacent extensions. No game logic or assertions weakened. Allocation imbalanced toward verification; no world/art/character implementation this round. Remaining gates and Claude list unchanged. All 62 mandatory.
