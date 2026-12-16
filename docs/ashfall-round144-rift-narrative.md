# Round 144 — optional Rift narrative remediation

Base `e335de71f33e4b9d46a9f6d13adaadcfdde4b902`. Scope: GPT-owned optional Rift, character voice and continuity. No mandatory source edits, settlement redevelopment, Claude assignments or tracker-schema migration.

## Implemented

Nine existing English messages revised and registered in `tools/dark_story/phase459_round144_rift_voice.tsv`: 12530–12531 (voluntarily shared Survey evidence), 12656–12658 (two examined traces), 12850–12851 (familiar Vale and Kalay fragments), 12985–12986 (earned Suhalla callback and Heart's subordination). No new IDs, no new vanilla replacements, no changes to flags, maps, battles, rewards or protected dialogue. A voice guide now records the editorial approach. The changes address portions of N3/N6/N8 and remove vague advice, but do not close structural narrative findings. N8 still needs a native review of behavior and staging; protected dialogue remains unchanged.

## Correction to N11 in Claude's review

The Rift callback #11039 is not dependent on the optional Lalivero coda. Current `LamakanDesert_AshJennaFinale` always shows #10868 (`MsgDarkFinaleJenna3`, she knew an Isaac and a Garet from her world) and #10872 (`MsgDarkFinaleJennaThreat`, her world was destroyed), before setting `FLAG_DARK_FINALE_DONE`. Current source has one setter, in Lamakan. `UmbralRift_TalkToMystery` checks precisely that flag before showing #11039 and #11040. The actual extracted branch was executed for all four combinations of Lamakan and Lalivero flags. No gate change needed; legacy saves/native routes not independently tested. Claude's broader convergence concern remains valid, but the premise already reaches the player before Tolbi on this route. Review counts based on message names are not exhaustive.

## Validation

- Effective catalogue: 13,155 messages, 6,916 TSV rows verified.
- Protected Heart/??? text: 280 messages, zero violations.
- Layout: 1,753 messages, 2,135 pages, maximum width 27, zero violations.
- Story contract: 8,437 checks passed.
- Narrative engine: zero new proven findings.
- Focused host tests: seven passed, one unrelated infirmary test deselected; covers actual conditional source for both trace reads, Lamakan recall, Survey disclosure and postbattle Heart order.

Native compiler/mGBA unavailable here. No fresh ROM, emulator captures, native acceptance, remote CI or main merge. Preserve all prior evidence and closed assignments. Next: native readback on the combined build, then rotate to other GPT-owned unfinished work. Coordinate any canonical voice restoration in the author's campaign and do not invent new story revelations.
