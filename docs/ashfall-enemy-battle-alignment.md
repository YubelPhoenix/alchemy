# Enemy battle alignment — Ossuary formation 405 (Claude, Dec 10)

Status: **static investigation on Round 55 source; root cause in the native build not yet confirmed.** Round 86
(`021ad1daaf`) was not available here, and there is no ARM toolchain or emulator in this environment, so no
native screenshots are included. The image in `docs/evidence/pass459-ossuary-405-host-sketch.png` is a host
sketch, not native evidence.

## How an enemy's feet reach the ground

* Depth: `BattlePlacement_LayoutEnemies` puts every enemy at x = -80 except a listed few at -62 (Heart, Karis,
  ??? …) and the Kraken/Fusion Dragon at -50. TLA's `Summon_LayoutPositions` is the same code with its own list.
  Formation 405 (Lich row 17, Ossuary Ghost row 181, Ossuary Ghost Mage row 182) has no exception: **all three
  stand at -80**, in row order (no layout field), so the Ossuary Ghost (sprite 507, TLA Mummy frames) is the middle one.
* Height: `Render_PlaceProjectedSprite` centres the image `(height/2 - adjust_y) × scale` above the projected
  spot, so the image's bottom edge lands `adjust_y × scale` below it and the feet land
  `(adjust_y - foot_margin) × scale` below it. `scale` = metadata scale × battle scale × 1.3 (all enemies).
* Return to rest: `BattleMotion_ReturnToSpot` snaps every enemy back to its own `anchorX/anchorZ` and restarts
  the standing pose; knockback, hop-back and leap targets are all multiples of the same anchor.

## What the data says

| Enemy | Sprite | Origin (TLA) | scale | adjust_y | idle foot margin | feet vs spot |
|---|---|---|---|---|---|---|
| Lich (left) | 404 witch | TBS | 0xc0 | 4 | 5 | −1.0 px (hovers) |
| Ossuary Ghost (middle) | 507 mummy | TLA 552, metadata identical | 0xa6 | 2 | 0 | +1.7 px |
| Ossuary Ghost Mage (right) | 508 skull mage | TLA 539, metadata identical | 0xc0 | 4 | 0 | +3.9 px |

Base game (all 166 formations with two or more grounded enemies): median +2.9 px; same-formation spreads up to
5.4 px, chiefly because the robed casters on sprite 404 hover 1 px above their spot. Formation 405's spread is
4.9 px, inside that envelope, and the **middle enemy is not the outlier**. The imported TLA metadata is unchanged
from TLA, back frames match front frames within 2 px, and every pose returns through the same anchor.

Conclusion so far: sprite origins and the layout depth do not explain a middle enemy standing visibly forward in
the Round 55 source. The cause must be in code changed after Round 55 or in something only the running game
shows (draw order between overlapping sprites, a pose left active, a different formation or sprite in Round 86).
No correction has been applied, deliberately: an adjust_y change here would be the arbitrary offset the assignment
rules out.

## Validator

`python3 tools/ashfall_devkit/battleforge/battleforge.py align [--formation ID] [--preview OUT.png] [--strict]`

Per enemy class: rest offset, standing bob, pose landings (leap, cast, damage) against rest, back-frame drift
(camera rotation), elevation (fliers are reported, not held to the ground check), depth and battle scale. Per
formation: grounded spread and depth planes. Imported sprites (id > 493) must stay within the base game's
envelope; base-game sprites are reported only. Aja (draw kind 44, per-frame ground table) is excluded and
untouched. Tests: `tools/ashfall_devkit/battleforge/test_battleforge.py` (11 pass, including a planted bad
anchor that the validator must catch).

## Needed to finish

1. Round 86 bundle, to re-run `align` on current code.
2. The screenshot showing the problem (which battle turn, camera angle).
3. Native mGBA 0.10.5 before/after captures from Ayre or CI once a correction exists.
