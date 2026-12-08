# Dungeon design brief: Sunken Aqueduct

| Field | Value |
|---|---|
| Master tracker assignment | `docs/ashfall-master-tracker.json` entry `aqueduct` (Dungeons; status open; quality gates all `review_required`) |
| Location manifest | `docs/locations/aqueduct.json` |
| Earlier design records | `docs/ashfall-pass-372-aqueduct-design-review.md` (Pass 372 proposal, Pass 376 correction, Pass 377 implementation) |
| Brief status | **Draft for author approval.** Nothing in section 9 is built. |
| Owners | design decisions: Raven · brief, plans and later generation: Claude · native verification and tracker: GPT/Ayre |
| Source checkout | Pass 457 at `688a071e72` (Claude's `d831b98306`). Ayre reports the location manifest and tracker at `8e7a67e3a9`; Claude has not received that commit, so anything that changed after `688a071e72` must be reconciled before implementation. |
| Floor plans | `sunken-aqueduct/plans.py` (cell grids per state, `python3 plans.py OUTDIR`), `sunken-aqueduct/plans.png`, `sunken-aqueduct/plans.txt` |

## 1. Identity
- **Premise:** an abandoned waterworks above Altin whose last operators deliberately cut off the lower
  channels to save their reservoir, leaving the downstream irrigation channel dry.
- **Theme and mood:** restrained, atmospheric, mechanical. Quiet stone halls, constant falling water, and a sense
  that the building still works and is waiting for someone who understands it.
- **Signature mechanic:** redirecting water to change which routes exist. Closing an inlet drains a basin into a
  walkable bed; opening the outlet lowers the collector; releasing the regulator empties the lower reservoir. Every
  route the party gains is a place water used to be.
- **What the player should remember:** standing on the regulator balcony as the lower reservoir drains, and walking
  down into the bed to find the passage the keepers sealed under the water.

## 2. Campaign fit
- **When:** optional excursion after Hydros, before Lamakan (existing pre-Hydros lock kept).
- **Party:** four members. **No Psynergy is required.** The mechanism is wheels, gates and inspection. Any later
  optional Psynergy touch needs a confirmed list of what the party has at this point (open question 1).
- **Mandatory bypass:** the main Altin-to-Lamakan trail remains complete without entering. The Aqueduct stays a side
  spur.
- **Narrative purpose:** the restored channel helps Altin recover after Hydros. It must not explain the Hydros flood
  or the desert, and it is not the Kalay palace aqueduct. The keeper's record shows a hard local choice ("we sealed
  the lower channels to save our reservoir"), not a villain.
- **Coordinates kept:** world cave icon (6992,1732), world return (6944,1732) facing west; gallery entrance 1
  (248,424) facing north, entrance 2 (248,24) facing south; regulator entrance 1 (152,296) facing north.

## 3. Existing functionality (keep)
| What | Where | Evidence |
|---|---|---|
| Two native scenes: AqueductGallery (32x28), AqueductRegulator (24x20) | `games/tbs/src/scene/gaol.c`, `map_editor_aqueductgallery`, `map_editor_aqueductregulator` | registered resources, Pass 378 |
| Seven progression flags | `FLAG_AQUEDUCT_WEST 0xaf2`, `OUTLET 0xaf3`, `EAST 0xaf4`, `INSPECTED 0xaf5`, `GAUGE 0xaf6`, `DRAINED 0xaf7`, `REWARD 0xaf8` | restored on scene entry; cartridge reloads verified |
| Ring claim flag | `FLAG_AQUEDUCT_RING_CLAIMED 0xb3a`, separate from the Vial | Pass 457 report 574 |
| Order enforced in code | West → Outlet → East → Inspect; Gauge → Drain → Reward | `AqueductWest/Outlet/East/Inspect/Gauge/Drain/Reward` |
| Packed water-state strips (gallery five states, regulator two) | `sAqueductWest`, `sAqueductOutlet`, `sAqueductEast`, `sAqueductRegulator`, `aqueduct_strips.inc` | mechanism checker 6 states, 0 errors |
| Rewards | Regulator Ring (item 0x0d, rare, all party, +12 PP, +15 Mercury resistance) and Vial | reward, repeat, full-bag retry, equip verified |
| Keeper's record | `MsgWeyardAqueductMaintenanceRecord` | Pass 457 |
| Messages | `MsgWeyardAqueduct*` (West, Outlet, East, Inspect, Gauge, Drain, Need*, Repeat, Reward, Empty, Full, Ring*) | dialogue guard |
| Altin callback | green-dress resident's restored-channel line only when `FLAG_AQUEDUCT_DRAINED` | reports 579-580 |
| Public candidate access | after Hydros, resident route clue, Lamakan bypass | 100-step world-to-reward-and-return run |
| Water art and animation | Set43 water and waterfall tiles, four gallery and two regulator cascade mouths | gallery crops animate; regulator capture pending |
| Native routes | 80- and 84-step four-member diagnostics, Save/Continue | reports 532, 571-574 |

Open items carried over unchanged: author visual acceptance, natural (unseeded) arrival, regulator cascade capture,
isolated Mercury-resistance readback, and two Pass 456 failures kept as history.

## 4. Set-pieces
1. **Grand intake gallery** (existing gallery scene, rebuilt within its 32x28 and entrances). The player enters on a
   raised dry spine and sees the whole hall at once: four cascades falling from the north wall into two header
   pools, two flooded basins either side of the spine, a backed-up collector across the south, and a dry
   downstream channel. The problem is readable before any text. *Hand-designed layout; native Mercury Lighthouse art
   drawn by the hall brush; cascades and pools from existing Set43 water.*
2. **Regulator chamber overlooking the lower reservoir** (existing regulator scene, proposed enlargement). A
   balcony with the pressure gauge and the regulator wheel, separated by a balustrade from a broad reservoir that
   two more cascades fill. *Hand-designed composition, the balcony edge and reservoir hand-placed.*
3. **The previously submerged passage (final reveal).** Releasing the regulator drains the reservoir while the
   cascades keep running in a channel round its edge. A gate in the balustrade opens to stairs down into the wet bed,
   and an arch in the reservoir's south wall, under the old waterline, leads to the keeper's vault with the record,
   the Ring and the Vial. *Hand-built; this room is the payoff and must not be generated.*

## 5. Progression
Each step keeps its existing flag. A stuck player always has the inscription and the visible water state to read.

| # | Player sees | Player does | What changes | Flag | Teaching role |
|---|---|---|---|---|---|
| 0 | Dry outflow channel at the entrance; flooded basins; maintenance inscription | Reads the inscription (`N`) | nothing | none | the goal: restore the outflow |
| 1 | West sluice wheel on the spine | Turns it | West inlet shuts; the west basin drains through the collector, revealing steps down to the maintenance ledge | `WEST 0xaf2` | **teach isolation:** closing an inlet empties its basin, and the bed becomes a path |
| 2 | Outlet wheel on the ledge, the collector churning behind a shut gate | Opens the outlet | The collector falls to a flowing runnel; the downstream channel runs | `OUTLET 0xaf3` | **interconnection:** basins drain into a shared collector that must have somewhere to go |
| 3 | East sluice wheel | Turns it (refused before step 2) | The east basin drains; the inspection grate (`I`) is exposed | `EAST 0xaf4` | **reasoning about levels:** if refused, the reason is the collector's level, shown by marks beside the spine bridge (proposed wording change, section 9) |
| 4 | The inspection grate in the east bed | Inspects it | The culvert to the regulator is confirmed dry; the north passage opens | `INSPECTED 0xaf5` | |
| 5 | Pressure gauge on the balcony | Reads it | nothing (information) | `GAUGE 0xaf6` | the regulator holds back the lower reservoir |
| 6 | Regulator wheel | Turns it (refused before step 5) | The reservoir drains, the cascades keep running in an edge channel, and the balustrade gate and stairs open | `DRAINED 0xaf7` | **restore the outflow:** the final release |
| 7 | The submerged passage | Walks down and in | The keeper's vault: record, Ring, Vial | `RING_CLAIMED 0xb3a`, `REWARD 0xaf8` | payoff and story |
| 8 | Return through the gallery | | The restored downstream channel is visibly running; the Altin resident's callback | | closure |

Safe retreat: the spine connects every state to the entrance; no state strands the party in a basin bed.

## 6. Floor plans (proposed, for approval)
Legend: `#` wall · `V` cascade mouth · `~` flowing water · `.` walkway · `=` raised spine or bridge · `,` drained
wet stone (walkable) · `D` passage · `S` sluice wheel · `O` outlet wheel · `N` inscription · `G` gauge · `R`
regulator wheel · `I` inspection grate · `K` keeper's vault · `>` water leaving the map. All five gallery states and
both regulator states are in `plans.txt` and `plans.png`.

**Gallery, 32 x 28, initial state.** Entrance cells (15,26) and passage (15,1) unchanged.
```
################################
####VV####VV########VV####VV####
####VV####VV########VV####VV####
###~~~~~~~~~~~....~~~~~~~~~~~###   header pools, spillway weirs either side of the landing
###~~~~~~~~~~~....~~~~~~~~~~~###
###~~~~~~~~~~~....~~~~~~~~~~~###
###~~~~~~~~~~~....~~~~~~~~~~~###
##############....##############
###~~~~~~~~~~#====#~~~~~~~~~~###   west basin | raised spine | east basin
###~~~~~~~~~~S====S~~~~~~~~~~###   west and east sluice wheels on the spine
###~~~~~~~~~~#====#~~~~~~~~~~###
   ... (basins continue to row 17)
##############====##############
###......~~~~~====~~~~~~~~~~~###   maintenance ledge | collector (backed up)
###......~~~~~====~~~~~~~~~~~###
###.....O~~~~~====~~~~~~~~~~~###   outlet wheel
##############====##############
#########,,,##====##############   downstream channel (dry)
#########,,,##N===##############   inscription
#########,,,##====##############
#########,,,###..###############
#########,>,###..###############   entrance
```
**Regulator, proposed 32 x 24 (from 24 x 20), drained state.** Entrance cell (9,18) unchanged.
```
################################
##################VV#####VV#####
##################VV#####VV#####
##............#,,,,,,,,,,,,,,,##
##...G....R...#,~~~~~~~~~~~~~~##   cascades kept running in an edge channel
##............#,,,,,,,,,,,,,,~##
   ...
##.............,,,,,,,,,,,,,,~##   balustrade gate and stairs into the bed
##.............,,,,,,,,,,,,,,~##
   ...
#########..####,,,,,,,,,,,,,,~##
#########..##########....####~##   the submerged arch
#########..#########......###~##
#########..#########..K...###>##   keeper's vault; outfall leaves the map
```
These are cell layouts for approval, not tile geometry. After approval they become the walk masks that the hall
brush draws with Mercury Lighthouse art. The set-pieces are then refined by hand, and every state is checked for
containment and reachability.

## 7. Art direction
- **Source art:** Mercury Lighthouse (`map_054`-`map_058`): stone walls, cascade mouths, channel edges, balustrades.
  Existing Set43 water and waterfall animation for all water. (The hall brush draws Mercury Lighthouse floors and
  walls now; its corridor pieces still need work before this build.)
- **Water:** every body of water has a visible source (a cascade or inlet) and a destination (a drain, the outlet
  or the outfall), and every visible water tile is animated. A drained bed is wet stone, never a still pool.
- **No exposed pipes.** Water moves in open stone channels only.
- **Restraint:** plain stone paving on walkways; grates only where water actually drains; no repeated inlays. The
  hall reads through its water and walls, not through floor decoration.
- **Light:** subdued; the cascades are the brightest things in each room.

## 8. Rewards, encounters, guardians
- **Kept:** Regulator Ring (0x0d) and Vial, with their separate flags and full-bag retry.
- **Moved (proposed):** the supply housing moves from the regulator room into the keeper's vault behind the
  submerged arch. Same trigger logic and flags.
- **Encounters:** none, as now. Any random encounters or a guardian at the vault need design approval
  (open question 3).

## 9. Changes proposed (needs approval)
1. **Rebuild the gallery layout** within 32x28 to the plan: a raised spine, two basins, two header pools with four
   cascades, a collector, a maintenance ledge and an outlet. Kept: scene, size, entrances, flags and their order,
   messages. Risk: the packed state strips must be regenerated for the new art (five states).
2. **Enlarge the regulator scene** to 32x24 for the overlook and the vault, keeping entrance 1 at (152,296). Risk:
   map resource size, regenerated state strips (two states), and the reward trigger's new position.
   *Alternative:* a third scene for the vault reached through the arch. That needs a new scene, exits and
   resources, so I recommend the enlargement.
3. **Collector level marks** by the spine bridge, plus a clearer refusal for the east sluice before the outlet
   (new message, for example "The collector is full. Open the outlet first."). Replaces the generic NeedWest line
   for that case only. Dialogue changes need author approval.
4. **Optional, not recommended for the first build:** a spillway control as a fourth wheel, for a stronger
   level-reasoning beat. It needs a new flag and changes the established order, so it is left out unless requested.

## 10. Old-save compatibility
The code enforces the order, so a save can only hold a prefix of the sequence. Each prefix maps to one state:
| Flags set | Gallery state | Regulator state |
|---|---|---|
| none | 0 initial | before drain |
| WEST | 1 west isolated | before drain |
| WEST, OUTLET | 2 outlet open | before drain |
| + EAST | 3 east isolated | before drain |
| + INSPECTED (+ GAUGE) | 4 passage open | before drain |
| + DRAINED | 4 | drained (vault reachable) |
| + REWARD and/or RING_CLAIMED | 4 | drained; claimed items stay claimed, an unclaimed Ring stays claimable |
A save made inside the old regulator room loads at entrance-equivalent coordinates in the enlarged room. This must be
checked with a cartridge save from the current build (gate 2).

## 11. Acceptance criteria (tracker entry `aqueduct`)
1. **Implementation (static).** Both rooms built from the approved plans. For every state: the built collision walks
   exactly the plan (hall brush containment), every control and exit is reachable, and no state traps the party. The
   quest solver proves the chain and that no step can be skipped. Every water tile is animated with a source and a
   destination. No pipes. Mechanism checker 0 errors.
2. **Native verification (diagnostic).** Full four-member route in every state with Save/Continue. Waterfall and
   water animation captured in both rooms, including the regulator cascades still open. Old-save loads for each row of
   the table in section 10. Reward, repeat and full-bag retry.
3. **Natural progression.** An unseeded campaign arrival after Hydros, completion, return, and the Altin callback,
   with the Lamakan bypass intact. A diagnostic run does not count for this gate.
4. **Author approval.** Raven's visual and narrative sign-off, separately for each room.

## 12. Open questions for the author
1. Which Psynergy does the party have at this point? (Required: none. Is an optional touch wanted?)
2. Enlarge the regulator scene (recommended) or add a third scene for the vault?
3. Should the vault have a guardian or encounter, or stay quiet as now?
4. Should the keeper's record gain a second page at the vault (what the reservoir saved, and who was left below),
   or stay as written?
5. Approve the level-mark refusal message (section 9.3)?
