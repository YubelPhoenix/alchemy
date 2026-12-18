# Round 198 — first native spectator proof (isolated diagnostic)

Active gameplay baseline: `c00bdc4780eea5621ba7d6a3c2dc5650b74569ce` (Round 197). Candidate `0439c038c23b8fa04423cb100029157bcb202e99` on `gpt/round198-spectator-diagnostic`. **Do not merge the diagnostic commit into active development or main.** It temporarily replaces formation 389 and boots directly into a debug battle, then holds on a black screen. This is not a release ROM. No actual story encounter, Eventforge link, protected dialogue, map, or persistent quest flag was added. No remote push or merge.

## Native results

mGBA 0.10.5, two prototype builds passed compilation and overlay capacity/growth gates. First exploratory candidate uses rows 101 and 92 with Avalanche and fire, wide camera swings; raw trace and patch retained. Second candidate uses Claude's exact combatants (Heart row 165/sprite 484 and Ash Jenna row 92/sprite 477) and his two abilities (Meltdown 223 then Avalanche 166), fixed seed 1. No controller keys or memory writes. Read-only emulator bus samples every ten frames; two independent final runs have identical JSON traces. 

- Frame 60: Heart 6500 HP, Ash Jenna 9999 HP (internal only).
- Frame 280: Heart 6258 HP (Meltdown dealt 242). Ash Jenna unchanged.
- Frame 700: Ash Jenna 9858 HP (Avalanche dealt 141). Heart unchanged.
- Frame 1050: result 1000, battle type reset to normal. No game-over/victory sequence. Diagnostic holds on black, not overworld; normal sequence return unverified.
- Entire 0xa60-byte player-unit block (including inventory, HP/PP, Djinn data and experience), party order and coins unchanged across all sampled frames from entry through exit. Seed is saved/restored by the candidate, but restoration was not separately traced. Djinn reconciliation and recovery bypassed in the prototype. This is not proof of all global state preservation or next normal battle behavior.
- Native image sequence has no player party, HP/PP/status windows, commands, automatic attack announcements or damage messages. Recoil and effects visible. Two-character composition and Meltdown run-up demonstrated. Attack effects can still cover the combatants, and camera motion/pose orientation require further work. Ash Jenna's red eye, Heart's face and eventual Aja handedness are not approved for mirroring.

Second ROM SHA256 `82e2aa670c08c2d9206587dca11058f8785529d66d34c3068c6162ed78e3b708`; ELF `1d9ccb75b50874b02b75e3a88dcab71744073077981e6fc1541074bc4ee0f4da`. First ROM `1aa678ee76b7be795fbc073ef3bead1a6820563e4168a6a4fbfdb6c450e1a2d`. Diagnostic bank 07 has 14396 bytes free versus baseline 16308 (growth 1912 bytes); bank 01 968 bytes free, bank 08 516 bytes free. Do not copy debug entry or replacement formation into release code.

## Claude handoff and measured interface

Bundle SHA256 `babb93301d0cf9bb7750a74790288964c5575d36de2659621402392899515612` matched; imported separately at `e428a3e10cfcf76ebd18d9839197d3778be5faef`. All 29 Battleforge tests passed in isolated worktree. Draft validation: 0 errors, 6 facing warnings. No schema merge into runtime or main.

- Successful neutral camera: actual engine yaw `0x4000`, nominal zoom 125%, far-line x=-80, z=+56 for Heart and -56 for Ash Jenna, gap 112 px. These are native-tested values for this pair, NOT verified bounds. Claude's schema uses yaw relative to the duel front view and z by screen side; the adapter must account for base yaw and reversed z sign. Front-arc range, zoom range, z limits and minimum spacing still provisional. Do not finalize constants based on one pose.
- Meltdown uses STAGING_ATTACK, native approach/leap; Avalanche uses STAGING_FULL_SCREEN and cast pose. Source staging table controls pose and ability-specific overrides, not a universal attack-formula rule. Validate individual abilities against actual staging and observed frames. Do not claim all other formulas are casts.
- Temporary fixed mirror: animation 477 flipped, 484 unflipped. Not a dynamic opponent-projection facing implementation. Standing/leap/cast/recoil/held facing tables for 477,484,489,493 remain unmeasured across every frame. Keep schema in draft. Preserve asymmetric features and visually verify each pose with Assetforge.
- Proposed runtime type 6, result 1000 are experiment values, not stable production ABI. C table generation should wait until the production-safe interface is defined; schema development may continue independently.
- Remaining release gates: named/guarded spectator type, dedicated formation without replacement, production event entry/return, HP floors across damage paths, correct dynamic facing incl. camera swings, vet effects and asymmetric art, complete HUD suppression for all staging and status routes, camera/spacing range measurements, script-owned dialogue/music, actual party/global-state and next ordinary battle regression, native Aja/??? and author visual approval.
