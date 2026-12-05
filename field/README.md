# Ashfall — Claude field-battle test fixtures

All three cartridges are **diagnostic fixtures**, not natural campaign saves. Each is a 65,536-byte flash image with two valid records (0 and 3) for slot 1 only (`--file 0`). All other sectors are erased. No original player cartridge, unmodified player save, unused save slots, or savestate is included. The original save was verified unchanged. Fixtures retain inherited party data and historical progression flags; do not treat them as naturally reached campaign milestones.

## Exact target build
- Pass 345 local candidate commit: `63b6dbadcd5ef186bada7b3c9ab55122ee1f4e4d`
- Tree: `fa51ab6c0079d694b1bf627a0ff8fcdae88ed163`
- ROM SHA-256: `07636ff43b898ef1056b37580c1f8610f481aeec3031e58e362104561c9455a5`
- ELF SHA-256: `ef8c6efa22b6b4a7b3530cb84138e1cf10a23688ffe80b9d3955840ff37789e4`
- Native build stamp: `0x7ade` (read from exact linked ROM, not guessed from current date).
- This is not official main or the experimental summon branch. The candidate contains the formation-cap correction through formation 404.

## Fixtures
| Filename | Native scene | Active party | SHA-256 |
|---|---|---|---|
| goma-bridge-early.sav | Goma Cave Bridge, 29, entrance 2, x/z 552/312 | Isaac 7, Garet 7, Ivan 5 | 320d69f99b138754ad303682cb7de8808fd0c70e46bfc50a2418f7ec78928f82 |
| altin-flood-four-party.sav | Third Water Beast, 81, entrance 98, x/z 747/258 | Isaac 21, Garet 21, Ivan 21, Mia 26 | 6383616c5df6d45b4eef47e5c7de2b738777822ec5469e18786db612dafb7e52 |
| altin-flood-low-level.sav | Third Water Beast, 81, entrance 98, x/z 747/258 | Isaac 7, Garet 7 | 19932bb9eda5337415e5a4f0f449e24943f5d4467d161ecdaf815c7fc2abcb84 |

Goma: armed bridge and Ivan-joined flags, explicitly activated pre-existing level-5 Ivan membership; cleared fight, cleared and reward flags plus crate pending and earlier diagnostic Altin/later-event flags. This isolates the guard and is not acceptance of the crate or Ivan rejoining sequence. Altin four-party: diagnostic reposition from Survey Cavern, uses the earlier Altin test prerequisites and clears third drain plus Survey alcove-related flags. Its party is overleveled for Altin; the early fixture is closer to Goma levels but also not a campaign-balance certification. Altin low-level: previously tested diagnostic slot isolated, no additional progression edits. All set flags and changes relative to the earlier diagnostic input payloads are enumerated in `manifest.json`; exact historical origin of inherited flags is not independently established.

## Native checks
Goma and Altin four-party exported cartridges were both loaded in mGBA 0.10.5 using ordinary inputs on the exact Pass 345 ROM. Their expected field scenes, coordinates and pending/clear flags were confirmed. Reports and screenshots are in evidence/. The low-level source was previously used to enter native formation 403; the isolated export has not been separately booted. No new victory, defeat, flight, natural traversal, or return routing is claimed. Battle-entry reference scenarios show the established field approach patterns; do not count them as passed on the new exports without running them.

## How to use
Use `goma-bridge-early.sav` as the safe substitute for `ASHFALL_BASE_SAVE` for early diagnostic tests, and `altin-flood-four-party.sav` for midgame field tests. Never use a user's original save. Verify `SHA256SUMS` and use copies. `route_status.py` can read these with `--file 0`. If testing a different build, regenerate a diagnostic copy with that ROM and ELF, using the current runner's `rom_build_stamp`, `stamp_diagnostic_buffer`, and `Sav.store` to update both native summary and sector checksums. Re-resolve scene IDs and flags against the target source. Never restamp a natural player save or assume ROM compatibility from date stamp alone. `make_fixtures.py` documents the isolation and generation procedure, requiring the original *diagnostic inputs* from the local workspace; those multi-slot source cartridges are intentionally not distributed.

Field outcome must be verified by current battle return, exact defeated count (`sequenceResult`), expected scene and entrance, and the proper completion flags. Prior sequenceResult can be stale during active combat. Do not infer victory from closed battle or a surviving party. For Goma count 3, Altin flood count 2; retain defeat/flee retry tests. For Pass 345 Altin the third drain is `0x907` and must remain unset until legitimate victory. Claude should validate on his actual branch separately; no full campaign acceptance is claimed here.
