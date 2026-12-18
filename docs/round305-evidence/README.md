# Round 305 detached palette-aware landscape benchmark

Reproduce the accepted generation diagnostic (not a visual or playable acceptance) from repository root with:

```
python tools/ashfall_devkit/environmentforge.py docs/round305-evidence/Landscape-Plan.json --landscape --out /tmp/r305-reproduction
python -m pytest -q tools/ashfall_devkit/map_factory/test_palette_budget.py tools/ashfall_devkit/test_environment_landscape.py tools/ashfall_devkit/test_director_artifacts.py
```

The `Base-Spec.json` is the R304 recipe; `Landscape-Spec.json` appends a separately named furnishing section and preserves all previous placements. The six new props use only previously reviewed native-art donors. Exact palette preflight uses a private cumulative collector with the actual Composite collector/greedy packer; it requires a fresh composite and an explicit zero-error budget. It is not a proof of optimal palette packing, nor a replacement for final graphics/animation/shape budget and movement verification. Test fallback injects a refusal at the packing boundary; the exploratory native donor trials separately demonstrate actual fit/refusal. Probe files contain provisional footprints and art crops solely for exploratory palette inspection; they are NOT approved donors. In particular the 5x4 connected Tolbi grove has terrain-height-offset native collision and was NOT placed, and the map_093 palm candidate fails exact packing against the baseline. Do not copy provisional review hashes into production. No palette approximation, shared resource edits, source installation, native movement, or author approval. The first generation invocation was interrupted, restarted in a new directory, and succeeded at seed 305. Independent Forge QA rejects the result.
