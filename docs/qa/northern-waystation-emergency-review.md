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
