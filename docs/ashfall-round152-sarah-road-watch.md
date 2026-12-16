# Round 152 — Sarah road-watch relay and acceptance reconciliation

Base: 0f0fe59215 (Round 151). STATUS preflight: Sarah and continuity are active, GPT-owned; optional dialogue only, no mandatory playthrough, map, terrain, or Claude-owned work.

## Implementation
The existing Xian road-watch discovery can now be reported to Sarah at her optional Kalay encounter rather than waiting until Lalivero. Reuse the same three registered messages, earned discovery flag and one-time relayed flag; preserve the Lalivero fallback for players who skip Kalay or acquire the clue later. The report occurs before the optional spar choice and does not depend on winning the spar. No message text, flags, battle, item or mandatory route changed. This is a partial remedy for the midgame investigation gap, not full arc acceptance.

## Acceptance correction
The author explicitly confirmed on Dec 10 that Astral Circlet verification was already completed earlier that day. Remove equipped-effect verification from the active Observatory requirement; preserve the remaining continuous lens route, world entry/return and bypass requirements. No new native test is claimed. The exact earlier equipped-effect trace was not recovered in this round; do not reopen this accepted subtask absent a documented regression. The abandoned untracked Circlet test was discarded.

## Validation
Focused host suite: 9 passed, 1 existing expected failure. Extracted actual Kalay and Lalivero relay gates exercised for all eight combinations of earned/relayed state and first meeting, with repeat interactions, original message order and speakers. No native compiler or mGBA available locally; native optional dialogue, actor staging and persistence on the current build remain open. No new map or asset needed.
