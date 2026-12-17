# R603 — Narrativeforge orphan textbox regression

R602 baseline `df701951091b89040a7e7f2d3151f34ff11610a3`. The reported `started.` is a separate message 13753, following 13752 within `Nythera_TalkJezera`, not an internal page break. New read-only `Narrativeforge pagination` inventories every standard-ended catalogue entry, flags one-word explicit pages, and identifies one-word continuations across literal adjacent same-actor calls through recognized dialogue helpers or direct set/show pairs. It is also included in the literary audit. A pytest baseline guard rejects new/changed candidates while retaining known unresolved defects; the baseline is not approval. Legitimate short utterances remain review entries rather than hard failures. No automated rewriting. Coverage of arbitrary dynamic message cursors, indirect calls, runtime layout, implicit pages and C-flow paths remains incomplete; the source scan is conservative, not a proof of all runtime adjacency.

## Results

13879 catalogue entries, 10501 standard-ended entries, 182 source files, 22 recognized helpers, 37 adjacent literal same-actor pairs. Five cross-message orphans (13734, 13742, 13750, 13753, 13774) in Nythera and 97 single-word review entries including those five. No claim that all 97 are defects. A disposable candidate reflows ten existing messages without changing any words, IDs, control tokens or source calls; all five findings disappear and all ten messages satisfy native-font static metrics and 27x3 budget. Patch application check passed, but the patch remains unapplied pending Claude's incoming bundle and ownership coordination. No game-source changes, ROM rebuild or new native run. User's native screenshot motivates the check; static reflow is not native evidence.

37 focused tests passed. Broader suite: 43 passed, 2 failed due to the absent historical vanilla revision `09c1b067e4` required by the existing literary audit. Do not waive these; recover genuine original history and rerun. R463 Library recovery archive contains a combined bundle with required prerequisite `d9c078ed3e...`; no confirmed source for the missing original revision in current recovery workspace. Existing layout gate: 1856 messages, 2247 pages, max width 27, zero violations. The R602 ROM remains byte-identical (`f8b488fd886865795cf8066c6df68250c82ab665c3962d931cd4e18f87c3d34f`). All 72 assignments retained, no acceptance status change and no main merge.

## Commands

```
python tools/ashfall_devkit/narrativeforge.py pagination --out audit.json
python tools/ashfall_devkit/narrativeforge.py pagination --baseline docs/round603-evidence/pagination-baseline.json --out audit.json
python -m pytest -q tools/ashfall_devkit/test_pagination.py tools/ashfall_devkit/test_narrativeforge.py
```

The first command exits nonzero while any defect candidates remain. The baseline invocation blocks newly introduced/changed candidates; existing five stay visible. Review every source-confirmed defect and retest after incoming Claude changes. Preserve his 12 approved reveal lines verbatim, separate from the existing Nythera legacy dialogue.
