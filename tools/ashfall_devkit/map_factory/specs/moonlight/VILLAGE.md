# Moonlit village: original exterior prototype (Pass 459)

Author-approved direction: Garoh cloaks, nighttime, a rippling moon reflected
in a body of water. Working location and village name deliberately unassigned.
Do not register an overworld icon until Worldforge validates an approach and
return on the connected playable world grid. Varethia remains a possibility,
not an approved coordinate. This is not a copy of Garoh's map or storyline.

## Source implementation
`moonlight_village.py --out games/tbs/src/map/fab_moonlightvillage` generates
native map tables and map-local art (TLA maps 054/055, TBS maps 031/093). The new
native folder is intentionally absent from the resource directory, gMaps,
scene tables and objects list. Candidate palette is already dark. BG2 holds
only the pond reflection. Full image and trunk/canopy colors of selected trees
are drawn from existing native resources; the eight cloaked sprites in the
preview are the imported sprite 498 placed at planned local cells, not actors
running in an emulator. `village.json` records reserved local approaches and
actor positions; they are not yet cue/exit IDs.

## Terraced exterior revision
36 x 32 metatiles, five buildings (including a rock-cut meeting house), eight
provisional actors. The upper residential and meeting district is 48 pixels
higher than the pond basin. Kalay cliff and stairs art is sourced from the
Map Factory harbor library; ground coordinates and visual offsets use the
same 8-pixel height units and slope-Y shape convention as Townforge.
Two independent stairways connect the levels. Each tread has a sequence of
6-to-4, 4-to-2 and 2-to-0 height slopes. Cliff edges are impassable elsewhere.
The approach paths, tree groups and full native boulders are repositioned.
The reflection remains the only content on BG2.

## Checks
- 612 tiles / 1024, 10 palette rows / 14, 111 animation-frame tiles / 512.
- 421 reachable cells with all eight provisional NPC stands occupied.
- Native terrain model checks each stair tread in both directions, all five
  building approaches, four pond viewpoints, all actor approaches, and the
  absence of crossing anywhere on the retaining edge outside the treads.
- 11 targeted tests passed (pond and village). All native map tables and four
  graphics sheets encode with ags-graphics. No linked ROM evidence.

## Design direction (not implemented dialogue)
An isolated community whose inhabitants maintain a vigil by the pond. Their
cloaks are not a sign of lycanthropy or a revival of the retired Vale watcher.
The horror comes from their behavior and what they refuse to discuss. A possible
optional investigation centers on a missing resident whose name has been struck
from a communal register. The keeper's account, other villagers' Mind Read and
physical evidence should disagree in ways the player can resolve. No original
character's prior knowledge or main-story progress is assumed. The meeting house,
inn and three homes need individual furnished interiors and reciprocal entrances.
Do not set a reward, quest flags, new scene ID or place the settlement on the
world map until its world and narrative brief is approved. Dedicated native
music, dusk approach, lighting accents, dynamic NPC routes and the DMA task
lifecycle still require implementation and native mGBA testing. More visual refinement is required: the long straight retaining wall, outer
boundary, repeated trees and uniform monochrome appearance are not release
quality. A future pass should break the cliff into irregular elevations and
add a natural waterfall/stream approach while preserving its collision.

## Waterfall revision (Pass459)
Fuchin Temple's TBS `map_060` is the new native waterfall donor. The crop crosses the terrace and feeds the moonlit pond through a revised north lip. Repacked native animation script and sheet D keep the water frames separate from BG2, which remains dedicated to the original moon reflection. The donor uses an eight-shade blue ramp to fit graphics without lossy palette merges. All provisional doors, stairs, actors and four viewpoints retain source collision reachability (399 cells). The map remains a permanently dark, unregistered candidate. The water source and rock seams need further polish; no village entrance, quest, native animation playback or new music is claimed.
