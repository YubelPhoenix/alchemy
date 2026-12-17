# R609 — Mournhollow family reunion

Base: R608 `77392116296e2c33dcd371e8362212a8f59dfb75`. The live repository was unavailable; recovered through the R600 complete bundle and cumulative R601–608 deltas, with R608 retrieved directly from the Library. Base ROM rebuilt SHA-256 `04b06a925a185c7ee09195eca906f64ffc268a3f450e7ab7dbbfb1afe775d0d2`. Final ROM SHA-256 `a6ec4d91a38aec9d02205974dfeb15233a957eb0acb46203f1ce0c8060b4662b`.

## Implementation

- Use the existing Veilrest family home, mother and Nessa actors. Tam moves to the home after his ward account; an old save with the account already set is supported. Empty ward interaction no longer targets an absent witness.
- Reunion requires medicine return, Tam account and actual actor presence. Existing medicine quest behavior is preserved. Eventforge routes move Tam, Nessa and mother, with a pause and conditional callbacks to the drawing and previously recognized Ossuary grave. Without earned flags, do not claim those discoveries.
- Add 17 messages (13895–13911) and registered persistent reunion flag 0xbec. No reward, map, battle or separate detention-rescue changes. Repeated talk and Continue do not replay the reunion. Tam stays at home.

## Verification

Five final-build headless native mGBA diagnostic routes: earned, fallback, no Tam, waiting for aid and ward migration. Both reunion paths verify completion, repeat dialogue and native Save/Continue; ward route exercises the account and removal after reload. These are seeded starts, not a natural quest chain. Evidence, route plans and native reports are in `docs/round609-evidence/`. Eventforge plan check and C generation pass. All 17 messages pass native font strict width/row/pagination checking; 36 focused host tests pass (initial host test needed updated mocks for new dispatch). Allocation scan has zero errors and eight existing warnings. Existing layout check passed. The first staging revision placed mother too close to Isaac and Tam near the camera edge; revised movement verified on the final ROM.

## Open

Tam currently relocates on map reload rather than visibly leaving the gaol. The physical escape walk, drawing prop, memorial aftermath and natural connected quest chain remain unimplemented/unverified. Native capture indicates bookcase occlusion and final actor spacing still warrant visual polish. All-direction, full-party reunion cinematic and artistic approval remain open. No assignment closed or main merge. Long-running Map Factory and outstanding atmosphere/lighting audits remain open from earlier rounds.
