# Northern Waystation emergency stabilization

Static source review, not native or author acceptance.

- Exterior: 393 → 416 reachable source cells; phantom candidates 33 → 0, one-way edges 2 → 0. Existing path boundaries are visible with snow fences and mirrored local snow cliff art. Unsafe stair approaches have a visible existing crate prop. Existing entrances/exit events are unchanged.
- Refuge facade: expanded by one 16-pixel column toward the west, moving the gable/roof edge consistently while preserving existing door and chimney. Windows use a dedicated warm palette bank. This is a conservative enlargement, not a bespoke full new building. See [before and after](northern-waystation-review.png).
- Refuge: 14 phantom and 11 one-way findings reduced to zero. Fixed ordinary floor height, allowed clear floor beside the entrance, and retained special interactions. Corrected six covered actor cells. Home: seven phantom and three one-way findings reduced to zero; corrected two covered actor cells. Storehouse already passed source checks and was not modified.
- All four scenes pass collision approval with zero new waivers; hidden layer tool reports zero wall/step findings. Numeric actor spawn coordinates remain walkable.
- Inn architecture, scale, exact native layers/lighting, actor routes, service interaction and entrance transitions still require playthrough verification. No tracker acceptance status changed.

```sh
python3 tools/qa/test_northern_waystation_collision.py
python3 tools/qa/collision/approve.py NorthroadWaystation NorthroadRefuge NorthroadStorehouse NorthroadHome
```

## 1 January — visual finish candidate

The newer refuge facade is a wider, balanced lodge. Its existing entrance,
central chimney, snow roof and lit windows remain; the right wing is enlarged
using the left wing's existing artwork, yielding a second dormer and two
additional illuminated windows. The door and chimney use a local warm timber
palette; the storehouse retains the original shared palette. The previous
decorative supply stack beside the refuge is absorbed by the expanded wall.
The two isolated western fence fragments are replaced by snowy cliff faces using
the adjoining ledge's existing art. No services, map numbers, interior assets,
entrances, actors, stair height or other locations change.

- Source render: [full map](northern-waystation-visual-finish.png) and
  [detail comparison](northern-waystation-visual-detail.png).
- `tools/ashfall_devkit/map_factory/waystation_shelf.py --finish-current`
  deterministically replays the edit on the pinned emergency-repair input,
  refuses unreviewed changed input, and is idempotent.
- Eight behavior bytes changed inside/along the new right wing only: six
  formerly open cells became solid walls, two former crate cells became open
  around the wall. The total directly reachable count is 416 → 411 (seven
  lost, two gained; one lost cell is now behind the roof). All nine actor
  anchors and all four event IDs remain reachable. Heights and priority bits,
  entrance/exit tables and interiors are unchanged.
- Actual current-source `test_northern_waystation_collision.py` and
  `approve.py NorthroadWaystation NorthroadRefuge NorthroadStorehouse NorthroadHome`
  passed. All four scenes have zero phantom, same-level wall, hidden slope,
  blocked entrance, directed edge or walk-off findings and no hidden-layer
  findings. Source only; no native architectural, lighting or traversal approval.
