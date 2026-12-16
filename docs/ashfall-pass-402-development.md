# Pass 402 — Survey Cavern guardian report and crew completion

Shared base `11fe2f6d415614dd7b2ea9de794184fa289090c0`; parent Pass401 `5b2134f353f579864968d1048ea41850bb9a23ae`. Branch `dev/pass-402-survey-report`. Nothing merged to main or pushed. No Claude-owned files touched.

## Production changes
- `kalay.c`: the tunnel watchman accepts the guardian victory report on the first pending report, rather than forcing a separate overworld trip into Kalay. The existing town soldier remains a valid reporter. Both share the original report flag and guard against absent victory; the written survey report remains a separate quest. Subsequent tunnel dialogue returns to the ordinary cave inquiry. No new flags, formations, zones, or map changes.
- `en.po`: append one new symbolic message `MsgSurveyGuardianDirectReport` (12564), for a party that did not read the warning sign before defeating the guardian. Existing messages unchanged. This corrects the false claim of reading the warning while preserving the original warning-aware report. Renumber this appended block at merge if needed.
- `test_pass356_continuity.py`: original test follows the shared helper; exact-source C harness tests both warning states, no victory, first report and repeated cross-guard report before/after crew reward.
- Two reusable ordinary-input runner scenarios, source tracker and manifest updates.

## Evidence
- Native candidate build completed. ROM `3dc48e62c8bbd1183f1ab7692cfb65b02847c90383b194bb60e0896989638d4a`; ELF `f50e83937b7b506428aee021342009498aae05415fc2be787bfed3126efe3266`.
- Targeted exact-source host tests: 6 passed. Heart canon: 280 protected messages, zero violations. Static story contracts: 7710. Layout: 1365 messages, 1661 pages, zero violations.
- `return-report/report.json`: 62 steps, from the actual Pass401 guardian cartridge save (SHA256 `07e8ec088fe904675c39486e25709c385ac35d8772b2edd784edf41a199b93fe`), five-room reverse route, first report, flag 0xa6c and guardian/chest flags persisted through native save and Continue. No state modifications. Native watch save SHA256 `c42fb92d020eb34e5a535d61820c8177aeeaf8a8d279977843b98385df0f07d8`.
- `worker-route/report.json`: 46 steps from that unmodified watch save; re-entered dungeon, found tools, handed them to worker, received exactly +40 coins (17636 to 17676), repeat did not duplicate, native save and reload retained all 3 crew flags and coins. Final cartridge save SHA256 `642872fccf241467f78d7af2ee7adb7dd7763fdfec1b58a3fa16630326870a2a`.
- All 55 assignments, 15 manifests, 186 open requirements, 79 warnings, zero structural errors. Survey's substantive checkpoint advances to 402. No quality gate accepted prematurely. Checkpoint against Pass401 using actual evidence directory succeeded. Original save untouched.

## Remaining work
The new route is a deliberate convenience improvement for the existing optional dungeon, not a new quest. Diagnostic-origin save chain, not natural campaign acceptance. Town soldier alternate route and warning-read variant have host coverage but not fresh native runs; full-bag retries, early tool discovery/records/disclosure in a continuous route, realistic balance/equipment effects, natural campaign arrival, and native visual/collision inspection remain. No new Heart/??? narrative work, mandatory campaign expansion or other overdue tracks in this pass. Full regression suite was not run; targeted checks only. Next rotation should prioritize character/mandatory campaign work rather than spending another rotation solely on Survey verification.
