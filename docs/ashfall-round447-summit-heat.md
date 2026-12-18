# R447 — Summit heat shimmer and scoped environmental cue

Base R446: b931b836b98c1eed75d78810256516eaa2a1cb23. Candidate branch gpt/r447-summit-heat. Narrative freeze, always-on day/night, ownership reservations and no main promotion unchanged. All tests are seeded diagnostics, not the author's natural run. No Nythera changes/tests or shared renderer/water/linker edits.

## Implementation

Existing R139 summit BG1 parallax (12/16 both axes) retained; foreground remains 16/16. Actual Atmosphereforge `summit-heat --out /mnt/data/r447/authoring` authors source map row 256, 512x32 mountain band (0,27,32,2), four native tile states with tapered horizontal displacement up to two pixels. 186 local tile slots, 62 metatiles; 58 tile slots remain. Original foreground, palette, collision and metadata retained. All 16 Statepack phase pairs checked. Scene-local runtime swaps the background band on 16-tick phase changes, returns original at darkness >=4; existing field/menu/lag/transition guards. No new actor, global blend, palette or DMA allocation. Not a scanline shader or new parallax renderer.

Eventforge `check .../round447-observatory-record.json --require-scene-binding` and `c .../round447-observatory-record.json` generate the exact installed record event. New native field_message (mode 1), scoped environment_cue acquire/release, validated scene/map and allowlisted adapter; unknown/unbound cues rejected. Existing record text and guard unchanged. Local heat hold restores base band during record dialogue and releases on completion. No generic cinematic cue runtime or other scene changes. Clear is immediate, not a smooth transition; record viewpoint may not show affected mountain band, so native cue evidence is state readback, not visual certification.

## Exact build and native evidence

R446 control ROM 6d92789927cf65ced2675ce8fc6701ac2de021e7a41990b479f6ea7fc7567db0, ELF a3d6f4c55ae1d4529836930048d86930006639e25af4f7f0ece878d254e287f2.
R447 ROM 8d0dc8f4b4c655e2757c4f8ddcc3c199c59a2815c789ebbe21da2a6da4798e66, ELF 06a2e6f22d8824c23e3e8e79171854194c2453526367d73604bd272346b5b826. First two build attempts timed out during overlay packaging; third link passed. Headless libmGBA 0.10.5, copied diagnostic fixture, controller input and read-only bus sampling. `runner/summit_depth_probe.py` and `runner/summit_cue_probe.py`.

- Four exact day/night candidate/control runs held 600/600 engine frames and clock ticks; menu clock zero. Day all four band phases, night and control base only. Full two-row donor readback final pass (initial diagnostic sampled one row only).
- 182 paired camera/player/layer samples in each day/night pair, all matched. Existing layer offset follows native 12/16 scale within one fixed-point unit; camera span ~19.85 and 30.83 pixels. Four direction inputs, not full terrace/ladder traversal.
- Day 35/54 screenshots differ, max 3388 pixels in background mountain band. Night 53/54 exact; hold-024 differs by 133 pixels within Isaac sprite region (113,69)-(127,97), background unchanged. Initial all-night-pixel equality assertion failed and is not waived; cause of actor-region mismatch not independently established. Comparison JSON preserves actual sample differences.
- Both native record probes passed. Candidate band phase 1 -> 0 while reading -> all four after release. Dialogue clock delta zero across 120 frames, position/flags/coins unchanged. Not an artistic visibility certificate.
- Actual ashcol findings same seven prior warnings (one probable, six heuristic), no new findings. 39 focused host tests pass; first 38/39 run caught missing unregistered-cue guard, corrected and log retained.
- Evidence: docs/round447-evidence (native PNG/GIFs, exact reports and compressed trace, authoring receipt, first failure and final test logs). No ROM/save included. GIFs sample native frames rather than continuous video.

## Remaining gates

21 partial, 10 outstanding, zero fully accepted, all 31 remain open. No broader parallax system, volumetric rays, dawn/dusk transition, scene transfer, earned progression, full resource load, generic cue registry, visual acceptance or all other depth families completed. No Battleforge/Progressionforge new work this round. R448–449 prioritize substantial Battleforge and Lightingforge native work while continuing atmosphere. Reflection and lantern shared-resource coordination remains outstanding. All other mandatory subsets retained. Tracker: 71 assignments, 368 existing warnings, zero release-blocking errors; official checkpoint and working pass unchanged. Incremental bundle verification only; independent cumulative recovery target R449.
