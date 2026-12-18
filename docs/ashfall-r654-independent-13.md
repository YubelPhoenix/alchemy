# Harmel crossings • independent 13

Cumulative 12 matched SHA256 584b6d017bce4ccd7f7cc375cc7ccc731986e12e1c6beccc7096450c747dadea on R654 0bcccb546fc3f466222405a5b86f04db686fc8d5. Rift scope only, no R655 merge.

## Exterior

The R451 chapel stair repair still permits both directions. The east approach allowed movement into dark ground that looked like a continuation of the bank. Kept the passage width and used adjacent native paving on five ground cells (29–30,7–8 and 31,9). Map Factory comparison of 16,384 entries confirmed only these five art words changed, with identical flags, behaviors and shapes. No relocation required. Inspected the static render. The actual ags-graphics grid build passed (3,305 bytes, previously 3,309). No new collision defect confirmed.

Ashcol audit returned zero findings on both maps. test_harmel_crossings checks all three exterior and two interior spawns, 89 exterior and 176 chapel cells including exit triggers, and diagonal endpoints from each interior floor cell. Removing exits from the search leaves every other walkable cell connected. Direct stair and east bridge sweeps passed both ways. Static checks exclude actors and live transitions. The R459 challenge test executed its C choice checks but lacked historical object 5a0bae0e31. Repeated the choice test and unchanged encounter body comparison against R654 successfully.

## Maze route correction

Pass 450 recorded step 18 ending in scene 510 and attributed this to Harmel. The sequence table defines SEQUENCE_BATTLE as 0x1fe (510). The scene table places Maze at 203, Memory at 204, Harmel at 209 and chapel at 210. The recorded number supports battle interruption. It cannot establish the precise formation or a broken portal. The original diagnostic is preserved.

New scenario tools/ashfall_devkit/runner/scenarios/maze-circuits-with-encounters.json preserves the old start, 13 walking segments, forbidden exits, Memory arrival and return. Each walk permits up to two ordinary battles and must return to the Maze. Campaignforge static pathing passed all 13 legs. Mocked Run.step passed victory and rejected defeat, wrong return scene and actual Harmel entry. No live victory claimed.

Run the new scenario on the linked candidate with a suitable diagnostic save. Inspect the east landing, both portal round trips and chapel aisles with actors present. Keep rift-r145-01/02/03 open for remaining architecture, connected gameplay, native evidence and author review. No linked game run here.
