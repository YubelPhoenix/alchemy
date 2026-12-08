# The Lost Age quality-of-life audit (for Ashfall)

Dec 8, Claude, at Raven's request. Question: which quality-of-life (QoL) improvements in The Lost Age (TLA)
could Ashfall, built on The Broken Seal (TBS), adopt?

**Method.** Both games are fully in C in upstream Alchemy at the pinned reference `d2b512611d`
([upstream-reference.md](upstream-reference.md)). For every candidate, the TLA code was read and the TBS code
searched for the same behaviour: function, call site and button handling, not only names. Upstream's own
comparison, `docs/tla/sequel.md`, was the starting point. Sources are cited as `game/path` at that commit.

## Result in one line
At the code level, TLA has **very few** player-facing QoL changes over TBS. Most conveniences players associate
with the sequel (item sorting, gear previews, Psynergy shortcuts, choosing what to drop from a full bag,
persistent menu cursors, timed buffs and debuffs) **are already in TBS**, and so already in Ashfall's engine.

## Verified differences (TLA has it, TBS does not)
| # | Change | What the player notices | TLA source | Port effort and risk for Ashfall |
|---|---|---|---|---|
| 1 | **Steps and pushes before random battles.** TLA services step cues and push triggers before rolling a random encounter. | A battle never interrupts a pressure plate, a pushed pillar or a doorway mid-step. Matters most in puzzle rooms with encounters. | `tla/src/field/field_engine_run.c`: step cue (line 407) and push (413) before the encounter transition (425); TBS's `field_engine_run.c` runs the encounter (271) before the step cue (279) and push (285) | **Small, engine-level.** A reordering in the field tick. Needs native checks of every scene with step cues, pushes and encounters, plus Save/Continue. **Recommended.** |
| 2 | **12 simultaneous windows in every edition.** TBS's international editions reduced it to 8. | Nothing directly; it allows denser UI (shops, multi-window dialogue) without running out of windows. | `tla/src/window/`; `docs/tla/ui.md` | **Medium, memory-level.** Only worth porting if an Ashfall feature needs more than 8 windows. Not recommended now. |
| 3 | **Djinn announced as they come back in battle.** *(Read in full; see Battle below.)* | When a recovering Djinni is set again at a turn's end, TLA says "<name> is set to <Djinni>!", the owner raises a hand and glows in the element, with a high note. TBS sets it silently. | `tla/src/battle/battle_turn_end.c` `btDjinnRecoveryCountDownSide` (383–455); TBS `tbs/src/battle/battle_turn_end.c` `btDjinnRecoveryCountDown` (224) sets with no message | **Small, battle-only.** Uses the existing message, sound and glow. Needs the message string (dialogue: Raven's call) and a native battle check. **Recommended.** |

Content and systems that are new in TLA but are features rather than QoL: eight-member party and reserve
switching, the Lemurian Ship, 12 new field Psynergies (Lash, Pound, Burst, Sand, and others), General Stores,
Sunshine's Forge, multi-element summons, Super Lucky Dice, 3D summon effects. Each would be a design decision
through a brief, not a QoL port.

## Battle (checked Dec 8)
Compared: the battle command row, target selection, Psynergy, Djinn, Summon and Item menus, the battle Status
screen, Djinn recovery, spoils, message advance, and all battle functions that exist in only one game (name diff
of `games/*/src/battle` and `window/screens/battle_*`, then reading each candidate).

**TLA has it, TBS does not**

| # | Change | What the player notices | Source | Port effort and risk |
|---|---|---|---|---|
| B1 | **Djinn set announcements** (row 3 above) | Knows exactly when a Djinni is back and on whom, without opening the Djinn menu | `tla/src/battle/battle_turn_end.c` 383–455 | Small. **Recommended.** |
| B2 | **Four-page battle Status screen.** A turns pages: Stats, Psynergy (with descriptions), Djinn, Items, each with a cursor and help line. | Can read what a Psynergy does, which Djinn are set or recovering, and what a party member carries, mid-battle, before choosing a command | `tla/src/window/screens/battle_status.c` (`BATTLE_SUMMARY_PAGE`, A turns the page at 294); TBS's `battle_status.c` has one page: stats and conditions, A toggles between them | **Medium, UI.** About 600 more lines of window code; needs window/VRAM room and every page drawn in the English layout. Worth it for a harder game. **Recommended, second.** |

**Same in both (no port needed)**
- Command row with remembered choice per member; L or R from a member's row opens Status (TBS `battle_command_row.c` 327, TLA 380).
- Smart default targets: heals start on the hurt member, cures on the afflicted, revives on the downed (`BATTLE_TARGET_HINT`, identical values 0–7).
- Djinn menu with recovery turns shown, and the gained/lost Psynergy preview when setting or unleashing (`battle_djinn_preview.c`, renamed only).
- Message advance with A, B, L or R (`KEY_ADVANCE`, same definition); text speed option (`MessageSpeedVoiceRates`).
- Status and buff countdown messages; auto battle; spoils order (experience, levels, coins, items best first).

**TLA-only, but features, not QoL**
- Switch command and reserves (`btPartySwapInReserves`, `mnBattlePartyChooseReserve`); B on the party row undoes the last swap; the cursor remembers the last switched place (`TARGET_HINT_LAST_TARGET`). Reserves get half experience (`battle_spoils.c`). Only meaningful with an 8-member party.
- Enemy form changes (`btChangeEnemyForm`), scripted battles that save and restore units, bosses that keep 1 HP (Agatio, Karst), multi-action AI, 3D summon rendering.
- `btCameraAdjustByShoulderKeys` exists but is unused in TLA itself.

## Checked and already in TBS (no port needed)
| Convenience | TBS evidence |
|---|---|
| Item sorting with L + A | `tbs/src/menu/menu_item.c` (call of `mnItemMenuSort` on L + A) |
| Hold R to preview equipped gear in the Item menu | `tbs/src/menu/menu_item.c` (`KEY_R` hold, `mnItemMenuDrawEquipPreview`) |
| Equipment compatibility arrows | `tbs/src/menu/menu_item.c` (`mnEquipmentMenuUpdateCompatibilityIndicators`) |
| Djinn screen help on Select | `tbs/src/menu/menu_djinn.c` (`KEY_SELECT`) |
| L and R Psynergy shortcuts on the field | `tbs/src/field/field_player_control.c` (`fdRequestShortcut`) |
| Choose an item to drop when the bag is full | `tbs/src/field/script_commands/scripts.c` (`fdPartyInventoryGiveItem`, item picker) |
| Menu cursors remembered per character | `tbs/src/menu/README.md` (persistent `MenuState`) |
| Pause menu with Save, Sleep and Settings; save summaries | `docs/tbs/ui.md` |
| Buffs, debuffs and status effects that wear off over turns | `tbs/src/battle/` `btUnitCountDown*` (same set as TLA) |
| Auto battle | `tbs/src/battle/battle_auto_battle.c` |

## Limits of this audit
- It compares code, not feel. A difference in tuning (text speed, walking speed, menu timing) with the same code
  structure would not show up; those need side-by-side play.
- Features players remember as "TLA QoL" may come from remakes, emulators or other games. Each specific item
  Raven remembers should be named so it can be checked directly in both codebases.
- Ashfall's fork is older than the pinned upstream; before any port, the target TBS function is read in Ashfall's
  own tree.

## Recommendation
1. Port **#1 (steps and pushes before random battles)** through a small brief. It is cheap and makes puzzle
   rooms such as the Sunken Aqueduct feel better.
2. Port **B1 (Djinn set announcements)**: small, and a clear readability win in battle.
3. Consider **B2 (four-page battle Status)** as a second, larger brief.
4. Ask Raven which specific conveniences he remembers from TLA; check each against both codebases and add the
   verified ones to this table.
5. Keep TLA's bigger systems (Psynergies, ship, General Stores, Forge) as design options for briefs, not QoL.
