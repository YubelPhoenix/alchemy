# Round 256 — Aja and the unnamed commander

Base `68fb04e924`. Optional Babi Palace entrance courtyard, after Colosso and the existing supply bargain and pair meeting, before audience / Mystery and Rift resolution. The commander demands a place on Aja's next grain caravan. Aja refuses to expose her drivers and orders the quartermaster to permit assigned crew only. Isaac asks about the route but does not decide the conflict. The commander remains anonymous and uses the existing black silhouette and blink. The flag 0xbaf is set at completion and changes the two NPC replies. No actual shipment routing, battle, new duel, identity reveal or mandatory progression change. The commander appears within the same visit immediately after the supply bargain.

## Exact native evidence
English build passed. ROM `bbca1b088ccfdad439f65b8bdcef0f3b0d3c94b3b7a945e720111cb00abb55a5`; ELF `b9d4ed212470ce80dd1df2de6174b56ff4b5d56014691347f23d5fb3bd50dbab`. 13 of 14 scenarios pass, 115 completed steps in passing scenarios, including 3 historical supply regressions, north/south encounter, persistence, two changed NPC responses, same-visit arrival and eligibility controls. The east approach selected actor 11 instead of 12 at step 5 and remains open (not a passing route). See `docs/round256-evidence/summary.json` and individual native reports. Actual replay uses native session input timeline; 170 frames, all three reference screenshots match pixel-exactly. Seeded diagnostic saves, not natural campaign runs. No visual acceptance or full CI/all-edition claim.

Earlier candidate rejected after height-aware staging model exposed an elevated verge and an unsafe scripted drop. Corrected commander anchor (224,392), Aja (256,408), quartermaster (272,384); leader staged only when in the flat lane, restored to approach. Original actor anchors restored. Both north/south paths pass. Existing static Ashcol audit has 12 candidates; no map changes or claim of comprehensive courtyard collision acceptance.

## Tool utilization
- Eventforge: actual plan `tools/ashfall_devkit/scene/plans/round256-aja-commander.json`, validation and generated sequence; conditional gating, arrival, departure and anchor restoration integrated in C. 25.6 s estimated plan. 
- Map Factory: `view map_122 --rect 10,22,10,6 --png ...` visual staging reference; Assetforge `harvest map_122 --sheet ...` native props review. First attempts with wrong label corrected; neither installed new map art.
- Ashcol: `audit Field_Map122` (12 inherited findings), height model `ground_at` and `walk` used to reject raised-verge staging. Native approach tests, not exhaustive collision sweep.
- Campaignforge: 14 exact-build scenarios, 13 pass; direct east failure retained.
- Battleforge: allocation survey (183 enemy rows, 419 formations; 419 reserved). No combat changes.
- Dunforge: detached Sepulcher layout preview from `docs/maritime-redevelopment/round240/sepulcher-spec.json` passed. No installation.
- Townforge: detached Caer Vareth preview from `docs/maritime-redevelopment/round220/caer-vareth-town.json` passed with one existing harbor clutter warning. No installation.
- Quest Factory: `solve.py docs/maritime-redevelopment/round240/sepulcher/sepulcher_solve.json` passes four stages. Solver only; no quest generator or new puzzle installed.
- Worldforge: read-only stock reference survey, no shared geography writes.

17 focused host tests pass; narrative ledger 17 threads/28 beats, encounter ledger 17 groups, zero errors. 11 added English messages (13448–13458) meet 27-character/3-line limit. Existing Heart/??? protection unchanged. Review with author still open; wider character relationships remain development priorities. Next rotation combat/progression, then puzzle clues and remaining balanced scope. No shared tool, reserved map or remote changes.
