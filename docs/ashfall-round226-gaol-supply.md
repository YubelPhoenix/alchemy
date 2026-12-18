# Pass 459 / Round 226 — Gaol supply wing
Base `d6d891e608`; source `6bd18d7df62b09cd41e55eec09987f268db1519b`. GPT-owned Gaol only. Installed two furnished rooms, +52 ordinary walkable base tiles (355 to 407), escort-gated access, Isaac's record interaction, one Vial and full-bag refusal. Existing flags and gate donors retained. New 0xb9f flag and six appended messages 13368–13373. New local editorial choice: gate opens after escort; its mechanism and narrative need further polish. No additional dungeon floor, height transition or independent Psynergy puzzle implemented. No visual or natural acceptance.

## Forge execution audit
- Dunforge: `Floor.corridors()` in gaol_supply_wing.py builds authored two-room connection.
- Map Factory: `Builder.build()` with exact map-local transfer and preserved earlier art and ordinary collision, plus `mapfab.py view`.
- Assetforge: `_connected()` verification and `assetforge.py harvest map_editor_gaolward map_editor_gaolarchive --sheet ...`; furnished with existing curated native prefabs.
- Quest Factory: `solve.solve()` gate-order check (weight, force, escort); `quest_factory.py test docs/maritime-redevelopment/round220/eldermere-levy-test.json . --out ...` generated golden and decline scenarios, not run natively this round.
- Eventforge: `check()` and `to_c()` generated Isaac's ledger interaction.
- Campaignforge: headless native diagnostic scenarios and recorded controller replay.
- Townforge: `townforge.py preview court-candidate.json --png ...` eight-door capital candidate with one warning; not installed.
- Battleforge: `battleforge.py allocate` surveyed formation IDs, no enemy or formation changes.
- Worldforge: exported read-only stock map reference `659a113c27^` (table SHA256 `61ad41d0264b39342a70a809401c5b3ed5a06a949b3a75aa9a9e6e5eb7fd0697`); `worldforge.py survey --out ...` passed. No terrain, placement or icon writes. Coordinate actual geography with Claude.

## Verification
Final ROM SHA256 `b12f4f6f41e319aab1367280ec1d6ebd481ec132d990e9fcffba1dbdcdf75b18`; ELF `50aa545a4d6b3c5a946b441aec9a58fcdd68d1d4f7ca80254741b7099f47e774`. 5 native passes, 60 steps: supply-open 28, supply-closed 4, supply-full 6, legacy wrong-direction 15, Mind Read 7. Open route starts with escort seeded, uses ordinary input to cross gate, read record, claim and repeat, native save and reload. Initial ledger approach failed and was corrected with a wider route; failure retained. Legacy connected infirmary and tighter-alignment retry both fail at Force cast; not diagnosed. First ROM compile started before new message generation and failed, final build passed. 10 focused host tests passed; flag registry exit 0 with unnamed flag warnings; beat and encounter validators zero errors. Native GIF from actual recorded controller route, 173 sampled frames (every six frames), no audio. Inspected ledger and cache screenshots; Isaac visible, close to crate; furnishing remains simple, full visual acceptance not established. No full CI, natural playthrough, or main merge. No spectator or Claude branch changes.
