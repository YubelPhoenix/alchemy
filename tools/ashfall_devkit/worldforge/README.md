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
