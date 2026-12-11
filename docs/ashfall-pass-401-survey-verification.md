# Pass 401 — Survey Cavern route and backlog evidence

Base: `11fe2f6d415614dd7b2ea9de794184fa289090c0` (agreed shared integration). Development branch `dev/pass-401-survey`. No production code, content, flags, assets, messages, formations or linker edits in this pass. No merge to main. This is completion evidence, not a substantive source-development checkpoint.

## Build and evidence provenance

Initial incremental build interrupted; retry completed with the restored Pass247 toolchain. Retail ROM and ELF hashes match the Pass399–400 test binaries exactly:
- ROM: `0e1c5c59cc95b5a824c84b4fb6d585a20dbd56fae1126068c65e9dc25de14b6e`
- ELF: `5d176d0a589c44a3a149c29a795cfaee50f7e7b3c443b7b6232dea290eb6e60f`

The shared-head enemy AI change since the Quest Factory branch is within ASHFALL_DIAG_BATTLE only. Matching binaries confirm that earlier retail native evidence is applicable. Emulator: Claude's portable headless libmgba 0.10.5. Original save untouched. The initial party was the copied historical four-member Altin fixture (diagnostic, not representative natural Kalay progression).

## New evidence

- `five-room/report.json`: 96 ordinary-input steps passed. Starts at Survey Cavern Entrance, travels through Flooded, Excavation (release and open winch), Ancient, and Sanctuary. Actual guardian formation 396, exact victory count 1, pending flag cleared, victory flag 0xa52 set, one additional Water of Life and chest flag 0xa53 set. Native cartridge save and Continue passed. No optional alcove, downstream record, or crew report in this route.
- `five-room-return/report.json`: 49 steps passed from the unmodified cartridge save produced by the outbound route (same ROM/ELF). All five room transitions in reverse, exit to Kalay Tunnel Entrance 3, flags 0xa4f/0xa50/0xa52/0xa53 retained. No patching between outward and return routes. This is continuous dungeon evidence with a diagnostic start, not natural campaign acceptance.
- `survey-alcove-full-party/report.json`: full-party bag diagnostic, both reward flags remain clear, no boots/crystal granted. Previously proved one-slot equipment priority and successful both-reward persistence. Native freeing-a-slot retry remains outstanding.
- `survey-guardian-full-party/report.json` and `survey-guardian-full-party-retry/report.json`: failed free-dialogue assertions. Follow-up screenshot `survey-guardian-full-party-prompt/full-bag-prompt.png` shows the field menu, so actual chest activation was not established. Do not claim a gameplay defect or a passing full-bag test.
- `survey-review.png`, `map-204.png` through `map-209.png`, `terrain-ports.json`: inspected six source renders, including older study row 204. All portal cells reachable under static movement model except intentional closed-winch north exit. Visual/animation and detailed collision sweep remain pending. No map changes.

The three passing reusable scenario configs are in `tools/ashfall_devkit/runner/scenarios/`. To reproduce the return, use the actual native save from step 93 of the outbound run as `--base-save`; do not recreate or patch it. The portable evidence archive excludes ROMs, ELFs and saves. Earlier failure reports and corresponding passing retests are preserved in Pass399/400 evidence archives.

## Tracker reconciliation

Recorded Pass399–400 evidence for Survey, Aqueduct, Bilibin, Vault, Goma, Tret and Fuchin on the shared baseline. Reconciled the Survey winch and Aqueduct save-menu tests with successful same-binary retests, retaining historical failures. 188 to 186 open location requirements; 55 assignments still open, all 15 manifests preserved, 79 warnings (previous 74; staleness has increased with the checkpoint), zero structural errors. No substantive dates reset or quality gates accepted. Full natural campaign arrival, guardian normal-party balance, equipment effect, crew report/recovery, record comparison and disclosure, detailed visual/collision work, and guardian full-bag retry remain open. No other developer's assigned content changed.
