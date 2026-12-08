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
| 3 | **Djinn recovery countdown per side.** | Minor change to Djinn recovery timing display or logic in battle (exact behaviour to be read before any port). | `tla/src/battle/` `btDjinnRecoveryCountDownSide` | **Unclear value.** Read fully before proposing. Not recommended now. |

Content and systems that are new in TLA but are features rather than QoL: eight-member party and reserve
switching, the Lemurian Ship, 12 new field Psynergies (Lash, Pound, Burst, Sand, and others), General Stores,
Sunshine's Forge, multi-element summons, Super Lucky Dice, 3D summon effects. Each would be a design decision
through a brief, not a QoL port.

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
2. Ask Raven which specific conveniences he remembers from TLA; check each against both codebases and add the
   verified ones to this table.
3. Keep TLA's bigger systems (Psynergies, ship, General Stores, Forge) as design options for briefs, not QoL.
