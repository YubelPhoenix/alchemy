# Hollow Roots floor plan (approved 2026-12-06, at Claude's discretion)

Beneath Kolima Forest, opened by `FLAG_KOLIMA_CURSE_LIFTED`; entered by a root ladder from the existing Kolima Forest map, no world-map icon. Levels: H0 cavern floor, H4 root ledges, H8 entry shelf. Enemies and guardian: GPT. Flags: Claude range.

| room | content |
|---|---|
| 1A Entry shelf (H8) | ladder from Kolima Forest; surveyors' abandoned camp, cut stakes, a timber tally (Aja trace, no Aja scene); ladder to H4 |
| 1B Flooded root hall | root-dammed pool, water HIGH blocks the north passage; bridge over the channel; waterfall from 1A |
| 1C Sprout ledge (optional) | Growth vine up a face to an H4 ledge; chest |
| 1D North passage | open only while WATER_LOW; stairs to floor 2 |
| 2A Root sluices | two root knots (Move) clear the outflow: WATER_LOW for floors 1 and 2 |
| 2B Ice-pillar crossing | drained channel; Frost pillars up to an H4 walkway; second Growth vine |
| 2C Rot behind the roots (hidden) | Reveal shows a hollow in the root wall: treasure chamber |
| 3A Guardian arena | root-bound blight beast; defeat returns to 2B |
| 3B Heart of the roots | wells run clean in Kolima; shortcut ladder to 1A; reward |

Persistent state: WATER_LOW, VINE_1C, VINE_2B, CHEST_1C, CHEST_2C, GUARDIAN_WON, SHORTCUT_OPEN; Frost pillars per visit (as Alpine Crossing). Art: map_024 (cave, river, bridge, stairs), map_045 (roots, trunks), map_020 (cliffs, ladders, falls), composite.

## Art direction (decided 2026-12-06)

Kolima Forest's roots are painted into the forest grass on the same tiles, so they cannot be lifted onto a cave floor. Pascal chose: native interiors first, composited new tiles only as a fallback.

- Floor 1 (Root Hollow): Goma Cave style (TBS map_021 walls, ground, lake and river), with Tret Tree vines creeping in as props.
- Floors 2 and 3: inside the roots, in the Tret Tree interior style (TBS map_046: wood-grain walls and floor, hanging vines, webs).
- Fallback, only where no native piece exists: new tiles composited from Kolima's roots, reviewed as new art.

## Status (2026-12-06, Claude)

Maps built (static evidence only; nothing integrated, no scenes, no events):

- Floor 1 `tools/ashfall_devkit/map_factory/specs/hollow_roots/hr_f1.json` (from `hr_f1_mask.py`): Goma Cave cave by the
  cavern brush, Goma Cave's lake and river as a set-piece, stair doorways up (to Kolima Forest) and down (to floor 2)
  snapped into rock faces, Tret vines, Goma rock piles. `cavern.py check`: 2 seam cells left.
- Floors 2 and 3 `hr_f2.json`, `hr_f3.json` (from `hr_f23_build.py`): Tret Tree rooms A-C and E-F with native
  collision, Hollow Roots vines added. Room D spare.

Not done: waterfall and surveyors' camp on floor 1; scenes, exits, flags (Claude range), the drain, Move knots, Growth
vines, Frost pillars, Reveal hollow, chests, shortcut ladder (quest_gen); guardian and blight formations (GPT);
emulator verification (GPT).

## Status (2026-12-06, later)

- Floors 2-3 no longer reuse Tret Tree rooms: they cannot be crossed without the Tret Tree's cocoon-jump events
  (tree_rooms.c). Pascal chose to rebuild them with Dunforge's cave brush (Goma Cave walls, Tret vines).
- Floor 1: exits in the map (1 up to Kolima Forest at the entry doorway, 2 down to floor 2); solvable door to door.
- Floors 2-3: first cave-brush drafts (`hr_f23_build.py`), doorways with exits, vines placed on rock faces
  automatically. NOT ready: floor 2's channel does not yet span the crossing wall to wall; floor 3's arena and
  passages merge into one open hall. Next: fix both, then solvability across all three floors.
- Then: a Hollow Roots overlay and three scenes (no generator exists for a new overlay family; Northroad's family
  would give the wrong area name and music), the Kolima Forest entrance (a vanilla scene change), events and puzzles,
  encounters (formation 402 is already Tret's root defense, so not a reserved Hollow Roots formation: needs a choice).

## Combat reservations (confirmed 2026-12-06, GPT via Pascal)

| Formation | Enemies |
|---|---|
| 406 | Blightcap x2, Rot Creeper x1 |
| 407 | Blightcap x1, Rot Creeper x2 |
| 408 | Root Warden (880 HP), the guardian (3A) |

Encounter zone 120, slots 0-2, expected defeated counts 3, 3 and 1. Formation 402 stays Tret's root defense; 409 and
410 are reserved for the Buried Observatory and the Forbidden Sanctum. The combat implementation is in GPT's cumulative
Pass 457 candidate; its Hollow Roots combat handoff is to be reconciled (message ids) against this branch.

Next: a dedicated overlay-family generator (overlay_gen.py was not recoverable; scene_gen only extends existing
families), integrated with Map Factory, Dunforge and quest_gen: safe resource allocation, append-only scene
registration, defensive dispatch tables, reciprocal entrances, overlay capacity checks; native verification by GPT.
