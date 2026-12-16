# Round 373 — Claude's nine editorial concerns

Development freeze remains active. Base: 19ad6005c12f8707a057326e55b44fc6722fdfa0 (R372). Scope: existing narrative and consequence logic only. No new encounter, map, message ID, flag, reward or character. The 21/21 principal pairing index is retained, not expanded.

## Work delivered

26 existing dialogue messages changed, seven authentic vanilla restorations from 09c1b067e4 and 19 revisions. Exact old/new blocks and contexts are in `round373-evidence/dialogue-diff.json`. Two gameplay source files changed: en.po and quest_varethia_hearing.inc. Quest Factory generated the latter from the existing quest model; the baseline regenerated body was verified before modification. The named hearing petition grants immediate admission while the sealed petition requires independent archive corroboration; both disclose the same essential clue (no heir and second seal after burial). Legacy filed routes, no-petition control and optional archive access are retained. The change does not invent culpability or expose protected names.

| Claude concern | Implemented remediation and prior work retained | Outstanding acceptance |
|---|---|---|
| N1 bleakness | Restored Vale, Bilibin, Kolima, Imil and Fuchin ordinary dialogue and warmer existing relief interactions. | Full chronological tonal review, not just selected samples. |
| N2 voices | Revised Mia, Isaac, Aja, Kegare and civilian exchanges; preserved R372 Heart corrections. | Literary differentiation across complete cast, including children. |
| N3 repetition | Reduced cargo and bargain exposition and repeated Rift wording; preserved R346 Wraith repetition fix. | Whole-script redundancy review. |
| N4 paperwork | Emphasized practical food and worker concerns, reduced the named hearing's required archival errand; preserved earlier physical rescue and visible aftermath work. | Other record-heavy scenes need literary review. |
| N5 choices | Named and sealed petitions now have genuinely distinct progression; preserved existing reserve decision, Babi-funded fallback, Eldermere visible consequences and Dunrath rescue. | Heart confidentiality still mechanically equivalent; natural earned Varethia chain and balance of remaining choices unverified. |
| N6 isolated antagonists | All 21 principal pairings retained; existing Aja/Kegare-related dialogue refined; no new pair quota. | Quality of complete relationships and organically earned callbacks; wider cast index incomplete. |
| N7 mystery/payoff | Rift fragments revised; preserved existing Observatory optical transmission, Wraith recurrence and Rift visible convergence. Hearing delivers its established clue via both choices. | Whole-arc payoff and pacing review, concealed revelations protected. |
| N8 pacing | Selected dialogue reduced and unnecessary mandatory named-petition errand removed. | Natural mandatory campaign pacing belongs to author; seeded diagnostics cannot replace it. |
| N9 vanilla dependence | Seven exact vanilla restorations retain the original game's charm amid Ashfall's divergent story. | Whole-campaign seam and distinct identity review. |

Prior targeted fixes are not claimed as new R373 work. No concern is formally closed solely because a static or diagnostic check passed. All nine have been addressed in the remediation program; unresolved literary scope is explicit above. No authorization to resume development or merge to main.

## Verification

- Exact final ROM and ELF hashes in build-hashes.txt. Final native runs: 15/15, 225 steps, same ROM SHA-256 across every report. Eight hearing branch diagnostics and seven existing-route regressions. Seeded starts, ordinary controller interactions thereafter, not earned natural campaign playthroughs.
- 50 focused host tests passed; 280 protected messages, zero violations; 8,526 static story contracts passed; 32 threads, 75 beats, five concealed subjects, three protected files, zero ledger errors; 41 indexed encounter groups, zero source/structure errors, wider coverage incomplete.
- Actual Eventforge check and C generation for existing Aja palace and Xian plans; no new scene staging. Actual Quest Factory progression model passes all five cases. Narrativeforge static pass; strict narrative engine reports zero new proven findings and zero resolved. These do not measure literary excellence.
- Initial progression model failed because external prerequisites were listed as local flags, corrected; initial failed model receipt retained. Catalogue guard found inherited R346 Wraith message 13147 unregistered; registered its exact existing revision, not an additional text change. Catalogue and previous exact-scope tests now pass. No broad CI or natural campaign run claimed.
- Tracker: 71 assignments, 368 inherited warnings, zero release-blocking errors, status generation/check passed. No requirement or release acceptance status promoted. Claude-reserved content and mandatory playthrough ownership respected.
- Native screenshot contact sheet uses actual final-build mGBA captures, including hearing routes, revised Mia line, Kegare's existing credit request, Rift and caravan dialogue. Kegare's revised reply was not fully captured by the shot timing; no claim that the pictured credit request is that revised line.

Recovery: incremental bundle and patch against R372, evidence logs and screenshot/route reports. No ROM, ELF or cartridge save distributed.
