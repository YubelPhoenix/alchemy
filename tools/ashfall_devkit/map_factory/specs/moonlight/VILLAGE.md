# Moonlit village: original exterior prototype (Pass 459)

Author-approved direction: Garoh cloaks, nighttime, a rippling moon reflected
in a body of water. Working location and village name deliberately unassigned.
Do not register an overworld icon until Worldforge validates an approach and
return on the connected playable world grid. Varethia remains a possibility,
not an approved coordinate. This is not a copy of Garoh's map or storyline.

## Source implementation
`moonlight_village.py --out games/tbs/src/map/fab_moonlightvillage` generates
native map tables and map-local art (TLA maps 054/055, TBS map 031). The new
native folder is intentionally absent from the resource directory, gMaps,
scene tables and objects list. Candidate palette is already dark. BG2 holds
only the pond reflection. Full image and trunk/canopy colors of selected trees
are drawn from existing native resources; the six cloaked sprites in the
preview are the imported sprite 498 placed at planned local cells, not actors
running in an emulator. `village.json` records reserved local approaches and
actor positions; they are not yet cue/exit IDs.

## Checks
- 32 x 28 metatiles; five building approaches, six villager positions.
- 487 tiles / 1024, 9 palette rows / 14, 111 animation-frame tiles / 512.
- All native map tables and four graphics sheets encode: 15,877 bytes total.
- Native terrain movement model agrees with the 482 reachable cells in the
  design BFS when the six actor stands are occupied. Pond is impassable.
- Seven prior pond tests and four village tests pass. No linked ROM evidence.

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
lifecycle still require implementation and native mGBA testing. More visual
refinement is required: paths, natural boundary, non-repeating architecture and
remaining donor cliff fragments around the houses are not release quality.
