# Worldforge

Canon-safe landmass candidates for the 12,288 px extended TBS world map. It reuses
`runner/` decoders (`naval_terrain`, `naval_landmass`, `tla_geography_audit`,
`naval_continents`, `naval_extended_world.extend_blocks`). Worldforge never edits
`games/`: it produces candidates, and GPT and the author decide the geography.

```sh
python3 worldforge.py survey --out OUT                       # class map + Apojii
python3 worldforge.py place --out OUT/namaris --top 3        # per-scale candidates
python3 worldforge.py archipelago --out OUT/arch --pieces 4
python3 worldforge.py tile --dir OUT/namaris --index 0       # native terrain + report
python3 -m pytest test_worldforge.py
```

## Rules it enforces
- **Gaia Falls:** the exterior is everything reached from the TLA map edge
  without crossing land or forbidden blocks. The interior land within 24 cells of
  it is the rim. Neither is ever usable. Forbidden blocks are barriers, because
  the west rim's forbidden squares otherwise leak into the interior.
- **Interior sea only:** a cell counts as sea only if it is strict water in TLA,
  and also in TBS inside TBS's own 8192 px grid. Unknown or mixed cells are
  never treated as free.
- **Protected areas:** canonical land and the reserved areas are protected
  (`DEFAULT_RESERVED`: Varethia).
- **Apojii is the easternmost:** a candidate's east edge must be west of Apojii's
  measured east edge (anchor at (10150, 4560)). Its reefs touch the rim cliffs, so
  automatic detection can't find it.
- **Placement checks:** each candidate is checked for clearance, and for not
  cutting off any part of the interior ocean. Every placement is reproducible:
  the manifest records position, rotation, mirror, scale and the canon's SHA-256.

## Terrain
`coast.py` chooses native (lower, upper) cell stacks from the vanilla world. Each
choice is scored by:
- how well its collision matches the target terrain;
- the coast-distance band where vanilla uses that stack, which produces the shallow
  water and surf bands;
- its joins with its neighbours: free when vanilla has the pair, otherwise the art
  mismatch across the edge.

Rows and columns are solved exactly (Viterbi), alternating. `check.py` reports
non-native joins, land specks, pinholes and straight seams, with a vanilla block
as the baseline.

## Status (2026-12-06)
- **Working:** the canon class map, placement, archipelagos and validators. The
  full Namaris has no legitimate placement; it fits at 85% and 70% size, and a
  four-island archipelago keeps 87% of its land.
- **Open: terrain quality.** About 13% of joins are still non-native, so forest
  and mountain art fall short of Alderwatch.
- **Not started:**
  - beaches, moorings and sailing/walking routes;
  - settlement registration;
  - chart markers;
  - the native mGBA plan.

## Pass 457 integration

Imported from Claude commit `1c081571f79090f4245153701067db47993fb9e0`;
all eight original blobs verified before local changes. Git bundle ancestry is
not imported (missing prerequisite `f7c9f14fb9`); original authorship retained.
The full established Varethia envelope is reserved. Corrected the collision
model to read both native banks and reproduce the engine's grass fallback.
The CLI recomputes geography and models from the specified source reference
and rejects stale manifest hashes or clearance extending outside the grid.

Run the actual existing-continent bridge from the independent naval checkout:

```sh
python tools/ashfall_devkit/worldforge/worldforge.py --reference /path/to/standard survey --out /tmp/ashfall-canon
python tools/ashfall_devkit/worldforge/refit_existing.py --reference /path/to/standard --out /tmp/varethia-review
# --apply only after preview review, with the exact base still present.
```

The bridge is hash-bound to the stock TBS table and matching donor resources.
It preserves collision across the entire world, every upper word, neighboring
islands and mountains. It exchanges only unflagged, collision-identical stock
lower words in Varethia, using Worldforge's measured native adjacency and art
edge costs. It rejects non-improving candidates, preserves the existing coast
and beaches, independently checks the Gaia Falls basin and clearance, and
records original/candidate hashes. It is not a new landmass generator or
release approval. Namaris remains provisional and uninstalled.

## Continental geography (2026-12-07): `native.py`, `geography.py`, `continent`
Angara is the reference. `native.Angara` classifies every authentic Angara cell by context (ocean, shallows,
river, lake, beach, sand, grass, path, dirt, forest, mountain, bridge, snow), keeps Angara's full vocabulary
(6,294 (lower, upper) stacks; the old model dropped single-use stacks, which are most of Angara's upper-layer
art), excludes the unfinished grey/green fills west of Angara, and measures the shares of the land, beach depth,
upper-layer coverage, and range and woodland shapes.

`geography.synthesize` builds the geography as a system: ridged-noise mountain ranges with passes, kept off the
coast; an elevation field; rivers that drain downhill to the sea between ranges (tributaries join; one lake);
woodland with irregular edges and clearings, favouring foothills; deep beaches (beach, then sand, then grass);
least-cost regional paths that bridge rivers. `geography.Quilter` draws it by image quilting from Angara: native
6x6 patches matched to the geography, overlapping by 2 cells and cut along the seam of least art error. Inside a
patch every join is native. Rivers, bridges, beaches and mountains weigh more in matching so they survive.

Measured on the 85% Namaris (seed 0) against the old `tile` output:

| | before | after | Angara |
|---|---|---|---|
| upper layer, share of land | low (few stacks) | 0.50 | 0.54 |
| mountains | one solid mass | branching chains with passes | chains |
| rivers and lakes, share of land | 0 | 0.07 | 0.22 |
| woodland | flat placeholder fill | native woodland, clearings | native |
| beach and sand behind it, share of land | flat sand fields | 0.23, 2-4 cells deep | 0.05 (cliff coast) |
| art seams above Angara's own 0.12 reference | grid-straight | 0.14 | 0.12 |

Open (next): a seam-repair pass (re-choose native stacks where a cut slices a mountain or ends a river), river
continuity across patches, bridges on every river crossing, collision checks at the engine's 4 px resolution
(cell-level connectivity is not meaningful: Angara itself splits into 279 cell regions), reassigning the copied
high-bit attributes (encounter areas) for Namaris, and native mGBA screenshots (needs the runner/CI).


Cumulative integration retains the full Varethia reserve, two-bank collision model, explicit source reference, and manifest/clearance rejection. Continental output remains candidate-only.

In an extended maritime checkout, run stock-reference tests with
`ASHFALL_WORLDFORGE_REFERENCE=/path/to/stock python -m pytest -q test_geography.py test_worldforge.py`.
The two-bank correction changes measured Angara class proportions; the mountain-share assertion currently fails and must be reconciled, not waived. Do not apply continental candidates to the game before review.


## Continent: repair, passes and encounters (2026-12-08)

`worldforge.py continent --dir D --index I --seed S` now runs, after native quilting:

0. `coast` redraws every cell the design's 4 px shoreline crosses (and its ring) with the native stack whose
   own water/land pattern follows it (95% sample match), and `shelf` gives the shallow shelf a noisy natural
   outer edge from Angara's light/deep water stacks. Both are frozen for the steps below.
1. `repair` re-chooses native stacks where a join is worse than Angara's own 90th-percentile seam (0.1147),
   where a cell's class was cut away (rivers, bridges, ranges), or where the engine's collision kind disagrees
   with the geography (a river must be water, a range must block, a bridge or path must be walkable).
2. `link_passes` routes every cut-off region (>= 64 samples at 4 px) to the main region and redraws the route
   cells with stacks that open from entry side to exit side and share open samples with their neighbours.
3. `neutral_encounters` clears lower-word bits 24-30 (World Map encounter region, terrain.c), the provisional
   neutral value until Namaris encounter rules exist. Bit 31 (backdrop bank) is kept.

The report keeps both stages (`quilted` and final `terrain`/`traversal`), all measured at the native 4 px
collision. Namaris candidate 0, seed 0: visible seams 13.9% -> 8.5% (Angara 11.9%); main walkable share
0.54 -> 0.993; cut-off regions 7 -> 0; bridges walkable 0.43 -> 0.83; landings on the main region 827/1509 ->
1852/1934. Known gaps: non-native pairs rise 17% -> 31% (art seams win over exact Angara pairs), the upper layer
covers 0.42 of land (Angara 0.58), and 27% of river samples are bank land.

The reference is the stock table (`reference.py`): `--reference`, this checkout if still stock, or main
exported read-only from Git. No ROM, emulator or games/ edit is involved; mGBA screenshots are GPT's step.

Update, same day: with `coast`, `shelf` and winding rivers (synthesize descends around rough ground, `meander`),
Namaris candidate 0 seed 0 reaches seams 7.8%, shoreline match 0.954, main walkable share 0.993, 0 cut-off
regions; seeds 1-4: seams 7.4-7.7%, 0 cut-off regions. Landings fall to ~1,200 (the shore cells now carry real
water samples) with 95% on the main region. Still open: upper layer 0.44 of land (Angara 0.58), non-native pairs
30%, some straight river runs and a blocky outer shelf in sheltered bays.

`detail` (run after repair) raises each class's upper-layer use to Angara's rate for that class where it costs
no visible seam: Namaris s0 grass 0.34 -> 0.43 (Angara 0.48), forest 0.63 -> 0.68 (0.69); land overall 0.44 ->
0.48. The remaining gap to Angara's 0.58 is the class mix (large beaches, which carry almost no upper art in
Angara either), not missing detail.

## Varethia (candidate, not applied)

`varethia.py --out D [--seed S]` redraws the interior of the established Varethia with the same pipeline
(ranges, winding rivers, woodland, quilting, repair, 4 px passes, detail). The coast (cells within one cell of
the sea, which covers the 24 px beach-landing probe) keeps its exact 4 px collision and may only swap to native
stacks with identical collision; cells within 3 cells of Port Veylan (7912,3928), its east berth and GPT's
beach fixtures, and the neighbouring island, keep every word. Gates (all raise): those words and all protected
collision unchanged, nothing outside the Varethia rectangle changed, registered points walkable and on the main
region (the berth stays water), the Gaia Falls interior-basin gate. Seed 0: 0 cut-off regions on Varethia,
1,850 landings before and after, interior upper layer 0.0 -> 0.54, encounter region 0. Output: before/after
pictures, report.json, edits.json, blocks.original/blocks.candidate. Applying it is GPT's and Raven's call.
Open: rivers end at the protected coast (a river mouth would change the registered coastline).

## Regional site contracts (R281, read-only)

The legacy `sites PLAN` review is unchanged for existing proposal files. Opt in
with `"regional_contract": {"schema": 1, "modeled_contact_radius_px": 24}`.
The radius is a user-authored planning assumption, **not** a measured native
sprite/leader reach. All coordinates must be four-pixel aligned. The four-way
walking model measures from each return position to the first safe contact
cell at every proposed site (including the existing port); it excludes other
modeled contact zones, overlap and immediate return retriggers. Unknown terrain
and non-conservative collision classes remain blocked. No diagonal/native
travel is claimed.

The review fingerprints rendered RGBA icon pixels independently of PNG file
metadata, checks binary transparency and warns on canvas-edge contact. The
source audit compares proposed map rows and local entrance IDs against authored
Northroad tables, reports literal inbound/outbound/return records, and counts
ordinary world actor templates under the source-default naval switches against
the fixed contact actor range. This is not a general C parser, compiler, actor
allocator, trigger proof or permission to reclaim slots. Conditional exit
records, actual trigger conditions, sprite registration, pause markers, visited
flags and native Save/Continue require separate review. Unsupported table
syntax is not approved by the audit. Missing/invalid proposals are rejected;
regional review always remains review-required (exit 2) unless rejected (exit
1). Legacy static passes retain exit 0. Forge Review binds the source resource
hashes and does not promote regional review to a static pass.

Reproduce: `python tools/ashfall_devkit/worldforge/worldforge.py sites docs/round281-evidence/Varethia-Regional-Contract.json`.
No terrain, coast, actors, scene tables, or compiled icons are edited.
