# R306 — layered boundary and signed donor projection diagnostic

Tool-only round; frozen `games` tree remains `6035e1b89aa7836903e2976dcd7ac11c5a0f9f29`. R305 is the base. No gameplay installation or native verification.

## Reproduction
From repo root:

```
python -m pytest -q tools/ashfall_devkit/map_factory/test_projected_footprint.py tools/ashfall_devkit/map_factory/test_shoreline_clusters.py
python tools/ashfall_devkit/map_factory/mapfab.py build docs/round306-evidence/Benchmark-Spec.json --out /tmp/r306-build --preview /tmp/r306-preview.png
python tools/ashfall_devkit/map_factory/forge_qa.py docs/round306-evidence/Benchmark-Spec.json --json /tmp/r306-qa.json
```

The latter two commands are proposed follow-up verification, not completed receipts. The actual R306 Python Builder rendered both R305 and R306 to PNG, then its combined parity/reachability/QA invocation timed out before it emitted those checks. `Visual-Review.json` uses Visualforge on the produced renders: 5,882 changed pixels confined to southern boundary, all 261,120 interior pixels unchanged. The new recipe applies 34 north-facing transition cells using the actual map_106 (16,26) ground and layer 2 waterline. The recipe uses 362 graphics tiles and 14 palette rows with its existing exact resource contract. No full independent QA status claimed. The north/west edges, corner continuity, 48 prior unresolved prefab cells, architectural density, animation/native inspection and large grove placement remain unapproved.

New `shoreline_art_review` binds the upper artwork fingerprint to a single native ground donor; it refuses unsafe source metadata and unresolved upper art. Existing ground-only shoreline rules unchanged. Forge QA checks changed adjacency and surviving upper artwork. Signed projection evidence (`Grove-Projection.json`) is read-only and ranks candidate tiers without changing legacy automatic base estimation: map_119 5x4 grove tier -4, 20/20 matching ground records, two projected solid cells inside, two fringe candidates including (2,4). The fringe includes potentially unrelated neighboring objects; do not install this donor yet. Positive/rejection tests use small native-art fixtures (11 passed, 17 Pillow warnings); no full CI. The content freeze stays in effect.
