# Pass 456 campaign and narrative audit (Claude)

Source-grounded, static. Produced with `tools/qa/campaign_validator.py` and `tools/qa/continuity_validator.py` from en.po (the materialized shipped catalogue), the scene code and the canon registry; regenerate both reports with the commands at the end. Nothing here changes canon, approved dialogue or gameplay. Items marked **author** need a decision; every other item is a candidate for GPT's roadmap.

## 1. What the mandatory campaign actually is now

Against the latest pure upstream Alchemy commit in this history (`549b1dfb05`, vanilla code in its current form) and the vanilla English text (`09c1b067e4`):

- Dialogue is rewritten almost everywhere: 75–100% of the messages each mandatory segment's code names differ from vanilla.
- Mechanics are mostly vanilla. Seven of eighteen segments changed less than 5% of their scene code: Sol Sanctum, Vault, Tret/Kolima, Fuchin, Tolbi, Altmiller and Babi. Lamakan (26%), Lalivero (25%), Kalay and Gondowan (21%) diverge most.
- Original characters are absent from the scene code of Sol Sanctum, Goma, Tret/Kolima, Altmiller and Babi, although several of them are established both before and after those segments.

Ashfall currently reads as a heavily rewritten script over a largely unchanged game. The campaign's weakest point is not missing content but mandatory segments where the new story never touches what the player does.

### Static defects (confirm natively before changing anything)
| finding | row | evidence |
|---|---|---|
| **Withdrawn (Pass 457):** `FLAG_DARK_SARAH_STAGE_BIT1` looked never set; the setter is in `SARAH_START_BATTLE` (include/sarah_fight.h), which the validator did not scan, and native stage 2/3 entries passed. Validator now scans headers | sarah | `gSarahStages` is indexed by bit0 + 2·bit1, so stages 2 and 3 look unreachable: Sarah's later encounters may use her first-stage data |
| **Reclassified (Pass 457):** `FLAG_LAMAKAN_SENTINEL_PREVIEW`, `FLAG_LAMAKAN_SURVEY_PREVIEW` are intentionally disabled experiments (test_pass339_survey.py requires them unset); recorded as `audit.experimental_flags` | lamakan | unfinished feature, not a defect |
| `FLAG_ASHFALL_NAVAL_TRIAL` read, never set | maritime-e1 | matches E1: no natural ship acquisition exists |

All findings are attached to their rows (`audit.tool_findings`); the pre/post gates fail if a new critical finding is not recorded.

### Campaign improvement roadmap (ranked by the validator; candidates, not decisions)
1. **Babi** and **Altmiller**: vanilla mechanics, open native failures (first opening; activation retry), no original character, between segments where Ash Jenna, Kegare, ??? and Sarah are all established. Fix the failures first; then they are the strongest places to let existing threads touch play (Aja's palace route records already sit in Babi's court, `babi_palace.c`).
2. **Lamakan**: two preview mechanics are disabled experiments (Pass 457 reclassification); Ash Jenna's climb scene is already there.
3. **Fuchin**: vanilla mechanics and the Nyunpa failure; ??? already appears (`fuchin_temple.c`).
4. **Tret/Kolima**: vanilla mechanics, normal-level balance unresolved, no original character (only one Aja report line in kolima.c).
5. **Sol Sanctum**, **Tolbi**, **Vault**: light mechanical divergence; Tolbi's games and Colosso rooms are almost entirely vanilla text (39 of 44 and 23 of 24 messages untouched).
6. **Goma**: no original character between the Vale prologue and Bilibin.

Integration opportunities from what already exists, without new places: Aja's grain-and-records campaign (Bilibin → Kalay → Tolbi docks → Babi's palace → Suhalla → execution at Lalivero) is the most complete mandatory throughline; her consequences already reach Iodem, Ivan and Babi (12097–12104). Extending its consequences into Altmiller, Babi's lighthouse and the Tolbi games is cheaper and more coherent than new content.

## 2. Character record (from shipped text and scene code)

Placement: by the scene code that names a message, else by the area in its context or its dark_story TSV. Full lists: `out/validators/continuity.md`.

- **Aja** (Alderwatch; Bilibin, Kalay, Tolbi docks, Babi's palace, Suhalla, Lalivero, Hammet's palace). An outsider who tells Isaac she once tried to bring down the government her clan had served for generations, failed, and "will not fail again" (11329–11330, 11354). She tests Isaac's Psynergy to learn what she might face (11348–11350). In Weyard she gains power through documents rather than force: McCoy's letter (11360–11366), Kalay's caravan lists (11369–11370), a merchant's storehouse by deed (11373–11380), Tolbi's patrol route records (11384–11396), a captain's seal (11401–11411), then she executes that captain when he challenges her (11424–11437). Isaac's counter-actions carry consequences: Hammet restores the clerk (11677–11683), Kalay's watch checks route-list requests (11957–11961), Babi changes patrol routes (12097–12104).
  Gap: absent from five mandatory segments between Tret and Kalay.
- **Ash Jenna** (Vale; Bilibin, Lamakan, Tolbi, Suhalla gate, Lalivero; one Rift line). Cruel, dispossessed, afraid of abandonment (as ??? describes her, 10944). **Author**: canon section 6 says "Ash Jenna stays in Vale", but her sprite is placed in bilibin.c, bilibin_cave.c, lamakan_desert.c, tolbi.c, suhalla_gate.c and lalivero.c, and the canon sources list her Tolbi and Lalivero TSVs. Clarify what "stays in Vale" means; no change was made.
- **Kegare** (Mogall, Altin, Kalay, Lalivero; Xian). Lalivero holds her main arc (55 messages). Gap Kalay → Lalivero.
- **Sarah** (Vault, Imil, Kalay, Tolbi, Lalivero; Xian witness). Her four encounters (Vault, Kalay, Tolbi, Lalivero) are tracked by `FLAG_DARK_SARAH_*` flags; the stage finding was withdrawn (see section 1). Gap Mercury → Kalay. No message asserts her relationship to Sheba (the rule found none).
- **Heart** (Kalay reports, Suhalla desert battle, Venus, Umbral Rift). Text keeps her hatred on Matthew and Isaac's denial (10835, 10838); ??? explains Matthew ruined her face (10939, 11257). In the Rift ??? holds her back and rebukes her failure at the Apollo Lens (11064–11085). No line says Heart fears ???; one says "she was afraid to tell you what happened" (11633). **Author**: is fear of ??? meant to be explicit? It is not in shipped text.
- **???** (Fuchin, Altin, Kalay, Venus, Umbral Rift, Survey). Commands Heart ("one of my commanders", 11255), curious about Isaac as "the original" (10944) and "worth the trouble" (10952). Her identity is never stated: the only Empyror line (11898, approved, fight-together TSV) does not reveal it. Gap Kalay → Venus.
- **Vengeful Wraith** (Umbral Rift, 18 messages). Internal contexts say Karis; no player text names her Karis.

## 3. Proposed canon entry for Aja (for approval; not written into canon)

> ### Aja
> An outsider from another world. In her own world she tried to bring down the government her clan had served for generations; she failed because she underestimated those who stood against her, and she has resolved not to fail again. In Weyard she studies Psynergy as the power she may one day face, testing Isaac at Alderwatch. She takes power through letters, records, deeds and seals rather than open force: McCoy's letter, Kalay's caravan lists, a Tolbi storehouse, the army's patrol routes and a captain's seal, and she kills that captain when his men might follow his refusal. She does not lie about what she is doing to Isaac. Her campaign continues beyond The Broken Seal; do not resolve it.

Sources: 11316–11358 (approved Alderwatch dialogue), 11359–11437, 11672–11718, 11947–11961, 12097–12104. Not found anywhere in the repository and therefore not included until the author supplies them: the Yatagarasu origin, her possession history and her conquest of Weyard as an explicit aim. If those are canon, add them in the author's words.

## 4. Unresolved threads and sequel dependencies
- All six original arcs remain open by design (canon registry; ending row waits on continuity and wraith).
- Aja: controls Gondowan soldiers through the dead captain's seal; Babi's new patrol orders are not confirmed received (12102–12104). No later payoff yet.
- Heart and ???: the Apollo Lens history (Ace/Alex, Spade) is raised in the Rift and never followed up.
- Sarah: her search and four duels; stage data defect above.
- `FLAG_DARK_MYSTERY_PENDING` is read in Vale but first set at Venus: a return-visit dependency to verify natively.
- Continuity review of Passes 405–456 is still owed; this report is its evidence, not the review itself.

## 5. Tone review (minor)
Scenes that mix rewritten dialogue with untouched vanilla lines: tolbi_games.c (39/44 untouched), colosseum_navampa_match.c (23/24), world_map.c (14/18), lacquer_rooms_b.c, imil.c, log_rooms_b.c, mercury_lighthouse.c, tolbi_ship_mast.c. Untouched vanilla lines are allowed (canon section 1); these are candidates for the every-pass vanilla replacement requirement.

## 6. Author decisions requested
1. Aja's canon entry (section 3), and whether Yatagarasu origin, possession and conquest belong in it.
2. What "Ash Jenna stays in Vale" means, given her appearances elsewhere.
3. Whether Heart's fear of ??? should be explicit.
4. The Aqueduct redesign (unchanged: blocked pending decision).

## Commands
```
python3 tools/qa/campaign_validator.py            # out/validators/campaign.md and .json
python3 tools/qa/continuity_validator.py report   # out/validators/continuity.md and .json
python3 tools/qa/continuity_validator.py check --base <pass start>   # before and after writing story text
```
