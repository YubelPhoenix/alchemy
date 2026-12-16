# Ashfall narrative audit — part 2 (2026-12-07, Claude)

Base: `origin/dev/claude-generators` 1c081571, still the newest pushed checkpoint. Nothing was changed in the game:
dialogue and gameplay belong to GPT. Sources: `engine.py trace`, the vanilla baseline (09c1b067e4), and
`tools/qa/campaign_validator.py`.

## Part 1 decisions (GPT's recommendations, relayed by the author 2026-12-07)

| # | Decision | Implementation owner |
|---|---|---|
| 1 | Remove the Altin-witness requirement from the Lalivero miner callback (`MsgWeyardLaliveroSearchKegare`, lalivero.c:725). | GPT |
| 2 | Keep "Empyror's light" (#11898) as intentional foreshadowing. Recorded as an approved mystery in `docs/ashfall-narrative-canon.json`. | done |
| 3 | Unnamed Ash Jenna reference in the unknown Venus branch (`MsgDarkMysteryOthersUnknown` #11258). | GPT |
| 4 | Rework Isaac's reply to Ash Jenna's confession instead of repeating it (lalivero.c:339, #11448). | GPT |
| 5 | Character pacing stays a development concern, not a defect. | — |
| 6 | Clarify the Vale comment at vale.c:1680. | GPT |

Once GPT's changes land, `engine.py check` on that checkpoint should still show 0 new proven findings. Finding 3
can then become a name rule (???'s lines must not name Ash Jenna before `FLAG_DARK_ASH_JENNA_LAMAKAN_MET`).

## Retained vanilla dialogue

Shape of the shipped text, counting lines the scene code shows: **194 vanilla-unchanged, 2,663 vanilla lines
rewritten, 1,067 Ashfall-original**. Almost nothing reaches the player untouched, so "retained vanilla" here means
the rewritten vanilla lines, which keep vanilla's plot.

- **Events mixing vanilla-unchanged and Ashfall lines (36 events, 40 lines): no contradictions.** All of them are
  incidental: monks, shopkeepers, Imil's sickness, mind-read flavor. The closest to a seam is Imil, where vanilla's
  "Now, Mia can leave the village without any worries" sits beside Ashfall's "Her last apprentice never returned".
  They're compatible.
- **Bilibin and McCoy:** consistent. Lady McCoy is vanilla; Aja's letter (Ashfall) uses her correctly, and the
  palace, barricade and reward lines agree on Lord McCoy.
- **Felix, Sheba and Kraden (159 lines): no contradictions.** Sheba's hostage arc (Babi palace → released after
  Colosso → taken at Lalivero → falls from Venus) is consistent across Tolbi, Suhalla, Lalivero and the Babi palace.
  Ashfall darkens it: Lalivero blames itself for never asking what she wanted. Kraden's link to Babi ("his finest
  scholar") agrees with Venus Lighthouse's soldiers and scholars.

## Felix, Sheba and Kraden: characterization

- **Felix:** Vale stays sympathetic ("Felix was a good man. I still believe in him. Someone has to.";
  "I wonder whether he really had a choice"). Sol Sanctum makes him coercive ("You want Jenna and Kraden to live,
  don't you?"). This works as deliberate ambiguity, and Isaac's own line at the Suhalla gate ("We cannot assume it
  was Felix") keeps it open.
- **Development gap (the real finding):** apart from Ash Jenna's and Mia's passing mentions and the gate line,
  **no Ashfall-original line develops Felix, Sheba or Kraden.** They're carried entirely by rewritten vanilla. That
  isn't a contradiction, but it's where Ashfall reads most like vanilla. Ashfall's original cast never touches
  them, so ???'s "I came to see the original", Ash Jenna's "your Jenna and Kraden" and Sarah's search for a missing
  girl don't connect to the people the vanilla plot is chasing. Suggested (author/GPT): one or two original beats
  connecting an Ashfall character to Felix's choice or Sheba's captivity before Venus.

## Unresolved threads and consequences

- **Consequence flags:** the campaign validator finds no Ashfall flag that's set and never read. Every optional
  choice it tracks pays off somewhere. Twenty-four flags are set through helpers (Gaol/Mournhollow records, Survey,
  Alderwatch, Sarah's three duels) and need a quick read of the helper. The engine doesn't yet follow helpers in
  other files (roadmap below).
- **Pre-existing critical (gameplay; GPT's area, on the tracker):** `FLAG_ASHFALL_NAVAL_TRIAL` is read in four
  places but never set.
- **Return-visit dependencies** (read before the area that sets it, so they only matter on a return visit):
  `DARK_HEART_MET`/`BEATEN` in Kalay, `DARK_KEGARE_MET` in Altin, `DARK_MYSTERY_DONE` in Kalay and Gondowan,
  `DARK_MIA_THIEVES_DONE` in the Vault. Their Kalay and Altin branches read correctly (part 1 traces).
- **Threads intentionally left open** (per `docs/ashfall-current-canon.md` sequel continuity): Felix and Jenna's
  family, the beacons, Sheba's origin, ???'s identity, Heart's past with Matthew, Sarah's missing family. The
  Revelation Guard protects ??? and Heart.

## Coherence, Vale → Venus Lighthouse

- **Holds together:** Ashfall's original characters form a connected web rather than separate encounters. Kegare
  connects Mogall, Xian, Altin, Kalay and Lalivero. Aja connects Bilibin, Kalay, Hammet, Tolbi, Babi, Suhalla and
  Lalivero. Sarah connects the Vault, Imil, Kalay, Xian, Tolbi and Lalivero. Ash Jenna connects Bilibin, Lamakan,
  Tolbi, Suhalla, Lalivero and Vale. Heart and ??? connect Altin, Kalay, Suhalla, Venus and the Rift. Callbacks
  across these are flag-checked.
- **Where it reads like vanilla plus encounters** (campaign_validator, static): Sol Sanctum, the Vault, Tret and
  Fuchin are mechanically almost vanilla (2–5% of lines changed; the divergence is text). Sol Sanctum, Goma and Tret
  have no original character at all. The opening (Vale → Goma) is where the original story is thinnest: Sarah's
  Vault duel and Ash Jenna's optional Bilibin scene are the first Ashfall beats.
- **Overall:** consistent and increasingly its own story from Bilibin on. The two places that would most improve
  "stands on its own": (a) an original beat in the Sol Sanctum → Goma stretch, and (b) the Felix/Sheba/Kraden
  connection above. Both are design calls, not defects.

## Engine: ready for integration and CI

- `--root PATH` analyses any checkout (a worktree of GPT's latest dev branch), using that checkout's own canon
  database and baseline if it has them. `--vanilla REV` overrides the baseline commit.
- Proven on another branch: on `origin/dev/ashfall-validators` the engine reports
  `NCE-superseded-rule-ash-jenna-vale-only`, because that older branch still enforces the retired Vale-only rule.
  A GPT checkpoint built on it would be caught before merging.
- CI: a "Narrative continuity" step in `.github/workflows/validate-ashfall-dev.yml` fails on new proven findings and
  writes the report to the job summary. The 18 tests run in the existing pytest step.
- A missing vanilla baseline is now reported instead of silently skipping vanilla comparisons (CI already uses
  `fetch-depth: 0`).

```sh
git worktree add ../gpt-latest origin/<gpt-branch>
python3 tools/qa/narrative/engine.py --root ../gpt-latest check
python3 tools/qa/narrative/engine.py --root ../gpt-latest report --out out/narrative-gpt
```

## Engine roadmap (only where the audit showed a need)

1. Follow helpers and data tables in other files (the 24 helper-set flags; battle-code lines like ???'s fight lines).
2. Scene-variant selection (e.g. `Vale_GetActorTemplates`), so presence is exact.
3. Thread ledger: setup → development → resolution per original character, from the canon database plus flag
   reads, in place of the static absence counts.
