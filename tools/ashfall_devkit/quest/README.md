# quest_gen v1 — data-driven quest/event generator (host tool)
`python3 quest_gen.py plan CONFIG.json REPO` prints a reviewable unified diff, touching nothing. `apply` writes it (use an isolated worktree). Or package it: apply in a scratch worktree, then `ashfall_exchange.py create` to get a manifest+patch GPT can dry-run with `ashfall_exchange.py apply`.

## What it generates (append-only; never edits an existing function, message or trigger row)
- Flags: next free values in 0xa0d-0xee1 (not in flags.h, registry, retired, or any 3-digit hex literal in src); defined in flags.h (the define is the registration).
- Messages: appended at the end of games/tbs/text/en.po, contiguous IDs, named Msg<Quest><Key>, auto-wrapped 27x3 (author-formatted text with `\n` or `{}` controls is left alone).
- `games/tbs/src/scene/quest_<id>.inc` with one event function per NPC; one `#include` line after `include_after`; one trigger row per NPC inserted BEFORE the actor's existing row.
- Overlay imports: every engine symbol used is added to `games/tbs/src/scene/import/<scene>.s` (missing = link error; found and fixed during testing).
## Trigger ordering (Scene_FindTrigger takes the FIRST match)
Per NPC actor: no TALK row -> insert; exactly one CONDITION_ALWAYS row -> ours goes first and the event CHAINS to the original (MSGNO message or EVENT handler) when the quest has nothing to say, so nothing is suppressed; any other shape -> rejected with a message.
## Steps
say, say_leader, ask{yes,no}, if{cond,then,else}, set, clear, give_coins{once_flag}, take_coins, give_item{once_flag,full_say} (inventory-space check), take_item. Conditions: flag, not_flag, has_item, coins_at_least, all, any. `when` guards (first true wins) give stages/repeat/abandon-resume; `chain_first` runs the NPC's original line before the offer.
## Not implemented (rejected loudly): battle steps, Mind Read, multi-count items.
## Evidence
- Both examples: generated, native-compiled in isolated worktrees (overlay +1,176 B / +1,084 B, 24.5 KiB free), alloc_manifest 0 errors, dialogue fit 0 new regressions, patches dry-run clean onto dev/pass-214.
- NOT done: emulator verification of the quest flow (needs the scenario runner). Item flow, coins, yes/no and save/reload persistence are untested at runtime. Treat as compiled, not played.
- Built against dev/pass-214 @ 31db393858, NOT Pass 245: GPT should dry-run the patches or rerun `plan` on its tree.
## Known limits
- `give_item` once_flag reuses the accepted flag as the once-guard. If the player later discards the item the quest cannot re-give it.
- Delivered state is a flag; the herb item is not auto-removed if the player never delivers.
- Optional battle example not provided: battle steps need an encounter zone + return-scene wiring (see suhalla_gate.c) that v1 does not generate.
