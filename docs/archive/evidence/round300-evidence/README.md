# Round 300 Saveforge advanced compatibility

Schema 1 remains the current-source persistence review. Schema 2 uses exact local Git commit IDs and a declared 16-bit target build stamp to check unchanged persisted scene rows, numeric flag definitions and conservative serialization/load source equivalence. It models FileScreen's Continue fallback for changed stamps and invalid saved destinations. Optional `save_at_resume` checks an explicitly immediate-save fixture; it is not appropriate for saves after additional travel. Source-level resource changes require manual destination review. The declared stamp is not independently extracted from a newly built ROM. A source comparison is not compiled ABI verification, entrance validation, or native migration evidence.

Campaignforge now reads flash before and after the existing native save menu operation, requires both slot-0 records to advance by one (or wrap from 65000 to 1), and records input/output SHA256. A native reload checks that its input matches the most recent receipt. Exact 64 KiB images only; historical reports do not acquire the new receipt retroactively. A native runner pass still requires the scenario's own assertions and correct build identity. The receipt is not a natural-progression claim. This change needs a real-game regression once the build is available.

Run from repository root with fresh external paths:

```
python docs/round300-evidence/make_fixtures.py /tmp/r300-fixtures
python tools/ashfall_devkit/forge_director.py /tmp/r300-fixtures/Director-Manifest.json --out /tmp/r300-director.json
```

Expected: compatible_source static_pass; stale_stamp and wrong_destination failed; native, visual, author blocked. All saves and stamps used by this reproduction are synthetic. Do not commit or distribute raw saves. Native old/new ROM and ELF pair, actual unpatched Continue and native Save/Continue remain open.
