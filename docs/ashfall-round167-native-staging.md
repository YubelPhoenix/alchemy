# Pass 459 — Round 167 native character staging and owned-vessel checks

Base `2ae10e17f98e94157eff96626586509880e0d611`; source/test commit `0e013f294e823cc4cb3df4ea769ad3a9959ddf33`. Recovered exact base history from Ashfall-Main-Sync, Round33 cumulative, integration-78c8c281d4 and Round166 integration bundles; verified prerequisites and clean checkout. Offline tool kit hash and manifests verified. Rebuilt Round166 ROM and ELF byte-identically (`0c71020c5549fa6f74fac8f11add52ee37c068f9622f29d5c3382b1c9be0b139`, `3acfb229f61e94921d610d5e0f74b38ca3925ce61d62cf537013cdf3866181f7`). Remote Git transport still fails DNS; no remote refs or PR changed. No mandatory playthrough or Claude-owned work.

## Runtime change
Aja's optional palace negotiation: exact-build mGBA screenshots exposed the lower dialogue window obscuring Aja and Isaac. Applied above-speaker placement for seven existing messages, with Aja portrait left and Isaac portrait right; preserved Eventforge Round158 generated choreography, text, actor positions, trigger and witness flag. Only the optional `BabiPalace_WitnessAjaSupply` function changed in game source. No terrain, balance or narrative canon edits. Native after-images show Aja and Isaac visible in sampled dialogue, but the quartermaster can still be obscured during their lines; full staging and alternative approach coverage remain open. No author acceptance.

## Final native build
ROM SHA256 `f81506205b05e2da1f0fee70424f5422e2e489552bfddfd9b5fc424275ca17d7`; ELF SHA256 `0532c470877dacae229d964bd714c188ffbad2abfbd3ab18437ac88a4a370c5f`. Build and overlay growth/capacity checks passed. All five runs below use this exact ROM and ELF. Diagnostic save seed from Round33 Veylan berth (SHA256 `14e5e1098991f0d410f85140ae23464d110c351e635e2f83b6197bbe116ba79a`); controller-only inputs and read-only state assertions. Not natural progression, hardware, or audio acceptance.

| Scenario | Result | Proven scope |
|---|---|---|
| Aja optional courtyard | PASS, 14 steps | Conversation witness 0xa1a, control returned, save/continue; remaining quartermaster occlusion open. |
| Xian Mia/Kegare | PASS, 36 steps | Crate push, staged real Mia (party flag 0x3 seeded), portrait reply, cleanup, repeat and save/reload; both sampled speakers visible. |
| Ash Jenna Tolbi landfall | PASS, 11 steps | Arrival dialogue, original earned branch, choice and control return, Save/Continue; sampled core scenes improve earlier occlusion. |
| Mainland registered berth | PASS | Board 8 px inland, deny landing outside tolerance, offset reapproach, land, ashore Save/Continue, reboard. |
| Eastern registered berth | PASS | Same checks at independent eastern berth, correct owned/east flags. |

Initial Aja diagnostic at (216,408) was on higher terrain; second at (240,432) was an exit tile. Corrected to flat eastern approach (264,408) without weakening assertions. Initial Xian fixture lacked Mia's actual party membership flag 0x3; retained failed evidence, then seeded flag explicitly and passed. Existing Xian screenshot label `kegare-reply-native` still catches Mia's last page; `until-24-1.png` captures the actual Kegare reply. No broad maritime or connected campaign acceptance claimed; at-sea persistence, Wraith animation/battle and full optional routes remain open.

## Tests
10 focused current tests (including Eventforge); 7 related tests passed. Historical Round158 source and C-harness guards run unchanged at their original commit via round_anchor; new live scope test proves exact original choreography after stripping only the seven speaker flags and explanatory comment. Full suite and remote CI not rerun. Tracker evidence recorded without closing broad requirements. Next: finish quartermaster clearance with a collision-aware stage, then rotate into optional Wraith combat and maritime at-sea persistence and substantive town/dungeon content. Retain all recovery bundles.

## Evidence and tracker
Native evidence archive SHA256 `fe722bcff374380c7a31c5121f2d7f7420a0858ba5925d9f47962a7b90dee5a3`; includes captured PNGs, route/report JSON where present and diagnostic logs, including failed attempts. Strict tracker checks and beat ledger validation completed with existing review warnings retained.
