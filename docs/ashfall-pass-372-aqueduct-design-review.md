# Sunken Aqueduct: player-first design review (Pass 372)

**Proposal only. Not approved, not built, not public.** Existing two isolated native scenes, seven progression flags, Set43 water-animation assets, existing transitions and mechanisms stay unchanged. Current source: `games/tbs/src/scene/gaol.c`, `map_editor_aqueductgallery` and `map_editor_aqueductregulator`. Pass371 source render and native water-state captures are evidence of the prototype only. The gallery traversal remains incomplete; the waterfall has no independent native animation proof.

## Why the party enters and what it accomplishes
An abandoned waterworks has a dry downstream channel despite water still falling from the upper reservoir. The initial visible contradiction makes the objective clear: restore the outflow and discover why it stopped. A short maintenance inscription identifies the two settling basins, a blocked outlet and the pressure regulator. No new settlement, mandatory gate or specific established character involvement is proposed without review. The payoff should be the restored waterway and the maintenance chamber's account of the facility's last emergency, with a meaningful reward (equipment is a proposal, not a committed item). The existing Vial is not a satisfying sole dungeon reward.

## Hydraulic cross-section and plan
```
              UPSTREAM RESERVOIR (higher ground)
                          |
                   visible waterfall
                          v
                  [catch / intake tank]
                  |        |        |
                  W feed   bypass   E feed
                  |        |        |
  west sluice -> [west]    |    [east] <- east sluice
                  |        |        |
                  +--drain-+--drain-+
                           |
                       outlet gate ---> overflow / downstream channel
                           |
                  [regulator / lower sump]
                           |
                     lower maintenance
                     chamber (sealed)
```
This is a schematic, not tile geometry. Water enters a visible receiving basin, rather than disappearing behind a wall. It runs downhill into settling tanks and a low collector. Each sluice is mechanically linked to **isolate that basin's inlet and open its drain**; opening a drain alone while the waterfall continuously feeds the same basin is not a coherent explanation. A visible spillway keeps water flowing safely to the other basin or intake overflow while one is isolated. The outlet gate releases the backed-up collector to the downstream channel. The regulator is a pressure-relief chamber below the gallery; the lower passage is inaccessible while water is trapped. Show where the flow leaves the building, not just where it enters.

Player path (distinct from water flow): entry on raised dry service walk -> read notice / see dry outlet -> west sluice -> exposed basin access -> clear outlet -> east sluice -> exposed regulator stairs -> inspect regulator / read gauge -> release pressure -> maintenance chamber -> return to visible restored outlet. Retain safe raised walkways and a reciprocal route back to entry at every stage. Do not trap a player between water states; all state changes need readable feedback and collision validation before release.

| State | Visible physical feedback | Gameplay consequence |
|---|---|---|
| Initial | Waterfall feeds intake, both basins full; outflow dry; overflow safety path | Notice explains problem; western controls reachable |
| West isolated | West inlet visibly shut, drain visibly flows into collector; east remains wet | Exposed basin path leads to blocked outlet |
| Outlet opened | Collector empties to downstream channel, outflow animates | East sluice now safe to operate |
| East isolated | East feed shut; basin drains through collector | Regulator stairs revealed |
| Regulator released | Gauge falls; lower sump drains; pressure gate opens | Chamber accessible and return path remains open |

Proposed chamber: old maintenance records explain the emergency shutdown, a guardian or other encounter may protect the mechanism if it fits the waterworks narrative. Encounter, enemy, lore specifics, reward and access placement are **not selected**. Avoid arbitrary switches, identical rooms, decorative dead-end pipes, fake doors or battle for its own sake. Keep existing seven flag semantics where compatible; inspect old-save compatibility before migrating. Do not add new flags/rooms simply to match this schematic.

## Acceptance before further major development
1. User reviews purpose, flow, sequence and final payoff; revise before committing layout.
2. Render both current rooms beside proposed floor plan with complete wall sections, plausible water levels, inlet/drain/outlet channels, walkway continuity, support structures, and meaningful doorways. Source render is not emulator evidence.
3. Native captures independently verify waterfall and water animation and visually legible hydraulic changes in every state. Verify collision and reachability for each stage, not only isolated switches.
4. Test natural entry-to-exit traversal, alternate actions and safe retreat, encounter and reward if approved, duplicate prevention, old-save compatibility and save/reload. Keep overworld access disabled until all five location quality gates pass.
