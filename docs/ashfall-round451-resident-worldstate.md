# Ashfall Round 451 — Resident routines and optical WorldState

Base: `4b92e69c1e711e586d64e294b1abd0d3a4d5897f` (R450). Local branch `gpt/r451-resident-routine`. Living-environment cycle. No narrative expansion, Nythera test/edit, other Claude reservation, shared renderer/linker edit, mandatory natural run, push or merge.

## Implementation

Actual Atmosphereforge `routines` command validates the source-bound existing Caer Vareth exterior actor 8 (sprite 164, elder), scene row 280, original dialogue target and three flat stone route cells plus side strip. Generated `caer_vareth_routine.inc` from `tools/ashfall_devkit/map_factory/specs/caer_vareth_routine.json`; scene-local `caer_vareth_resident_runtime.inc` registered only for Caer Vareth exterior. Existing actor moves between (200,344) and (232,344) at 0.5px/frame, daytime ticks 10800–64800 with 512-tick cycle, then returns home. Explicit facing/native animation and collision refusal callback; skip during UI, busy scripts, cast, transition, lag and paused clock. Original resident, dialogue and interior actor unchanged. Native solid/blocked-by-solid flags and radius 14 set before departure when Isaac is at least 24px away. Radius remains enlarged during that scene visit after movement; fresh night entry retains native radius 8. No terrain, map collision metadata, sprite or text changes.

Author command:
```
PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:. python tools/ashfall_devkit/atmosphereforge.py routines tools/ashfall_devkit/map_factory/specs/caer_vareth_routine.json --out /mnt/data/r451/authoring-radius
pytest -q tools/ashfall_devkit/test_routines.py tools/ashfall_devkit/test_soundscape.py tools/ashfall_devkit/test_wildlife.py
JOBS=12 bash /mnt/data/ashfall-recovery/build-kit/build-local.sh "$PWD" /mnt/data/ashfall-recovery/build-kit/tools
```
33 focused tests passed. Both builds successful. Final native ROM SHA256 `eab8e4447233574c9b8f22d85296c722e0cfecd447cde1abd671245b49ece969`, ELF `03f5b5896b19dbe3403b12f1962f6c473c902ce7507f4f9b5fb2c098be0303fa`. R450 control ROM `e703db4f3e4186e77cfcd01e76ef627f7dc7994709ab385d8f23873f5193f089`, ELF `b0235e436a7e970ded38071b68a75b7cb80b139bb6da6c2f20c5f05163e1d95e`. First candidate ROM `1faecfae6b364b5ebd3ba9a5c1403e0e0cb1603ed609b18b8d930a7266663e09`, ELF `cd12bc03f16514185fef91661c0b51aab8fa7b67f6f5358700a2fbf6f62f0557`.

## Exact-build native tests

Headless libmGBA 0.10.5, actual Campaignforge runner and ordinary controller inputs after diagnostic boot; read-only bus sampling. Diagnostic seed SHA256 `62f1d47df0d6289ee314c58d4f5447592ca539fc8052b07f862c92e716acab86` (R450 day seed). Not hardware, not natural run. `runner/capital_resident_probe.py` day, night, dusk, contact, historical control, day with --travel. Day/dusk east and west 63 samples each; six native walk frames 16,19,22,25,28,31. Night and R450 control stationary; corrected contact min 18.481079px, no crossing, original dialogue and release verified, actor and clock pause. Eight resident 600/600 engine and clock holds including interior and return, menu pause. Initial reader used wrong leader ID and traces failed, historical control path conflict fixed. First candidate contact min 12.4729px, visible intersection; corrected radius and phase seed. Corrected radius first dialogue input failed because facing was not yet west; 12-frame left hold then original talk passed. Retain failed cases in evidence. No broader schedule, crowd or artistic acceptance.

WorldState: no Observatory code changed. New Campaignforge `runner/optical_worldstate_probe.py` reuses `runner/scenarios/pass459/round190/reveal.json`. Earlier two lenses seeded; actual native L Reveal sets 0xce9/0xcea from clear, with 0xce7/0xce8 retained. Read-only optical 16-cell metadata samples at (23,17), exact normal/lit donor rows (96,1)/(96,2). Locked 151 samples without pulse; earned, actual native Save/Continue and Hall-Ascent-Hall each 151 samples and all 16 phases. Four 600/600 holds. No new full three-lens run, no particle or other optical effect acceptance. Native images, GIFs, reports, traces and failures in `docs/round451-evidence` (no ROM/ELF/save distributed).

## Completion and ownership

All 31 gates preserved: 23 partial, 8 open, 0 fully accepted. Resident routines newly partial, ambient animation and WorldState strengthened. Master tracker 71 assignments, 368 existing warnings, zero release-blocking errors; official checkpoint unchanged. No new Lightingforge/Eventforge/Battleforge/Progressionforge implementation this round. Battle-intro 598/600 and active-animation failures still open. Next R452 emphasize combat/event/lighting gates while continuing living-environment cycle. Next cumulative recovery R454; reassess chat by R453. Author acceptance, generalized schedules, remaining reflection, lighting, regional/weather/particle/editor/governor and other original gates remain required.
