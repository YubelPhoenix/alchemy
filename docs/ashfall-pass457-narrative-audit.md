# Pass 457 narrative and continuity audit (Claude, 2026-12-07)

Branch audited: `dev/pass457-gpt-review` @ `0c8a908faa` (GPT bundle), which already contains Claude's cumulative
bundle (`3db35a04a1`, `20dd735c93`, `1c081571f7`). Method: the Narrative Continuity Engine (GPT's Pass 457 version
plus three reader fixes below), traces of every changed thread, and the code read wherever a result looked wrong.
Nothing in the game was changed. Do not merge into main.

## Summary

- **Mechanical result:** 0 proven defects. No callback shows before its event, no party member uses a name before
  learning it, and no line needs an impossible flag state.
- **Author clarification honoured:** Aja's and Ash Jenna's first appearances are after the Vault (Bilibin:
  Alderwatch, the letter, Ash Jenna's early meeting). Their only Vale lines are the post-Colosso superboss, which
  loads only after Kalay. Isaac meets Felix's group only at Sol Sanctum, Mercury and Venus; no gap-filler meetings.
- **Findings:** 1 potential contradiction, 1 agreed fix not done, 2 repetition items, 43 cut lines left in the
  catalogue, and opportunities for mandatory gameplay in the Mercury → Colosso window.

## Original audit findings

| # | Item | Status in Pass 457 |
|---|---|---|
| 1 | Lalivero miner callback (`MsgWeyardLaliveroSearchKegare`, lalivero.c:787) | **Fixed.** Needs only `FLAG_WEYARD_ALTIN_SHOP_CLEARED`. |
| 2 | "Empyror's light" (`MsgMysteryEnragedContinuation`) | Kept unchanged. Canon now lists it as pending author review rather than approved; the author's confirmation is still needed. |
| 3 | Unknown Venus branch names Ash Jenna (`MsgDarkMysteryOthersUnknown` #11258, venus_lighthouse.c:2838) | **Not fixed.** The branch for players who never met her (`!FLAG_DARK_ASH_JENNA_LAMAKAN_MET`) still says "Ash Jenna lost everything." Suggest: "One of them wears Jenna's face. She lost everything." The rest of the line is fine. |
| 4 | Isaac repeating Ash Jenna's confession (lalivero.c:397) | **Fixed.** "You wanted us to stand by and watch them suffer. What did that change for you?" moves the scene forward. |
| 5 | Pacing | Development concern; see the opportunities below. |
| 6 | Vale comment (vale.c:1680) | **Fixed.** |

## New findings

### A. Potential contradiction: how Sheba fell (Sheba–Sarah investigation)
`MsgWeyardSarahFelixWitness` (lalivero.c:1272), Isaac: "Felix tried to hold her up when the ledge broke. She lost her
grip." It's shown right after `MsgWeyardSarahVenusFallReport` ("Sheba fell at Venus Lighthouse. Felix went after
her. / We lost sight of them both."), and Lalivero's `MsgDarkLaliveroIsaacFall` says "Felix jumped after her."
- Isaac gives two accounts of the fall in two lines, and the second adds an eyewitness detail the first doesn't.
- Vanilla shows the fall as a wordless cutscene; in the original game Felix leaps after Sheba, and I know of
  nothing showing him holding her first. Confirm against the cutscene in mGBA.
- Suggested: drop `WeyardSarahFelixWitness`, or rewrite it to agree: "Felix leapt after her without a moment's
  thought." Sarah's reply ("Then his name matters to the search too") still follows.

### B. Repetition: Ash Jenna at Lamakan (lamakan_desert.c:564–576)
In the post-Manticore conversation Isaac asks twice in one scene: "When I last saw Felix, Jenna was with him. Have
you seen them?" (`WeyardAshFelixQuestion`), and four lines later "We're looking for Jenna. Have you seen her?"
(`DarkFinaleIsaacWarning`). Ash Jenna answers both evasively.
- Suggested: cut `DarkFinaleIsaacWarning`, so her "You can't watch over all of them forever" follows Garet or Ivan
  directly. Or turn it into a response to her leverage ("Then we'll find them without you.").
- Otherwise the revised Lamakan is strong. "What if I sent you in the wrong direction? How far would you go?" uses
  Isaac's pursuit without granting anyone knowledge of Felix's whereabouts, and "Remember that when one of them is
  missing" foreshadows Venus fairly.

### C. Repetition in the Sheba request (minor)
`WeyardSarahShebaPromise` is shared by Tolbi and Lalivero ("Then no names. I'll listen to the people who came
here."). It suits Tolbi. In Lalivero, Sheba's home, "the people who came here" reads oddly. Give Lalivero its own
reply.

### D. 43 cut story lines left in the catalogue (no player impact)
These are never shown and never named: the cuts to the Umbral Rift pre-battle, post-battle and seal scenes (Pre027–096
subset, Seal013/014/017, Post009/024, Fountain002/005, Maze007, Approach Isaac/Ivan), ???/Heart lines
(`MsgWeyardMysteryHeartExplain` "Matthew ruined her face…", `HeartRefusalAnswer`, `HeartReturnAnswer`, `IsaacEarly`,
`SurveyIsaac`/`SurveyAnswer`, `PairBreakRoadAnswer`) and `MsgWeyardFragmentResult`. Several were right to cut:
`MsgDarkRiftPre045` "Kraden spoke his name at the Apollo Lens" would have been premature knowledge. **Retire them** in
the reserved range so a later pass can't reconnect them by accident. Full list: `engine.py report` (orphan items).

### E. Engine housekeeping
`tools/qa/narrative/engine.py.orig` was committed by accident; delete it.

## Reviewed and consistent

- **Sheba–Sarah investigation:** Sheba's anonymous request (Babi palace, before Colosso) → Sarah in Tolbi → Lalivero
  after the kidnapping. Her anonymity is respected throughout, Sarah's family relationship stays unconfirmed ("Even
  if she's the girl I seek, it's her choice"), and Iodem's "Do not confuse suspicion with proof of guilt" fits the
  knowledge gate. The facts `sheba-private-request` and `sheba-request-shared` check out.
- **Aja's economy:** the Bilibin letter → the Goma cargo loss (recorded without accusing her: "It names the loss, not
  the thief") → the Kalay watch keeps a separate account → grain-for-route-records deal in Babi's courtyard → Iodem's
  independent reserve order to Suhalla → Lalivero order revoked → Suhalla relay → the execution. Each step is gated
  on the step before it. Culpability is never asserted without proof, and the escalation from influence to
  violence is clear.
- **Goma cargo looters:** independent local criminals, as the chronology says. The crate's Bilibin mark and the report
  to Bilibin are properly earned.
- **Pursuit chronology document:** matches vanilla and the canon; it's the right rule set.
- **Canon updates:** ??? is named exactly `???`, "High Empyror" is a title, and Heart is kept separate. Consistent with
  the Revelation Guard.

## Six original characters

- **Kegare:** unchanged and consistent; the miner fix lands.
- **Sarah:** strongest growth this pass. The Tolbi and Lalivero returns and the Felix eyewitness hook make her the
  bridge to the vanilla plot that audit part 2 asked for. Fix A first.
- **Heart and ???:** consistent. The cut explanation lines leave Heart's Matthew backstory only to Heart's own
  lines; that's enough and keeps the mystery. Item 3 is still open.
- **Aja:** now a real antagonist arc with consequences across two continents.
- **Ash Jenna:** Lamakan is better; fix B. Her Suhalla, Lalivero and Vale arc is consistent.

## Opportunities for meaningful mandatory gameplay (Mercury → Colosso)

Where Aja and Ash Jenna lines appear: Lalivero 38, Lamakan 36, Bilibin 25, Tolbi 23, Suhalla gate 20, McCoy grounds
11, Babi lighthouse 10; Kalay 3, Hammet 1; Xian, Altin, Mogall and Fuchin none. The heart of the antagonist gap
(Fuchin → Xian → Altin) has no Aja or Ash Jenna presence; Kegare covers it, mostly optionally.
1. **Xian or Altin (Aja):** a mandatory supply shortage caused by her route records, such as relief that arrives short
   because her grain carts took the passes first. The player clears or reroutes it (a combat or puzzle step), with no
   proof it was her, which pays off at Kalay.
2. **Lamakan crossing (Ash Jenna):** make one of her false leads ("What if I sent you in the wrong direction?") a
   mandatory navigation choice in the desert. Following it costs time or water but changes nothing about Felix's
   position.
3. **Kalay and Tolbi:** turn the cargo account into a mandatory step before Colosso. Hammet's officials won't release
   supplies without a counted record, so the optional ledger becomes the game's own reason to care.
Each keeps Isaac one step behind Felix and gives no one knowledge they couldn't have.

## Engine changes in this branch (tests: 23 passed)

- Raw message numbers (`Event_SetMessageId(11316)`) are resolved, as Alderwatch uses them.
- A branch that returns no longer leaks its message position into shared code after the `if` (a false Laurel line at
  Tret).
- The message-name scan includes `.inc` and `.s` files.

```sh
python3 tools/qa/narrative/engine.py report --out out/narrative     # 0 proven
python3 tools/qa/narrative/engine.py trace 'Sheba|Sarah'
python3 -m pytest -q tools/qa/test_narrative_engine.py               # 23 passed
```
