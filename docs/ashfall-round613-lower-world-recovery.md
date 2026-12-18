# R613 — Local Lower Weyard recovery

Base `974a69a0a43d0c40b81b9f0ae123bdec921d0203`, tree `32fca0130569a9cf9818df773a60cdd7cf72ce44`. Recovered exact source by alternate verified Library bundle chain (R561 standalone, R593 cumulative, R594–595, R596, R597, R598–600, R612 cumulative); named R600 standalone absent. R463 build kit and historical refs recovered; baseline English ROM SHA256 reproduced `9fc5dd24327ebbdabf75b9ff31a3a8ee9b766b50a146b3e44de2db1b8e6cbafa`. No main push or merge.

## Implementation
Ordinary battle defeat, party-wide hazard loss and file-screen fallback share the origin-aware recovery helper. Below uses the existing recorded naval land endpoint at entrance 207; no surface restart overwrite, no new discovery or relocation of the ship. Normal Continue retains position. Explicit scripted defeat destinations unchanged. This is a provisional berth fallback until actual lower sanctums exist. No geography, portraits, dialogue, lighting, flag allocation, or Claude-owned map changes.

## Native seeded diagnostics
English ROM SHA256 `7edb62a291e331c8fc9d0cab44fa500dc6fe06ff69f9dac9b3d231a0c8568623`; ELF SHA256 `ca39756ee8920a86795df73a5eedb2ce3e6b2d459b880638fddd03d374db4ab4`. Campaignforge runner / mGBA 0.10.5, actual ordinary movement and Defend until defeat, read-only memory readback. `round613-evidence/replay.py` drives the controller directly; the copied scenario's legacy steps are intentionally unused, retained to preserve the original scenario hash. Source save is the R463 kit diagnostic fixture, not a natural playthrough. Actual menu save and cold Continue at both berths. Separate synthetic stale stamp (one bit changed with checksums recomputed) on the Port diagnostic fixture exercises build mismatch recovery, not an actual historical player save.

| Case | Expected and observed | Evidence |
|---|---|---|
| Initial shore | scene314/207, x6192 z3000; no Port discovery; lower ship retained | shore/defeat.json, continued.json |
| Port Veylan | scene314/207, x7912 z3928; Port discovery retained; lower ship retained | port/defeat.json, continued.json |
| Surface | scene179/12, x432 z630; all tested lower flags clear | surface/defeat.json |
| Stale-build Continue | scene314/207, x7912 z3928; original lower naval flags | stale-stamp/result.json |

Evidence paths relative to `docs/round613-evidence/`. All three defeat runs pass; both lower cold Continue runs pass; synthetic stale stamp passes. Progressionforge/dispatch/route focused host tests: 53 passed. Worldforge broad test run reached 16 progress dots before timeout; no full-suite pass claimed. Historical refs restored but full forge review remains open.

## Limits and next step
No author acceptance. Native hazard/poison, arbitrary beach collision/reboarding, actual prior-version saves, malformed scenes, scripted defeat, victory/flee and full reciprocal world travel remain unverified. Shared town entry routes and surface chronology remain open. R612's 15 stale narrative hashes and one protected Heart mismatch still require approved-source reconciliation, not hash bypass. R613 repairs the reproduced ordinary defeat regression; no new regional plot implemented. Preserve original 72 assignments, 31 forge requirements and ownership. LW-01 remains open for remaining verification; LW-02 chronology and LW-03 continuity are the next story gates. LW-13 is a separate provisional mythology proposal.
