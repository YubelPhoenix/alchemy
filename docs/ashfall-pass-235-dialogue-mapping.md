# Pass 235 — Dialogue mapping: correct the unit of analysis (B7)

Baseline c93e52be8410b59e1c236b8c4d7c57b4ea665779; inspected development commit 62c133d460501434a06ba4aff057c57f558d9874. Static source evidence only; not gameplay. No text, event, actor, map or flag modifications.

The earlier worklist keyed the current PO by context with setdefault. The repeated literal context `message` therefore collapsed thousands of distinct numeric IDs. An unresolved count from that method is not a reliable denominator for actual dialogue coverage. Recount by numeric ID: 11908 development entries, 10723 baseline entries, 5231 matching normalized word sequences at the same numeric ID, including 4331 with generic context and 900 with unique contexts. This is a lexical comparison, not a semantic equivalence test; controls and punctuation are ignored, and repeated text/empty slots are included. The baseline has fewer entries; do not assume all IDs still align semantically. Generic records include menu strings and indexed tables, not just NPC dialogue. Do not infer that all 5231 are dialogue needing rewrite, or that they are identical to Claude's 2,426 unresolved set.

## Focused source inventory

| Source | Named IDs | Actor-trigger IDs | Constant-offset IDs | Generic offset IDs |
|---|---:|---:|---:|---:|
| log_rooms_b.c | 27 | 17 | 0 | 0 |
| tolbi_games.c | 41 | 19 | 0 | 0 |
| lacquer_rooms_b.c | 50 | 32 | 0 | 0 |
| cottage_rooms_c.c | 15 | 5 | 0 | 0 |
| djinn.c | 29 | 0 | 5 | 0 |
| item.c | 43 | 0 | 3 | 2 |
| status.c | 31 | 0 | 13 | 11 |
| file_screen.c | 8 | 0 | 3 | 2 |
| psynergy.c | 20 | 0 | 0 | 0 |

The accompanying CSV records 365 source evidence rows across 272 distinct numeric IDs; 73 distinct IDs have explicit talk/Mind Read actor trigger rows, and 15 generic-context IDs are identified by constant-offset source expressions. Categories overlap. This is a targeted nine-file sample, not a complete mapping of the original unresolved population. It distinguishes direct actor bindings from source references and offset expressions. It does not promote a function-local reference to an actor identity, or infer an actor from a nearby comment. Constant offsets identify static expressions, not verified runtime execution; dynamic indices, macro-expanded ranges, continuation pages, assembly and shared event dispatch need additional tracing. Shared overlay source filenames are not necessarily individual playable maps.

## Decisions and remaining work

Preserve existing catalogue. Expand to full source inventory, then trace indexed groups with their actual bounds and caller/event ownership. Preserve unresolved as unresolved. The user's natural playthrough remains necessary for route reachability. No broad dialogue rewrite, no new IDs or flags, no main changes.
