# Pass 459 / Round 220 — Eldermere services
Parent: aa70e54dc48170a439dff39ca81b499d86b9be5a. Branch gpt/round220-varethia-services.

## Installed
Native Vault-derived furnished inn and supply shop replace the two generic Eldermere interiors; same exterior entrances 5/6 and scene/map IDs. Five ordinary items (Herb, Nut, Antidote, Elixir, Smoke Bomb); ten-coin party rest. Existing stock rows preserved; bound for appended rows uses SHOP_STOCK_ROWS rather than 39, preventing unintended artifact flags. Side approaches retain local dialogue. Counter approach and rest-dialogue timing required corrections.

## Verification
Final ROM SHA256 f6d67f06ebb5081ad8bbdffc7e65e8a4e544cfedd27eb262fa9eba612972979b; ELF 125eb53369d214f6ecdd8f4da7ff775232d2d43aac852495b80217c9fed89bea. Headless native libmGBA 0.10.5, diagnostic patched save (not natural). Shop: Herb +1, 200→190 coins, exterior entrance 6. Inn: HP 10→30, PP 3→13, 200→190 coins, exterior entrance 5. Final routes both passed. Map QA both rooms passed; host stock check passed, historical Round219 test 2 passed. No visual acceptance, no old interior-save migration test, no current-round petition retest. GIF is prior build before shared stock-flag guard correction; final screenshots use final build.

## Tool execution audit
- Assetforge: harvested native Vault rooms; curated two donor prefabs.
- Map Factory: built both service rooms; static QA passed. Built capital candidate exterior.
- Townforge: 52x38 capital candidate, nine interiors, twelve exterior residents. No installation, public link or approval.
- Dunforge: three floors, eighteen planned rooms; floor specs produced, full generation timed out. Unverified/uninstalled.
- Quest Factory: duplicate existing flag blocked check; generated golden and decline scenarios using test spec, not run natively this round.
- Eventforge: checked existing clerk plan, no new staging.
- Battleforge: allocation survey, next formation 419 reserved spectator; no allocation.
- Worldforge: survey failed because restored references lack stock main/origin/main. No geographical edits; coordinate with Claude.
- Campaignforge: two complete final-build native diagnostic service routes.

## Open
Capital installation and succession arc; Dunrath, Hollow Crown, Sepulcher of Kings; broader rotation (Observatory, Gaol, Rift, original characters, combat, maritime). No new work in those other lanes this round. Main untouched. Spectator and Claude references unchanged. User owns mandatory playthroughs. Heart vs Ash Jenna approval remains prerequisite for more duels. Keep R218 and R219 recovery packages.

Final commit: `498d654d15164132246cfc915c3db82f3b66c0d6`
