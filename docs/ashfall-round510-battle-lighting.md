# R510 — Bounded battle ambient preparation
- Verified R509 ancestry; isolated native runtime candidate uses four 32-color main-loop batches and atomic cached VBlank commit; no new allocation IDs or Claude-owned map/table edits.
- Effect ownership is rechecked against both source and hardware palettes. Prepared adjacent grades catch up faster after release; never skip a grade. Extra battle-local EWRAM: 528 bytes, including on non-grassland battles; wider memory regression still required.
- Final ROM/ELF built; 21 focused host tests pass. Dawn/dusk/night: 1,803/1,803 source/hardware and grade checks, invariant other BG/OBJ banks; all three retain introduction miss (599/600).
- Same active seeded replay: 3504/3617 engine frames vs 3502 baseline; max grade lag 5 vs 6, max eligible lag 4 vs 6, final lag zero. Sampled worst-episode recovery 21 vs 45 frames to within one grade after first matching full-brightness sample.
- Ownership readback: 127 busy, 19 hardware-owned, zero source-owned samples; counters are sampled last-result labels, not event totals. Both active replays timeout; no victory, summon, full ordinary-battle regression or protected-background native claim.
- Timing defect not solved; retain strict failures. Review candidate and heap impact with Claude before integration; no main merge. No Kegare, Nythera or shared allocation changes.
- Evidence: docs/round510-evidence/summary.json and compressed read-only native traces. Next: finite acceptance reconciliation and a bounded ordinary-battle timing control; no new renderer features until genuine blockers understood.
