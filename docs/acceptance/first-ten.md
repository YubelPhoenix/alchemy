# Acceptance checklists: the first ten assignments (draft for Raven and GPT)

Claude, Dec 8. Built from `docs/ashfall-master-tracker.json` at `dev/integration` 688a071e72 (checkpoint 456,
open pass 457) and the Pass 459 Round 8 results Raven relayed. GPT's newest tracker (5961e8582b) is not on GitHub,
so items marked 🔁 must be checked against it before they count.

**Tags.** How a requirement is satisfied:
- **[S] Static:** source, host tests, map and text guards.
- **[D] Diagnostic native:** a native run from a declared diagnostic start.
- **[N] Natural:** a native run reached by ordinary input from a naturally earned checkpoint.
- **[R] Raven:** your own visual or gameplay approval.

**Status:** ✅ evidenced (source named), ⬜ open, 🔁 claimed in Round 8, to confirm on GPT's tracker.

## Why nothing has closed, and the rules that fix it
1. **No assignment had a finite definition of done.** 45 entries have no acceptance list. The 17 location gates
   all read `review_required` with free text. Each pass appended "Prior outstanding next step (retained)", so the
   lists grew as work was done. Two entries are even corrupted: `sprites.next` repeats Heart's text and
   `wraith.next` repeats Formations'.
2. **Rule: an assignment is complete when its checklist is green and Raven signs it.** Nothing outside the
   checklist reopens it. New ideas go to another assignment or the backlog, with Raven's agreement.
3. **Rule: "natural" means reached by ordinary input from a naturally earned checkpoint.** These come from
   Campaignforge's library: chains of native saves from a blank cartridge. It does not mean a fresh New Game for
   every assignment. One natural arrival per location is enough.
4. **Rule: a mechanic proven in a diagnostic run is not repeated naturally.** Only what depends on campaign
   state is repeated: arrival, order of events, rewards gated by earlier choices, and persistence across the
   chain.
5. **Rule: what you deferred is not a gate until you lift it.** Music is deferred ("do not compose, convert,
   route or install further music until authorized"), so no location waits on its soundtrack. It is recorded as
   deferred, not dropped. Likewise "release profile verification" belongs to the `release` assignment.
6. **Rule: revised dialogue needs one native readback per line.** That means one screenshot, batched per
   location in a single diagnostic run, plus the static protected-dialogue guard.
7. **Rule: every retained failure ends one of three ways:**
   - fixed;
   - triaged as a harness fault with a passing corrected run on the same ROM, and kept as history;
   - listed as an open item below.
8. **Rule: the visual standard is Alderwatch.** You approve one render set per map plus one native screenshot
   of each map.

## The ten, and why these
These have their mechanics proven and a short, concrete remainder. Most of what is left is natural arrival,
dialogue readback and your approval, which the natural Vale-to-Sol chains and Campaignforge make cheap.
Waystation's own audit already calls it "closest settlement to acceptance".

| # | Assignment | Owner (proposed) | Open items |
|---|---|---|---|
| 1 | vale | GPT | 3 |
| 2 | sol | GPT | 5 |
| 3 | vault | GPT | 4 |
| 4 | tret | GPT | 3 |
| 5 | waystation | GPT, sweep by Claude | 4 |
| 6 | parish | GPT | 3 |
| 7 | ossuary | Claude (Reveal defect), GPT (rest) | 3 |
| 8 | mournhollow | GPT | 5 |
| 9 | altin | GPT | 4 |
| 10 | gondowan | GPT | 5 |

---

### 1. vale (Mandatory campaign)
- ✅🔁 [N] Blank cartridge → storm night → adult Vale → Sol Sanctum, **both survivor branches** (Round 8).
- ✅🔁 [N] Adult survivor reward once, no duplicate, kept through Save/Continue (Round 8).
- ✅ [S] Dialogue guards: 280 protected messages unchanged, layout limits (Pass 457).
- ⬜ [D] Native readback of revised Vale lines 07186 and 07219 (one batched run).
- ⬜ [N] Keep the Vale→Sol checkpoint in the Campaignforge library, so later assignments start from it.
- ⬜ [R] Raven approves the prologue and Vale presentation.
- Retained failures: the storm walk_to trials (ascent, central, west waterfall, Felix detours) close as harness
  history once the natural branches above are confirmed. Keep them; nothing to fix.

### 2. sol (Mandatory campaign)
- ✅ [D] Menardi duel: revised pattern, exact victory guard, return to the passage, Star Room arrival
  (Pass 393–394).
- ✅ [S] Kraden's responsibility lines 04112/04114 and the restricted-access lines from Pass 443 are written
  and guarded.
- ⬜ [N] From the Vale→Sol checkpoint: the seal puzzle solved by ordinary input.
- ⬜ [N] The Menardi duel won by the party the chain actually has.
- ⬜ [D] Native readback of 04112/04114 and the two Pass 443 lines.
- ⬜ [N] Leave Sol Sanctum to adult Vale (the campaign continues) and keep that checkpoint.
- ⬜ [R] Raven approves.

### 3. vault (Mandatory campaign)
- ✅ [D] Move on the crate, Smoke Bomb once, both flags through native Save/Continue (Pass 457).
- ✅ [D] Thieves battle, prepared and unprepared: all three defeated, 110 coins, jail (Pass 457).
- ✅ [D] Mayor's wife conversation and festival-girl Mind Read (Pass 457).
- ✅ [S] 18 revised exchanges, 4 throne and 4 clue lines registered; guards pass.
- ⬜ [D] One batched native readback of the remaining revised Vault lines.
- ⬜ [D] Smoke Bomb retry (the Pass 400 failure): fix it, or close it as harness with a passing rerun.
- ⬜ [N] Natural arrival from the chain and the thieves sequence in campaign order.
- ⬜ [R] Raven approves.

### 4. tret (Mandatory campaign)
- ✅ [D] Root defense: formation 402 victory (result 3), cure only after victory, Hermes Water used once →
  Empty Bottle, kept through Save/Continue; refusal and missing-clue branches keep the water (Pass 457).
- ✅ [D] Second Laurel Mind Read 0xb75 gate; legacy saves not gated (Pass 457, report 713).
- ✅🔁 [D] Control party wins with Earthquake, Flare Wall and Ray, without weakening the fight (Round 8). The
  earlier headless control-party defeats (plain Fight every turn) are kept as evidence of a strategy that
  loses, not a defect.
- ⬜ [N] From the chain, with the party it has: both clues → root defense won → cure.
- ⬜ [D] Defeat → retry: no premature cure, no duplicate water use.
- ⬜ [R] Raven approves the fight's difficulty for the party at that point.

### 5. waystation (Settlement)
- ✅ [D] Inn, both supply choices, firewood route, Nut exactly once, full-bag refusal, every door in and out,
  world-map exit and re-entry, five NPCs talked to and Mind Read, native save/reload (Passes 396, 398, 425).
- ✅ [S] All 22 terrain targets reachable in the collision model; four map renders inspected (Pass 396).
- ⬜ [D] The Pass 457 changes built and played once: snow-path cells, firewood overlay, the new supplykeeper
  Mind Read states, the resident's response to delivered wood.
- ⬜ [D] Native collision sweep, made finite: every door, both exits, and the 22 targets reached by controller
  in one headless batch (Claude).
- ⬜ [N] Natural arrival from the world map.
- ⬜ [R] Raven approves the four maps' visuals at Alderwatch standard.

### 6. parish (Settlement)
- ✅ [D] Hearing: refusal, acceptance, exactly +1 Vial, repeat, native Continue; pre-Kolima exclusion; gated
  world icon round trip; upper hall and southern doors; pantry doorway (reports 519–523, 527–528, 531).
- ✅🔁 [D] Full-inventory hearing recovery: clear a slot, retry, Vial given once (Round 8).
- ✅ [S] Tree restamps: behaviour and shape layers identical; no new flags, geometry or doors.
- ⬜ [S+R] The remaining clipped border fragments repaired, then approved by eye.
- ⬜ [N] Natural arrival through the gated world icon.
- ⬜ [R] Raven approves.

### 7. ossuary (Dungeon)
- ✅ [D] Formation 405, four-member party: victory, Spirit Armlet exactly once, native Save/Continue (Pass 457).
  Solo defeat path: nothing awarded, flags clear (reports 748–749).
- ✅🔁 [D] Earned-register route headless in 9.5 s with guardian victory and both rewards; full-inventory
  reward recovery (Round 8). Old fixture entry fixed (Claude, `claude/campaignforge` 704c7ac6f4).
- ✅ [D] West/east Reveal copies one at a time, register, Blackmere report, pillar traversal (Pass 457).
- ⬜ [D] **Real open defect:** in one continuous visit the second Reveal does not set the east flag 0xb05,
  although each Reveal passes on its own (ossuary-continuous-*). Fix or explain it (Claude: replay it headless
  frame by frame).
- ⬜ [N] Natural arrival and return to Blackmere.
- ⬜ [R] Raven approves the burial courts and aisle redesign and the guardian fight.

### 8. mournhollow (Settlement)
- ✅ [D] Reconstruction quest on the corrected north approach: memorial dialogue, cargo and fate decisions,
  flag, repeat, native Save/Continue (23 steps, Pass 457).
- ✅ [S] All 16 clue combinations (exact-source tests). Connected 37-step report → clerk → workshop →
  Save/Continue; earned, repeat, unearned and full-bag controls pass.
- ⬜ [D] Family conversation native readback.
- ⬜ [D] Full-bag clear and retry for the Hard Nut.
- ⬜ [D] East home loop: the failures were exit holds too short and a menu opened instead of the table. Rerun
  with corrected inputs; retain the old runs.
- ⬜ [N] Natural arrival.
- ⬜ [R] Raven approves.

### 9. altin (Mandatory campaign)
- ✅ [D] Hsu's two thoughts differentiated by the rescue flag 0x8b3 (both pages captured); miner-only
  testimony shown, house-only not (Pass 457).
- ✅ Retained Xian approach failures: triaged as harness, with the original fixture passing on both builds.
- ⬜ [D] Post-Hydros supply reward without Kegare: claim, full-inventory retry, repeat, Save/Continue.
- ⬜ [D] Actual Altin supply-fight defeat: obligation kept, nothing awarded.
- ⬜ [N] Natural arrival.
- ⬜ [R] Raven approves.

### 10. gondowan (Mandatory campaign)
- ✅ [D] Suhalla testimony, earned and unearned, both reach formation 387 (reports 525–526).
- ✅ [D] Storm choice answers 09693/09694 confirmed on screen (Pass 457).
- ⬜ [D] The Suhalla battle's actual outcome, victory and defeat.
- ⬜ [D] Native readback of 09781 and 09784–09786.
- ⬜ [D] Heart gate watch: the guard's acknowledgement with and without the warning.
- ⬜ [N] Testimony chained naturally into the battle.
- ⬜ [R] Raven approves.

---

## Totals
- **39 open items** across the ten: 16 diagnostic, 12 natural, 10 Raven approvals and 1 static.
- **The static item is a fix:** Parish's clipped border fragments, paired with your visual check.
- **The 12 natural items share one need: a natural checkpoint chain past Sol.** A single chain Vale → Sol →
  Vault → Tret, kept in the library, serves vale, sol, vault and tret. The later regions need it extended.

## Ownership and coordination
- **GPT** runs the checklists (he has the current ROM and the Round 8 chains) and updates each entry's status
  here.
- **Claude** (from Sunday, to save usage): Ossuary's continuous-Reveal defect, Waystation's headless collision
  sweep, and the inherited CI failures.
- **Flags:** nothing here needs a new flag. If a fix does, it comes from the agreed ranges (GPT 0xb13–0xcff,
  Claude 0xd00–0xebf).

## For Raven
1. Approve these ten lists and the eight rules, or mark changes.
2. After that, an assignment is done when its list is green and you sign it. Your [R] items are best batched:
   one review session per two or three assignments.
