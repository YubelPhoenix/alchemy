# Round 139 — scenic Observatory summit

ROM SHA-256 `2f3191db30347649218bbfe8ecd26c30d99ff8b250f4c354abf64184e7b9950d`; ELF SHA-256 `cd81f4b0cf6a3e6029f2217a25e98ebcb58204f095ad63f68e50f9d56c6cf98c`. Exact candidate locally compiled; prior source head 2a4f57c348. The local branch preserves the PR24 linker/padding corrections but is not yet reconciled with all new main documentation and CI files.

Map Factory and Composite use original TLA Ankohl map031 structure and approved independent Suhalla vista. 32x24 scene bounds retained. Foreground priorities 2/2; background priority 3, 12/16 scroll, all 768 background cells populated. 780/1024 tiles, 11/14 palette rows, 487 metatiles. Two native MB_CLIMB pairs connect three authored terraces at heights 64/32/0. Entry and exit from existing ascent via upper doorway; chest ID101 and record ID51 preserved, relocated to reward deck; flags, scene IDs and resource IDs unchanged. Legacy off-terrace saves restored to safe upper arrival. Decorative side apertures and lower exterior tiers are not exits, await author review. No new narrative or combat-stat changes.

## Native results
- `native`: PASS; 55 steps; no error; ROM `2f3191db30347649218bbfe8ecd26c30d99ff8b250f4c354abf64184e7b9950d`.
- `camera`: PASS; 61 steps; no error; ROM `2f3191db30347649218bbfe8ecd26c30d99ff8b250f4c354abf64184e7b9950d`.
- `guardian-retry`: PASS; 28 steps; no error; ROM `2f3191db30347649218bbfe8ecd26c30d99ff8b250f4c354abf64184e7b9950d`.
- `full-bag`: PASS; 43 steps; no error; ROM `2f3191db30347649218bbfe8ecd26c30d99ff8b250f4c354abf64184e7b9950d`.
- `old-save`: PASS; 3 steps; no error; ROM `a14c57e3e92dc8247185fa944754983fd5ac3536198dcc08b1e8d6e993bdc896`.
- `migration`: PASS; 5 steps; no error; ROM `2f3191db30347649218bbfe8ecd26c30d99ff8b250f4c354abf64184e7b9950d`.
- `guardian`: FAIL; 0 steps; natural start needs an expected scene and explicit boot_inputs; ROM `2f3191db30347649218bbfe8ecd26c30d99ff8b250f4c354abf64184e7b9950d`.

Five current-ROM passes, 192 steps; old-save fixture generated through native save on previous ROM; initial guardian launch rejected by runner for missing explicit boot inputs, corrected using byte-exact existing cartridge. Guardian victory on overlevelled diagnostic-origin party is not representative combat balance. Seven host tests passed; first build interrupted by command timeout, incremental retry compiled. Prior-to-current resource alignment 1321 rows checked and ELF/flag ABI comparison passed; not a fresh official upstream-baseline check. Natural arrival, full author visual review and release acceptance remain open. No main merge.
