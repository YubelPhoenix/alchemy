# Alderwatch prerelease collision repair – author roof review recorded

Source inspection and map projection, not native emulator acceptance.

- Repaired visible walkable terrain and one-way stair-side edges outdoors, and erroneous slopes/height and furniture collision indoors. Four stair-side boundary cells have visible crate art rather than invisible blocking edges.
- Exterior reachable cells: 692 → 725. The remaining three scan candidates are at (7,23), (21,32), (31,21). Each is visibly a roof at the tested projected height: see [roof review](alderwatch-roof-review.png). The author confirmed on 2026-12-31 that these exact three roof cells must remain blocked. A map-hash-bound review records only these three findings.
- Eight interiors pass `approve.py` without a new review waiver. All nine scenes have zero blocked entrance, walk-off-edge, same-level wall, one-way, hidden-slope and unreachable event findings. All numeric NPC spawn coordinates are on nonblocked cells. This is not native evidence.
- Armor shopkeeper moved from (168,104) to (168,120) behind the counter, alongside the existing smith.
- Previously inaccessible ridge cottage has a new appended scene ID, using the furnished south-home layout with no duplicate resident. Exterior door behavior 11 returns at (312,64,248), facing south. Existing scene IDs remain unchanged. This reused room is a pragmatic prerelease repair, not a new bespoke interior.
- Native tests still required: all entrances/exits, terrace stairs, flat floor traversal, furniture interaction, shop interactions, wandering routes, day/night and Aja cutscene. No tracker acceptance status changed.

## Gate

```sh
python3 tools/qa/collision/worldscan.py --only Alderwatch
python3 tools/qa/collision/approve.py Alderwatch AlderwatchInn AlderwatchItemShop AlderwatchHall AlderwatchWestHome AlderwatchWeaponShop AlderwatchEastHome AlderwatchSouthHome AlderwatchRidgeHome
```

Both commands ran after author review; all nine scenes pass the approval gate. Native emulator acceptance remains pending.
