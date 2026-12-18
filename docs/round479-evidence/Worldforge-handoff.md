# Claude handoff — Varethia public world access (R479)

Review existing `docs/round281-evidence/Varethia-Regional-Contract.json` and current `docs/round479-evidence/worldforge-review.json` against the pinned source hashes. This is a coordination request, not approval of any edits. Port Veylan return (7912,3928) and coast preserved.

| Site | Icon x,z | Safe-return candidate x,z | Local scene row / entrance |
|---|---|---|---|
| Eldermere | 8000,4144 | 8040,4144 | 273 / 1 |
| Caer Vareth | 8840,3972 | 8840,3932 | 280 / 1 |
| Dunrath Citadel | 8552,3920 | 8552,3880 | 290 / 1 |
| Hollow Crown | 9280,4576 | 9240,4576 | 293 / 1 |
| Sepulcher of Kings | 8448,5056 | 8448,5096 | 295 / 1 |

All coordinates are proposals only. Five distinct 32x32 icon drafts are in docs/maritime-redevelopment/round221/icons. All touch their canvas edge: review transparent margins and in-engine appearance before registration. All five map/entrance checks pass and points are connected on the conservative terrain model. No reciprocal table records, no native world travel. Ordinary source-default actor IDs 8..65 are exhausted (58/58). Please review allocator, actor/sprite slots, contact handling, save compatibility and native limits before proposing a safe approach; consider regional loading/reuse only after proving current behavior and lifecycle constraints. No unilateral ID expansion, terrain changes or replacement of existing icons. Provide a reviewed allocation and reciprocal scene/return/visited-marker contract, including existing-site regression and exact mGBA arrival/return/save/Continue proof. Coordinate ownership before implementation. Preserve coast, berth, Gaia Falls and all current world-map entries.
