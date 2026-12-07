# Ashfall narrative audit — 2026-12-07 (Claude, part 1)

Scope: the original characters' implemented dialogue and its flag conditions: Kegare, Sarah, Heart, ???, Aja and Ash
Jenna (~380 distinct shown lines). Read from `tools/qa/narrative/engine.py trace` output (effective `en.po` plus the
scene code's real conditions), with the code checked wherever something looked wrong. Base:
`origin/dev/claude-generators` 1c081571. Nothing was changed in the game. Every item below is for reconciliation
with the author.

Not yet covered (part 2): a sweep of retained vanilla lines against Ashfall canon across all towns; thread
coverage (what's set up, developed and resolved) per original character; Felix/Sheba/Kraden lines; battle-code
dialogue beyond the fight-together lines.

## Summary

- **Confirmed contradictions: none.** Every callback I checked is gated on the event it recalls, and optional
  encounters feed later scenes through explicit branches. Examples: Aja's Suhalla seal scene feeds the Lalivero
  execution (`MsgWeyardExecutionIsaacKnown`/`Unknown`); Ash Jenna's Bilibin meeting changes her Lamakan and gate
  lines (`FLAG_WEYARD_ASH_EARLY`, `FLAG_DARK_FINALE_DONE`); Heart's Suhalla lines branch on the Rift, the early
  meeting, the Kalay map and the tunnel; Sarah's Imil traveler pays off in Kalay.
- **Engine proof:** no line is shown before the event it recalls (registered facts), and no party member says
  Kegare's or Ash Jenna's name before learning it. No line requires a flag state that cannot occur.
- **All six apparent defects found on the way were engine errors, now fixed and covered by tests:** lines shown
  through helper functions (Venus aftermath speakers, Heart's defeat line, ???'s fight lines), a message position
  saved and restored in Babi's audience, an ordering wrongly inferred at the Umbral Rift, Kegare's name after her
  win, and the Altin miner callback.

## Findings for review

| # | Class | Where | What | Suggested action |
|---|---|---|---|---|
| 1 | Potential: missable consequence (minor) | `MsgWeyardLaliveroSearchKegare` #12626, lalivero.c:725 `Lalivero_WatchWoundedSoldiers` | Isaac: "A miner in Altin saw two women with the same face." Needs `FLAG_WEYARD_ALTIN_SHOP_CLEARED` (the miner's testimony; earned) **and** `FLAG_WEYARD_KEGARE_ALTIN_WITNESSED` (talking to the coated-house woman, a separate optional event). A player who cleared the shop through the miner alone never hears it. | Drop the WITNESSED requirement, or keep it if the callback is meant to need both. Author call. |
| 2 | Intentional mystery: confirm | `MsgMysteryEnragedContinuation` #11898, `boss_ai.c:698`, protected `phase_fight_together.tsv` | ???: "You've earned a glimpse / of the Empyror's light." The only place "Empyror" reaches the player. | Recorded as an approved mystery. Confirm it doesn't hint too much at ???'s identity. |
| 3 | Potential: knowledge (minor) | `MsgDarkMysteryOthersUnknown` #11258, venus_lighthouse.c:2838 | The variant for players who **haven't** met Ash Jenna at Lamakan (`!FLAG_DARK_ASH_JENNA_LAMAKAN_MET`) still has ??? say "Ash Jenna lost everything." ??? may know the name, but nobody explains to the party who that is. | Either let ??? say "a woman with Jenna's face", or accept it as foreshadowing. |
| 4 | Writing (subjective) | lalivero.c:324-341 (`MsgDarkLaliveroAshWaiting` #10895, `MsgWeyardAshIsaacMedicine` #11448) | If the gate fight happened (`FLAG_DARK_ASH_GATE_FOUGHT`), Ash Jenna confesses to burning the Suhalla medicine and then Isaac says "You burned their medicine" a few lines later. Not a contradiction, but she tells them twice. | Optionally make her confession branch on `FLAG_DARK_ASH_GATE_FOUGHT`. |
| 5 | Pacing (subjective, from continuity_validator) | campaign segments | Long mandatory absences: Aja Tret→Kalay (5 segments), Ash Jenna Bilibin→Lamakan (5), ??? Kalay→Venus (5), Sarah Mercury→Kalay (4), Kegare Kalay→Lalivero (4). Heart first appears in the mandatory campaign at Kalay, Kegare at Mogall. | Judge against the intended arc pacing; optional encounters already cover several gaps. |
| 6 | Code comment only | vale.c:1680 | The comment "Keep Ash Jenna hidden until after Colosso" is right only because the after-Kalay Vale variant (`Vale_GetActorTemplates`) loads her; the check itself hides her only between Kalay and Colosso. No player-facing effect. | Optional comment clarification. |

## Checked and consistent (selected)

- Kegare: Mogall (`FLAG_WEYARD_KEGARE_EARLY`) → Xian relief (needs the Mogall meeting) → Altin medicine and
  separation → Kalay witness → Lalivero confrontation; restitution lines need `FLAG_WEYARD_ALTIN_MEDICINE_REPLACED`.
  She gives her name only in `MsgDarkKegareName`.
- Sarah: Imil traveler (Elias is the brother waiting in Kalay; the reunion and registry lines agree), Kalay evidence
  sharing chain, Tolbi list/notice chain, Lalivero relief. The relationship to Sheba stays unconfirmed in player
  text, matching the revision record.
- Ash Jenna: Bilibin (optional) → Lamakan (introduces "Ash Jenna", `FLAG_DARK_FINALE_DONE`) → Tolbi → Suhalla gate →
  Lalivero; Vale superboss appears only after Colosso, matching the 2026-12-06 decision (Vale is her superboss
  location, not a story restriction).
- Heart and ???: early Altin pair scene, Kalay map rumor, Suhalla desert duel with recall branches, Venus approach;
  Heart's "I'm not Matthew" lines need `FLAG_DARK_HEART_MET`.
- Aja: Bilibin letter → Kalay records and account → Hammet → Tolbi docks → Babi supply deal → Suhalla seal →
  Lalivero execution. Mandatory Babi and gate lines don't assume the optional courtyard scene.

## Reproduce

```sh
python3 tools/qa/narrative/engine.py trace 'Kegare|Sarah|Heart|Mystery|Aja|AshJenna|Ash Jenna'
python3 tools/qa/narrative/engine.py report --out out/narrative
python3 -m pytest -q -p no:cacheprovider tools/qa/test_narrative_engine.py   # 18 passed
```
