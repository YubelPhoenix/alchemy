# Round 265 — Caer Vareth asset completeness and boundary repair (detached)

Base f00fb49660. Author identified partial trees, incomplete prefab art and absent
perimeter on R264 draft. Existing production remains R263. The new recipe in
`docs/round265-evidence` is a detached, reproducible candidate, not an installed map.

## Actual changes
- Removed the old truncated palm and grove prefabs and uncurated scatter. Native
  Tolbi map_119 (12,7) 3x4 complete tree is stamped as a layer-2-only overlay;
  all 21 occurrences preserve all eight nontransparent donor metatiles, with a
  solid trunk footprint. It is not a conventional scatter/place prefab.
- Excluded neighboring tree fragments from the awning house, and unrelated
  edge detail from the dome donor. Inspected full source and placed prefab sheets.
- Replaced open outer edges with a visible native cliff bank and actual solid
  behavior 255 on 174 of 176 edge cells. Added a whole native four-by-three
  arch and two designated gate cells, using Map Factory exit ID 1 only in the
  detached candidate. This exit is NOT wired into the production scene: the
  actual world map coordinate/icon and return link require Claude coordination.
  The existing exit fallback would be unsafe; do not install the candidate until
  the explicit reciprocal mapping exists. This is not a claim of native containment.
- All ten entrance/return anchors and twelve resident approaches reachable under
  actual Ashcol static terrain model, only (5,37)/(6,37) reachable on the edge.

## Tools and results
Assetforge harvest map_119 returned 30 candidates; automatic harvest includes
partial trees and architectural fragments, so rejected these as uncurated props.
Map Factory prefab_sheet, view, actual Builder overlay/stash/exit ops, CLI build
and check: zero damaged prefab cells, zero manual edits, static reachability pass.
Townforge Plan library used; existing R264 layout preserved, no new automated
scatter. GS Map Editor 0.7.1 Project.apply_edits staged 2680 block, 755 behavior,
1418 shape edits, all 16384 resolved grid records match independent Map Factory.
Ashcol static audit 100 candidates; review required. New verifier checks bounds,
full canopy stamp preservation, solid trunk, actual physical edge behavior and
height-aware reachability. This verifies selected static properties, not all artwork.

Not run: native build/Campaignforge, Eventforge scene anchor/camera update,
Dunforge, Quest Factory, Battleforge, Worldforge. Blockers: no production install,
public gate integration and native actor/door/diagonal coverage. No new ROM,
no approval, no claimed final quality, no main merge. No shared tool source or
reserved geography changed. The new exterior quality gate is recorded in policy;
carry it across all maps. The bank remains regular and scenery variety limited.
