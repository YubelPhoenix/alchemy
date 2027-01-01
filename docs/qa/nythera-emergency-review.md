# Nythera emergency stabilization — static evidence, author collision review recorded

Base: main fabceef2f2c786b8f23068dc2604ad5f699f607f.

- Exterior: 45 → 27 phantom scan candidates; 2 → 0 one-way edges; 0 blocked entrances, walk-off edges, unreachable event IDs, same-level walls and hidden slopes. The south edge is visibly bounded using the existing rock tiles; openings at clear grass/path shoulders are repaired; crates visibly block the two unsafe stair-side edges. Six actual behavior changes are reflected in the kept-position mask. Existing event exclusions in that mask are unchanged.
- The layering checker reported three covered-head cases and two covered-feet cases in the original exterior; after the repairs, all of its head/feet findings are zero. Tree canopy overlap is preserved where anchored to a solid trunk. This cannot prove all stray art is fixed at runtime.
- The four residential interior maps originally inherited distorted height, walls on floor, and passable furniture; ordinary flat floor and special furniture were corrected. All four pass the collision approval gate. Actors' numeric spawn cells remain walkable. Inn wooden box interactions retain MB_WOODEN_BOX and a flat elevated shape.
- Meeting house: existing scene, three vigil NPCs and exits are unchanged. Gold furnishings are now restrained stone, with a blue-violet central inlay made from existing floor tiles. This is an initial polish pass, not a custom rebuilt architecture. See [before and after](nythera-meeting-house-review.png).
- Facility: opened eight Spillway and five Receiver floor cells from the phantom scan, leaving flag-gated mechanisms unchanged; maintained kept-position masks. All four facility scenes pass collision approval. Reflection chest 100 is not adjacent to reachable terrain at initial arrival; applying the original grid-copy mechanism sequence makes the chest and exit 2 reachable. This is tested, not a progression bypass.
- Remaining: 27 exterior tree/bridge rail candidates are visible in [the review sheet](nythera-collision-review.png). The author confirmed on 2026-12-31 that those exact cells should remain blocked. Collision review is tied to the current map hash; all ten scene gates pass.
- Water-under-wall and shoreline square seams reported in the prerelease run still need native screenshots/precise identification and targeted visual work; no claim that they are fixed. Full native traversal, battle/actor staging, fog and day/night are pending.

## Reproduce

```sh
python3 tools/qa/test_nythera_emergency_collision.py
python3 tools/qa/collision/approve.py NorthroadMoonlightVillage NorthroadMoonlightKeeperHome NorthroadMoonlightInn NorthroadMoonlightWesternHome NorthroadMoonlightEasternHome NorthroadMoonlightMeetingHouse NorthroadNytheraAccess NorthroadNytheraReflection NorthroadNytheraSpillway NorthroadNytheraReceiver
```

First command passes. Second passes all ten scenes following the author’s review of 27 exterior candidates. Native acceptance remains pending. No tracker acceptance status changed.
