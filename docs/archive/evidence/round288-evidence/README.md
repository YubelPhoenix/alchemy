# Round 288 Saveforge

Read-only flash audit and same-layout before/after persistence comparison.
The TBS format is derived from `save.h`, `save_block.h`, `battle_unit.h`,
`runtime/runtime/save.c`, `window/screens/save.c` and EWRAM assembly. This is
not a native load test, recovery writer, or cross-build ABI proof. The summary
checksum is an independent integrity observation, not a claim that the native
Continue screen checks it. Diagnostic patchers may intentionally leave that
summary stale. A valid older copy can be selected when a newer copy is corrupt;
warnings are retained, and mismatched record pairs fail rather than attempting
an automatic repair. The final eight bytes of each sector payload are not
covered by the engine's sector checksum. Only 64 KiB flash images are supported.

Reproduce from repository root (new external fixture and output paths):

```
python docs/round288-evidence/make_fixtures.py /tmp/r288-synthetic
python tools/ashfall_devkit/forge_director.py /tmp/r288-synthetic/Director-Manifest.json --out /tmp/r288-director.json
```

Expected: intact static_pass; lost_progress and torn_write failed; native,
visual, author blocked. The Director exits 1 intentionally. Do not treat
synthetic fixtures as earned saves. Raw fixtures are not committed or included
in source bundles. The preserved item words include equipped, broken and quantity
bits. Contracts are explicitly scoped, not proofs of all quest invariants.
