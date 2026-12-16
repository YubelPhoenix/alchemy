# Pass 254 — Kolima recovery and Alderwatch road reward
Baseline 729f2b3 (Pass 253), recovered clean. Local candidate only; no remote operations.

## Narrative
New optional quest, **What Has Fallen**, after the Kolima curse is lifted. The forest-dependent villager asks Isaac to arrange transport of already fallen timber for roof repairs. Accept/decline with retry, bridge keeper's agreement only after the native bridge is lowered, then return to the woman. Three flags 0xa71–0xa73. The old man receives a post-completion dialogue, and the woman and bridge keeper have conditional Mind Read lines. Original village/bridge base messages remain in source; original curse and bridge mechanics unchanged. Seventeen appended entries 11965–11981. No map, actor, item, battle or music edits. The cart and repaired roofs are narrative intentions, not simulated physical changes. New narrative is a candidate, not previously approved canon.

## Runtime
Kolima return stage PASSED on current ROM from a diagnostic fixture with request and bridge agreement flags set. Native dialogue and final completion flag verified, no coin change. Screenshots include return conversation. Offer, decline, bridge agreement, Mind Read, natural traversal and save/reload unverified. Bridge scenario prepared but not executed.
Established Alderwatch road quest reward stage PASSED from a diagnostic hall fixture with all accounts collected. Final assertion confirms 0xa19=1 and 100→140 coins. Screenshot named reward in original report shows later conversation, not the coin receipt; numeric checks are the evidence for reward. Earlier attempts failed (namespace unavailable, then insufficient dialogue advancement). Natural acceptance, three accounts, repeat and save/reload remain unverified. Aja bypassed by fixture.

## Build and static QA
Native tbs-en build successful after incremental resume; SHA256 0f695b2370c165e895b5817858209ad61ef09da8827165de7c074cdb6db7533f. Kolima overlay 0x38f: 14468/32768, 18300 free, growth +408 B vs baseline. Overlay growth check passed. 45 generator tests passed with ASHFALL_TREE set; flag check no errors (existing unnamed warnings); Weyard layout 703 messages/889 pages, maximum width 27, zero violations; 280 protected Heart/??? entries unchanged. Runtime logs/reports are retained; earlier failed attempts not passed.
