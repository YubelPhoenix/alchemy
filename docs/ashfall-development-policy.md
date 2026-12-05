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

## 5. Tracker integrity

- All 55 assignments in `docs/ashfall-master-tracker.json` and all 15 location manifests are preserved.
- Never remove an unfinished assignment, lower an acceptance standard, hide a failed test, reset a stale development
  date, or record diagnostic gameplay (patched-save starts) as natural campaign acceptance.
- Check with `python3 tools/qa/master_tracker.py` and `python3 tools/qa/location_manifest.py check --show-open`.

## Record

- 2026-12-05: agreed. Shared integration head at agreement: `dev/pass-398-integration` at `0aeee47c`.
