# R605 — Restore forge dependencies and repair stale host audits

Baseline: R604 `b579ed18e2c607d0d3260d65dc64c9e1b37f7bc3`. No production source, art, dialogue, save data or ROM changes. No merge or push.

## Recovery (reference objects only)

Recovered `Ashfall-Main-Sync.bundle` from the author's ChatGPT Library (SHA-256 `af3f50dfc4c3d0c991b0bd14c4ffba03b5a51aa1c3d5bfe6de6f9a6f7ecfd70b`), then extracted `Ashfall-Round463-Combined-Recovery.bundle` (SHA-256 `7ab0caf69e2641c209fc8086a9adec6c69686b7c821ec01dde3f00e6d13b64b5`) from the existing Library recovery `Ashfall-R463-Complete-Handoff(2).zip` (SHA-256 `26e46cb9cd10b411b02d296a89080e3f9179e406054e8d027ec46862b59858ae`). Verified each bundle before importing objects. R463 needs `d9c078ed3e413fb0d8f4f5342b702fcf4c14a13e`, provided by the first bundle. No history graft, replacement, merge, or baseline substitution. Local reference anchors: `refs/recovery/r605/main` = `d9c078ed3e413fb0d8f4f5342b702fcf4c14a13e`, `refs/recovery/r605/r463` = `72c9fa35d627a8ef4a474d613d9e3d31588059a2`.

Recovered exact stock-world `5508cb3c1c23a34a50cf2d2029034721611e309d`, pre-emissive `accb56ad504f0366ffe408a448cbd379661a8497`, vanilla catalogue `09c1b067e4`, original Rift scope `93a611c2ce` / `1aa99ae44c6264c97a742534c760df8cde3a5b8d`, Survey `d1df95cc624200af426fc5b16419ea790ba3b0a3`, and integration checkpoint `63bf8dde1078e551d0db49fbdfad4f5ffd326878`. On recovery: run `git bundle verify` then `git bundle unbundle` in the active repository for the main bundle, create its reference anchor, then do likewise for the extracted R463 bundle. Verify each historical commit exists and HEAD has not changed. Do not fetch or merge remote main.

## Corrections and results

- Lightingforge host audit now includes the real Lower Weyard palette helper and enum, and surfaces compiler diagnostics; no engine function rewritten. Existing arithmetic checks pass (108,000 clock cases, 393,216 palette endpoints, 16,384 intermediate samples); this does not add below-world arithmetic parity or native renderer acceptance. 4/4 lighting audit tests pass.
- R119 historical scope check now compares its actual historical R119 source to R118, rather than demanding the modern entire Rift file match R118. The current-source archive runtime behavior check remains intact. Both historical QA modules: 7/7 pass (previously uncollectable; initial recovered run had one scope failure and six passes).
- Worldforge geography: 9/9 pass; Atmosphereforge copy-on-write and safety: 7/7 pass; three real dialogue contract cases pass; bound Tolbi dialogue contract passes. Total 31 completed focused tests across these five groups. The combined dialogue/QA run hit the execution limit before reporting a complete result; no credit claimed for its partial progress.
- Existing ROM remains exactly `a0fb34fbcac8ba90279bd90b62c5557aed0113098cdc1b1e0d19d838fb693b0e` (R604). No fresh native capture needed for host-only changes; R604 native evidence retains its original scope.

Full-suite verification is still open: rerun previously timed-out Eventforge/Battleforge/collision/Map Factory suites, full Worldforge and remaining atmosphere/lighting coverage; do not waive failures or infer full acceptance from these focused checks. Review the 92 one-word dialogue entries contextually, then return to Another Vale's outstanding refinements and balanced content rotation. No Jezera combat expansion until an approved battle sprite exists. Preserve all assignments and Claude's reservations.
