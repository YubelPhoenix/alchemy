# Pass 459 — Round 22

Base 68dab0a463; working branch gpt/pass459-reconciled. No main merge/push.
- Four random encounter slots improperly referencing the Tret boss now use local formations 416 (Gnome, two Wild Mushrooms) or 417 (Death Head, two Spirits). Preserve scripted Tret fight, rates and weights. Host combat checks 11/11; build passed after resumption; battle balance still untested in native combat.
- Exact ROM SHA256 e3f2b5f59191f27a36df65c49d7c66062c33dc00cb0327547699fef8f51067c9. Headless libmGBA 0.10.5 diagnostic seeded-save evidence, not natural campaign acceptance. Varethia 8972,5148: landfall, moored marker, walk inland, save/continue, return and reboard passed; open-water 6516,3000 rejection passed. East/west Aqueduct waterfall captures differ across phases; west-drain still fails dialogue closure. Old Vault Sarah fixture nominally passed but targeted actor 10, not Sarah, and is not accepted. Retain all reports including failures.
- 62 tracker assignments preserved. Round focused on combat correction and existing maritime/QA checks; no new dialogue, character, moonlit village, lighting or geography implementation. Balanced allocation not attained. Goma earned checkpoint preserved without replay; invisible stump/ivy blocker remains isolated and unresolved. Next: substantive mandatory narrative and world development with validated routes.

- Tracker regression: 15 passed, 4 failed; identical failures reproduced on unchanged Round 21 tracker. Existing schema/staleness issues retained, not new regressions.
