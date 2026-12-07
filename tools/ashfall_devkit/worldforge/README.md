# Worldforge

Canon-safe landmass candidates for the 12,288 px extended TBS world map. It reuses
`runner/` decoders (`naval_terrain`, `naval_landmass`, `tla_geography_audit`,
`naval_continents`, `naval_extended_world.extend_blocks`). Worldforge never edits
`games/`: it produces candidates, and GPT and the author decide the geography.

```sh
python3 worldforge.py survey --out OUT                       # class map + Apojii
python3 worldforge.py place --out OUT/namaris --top 3        # per-scale candidates
python3 worldforge.py archipelago --out OUT/arch --pieces 4
python3 worldforge.py tile --dir OUT/namaris --index 0       # (old) per-cell native terrain + report
python3 worldforge.py continent --dir OUT/namaris --index 0 --seed 0   # continental geography, Angara reference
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
