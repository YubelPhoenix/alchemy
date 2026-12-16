# R509 — Battle lighting defect baseline
- Clean R508 `f4f73c7507a41f0dfe6980933a3a3ed25a88ec68` rebuilt; ROM and ELF SHA256 match retained R508 manifest exactly.
- Reused native Lightingforge battle probe, with explicit expected-party size and active ownership/frame tracing every <=8 frames. Three focused host tests pass; no game source modifications.
- Original four-party fixture assertion failed with two live members; explicit two-party diagnostic repeated deterministically. Not natural progression or direct comparison with historical four-member combat.
- Held intro: 599/600 engine frames, 600 clock ticks, 601/601 grade and source/hardware matches; missed offset 3 had no refresh due. Other BG and OBJ banks invariant in this interval.
- Active: 477 samples, 3617 emulated frames/clock ticks, 3502 engine frames, 144 sampled source/hardware mismatches (22 at full brightness), max six-step grade lag, final zero. Combat timed out; no victory or summon proof.
- Exact palette ownership guard and double blend calculation confirmed in source; lag during effects is observed, causation for missed engine frames is not proven. Preserve effect ownership; compare bounded preparation and VBlank commit against identical replay next.
- Evidence: `docs/round509-evidence/summary.json`, compressed raw traces and native screenshots. Native captures are seeded mGBA 0.10.5, not physical hardware.
- Claude handles shared allocation registry/duel; no table, Kegare, Nythera, or reserved-area edits. No acceptance closure or main merge. Next R510 isolate and reduce VBlank workload, verify guard/clock/special backgrounds.
