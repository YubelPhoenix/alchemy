# Pass 459 — Round 171 — Mournhollow cottage review candidate

Active parent `eda68fef111eb62d7f05db9cc74327da1ac4571f`; isolated candidate source `eaa99d0f8122d30688a59adcbb4a9c0b2d544e63`, branch `gpt/round171-cottage-review`. **Not included in active continuation or integration**: schema-2 tracker marks Mournhollow `hold_approval_recovery`, development deferred and release pending. Selecting this area for development was a scheduling mistake; exact individual author approval was not recovered. Preserve the candidate for review rather than silently overwrite possibly accepted content. No release signoff or requirement closure. No GitHub refs changed. No mandatory playthrough, Claude-owned content or terrain changed.

## Candidate implementation

Map Factory source-cell serialization, native 8x8 wall tiles and Assetforge connectivity check. Cottage expands from 16x19 to 20x19, flat walkable cells 48→93, all original flat floor coordinates retained. One duplicate bed removed, complete window preserved, right wall relocated, pottery moved to new alcove, original rug/entrance and clue at (7,8) unchanged. Three append-only metatiles, one raised collision shape, one additional inspectable jar at (14,5) (behavior 51). New English environmental line 13157 (dried beans); no flag, item reward or change to the four required clues. The shared gaol.c edit is exactly limited to one new cottage function and trigger; original scene tables, exits, all other scene functions and original dialogue exact. No Townforge regeneration, no new scene, no vanilla dialogue replacement. Existing drawing clue remains unmarked by new artwork; visual approval and furnishing refinement open. Four source preview iterations corrected window repeats, bed fragments and lower edge seam; retained in evidence archive, not represented as native screenshots.

## Exact candidate tests

Pinned offline native ARM build passed all executed overlay capacity checks. ROM SHA256 `654a45fcba72691a39361326b4bb2fb99b7504210877f57ffd01e1d6d4488184`; ELF SHA256 `775c1576b4527564c03e5edfe67746a5405f745b71545db141ddad8aa062928f`.

- 32-step headless mGBA 0.10.5 cottage diagnostic: new annex traversal, jar dialogue and no clue flags, native Save/Continue in annex, original clue acquisition and reciprocal exit.
- 120-step existing full Mournhollow investigation diagnostic: four independently acquired clues, reconstruction questions, return and Save/Continue.
- Both use patched diagnostic starts, not naturally earned world access. Both reports match exact candidate ROM and ELF. Sampled principal actor and jar visible, dialogue readable; no exhaustive visual signoff.
- Six focused host tests passed (including new scope and collision tests), 8,468 static story contracts, 1,755 messages / 2,138 pages, maximum width 27, zero layout violations. Initial host assertion pointed at solid right wall (16,9); corrected to actual floor (15,9). First native runner attempts failed because default paths targeted absent Claude checkout; explicit local ROM/ELF corrected startup. All logs retained. Full repository suite and remote CI not rerun.

## Active continuation

Candidate is held on separate branch and incremental candidate bundle. Active source resumes Round 170 exactly, plus this report and tracker history note. Do not apply candidate absent confirmation of Mournhollow scheduling; no reapproval assumed. Prioritize active GPT-owned Observatory lower chambers/connected route next, then maritime gameplay; check current tracker and ownership before source changes. Keep user-owned mandatory natural playthroughs and Claude reservations untouched.
