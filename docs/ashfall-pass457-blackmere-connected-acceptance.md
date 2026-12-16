# Pass 457 — Blackmere connected theft acceptance and chat close

Parent and exact tested gameplay source `566a5544a25572918adef3eac2ea24e2d1333b0f`. ROM `1a22b38e2700d5ebd8c52a5b6e68fa3d197766c00c10d3642bc645a2bf6e91ff`; ELF `26d5b691339a1d342bff127797871dab39e0aa7133356d94d2351276e8413bff`. No game source, flags, dialogue, sprite, terrain, rewards or encounter changes. This is existing-content completion, not a new quest; no new vanilla replacements in this evidence-only round. Ten focused host tests passed.

| Report | Scenario | Result |
|---|---|---|
| 1011 | Actual first world entrance with 120 coins, native debit to 70, Save/Continue | passed |
| 1012 | 23 coins, inherited incorrect pre-entry expectation of 120 | failed driver |
| 1013 | 0 coins, inherited incorrect pre-entry expectation of 120 | failed driver |
| 1014 | Corrected 23-coin entrance, debit to 0, Save/Continue | passed |
| 1015 | Corrected empty-purse entrance, no debit, Save/Continue | passed |
| 1016–1017 | Connected reclaim and mercy attempts; slip approach opened menu | failed driver |
| 1018–1019 | Corrected connected reclaim and mercy using exact saved report 1011; actual witness, family entrance, ration slip, aunt corroboration without Mind Read, child confession and decision, repeat dialogue, native Save/Continue | passed |
| 1020 | Exact native mercy save, reciprocal house exit, world exit, reentry, no duplicate theft, Save/Continue | passed |

Reproducible passed scenarios are under `tools/ashfall_devkit/runner/scenarios/pass457/blackmere-{first-visit-save,low-purse-save,empty-purse-save,connected-reclaim,connected-mercy,resolved-reentry}.json`. First three use the recovered four-member diagnostic fixture; connected routes use report 1011's byte-exact native-save-9.sav; reentry uses report 1019's native-save-38.sav. No edits to these continuation saves. Six successful native runs and four retained failures. World entrance and subsequent route are real controller transitions, but initial campaign prerequisites were seeded; not a natural whole-campaign run. Low/zero-purse resolution, no-Garet branch, alternative Mind Read route on this build, sibling responses and full author visual acceptance remain open. No terrain redevelopment. Historical reports retained. All 62 tracker assignments and 1020 evidence references preserved. 43 baseline failures last known, not rerun. Main untouched.
