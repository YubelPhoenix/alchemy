# Battle bank capacity (Pass 459, Claude)

Branch `claude/battle-bank`, cut from `dev/integration` (688a071e72). One data change, `games/tbs/objects.tsv`;
no source, header, save or script changes.

## Problem
The battle code and data link into the far-call bank `rom_main_07`. Its start is pinned in `main.ld`, and so is
the next bank's. GPT's English build has **304 bytes** left in it. Twice before, room was borrowed from the
padding after `rom_main_08` by moving that bank's start (0x400, then 0x600; see the comment in `main.ld`). That
padding is now shared out, so borrowing again only shrinks `rom_main_08`.

## Change
Two pure-data objects leave the battle bank for the open end of the ROM (`rom_tail_02`, appended after its last
object):

| Object | What it is | Rows | Bytes (static count) |
|---|---|---|---|
| `battle/formations.c` | `gFormations` (enemy formations), `gBattleFormation_LevelMatchedEnemies` | 412 × 16 B, 20 × 2 B | 6592 + 40 |
| `battle/debug_presets.c` | `gDebug_PartyPresets` (debug party presets) | 333 × 20 B | 6660 |

The expected gain is about **13.3 KB**, so roughly 13.6 KB free in `rom_main_07` (304 B + 13,292 B, before
alignment). Neither bank's start moves.

## Why it is safe (static reasoning)
- **Both are const C data**, read only through their symbols from C (`battle/battle/formation.c` and
  `battle/battle/debug.c` load their addresses from literal pools). No assembly or tool refers to their
  addresses (`git grep`: the only other uses are source-text checks in `tools/qa` and `tools/dark_story`).
- **The ROM tail already holds battle code and data:** `battle/party_join`, `battle/regenerate`,
  `battle/mystery_backdrop` and `battle_anim/aja_effects`. Thumb `BL` reaches all of it, and data needs no reach
  at all.
- **They are appended at the end of `rom_tail_02`**, so nothing before them moves. That includes the resource
  directory at its head, whose entry addresses scene code stores (for example `gSaveBlock.special =
  &ResourceId_...`). Only `rom_tail_03` (new sprite frames, symbol-referenced) moves, by the same 13 KB.
- **Inside the battle bank**, `battle_vars` (symbol-referenced `.rodata`) moves down by the size of
  `debug_presets`. Nothing refers to it by number.
- **Saves hold formation ids, never addresses**, so Save/Continue is unaffected in principle. That still needs
  checking natively.
- The generated linker scripts were checked with the project's own `ags-objects`. Against `dev/integration`,
  the only difference is the two lines moving from `rom_main_07.ld` to the end of `rom_tail_02.ld`.

## Not verified (needs a native build: Claude's workspace has no ARM compilers or network)
1. `make tbs-en` links, and `tools/ci/bank_headroom.py games/tbs/main.ld out/tbs-en/tbs-en.elf` shows
   `rom_main_07` free ≈ 0x3500 or more. Record ROM/ELF SHA-256.
2. Random encounters and fixed battles draw the right formations: GPT's field-verify set (goma, altin-flood
   victory and defeat, tret, fuchin, lamakan, survey-alcove, ossuary) plus one level-matched formation.
3. Debug party presets load (`DebugParty_LoadPreset`), since the runner's diagnostic fixtures use them.
4. Save/Continue: an old save made on `dev/integration` loads and battles on this build.
5. Battle animations and sprite frames (`rom_tail_03` moved): one battle with an Ashfall sprite and one
   with an Aja effect.

## Further capacity if ever needed
- `ability_staging.c` and the larger tables in `battle_data.s` are the next candidates. `battle_data.s` is
  assembly, so it needs checking for PC-relative loads first.
- New battle code should go into `rom_tail_02` objects by default, as `party_join` and `regenerate` do. The
  pinned bank is for code that must stay beside the original.

## Recovery
Revert `games/tbs/objects.tsv` to `dev/integration` (one commit).
