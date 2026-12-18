# R585 — Mournhollow family investigation, first portion

Base R584 1347b13b8e8129c57b50598f660f9be268bbf384. Full Mournhollow tracker history, location manifest, author-approved Claude story and effective scene/dialogue preflight reviewed. Existing four physical clue flags, two deduction questions, Blackmere clerk consent, joint review, Smoke Bomb/Hard Nut and native routes are already implemented; existing Ossuary father-mark recognition in `OssuaryWest` is also already present (13790–13794, flag 0xbe6). Preserve them. No map, collision, inventory, ship, flag allocation or Claude-owned architectural changes. No Aja involvement.

## Implementation

- Mournhollow cottage: Garet reacts to the crossed-out door and Isaac keeps the drawing. Existing physical clue flag 0xade records possession; legacy saves that already earned it do not repeat the first-time exchange. No inventory slot is required. Existing inspection remains repeatable.
- Mournhollow home: Mia reacts to the two cups on first examination, in the actual separate room where the cups already are. Missing companions are guarded by existing party flags. Home flag 0xadf preserved.
- Blackmere clerk: existing consent gate preserved. New testimony identifies the officers' fraudulent signatures and directs the party toward the old gaol. Ivan/Garet ask questions when present; Isaac responds. Existing comparison flag 0xae2 earned only after accepted testimony. Repeat comparison gives the lead if joint review is not yet complete. Sarah's earned callback now follows the new testimony; memorial repeat does not claim a fate before proof.
- Seven append-only messages 13852–13858 (after lower-world IDs), six existing text revisions. Eventforge native scene bindings for all three full-party paths checked and C generated; integrated with the preexisting branch/party guards. No new quest flags; no changed reward or reward eligibility. Story remains partial.

## Evidence

Exact rebuilt English ROM SHA256 `1580e3fc5e105c92d6ee460be7b613a4087b37a9ac51023a3ccbdd196c6d144e`. Full overlay capacity/growth and dialogue layout/Heart text guards passed. Nine headless mGBA diagnostic scenarios passed: drawing and cups both with and without companion flags, native first/repeat inspections and Save/Continue; clerk accepted with and without companions, declined, unearned and legacy comparison. Screenshot sequence reviewed; Garet, Mia and Ivan mugshots present with full party flags. No natural campaign or unseeded cross-map proof. Native `report.json`, scenarios, route receipts and screenshots retained under round585-evidence. Focused Eventforge/tracker suite: 52 passed, 1 failed, the preexisting protected Heart-canon JSON hash mismatch from R584; no protected source/ledger altered. Full suite not run. The separate Sarah callback and joint-review path were not replayed this round.

## Next

Tam is the existing ward testimony subject, whose current actor template is female; verify replacement art and separate identity from the detention rescue before editing. Add Tam's earned release and drawing readback (including order-independent fallback) and Veilrest family reunion, memorial aftermath/legacy completed-save entry. Review grave recognition prerequisite ordering without modifying Claude-owned geometry; do not identify unmarked graves. Existing drawing clue remains the possession gate, no duplicate reward. Author owns natural route and final approval. Lower-world integration stays isolated pending existing gates. Jezera and combat corrections remain active.
