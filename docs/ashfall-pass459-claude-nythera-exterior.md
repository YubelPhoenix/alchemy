# Nythera exterior rebuild (Claude, December 9, 2026)

Branch `claude/nythera-exterior`, based on Ayre's Round 55 (`b74e824bdc`). Layout approved by the author from the
sketch on December 9; visual acceptance remains the author's, after native screenshots.

## What changed
- `tools/ashfall_devkit/map_factory/moonlight_village.py` builds the approved layout. These come from authentic
  Garoh 054/055 art:
  - two irregular terraces from Garoh 054, with stepped 2-row faces, end caps and lips (32 px high, was 48);
  - a Garoh cave mouth for the facility;
  - the Moon Pool from Garoh 055, with its whole rock rim; BG2 carries only the reflection;
  - hut crops widened so no building is clipped;
  - Garoh boulder piles, a rocky knoll, and mottled ground.
- These come from other sources:
  - Kalay stairs (all three rows) that jut onto the lower ground;
  - Goma falls that end above a boulder lip, so falling water never meets the still pool;
  - Kalay weathered stones;
  - groves with overhead canopies (only the trunks are solid), placed only where every route stays reachable.
- The rejected tile-grid cloud layer (TLA map_220) and its alpha blend are retired (`blend.tsv` control 0x3000).
  The drifting BG1 fog is a separate change, to be coordinated with Ayre.
- `games/tbs/src/map/fab_moonlightvillage/` is regenerated: 653/1024 tiles, 14/14 palette rows, 0 unresolved words.
  The full palette matters for the fog.
- `northroad_scene_tables.inc` has new exterior arrivals for entrances 2–7 (terrace arrivals at height 32) and new
  stands for residents 8–15. Each resident stands where her line belongs:
  - 8 at the foot of the steps;
  - 9 above the falls;
  - 10 at the lookout over the moon below;
  - 11 on the slick bank;
  - 12 at the meeting house door;
  - 13 first to meet a visitor;
  - 14 at the cold water;
  - 15 by the flower ground.
- IDs, destinations, triggers, flags and dialogue are unchanged. Entrance 1 is unchanged.
- Jezera (actors 16/17) keeps her original waypoints and stands; every cell of her route is walkable.
- Old-save safety: `Northroad_NytheraSettleKeptPosition()` in `northroad.c`, using the generated
  `nythera_exterior_walkable.inc`.
  - When the village loads with `FLAG_KEEP_PARTY_POSITION` and the leader's cell is not walkable in this layout,
    the party is placed at the world-map arrival (296, 488).
  - Positions recorded in this layout are always walkable, so ordinary returns are unaffected.

## Follow-up (December 9, after Ayre's review)
- **The Moon Pool black box is fixed at its source.** Garoh draws the reflection behind the water. This map's
  header gives BG3 priority 3 (back), BG2 priority 2 and BG1 priority 1. So the reflection now goes on BG3 and the
  water on BG2. Before, the opaque night sky covered the water; that was the black rectangle in the author's
  screenshot. The generator preview now composes in native order, so it can no longer hide this.
- **Jezera's first visit is staged mid-screen.** After the fade-in Isaac walks up the path to (296,408). She waits at
  (296,344) (template moved from 424), lunges to (296,398), recovers at (296,384), and retreats via (296,344) and
  (232,344) to (232,312). At the camera clamp, Isaac's feet are at screen y 80/160 and hers at 56–66, away from the
  bottom edge and the dialogue box. Messages, flags, timing and the release are unchanged.
  - `claude-nythera-first-arrival.json` is the retimed copy (wait 5.5 s). The originals
    `pass459_moonlight_first_arrival` and `round41-first-arrival` need the longer wait and are superseded.
- **No canopy covers an important sprite's body.** This applies to residents, Jezera's route and stands, door
  arrivals and the entrance (the cell and the cell above). Resident 13 was half under a canopy and is now clear.
- **Fog:** see `docs/ashfall-nythera-fog-design.md` (OBJ overlay, no BG layer, no BG palette).

## Tests
`tools/qa/test_pass459_moonlight_village.py`: 8 passed. The geometry and fog assertions are rewritten to the new
layout. The following functional coverage is kept:
- reciprocal doors and arrivals;
- both stairs in both directions;
- retaining edges everywhere else;
- the facility doorway from below only;
- the pool unreachable;
- every resident reachable;
- Jezera's route dry;
- inn service, concealed name and no global tint.

The tile-grid fog assertions are replaced by "BG2 holds only the reflection; no tile-grid fog or alpha blend".

## Native verification (not run here: no ARM toolchain or emulator in this session)
New scenarios in `tools/ashfall_devkit/runner/scenarios/pass459/claude-nythera-*.json`:
- six doors (keeper, inn, western/eastern home, meeting, facility), in and back;
- eight residents, Talk;
- west and east stairs (height 0 ↔ 32);
- save-in-place;
- old-save-settle: a diagnostic start on a Moon Pool cell with 0x109 set expects the arrival.

Still valid unchanged: `pass459_moonlight_first_arrival`, `pass459_moonlight_world_reentry`,
`pass459/round41-first-arrival`, `pass459/round45-nythera-return`, `pass459/round48-jenei-access-exit1`.

Superseded by the new layout. The files and their evidence are kept as history; do not rerun them as acceptance:

| Old scenario | Why | Replacement |
|---|---|---|
| round41-keeper | keeper door moved | claude-nythera-door-keeper |
| round41-meeting | meeting door moved | claude-nythera-door-meeting |
| round41-west | western home door moved | claude-nythera-door-western-home |
| round41-water | pond viewpoint moved | claude-nythera-resident-11, -14 |
| round43-mist | tile-grid fog retired | (BG1 drifting fog, later) |
| round55-jenei-entry-east / -west | facility is now one cave mouth at (13,12) | claude-nythera-door-facility |

Also needed: the English ROM build, and native screenshots and video of the actual art (falls and reflection
animation, readability of residents and UI) for the author's review.
