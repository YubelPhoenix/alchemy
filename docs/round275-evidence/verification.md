# Round 275 reproduction

From the repository root:

```sh
python tools/ashfall_devkit/map_factory/assetforge.py discover-overlay map_119 13 9
python -m pytest -q tools/ashfall_devkit/map_factory/test_outdoor_furnish.py tools/ashfall_devkit/map_factory/test_assetforge.py tools/ashfall_devkit/map_factory/test_neighborhood_assets.py
python tools/ashfall_devkit/map_factory/forge_qa.py docs/round275-evidence/Fixture-Spec.json --maps-only --json /tmp/r275-qa.json
```

The QA exit is expected to be nonzero: the fixture is not a finished settlement. Use exact reviewed fingerprints embedded in `Fixture-Spec.json`, do not regenerate approvals automatically. Two source donors: the complete 3x4 Tolbi palm at (12,7), with only its trunk explicitly solid; 1x1 Tolbi boulder at (4,23). The earlier candidate stump at (37,30) was rejected because it touches the native map edge. The native palm's original five nonwalkable cells are not copied as the recipient collision; the eight visible upper cells are preserved, seven as overhead. The user has not visually accepted the fixture.

The new Map Factory `furnish_outdoor` operation is a terminal operation; zone rectangle uses ground cells, `elevation` is explicit in shape-table units, count is exact, props carry `reviewed_outdoor` (digest and reviewed edge contacts). The new donor proposal is a pixel-connected, bounded static component, not object segmentation or automatic approval. No animation/priority/native emulator proof. No source gameplay changes. The former indoor furnish path remains unchanged.
