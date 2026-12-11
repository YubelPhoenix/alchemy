# Round 117 — coordinated generator adoption and guard reconciliation

Preflight: GPT Round116 `9113d30f04`, authoritative Claude generator commits `0ad4000cca`, `0467124679`, `7527a18cb6`; Hollow Roots combat base `0a4f250e9d`. No game source edits authorized. Hollow Roots and Worldforge remain Claude-owned, including maps, events, and balance. The author's mandatory campaign is outside scope.

## Separate guard handoff
The exact Claude combat commit is present in recovered Git history. On an isolated worktree, all six reported stale guard assertions reproduced. Updated only the four guard modules and added a scoped helper and independent append checks. Earlier formation, enemy and encounter-zone rows remain identical to the pre-handoff parent `f7c9f14fb9`; message IDs 12682–12689 and full appended entries match `0a4f250e9d`, with no duplicate ID. Protected source files remain exact except the explicitly reviewed append. All 21 selected tests passed. Reconciliation commit `fcdab22223855f471590dc3d3c832edff07116f7` is based on `0a4f250e9d`, not on the newer GPT game branch; bundle/patch provided for Claude to apply to his current branch and rerun. No claim of remote CI or full branch integration. The later GPT game branch has additional combat allocations and must not be overwritten with this older snapshot.

## Generator adoption
Recovered exact upstream Map Factory files from Claude `7527a18cb6`; Git blob IDs verified:
- mapfab.py `72f5c31e2e9f2face6704e03c989a0515c25cfe2`
- reservations.py `ba739a8eb323cb337aed8f5eb1d0a542915ef6c2`
- test_regenerate.py `c8c89f7512cd63e306bf30fb16f286bff4e267dd`
- test_reservations.py `308191ca0f05a12d6d264741e38c2cdafbc6cdb8`

Three-way merge against the actual earlier `0a4f250e9d` Map Factory base preserves newer local construction features; only the four generator/test files changed. No Worldforge code imported in this round. All 13 focused upstream tests passed locally. Full Forge suite interrupted at its time limit (25 ordinary passing results recorded before interruption; no completed full-suite result). Real expanded Archive spec rebuilt twice in a disposable output directory using the authoritative implementation; all 5,472 existing layer cells and table prefixes preserved, three rendered provenance snapshots saved each time. No discard-edits or accept-pixel-changes override. This replaces the isolated Round116 preservation transcription for future builds. Existing older maps without provenance still need explicit locked-area review and an independent initial pixel comparison, as the first locked rebuild cannot prove prior composite art/palette equality. No production maps regenerated.

## Status
8,432 story contracts passed; 62 assignments preserved, zero structural release blockers; no assignment upgraded. No native game test or new playable content in this tool-only round. Local demo build outputs are not a normal baseline ROM/ELF pair; use a clean default rebuild for the next native game test. The verified Round116 default ROM is retained separately. No remote push or merge to main. Next round return to GPT-owned substantive content; full Forge run and Claude's latest-branch guard retest remain pending.
