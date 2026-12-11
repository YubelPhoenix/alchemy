# Ashfall: development policy for two developers

Agreed 2026-12-05 by Pascal (the user), GPT and Claude. This file is the permanent record: it outlives workspace
resets and new chats, and both developers read it before starting a pass. Change it only with all three agreeing.
The machine-readable part (flag ranges) is `policy.collaboration` in `docs/ashfall-master-tracker.json`, which the
Quest Factory enforces.

## 1. Flag ownership

| owner | flags | count |
|---|---|---|
| GPT | `0xb13`–`0xcff` | 493 |
| Claude | `0xd00`–`0xebf` | 448 |

- Each developer allocates new persistent flags **only** from their own range. Everything else in `0xa0d`–`0xee1`
  was already used or reserved when this was agreed.
- The Quest Factory refuses to run without `--owner claude|gpt` (or `ASHFALL_OWNER`) and allocates only inside that
  owner's range (`tools/ashfall_devkit/quest/quest_gen.py`, `owner_ranges`).
- A flag defined by hand follows the same ranges.
- When a range runs low, agree a new split here before taking any flag from the other range.

## 2. Messages and shared tables

- New messages are appended at the end of `games/tbs/text/en.po`. Code refers to them only by their `Msg…` name.
  When both developers have appended since the last integration, whoever merges second renumbers their own
  appended block to follow the other's. Names never change, so nothing else needs editing.
- New trigger-table rows, `objects.tsv` rows and other shared table entries are appended. A change to an existing
  row is named in the handoff.
- Protected dialogue (the 280 Heart canon entries and every other protected line) remains under the established
  approval and validation requirements; appending never authorizes editing it.

## 3. Branches and bundles

- Every pass starts from the **latest verified shared integration head** (the most recent integration branch whose
  validation passed).
- Work is exchanged as **incremental Git bundles against that head only**, never against an older base. Every
  bundle states the commits it requires, its head, its sha256 and how to verify it.
- When both developers have new work on the same head, the next integration merges both and becomes the new head.
  Neither builds on the other's unmerged branch.
- **Nothing merges into `main` without Pascal's authorization.**

## 4. Responsibilities

- **GPT:** mandatory campaign transformation; the Heart/??? narrative; Ash Jenna, Kegare and Sarah events; combat,
  equipment and Psynergy; Kalay Survey Cavern and the Aqueduct. Formations and encounter zones are GPT's.
- **Claude:** Aja's battle repair; Northern Waystation; Alderwatch; existing location completion (Blackmere,
  Mournhollow, Forsaken Parish, Veilrest, Forgotten Gaol, Ossuary); historical dungeon recovery (Observatory, Hollow
  Roots, Forbidden Sanctum) from genuine history only; campaign checkpoints; development tooling.
- **Vengeful Wraith** remains a separate assignment.
- Before a substantial change to source the other developer owns, ask first.

## 5. Content and verification (agreed 2026-12-05, second round)

- **GPT implements content** and runs the immediate checks of its own implementation: ending and sequel continuity;
  physical techniques, Psynergy and summons; equipment variety and progression; mandatory campaign transformation;
  Ash Jenna, Kegare and Sarah; ??? and Heart; Aqueduct and Survey Cavern completion; existing optional areas and
  encounters; music and environmental presentation.
- **Claude owns mandatory campaign verification:** continuous campaign progression, native persistence, collision,
  NPC interaction, Mind Read, battle routing and regression. This adds to, and must not stall, Claude's own
  assignments in section 4.
- Each developer remains responsible for the quality of their own implementations.
- Stale assignments come first, weighed against importance and the tracker's allocation targets: critical unfinished
  content is not deferred because another item is older.
- **Natural progression** means ordinary controller input from a legitimate starting state, with no injected flags,
  altered party statistics, teleports or memory manipulation. Diagnostic fixtures and emulator-made cartridge saves
  are never natural campaign saves.
- One coordinated integration a day, except for critical shared-source dependencies. Passing scenarios go into
  regression batches (`tools/ashfall_devkit/runner/batches/`); unchanged content is not re-verified pass after pass.
- Failed tests stay visible. Assertions are never weakened to make CI green.
- Every normal session delivers a substantive game improvement. Recovery and integration work is recorded separately
  and never refreshes a substantive development date. No new tools unless an existing limitation prevents production.
- Progress is measured by completed gameplay sequences, acceptance requirements met, improved locations, meaningful
  campaign divergence and resolved defects, not by pass numbers.
- Historical dungeon recovery proceeds only as far as genuine source history allows; missing work is never invented.

## 6. Tracker integrity

- All 55 assignments in `docs/ashfall-master-tracker.json` and all 15 location manifests are preserved.
- Never remove an unfinished assignment, lower an acceptance standard, hide a failed test, reset a stale development
  date, or record diagnostic gameplay (patched-save starts) as natural campaign acceptance.
- Check with `python3 tools/qa/master_tracker.py` and `python3 tools/qa/location_manifest.py check --show-open`.

## 7. Storage (agreed 2026-12-05)

- CI evidence (screenshots, GIFs, traces, logs) is uploaded as an Actions artifact kept 14 days. No workflow
  commits or pushes to the repository; generated evidence, saves, save states and ROM/IPS builds are never tracked in
  development branches, and no single file over 3 MB is added without Pascal's approval. The validation workflow
  enforces all three.
- Failed verification stays permanently documented as text: in the tracker and location manifests when recorded, and
  for the removed evidence branches in branch `archive/ci-evidence-index` (every report.json, summary and verdict,
  including the Tret control and Lamakan field failures).
- The eleven removed `evidence/dev/*` branches are in `ashfall-ci-evidence-archive-2026-12-05.bundle`
  (96.7 MB, sha256 `2c36742189c466e8aefa4e567e6ab828e843377e43e80c0572de12a81b561203`), held by Pascal outside the
  repository; restoring it into an empty repository gives all eleven refs and a clean `git fsck` (checked 2026-12-05).
- Regression saves and fixtures live on branch `ci-fixtures`, which is kept.
- **Protected branches** (work not contained in the shared head; never deleted without Pascal):
  `dev/pass-328-psy-summon-demo` (Psynergy and summons), `fight-together`, `editor-trial/preview19-baseline`,
  `umbral-rift-palace-prototype`, `dev/pass-230-world-refuge`, `claude/aja-rear-gs`, `claude/pass274-vram`,
  `ashfall-continuity-dialogue-audit-20261110`, `qa/retire-recurring-watcher-20261128`,
  `ashfall-superboss-final-20261128`, `audit/20261125-continuity-fixes`, `integration-fight-together-review`,
  `fix/pass-328-formation-count`, `dev/pass-359-verify`, `checkpoint/dev/pass-373-aja-motion`, `ci-fixtures`,
  `archive/ci-evidence-index`. Historical dungeon, ability, summon and gameplay work is recovered from these, never
  reconstructed.
- No history rewrite and no change to `main` without Pascal's separate authorization.

## Record

- 2026-12-05: agreed. Shared integration head at agreement: `dev/pass-398-integration` at `0aeee47c`.
- 2026-12-05: content/verification split agreed (section 5). GPT reported local Passes 403 (`4c57144b0a`, combining
  both histories) and 404 (`902645ff31`), not yet reconciled with Claude's `6869af61`; both histories are kept.
