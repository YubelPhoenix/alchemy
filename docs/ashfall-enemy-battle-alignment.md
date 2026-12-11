# Enemy battle alignment — Ossuary formation 405 (Claude, Dec 10)

## Update — Round 86 native evidence and correction

Native capture (Round 86 `021ad1daaf`, ROM SHA256 `095f3667…b979`, ELF `6d517f4d…7f9e`, headless libmgba 0.10.5,
diagnostic start) shows the runtime draw order **Mummy (507), Skull Mage (508), Lich (404)** — not the formation's
row order. The middle enemy is the **Ossuary Ghost Mage (Skull Mage)**, and its feet sit about 5 native px below
the line through its neighbours' feet, in the opening view and in the rotated command view alike.

**Root cause.** TLA's Skull Mage art has no empty row under its feet (idle foot margin 0), but it was imported with
TLA's generic monster anchor `adjust_y 4`, which assumes four. `Render_PlaceProjectedSprite` therefore draws its
feet 4 sprite rows (3.9 px at 0.75 × 1.3, before perspective) below its battle spot. Its neighbours stand at
+1.7 px (Mummy: anchor 2 on a 0-margin frame, at the smaller 0xa6 scale) and −1.0 px (the Lich, native witch
sprite, which hovers as every robed caster on sprite 404 does in the base game). Depth, spacing, scale and the
battle code were not at fault.

**Correction (metadata only).** `SPR_508 adjust_y 4 → 2` in sprites.tsv, spriteja.tsv and spriteit.tsv: the
Skull Mage's ground anchor now matches the Mummy's (two rows under a zero-margin frame), putting its feet at
+1.9 px. Residual against its formation-mates: +3.5 → +1.6 px. Nothing else moves: Lich, Mummy, Treant,
Man Eater, every base-game sprite, Aja and all enemy stats are unchanged. `test_pass459_tla_sprite_import.py`
now records this one re-measured anchor (`GROUND_ANCHORS`) instead of requiring the donor value.

**Validator.** `align` now also flags an imported sprite standing more than 2.5 px from the median of its grounded
formation-mates (the Round 86 defect gives +3.5 and is caught by a test that restores the old anchor), `--order`
draws `--preview` in the battle's runtime order, and `--strict` with `--formation` is scoped to that formation.

**Still needed (native, Ayre/CI):** after-capture of formation 405 at the same diagnostic start; a mixed
TBS/TLA formation (406/407 Hollow Roots, unchanged here); an enemy turn from the Mummy and Skull Mage to see
attack/cast/damage returns natively (the Round 86 run never captured an enemy action). ROM/ELF hashes with each.

---

Original status (Dec 10, morning): **static investigation on Round 55 source; root cause in the native build not yet confirmed.** Round 86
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
