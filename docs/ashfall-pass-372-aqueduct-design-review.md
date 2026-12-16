# Sunken Aqueduct: player-first design review (Pass 372)

**Proposal only. Not approved, not built, not public.** Existing two isolated native scenes, seven progression flags, Set43 water-animation assets, existing transitions and mechanisms stay unchanged. Current source: `games/tbs/src/scene/gaol.c`, `map_editor_aqueductgallery` and `map_editor_aqueductregulator`. Pass371 source render and native water-state captures are evidence of the prototype only. The gallery traversal remains incomplete; the waterfall has no independent native animation proof.

## Why the party enters and what it accomplishes
An abandoned waterworks has a dry downstream channel despite water still falling from the upper reservoir. The initial visible contradiction makes the objective clear: restore the outflow and discover why it stopped. A short maintenance inscription identifies the two settling basins, a blocked outlet and the pressure regulator. No new settlement, mandatory gate or specific established character involvement is proposed without review. The payoff should be the restored waterway and the maintenance chamber's account of the facility's last emergency, with a meaningful reward (equipment is a proposal, not a committed item). The existing Vial is not a satisfying sole dungeon reward.

## User correction after Pass 376 — supersedes single-intake layout
The user identifies the prominent exposed pipe as detrimental to the design, requests more water sources in the northern section, and reports that Claude also considers the prototype rushed and in need of a redesign. Reinspection of the Pass 371 source render confirms that the exposed bent pipe occupies the central service space and is not visibly connected to a coherent receiving/outflow system. The following is the revised design direction, not implemented tile geometry or an approval to expose the dungeon.

Remove the prominent exposed pipe. Replace the single-intake schematic below with multiple visibly distinct northern waterfall feeds: a northwest cascade into a west header pool and a northeast cascade into an east header pool, both fed from higher ground. A northern stone spillway between the headers keeps inflow moving when a basin is isolated. Each header has a visible inlet sluice and an overflow into the lower collector. Give the waterfall mouths credible upper ledges, retaining walls and receiving pools; do not use flat water rectangles as substitutes for vertical cascades. Use open stone channels, not a decorative pipe across the walkway. Distinguish the basins in shape and elevation and leave a continuous dry service route with meaningful bridges/stairs. The southern collector and regulator must visibly connect to the downstream outfall. Water must have a plausible destination in every puzzle state.

```
 NORTH / HIGH GROUND
    NW cascade                    NE cascade
         v                              v
   [West header]---stone spillway---[East header]
         | sluice                       | sluice
   [West basin]   dry service spine  [East basin]
         | drain                        | drain
         +-------> lower collector <----+
                         |
               regulator / outfall ---> downstream
```

Retain the previous objective and progression as a starting proposal, but revise geometry, flow and readable state changes around these feeds before further implementation. Compare at least the initial flooded and drained-state floor plans, then review with the user. Reuse verified native water assets and mechanisms only where they fit the redesign. No map, runtime, flag, access or acceptance changes are authorized by this design note alone.

## Hydraulic cross-section and plan (earlier single-intake proposal; superseded by correction above)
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

## Pass 377 authorized implementation and visual revision
Both native rooms were rebuilt after the user authorized the pipe-free redesign. Four gallery and two regulator northern cascades, permanent intakes, stone bypasses, central service routes, and a visible outfall replace the pipe-based prototype. Existing seven flags and Vial reward retained. Entrance instruction and visible outlet state implemented. User said it is an improvement but should look less chaotic; removed repeated floor inlays and replaced most drained-basin lattice tiles with quieter stone paving, leaving functional drainage grates and crossings. 121 graphics-only changes; no collision metadata changed during this refinement. Source renders are in checkpoint evidence. Final reward, encounter and campaign entry remain unapproved. No public overworld access.

Native pre-refinement continuous route: 74 steps passed on ROM d7ad2ac. Four native waterfall mouth crops show independent pixel changes. Refined ROM e39f3327: first run stopped short of regulator doorway at (266.27,7.91) due to runner tolerance; second run corrected lane/transition target and verified both room transitions, all seven flags, one Vial and duplicate prevention. Save-menu assertion stopped after 77 completed steps; actual file contained all seven flags and scene 251; separate unmodified-save emulator load passed exact flags and Vial count. Preserve both failed reports. Source-only entrance formatting enabled Claude's exact mechanism checker: all six states, zero errors, 33 reviewed warnings (three intended locked entrance states, thirty picture-only blocked inlet/outfall cells). Manifest draft staged for later genuine integration. No final artistic, natural-gameplay or release acceptance. Regulator native cascade capture, final candidate gallery animation, broader collision and narrative/reward still open.
