# Pass 459 / Round 248 — Port Veylan inland finish (partial)

Base `b4665dab0a` (editor compatibility work). Author's R245 visual rejection remains active. This round installs a local improvement, not a fully polished or accepted port. No upstream editor installation, shared geography, coastal changes, battle, dialogue, actor, quest, or scene changes. No remote writes.

## Installed changes
- Existing Townforge lane primitives retain the two north/south lanes and east/west connection. Full Townforge harbor generator assumes south-facing docks and is unsuitable for replacing Veylan's east-facing shoreline; it was not run for whole-map replacement.
- Map Factory's native Kalay (`map_093`) donor ground provides varied connected paving and grassy edges. A detached deterministic local planner screened native swatches and edge transitions, then installed an `inland_ground_finish` section using existing overlay/place operations. Narrow repeated grass strips become a connected freight square; four mismatched flower stamps removed. Eight accidentally elevated cells are flattened (32px to level ground). No new invented pixel art. 223 grid picture words change, including 134 high-nibble changes to picture metadata; all 16,384 behavior codes unchanged, exactly eight shape indices change from height 4 to 0; shape table unchanged. Metatiles 432 to 468, original rows retained. Layer 2 unchanged in the active windows. Nine existing door cells unchanged. All raw records and rendered layer pixels in the eastern 12x30 waterfront and raised 8x9 memorial garden unchanged. Original map header, palettes, sheets A/C/D and animation table byte-identical.
- Initial recipe removed superseded stamps too early, changing 239 fresh generated layer cells through allocation order. Fixed by retaining the original operations and appending the finish. Clean detached generation now matches all ten tested installed map assets byte for byte. Map Factory check: zero structural/prefab/manual issues, 565 reachable cells, all 43 targets reached, 23,677 encoded bytes.

## Actual tool usage
- Townforge: `Plan.street_ops()` fixed existing lane planning, not a full harbor rebuild.
- Map Factory: `build` candidate iterations, final fresh reproduction, `check` on installed map; substantive source installation.
- Assetforge: `harvest map_093 map_106 --sheet ...` native donor survey only, no new prop installed.
- Eventforge: `check tools/ashfall_devkit/scene/plans/round244-jezera-veylan.json` passed existing encounter check. No new event.
- Campaignforge: nine native diagnostic routes and recorded moving footage on exact rebuilt English ROM.
- Ashcol: static artwork/collision report and 16 native movement probes. Static candidate count remains 58; not individually adjudicated.
- Quest Factory, Dunforge, Battleforge, Worldforge: not executed in this narrowly scoped exterior finish; no new quest, dungeon, battle or world geography. Existing quest regressions tested via Campaignforge, not claimed as Quest Factory generation. Editor v0.7.1 adapter remains detached pending archive and integration tests.

## Exact build and verification
English local build passed; ROM SHA-256 `a1a782d69dadf95f283274b91aa3190200f00102a8cc9c8c21752ab4945b35f0`, ELF `3d09f7fc2e4aee9a4f743d4568843b09513b41f48cb642ad1cc88219b08b63fe`. Nine mGBA 0.10.5 diagnostic scenarios, 239 steps total: Jezera decline/retry 26; owned berth 37; lodging 30; pier 11; raised garden 17; netmaker 10; pilot home 14; quay home 10; register 84. Seeded starts, not a natural voyage. Ashcol: one cardinal and one diagonal probe entering each of eight corrected cells; 16/16 pass and agree with model. Native pier GIF 120 actual replay frames, every 8 frames, three exact reference frame matches. Silent. Contact sheet and before/after source comparison separately available. Native traces and exact hashes in companion JSON (no ROM/ELF/save artifacts).

Focused tests: 6 passed, 2 expected failures, including new full-grid physics/locks and append-only tests, plus existing fresh generation guard. Historical broader suite on base: 3 failed,16 passed,2 xfailed; final 4 failed,15 passed,2 xfailed. Three failures predate R248 (R238 old scene scope, R175 old scope and text catalogue); additional R244 old exact-scope guard intentionally detects new map files, not a gameplay test. No guards weakened; broader suite not green. Full CI not run.

## Remaining visual work
Warehouse foundation grass/color joins, raised garden square flowers, broad freight paving needs detail/variety, timber seams on waterfront and broader coast architecture. Author approval pending; 58 static candidates require adjudication, broader native routes and natural acquisition still open. Keep coastal geography coordinated with Claude. The inland revision is not a substitute for the full harbor redesign.
