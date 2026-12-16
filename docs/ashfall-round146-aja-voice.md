# Round 146 — Aja's voice and political leverage

Base: `8d2cc12c5a` (Round 145 schema-2 migration, local only). Preflight: read generated `STATUS.md`; `aja` and `dialogue` are GPT-owned, active. Approved settlements, author-owned mandatory playthrough and Claude's reservations excluded.

## Source changes

15 existing catalogue messages revised (11372–11378, 11380, 11385, 11388, 11390–11391, 11393, 11396, 11685). Registered exact numeric IDs in `tools/dark_story/phase459_round146_aja_voice.tsv`. All are spoken or thought lines in the optional Tolbi docks and Babi palace Aja content. No new messages, no vanilla replacements, no scene, map, battle or flag changes.

- The merchant's desperation contrasts with Aja's controlled instructions. Her purchase of the Kalay creditors' claims, the merchant's retained home, her wage offer and his existing debt are preserved.
- Optional dock Mind Read now hints at Aja's prior failure without naming her origin or adding a specific backstory event. Isaac's known/unknown Alderwatch responses remain separately gated. No later scene depends on reading her mind.
- The palace grain-for-route-records exchange emphasizes her manipulative leverage. Her thoughts express interest in cutting supply roads, not a gratuitous confession. Existing witness flags and private wage statement remain unchanged.
- This advances N6/N9 and the voice portion of N1, not the complete midgame gap (N4). No new reveal beat, no protected dialogue edit, no mandatory campaign edit. Additional convergence or mandatory scenes require author coordination.

## Validation

- 7 focused pytest tests passed, including original Aja departure/wage and campaign callback host checks and Rift gate regression.
- 13,155 catalogue messages; 6,931 TSV rows verified; 8,453 static story contracts passed.
- 1,753 layout-checked messages, maximum width 27, zero violations; new test checks all 15 revised rows and three-line pages independently.
- 280 protected Heart/??? messages unchanged; narrative engine zero new proven findings; beat ledger zero errors (empty thread list; does not yet verify future beats).
- Native compiler and mGBA unavailable; no ROM build, screenshot or native acceptance. No remote write or merge. Preserve all prior evidence.

Next: rotate into remaining optional Observatory architecture or other independent gameplay requirement; later review the revised Aja dialogue on a real build and address remaining narrative gaps with author coordination. Broad Aja and dialogue requirements stay open.
