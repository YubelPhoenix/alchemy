# Acceptance checklists: assignments 11–20 (draft for Raven and GPT)

Claude, Dec 9. Built from `docs/ashfall-master-tracker.json` at GPT's Pass 459 head 1414ebb111. The tags,
statuses and eight rules are the same as in `first-ten.md`. GPT's Rounds 34–36 are not committed yet, so any
item they already satisfy is marked 🔁 once Ayre confirms it.

## The ten, and why these
These are the campaign locations from Goma Cave to Lalivero, the next stretch of the main road after the first
ten. Every one is at "diagnostic" evidence, so the mechanics mostly work. What's left is the same three things
almost everywhere: one continuous diagnostic run of features that were tested in pieces, one natural arrival,
and Raven's approval.

**The single biggest saving: one natural chain covers all ten [N] items.** By rule 3, one natural arrival per
location is enough. Campaignforge can record **one** continuous natural run, Gondowan/Vault checkpoint → Goma →
Bilibin → Mogall → Mercury → Fuchin → Altin → Lamakan → Kalay → Tolbi → Altmiller → Lalivero, as linked
checkpoints. That one chain closes every ⬜ [N] item below, instead of ten separate natural campaigns.

| # | Assignment | Owner (proposed) | Open items |
|---|---|---|---|
| 11 | goma | GPT | 3 |
| 12 | bilibin | GPT | 5 |
| 13 | mogall | GPT | 4 |
| 14 | mercury | GPT | 3 |
| 15 | fuchin | GPT | 3 |
| 16 | lamakan | GPT (Raven approval first) | 4 |
| 17 | kalay | GPT | 5 |
| 18 | tolbi | GPT (Raven approval first) | 5 |
| 19 | altmiller | GPT, collision check by Claude | 4 |
| 20 | lalivero | GPT | 5 |

41 open items: 16 D, 10 N, 10 R, 5 S-or-readback (Round 39: two D items passed). The 10 N are one Campaignforge chain.

---

### 11. goma (Goma Cave)
- ✅ [D] Bridge battle with formation 400: retreat No, reapproach Yes, exactly three enemies, entrance 97, flags and coins (Pass 457).
- ✅ [D] Move on the Goma crate displaces it and records the cargo evidence. Round 39 final native diagnostic: settled east facing and complete Move input; flags 0xab5=0, 0xada=1. Earlier failures retained.
- ⬜ [D] The full-bag reward is withheld, then granted on return.
- ⬜ [N] Natural arrival through the bridge battle, then exit toward Bilibin, with Save/Continue.
- ⬜ [R] Raven approves.

### 12. bilibin
- ✅ [D] Witness to reward, shield repeat with save and reload, gloves choice with save and reload (Pass 400).
- ⬜ [D] **One continuous run:** west-road Ash Jenna confrontation victory → cache search → report → one-time reward. These were only tested from separate starts.
- ⬜ [D] Worker Yes/No/retry, earned and unearned.
- ⬜ [S] Native readback of the revised lines in one batched run: 05890, 05947–05949, 05869/05870/05872 and the two McCoy reward-scene lines.
- ⬜ [N] Natural arrival from Goma; the chosen reward persists on departure.
- ⬜ [R] Raven approves.

### 13. mogall (Mogall Forest)
- ✅ [D] Escort completion (747); freight testimony sets 0xb81 and names no culprit (750).
- ✅ [S] All 16 record/rescue flag combinations, the message order and no duplication (Round 7).
- ⬜ [D] Herb and Ply treatments in native (the splint is done).
- ⬜ [D] Sarah relay arrives as a report at Tolbi in one native run.
- ⬜ [N] Natural Killer Ape victory → rescue → escort → departure, with Save/Continue.
- ⬜ [R] Raven approves.

### 14. mercury (Imil and Mercury Lighthouse)
- ✅ [D] Each pipe restored independently; all 8 partial states (Pass 381 and Pass 456).
- ✅🔁 [N] Round 18: five byte-exact linked segments from the earned Vault thieves completion through Mia's solo interlude (380/381). **If Ayre confirms these were earned, the N item is done.**
- ⬜ [D] Readback of the three untested healed-Imil lines: 05705, 05719 and 05721.
- ⬜ [N] Mia's departure and recovery consequences in the natural chain, with no diagnostic flags.
- ⬜ [R] Raven approves.

### 15. fuchin (Fuchin Temple)
- ✅ [D] Ape decline and victory, formation 138 (Pass 456). Monk branches No/No and No/Yes (Pass 457).
- ✅ [D] Nyunpa acceptance reaches the trial flag. Original scenario passed on Round 39 final ROM: 0x891=1, dialogue closed. Pass 456 failure retained as history; exact cause not proven.
- ⬜ [D] The whole encounter (Ape → Nyunpa → Heart presentation) in one run on the current ROM.
- ⬜ [N] Natural arrival and exit.
- ⬜ [R] Raven approves, including Heart's portrait timing.

### 16. lamakan (Lamakan Desert)
- ✅ [D] 42-step cave survey: two-enemy guard victory, both Reveal clues, native Continue, exit 537 (Pass 457).
- **Gate:** Raven approves or rejects the new Ash Jenna cave-search choice (scan finding 3) before the first item counts.
- ⬜ [D] Ash Jenna cave detour, both Yes and No, on the current ROM.
- ⬜ [D] Defeat and retry at the detour guardian returns to a safe state.
- ⬜ [N] Natural crossing: Manticore victory → Ash Jenna choice → cave route → Kalay arrival, with Save/Continue.
- ⬜ [R] Raven reviews pacing and difficulty.
- Not an item: the preview flags are intentionally disabled (GPT, Pass 457). Record them as a non-goal.

### 17. kalay (Kalay and cargo)
- ✅ [D] Ticket and ledger evidence, collapse report, Aja Suhalla callback earned and unearned (Pass 376–457).
- ⬜ [D] **One continuous run:** Altin battle → docket filing → ticket purchase → boarding.
- ⬜ [D] Kegare witness correction (kalay.c:1054) and Mia's privacy lines, one run per branch.
- ⬜ [S] Readback batch: 07597, 07599, 06772, 06774, 06777, 06779, 11479, 11508, 11601, 11628.
- ⬜ [N] Natural arrival from Lamakan, boarding for Tolbi, Save/Continue.
- ⬜ [R] Raven approves the allowance amount and the visuals.

### 18. tolbi (Tolbi and Colosso)
- ✅ [D] Lookout mast states, the pre-Colosso tourist, the docks two-source scenario (21 steps) (Pass 453–457).
- **Gate:** Raven approves or rejects the new Ash Jenna dock decoy (scan finding 3).
- ⬜ [D] Crossing to arrival in one run: rower balance and anchor, then the dock decoy and the two-witness report.
- ⬜ [D] Aja and the merchant stage → Iodem consequence; after-Colosso and old-save controls.
- ⬜ [S] Readback batch: 08810/08811, 07585/07587, 03613/08113/08700 and this pass's Tolbi lines.
- ⬜ [N] Natural ship arrival → Colosso → palace → Iodem, with Save/Continue.
- ⬜ [R] Raven reviews pacing and portrait visibility.

### 19. altmiller (Altmiller Cave)
- ✅🔁 [D] Full 136-step puzzle: wrong activation, reset, match/reflection/match, solved repeat, save and Continue (Pass 457 follow-up). Confirm it ran on the current ROM.
- ⬜ [D] Walk into the puzzle room by ordinary movement. **Movement stopped at (570.3, 204.5).** Fix the collision or confirm it is intended. Claude can take this with the Waystation collision check.
- ⬜ [S] Readback of 08615 and its sibling line.
- ⬜ [N] Natural arrival and exit.
- ⬜ [R] Raven approves.

### 20. lalivero
- ✅ [D] Kegare strengthened victory, farewell, Save/Continue; 64 state combinations for the name delivery (Pass 457).
- ⬜ [D] Grain order: execution → witness → local-order resolution in one run, plus one old save loading cleanly.
- ⬜ [D] Kegare: witness → battle → aftermath in one run, approached from the north with a fallback.
- ⬜ [S] Readback batch: the Venus farewell lines 13010–13013, the Ash Jenna coda, 10382 and the Suhalla search line.
- ⬜ [N] Natural arrival before Venus → Venus → return, including the ending and wharf routing.
- ⬜ [R] Raven approves the visuals.

---

## What this means for Ayre
- **16 remaining [D] items** are mostly "run what was tested in pieces as one continuous run on the current ROM". Each is a single Campaignforge scenario.
- **10 [N] items** are one recorded natural chain. Do it once, after the [D] items for those locations are green, so it doesn't need re-recording.
- **5 readback items** batch into about five native runs of screenshots.
- **10 [R] items** wait on Raven. Two gates (Lamakan, Tolbi) also wait on the Ash Jenna approval.
- **Remaining known defect in the original three:** Altmiller walk-in collision. Goma crate and Nyunpa diagnostics passed in Round 39; Goma natural exit and Fuchin continuous encounter remain open.
