# Pass 459 — Round 7 completion verification

HOLD. 0/62 accepted, 68 registered original maps, 1307 evidence records ({'passed': 945, 'failed': 333, 'running': 29}). All 1294 earlier rows unchanged. No game-source/dialogue/map changes. No new scope. Local commits only.

Round7 native reports 1295–1307: 8 passed, 5 failed. Both earned reward saves byte-exact to Kraden preparations 0x800/0x801/0x808 and preserved 0xb10/0xb11, native resave/Continue; diagnostic actor 14 inn #04522 readback, both first-choice routes and second choice probes retained; natural return remains open.

Native screenshots show the revised masked-man question and responses. Three approach probes passed, one failed; all choice probes returned control but no automatic text comparison. The no-yes second-response screenshot still shows a choice menu: do not claim independent exact second-yes text readback. The other two failed earned route pairs were corrected by deliberately entering the existing Kraden event and waiting for 0x800; no collision/flags patched. Two new byte-exact natural continuations save and reload at 0x801.

Earned saves:
- rescued: `round7/kraden-earned-trigger-rescued/native-save-14.sav` SHA256 `995989547fb581266d468762ca3e3b8824ec926d326c80d1eb61a53bf46b6f98`.
- unrescued: `round7/kraden-earned-trigger-unrescued/native-save-14.sav` SHA256 `617c9755503301a1c625654d868b2ea1c52a79d746017698f96f8ebf581b85ae`.

Exact primary ROM 739bb501a58a0d5dfcba01fd9ee4ef02cd1bed2547dbe826775ec5c1ac35e82f, ELF 991da98e6333461f94f4d9e19cb235fefa08f783cd1c57c05d36143e0420f4c7. Both starts match Round6 earned saves byte-for-byte; no restamp. Continue north to the Sol Entrance with Kraden (vanilla references https://goldensunwiki.net/wiki/Sol_Sanctum and https://goldensunwiki.net/wiki/Vale). Do not reconstruct.

Host: full original 98 nodes 57/41 before corrections, 4 distinct failing nodes subsequently passed; composite 61/37. Broad tools/qa fail-fast 198 passes, 1 Wraith extraction failure fixed. 18 targeted tests passed. Old Wraith extraction bounded before Fractured bridge; exact appended formation rows 406–411, Vault/Goma separation, Sarah Mogall helper matrix all 16 combinations. Full remote CI and current full host suite not passed. Preserve failures and do not weaken gates. Round6 Claude list remains binding except tactical Tret defeat solved. Pinned TLA still not recovered. Allocation remains imbalanced: verification round, not new implementation. No assignment closed. All 62 mandatory.
