# Ashfall active development board

Author-approved cleanup, 2026-12-10. Baseline `cab5116a1a` (PR #23 candidate).

> Use this board to select work. The [master tracker](ashfall-master-tracker.json) remains the authoritative evidence and acceptance register. This view does not delete assignments, waive natural acceptance, change last-known passes, or supersede merge gates. Reconcile against current tracker before each round; accepted items reopen only on documented regression.

## Retired from active scheduling

- Sol Sanctum (`sol`): accepted naturally; regression only.
- Vault (`vault`): accepted naturally; regression only.

## Verification only (no new development unless a defect is found)

- Altmiller Cave (`altmiller`): author-owned campaign readback and natural sequence remain required.

## Conditional closeout (not recurring development)

- Genuine Git integration (`integration`): finish PR #23 CI, native checks and failure disposition; retire the one-time reconciliation after authorized merge. Regular integration remains an engineering duty.

## Deferred from active scheduling

- Music and audio (`music`): explicit author deferral; no new music until authorized.
- Release and sequel portability (`release`): defer final-release preparation only; merge readiness and save compatibility remain mandatory now.
- Maritime side content and balance (`maritime-e7`): defer until core sailing and regional terrain are established; retain acceptance requirements.

## Embedded obligations (retired as standalone scheduling lanes)

- Ending / Lost Age bridge (`ending`): retired as a standalone assignment at the author's direction; its dialogue and sequel continuity requirements transfer entirely to the author-owned mandatory campaign. No independent GPT or Claude scheduling.

- Historical technical worklist (`legacy-audit`): transfer remaining flag-registry, null-table, message-mapping, Djinn discrepancy, budget/graphics and collision-review checks to Engineering and toolchain / relevant location. Keep original evidence and resolve unique defects; do not reopen the historical worklist as a recurring assignment or retire its unresolved checks.
- Master tracker (`tracker`): maintain as part of normal round closure and integration, not a separate development round. Keep evidence, assignment IDs, acceptance decisions and failed reports.
- Architecture and collision (`architecture`): apply as a quality gate within each settlement, dungeon and regional milestone; retain global inventory, donor provenance, collision, visual/native and author-review obligations. Do not schedule a duplicate location rebuild under this heading.

## Consolidated active workstreams

| Active workstream | Canonical tracker IDs | Scope |
|---|---|---|
| Engineering and toolchain | Native QA / tools (`native`); Map editor and export acceptance (`map-editor`) | Preserve all original acceptance criteria; one scheduling lane, distinct evidence |
| Narrative quality and continuity | Dialogue presentation (`dialogue`); Narrative continuity audit (`continuity`) | Preserve all original acceptance criteria; one scheduling lane, distinct evidence |
| Ship mechanics and persistence | Maritime E1: ship acquisition and voyage (`maritime-e1`); Maritime E2: ownership and save persistence (`maritime-e2`) | Preserve all original acceptance criteria; separate acquisition, ownership and persistence tests |
| Regional expansion (separate milestones) | Maritime E4: northern Varethia campaign (`maritime-e4`); Maritime E5: southern Namaris campaign (`maritime-e5`) | Preserve all original acceptance criteria; separate terrain and campaign milestones; coordinate Claude's terrain ownership |

## Other active assignments

| Assignment | ID | Ownership / coordination |
|---|---|---|
| Alderwatch | `alderwatch` | Coordinate per current handoff |
| Blackmere | `blackmere` | Coordinate per current handoff |
| Northern Waystation | `waystation` | Claude collision reservation; coordinate other work |
| Mournhollow | `mournhollow` | Coordinate per current handoff |
| Forsaken Parish | `parish` | Coordinate per current handoff |
| Veilrest | `veilrest` | Coordinate per current handoff |
| Kalay Survey Cavern | `survey` | Coordinate per current handoff |
| Forgotten Gaol | `gaol` | Coordinate per current handoff |
| Ossuary | `ossuary` | Claude reservation |
| Sunken Aqueduct | `aqueduct` | Claude |
| Buried Observatory | `observatory` | Coordinate per current handoff |
| Hollow Roots | `hollow-roots` | Hold pending ownership confirmation |
| Forbidden Sanctum | `forbidden-sanctum` | Coordinate per current handoff |
| Aja | `aja` | Coordinate per current handoff |
| Ash Jenna | `ash-jenna` | Coordinate per current handoff |
| Kegare | `kegare` | Coordinate per current handoff |
| Sarah | `sarah` | Coordinate per current handoff |
| ??? Heart | `heart` | Coordinate per current handoff |
| ??? | `mystery` | Coordinate per current handoff |
| Vale and disaster | `vale` | Author |
| Goma Cave | `goma` | Author |
| Bilibin | `bilibin` | Author |
| Kolima/Tret | `tret` | Author |
| Imil/Mercury Lighthouse | `mercury` | Author |
| Mogall Forest | `mogall` | Author |
| Fuchin Temple | `fuchin` | Author |
| Altin | `altin` | Author |
| Lamakan Desert | `lamakan` | Author |
| Kalay and cargo | `kalay` | Author |
| Tolbi and Colosso | `tolbi` | Author |
| Babi Lighthouse | `babi` | Author |
| Gondowan/Suhalla | `gondowan` | Author |
| Lalivero | `lalivero` | Author |
| Venus Lighthouse | `venus` | Author |
| Bosses and formations | `formations` | Coordinate; Claude imported enemy alignment reserved |
| Equipment and rewards | `gear` | Coordinate per current handoff |
| Physical techniques / Psynergy / summons | `abilities` | Coordinate per current handoff |
| Sprites and voices | `sprites` | Coordinate per current handoff |
| Umbral Rift | `rift` | Coordinate per current handoff |
| Vengeful Wraith | `wraith` | Coordinate per current handoff |
| Existing Golden Sun optional areas | `side-areas` | Coordinate per current handoff |
| Maritime E3: Port Veylan harbor | `maritime-e3` | Coordinate terrain vs gameplay |
| Maritime E6: TLA terrain import and overview | `maritime-e6` | Claude terrain reservation |

## Completion freeze — author direction, December 10

Use the [62-entry re-audit](ashfall-round125-full-assignment-audit.md) for historical credits, and the agreed [first-ten](acceptance/first-ten.md) / [next-ten](acceptance/next-ten.md) checklists where applicable. This freeze concerns scheduling: no claim of formal acceptance, no waiver of mandatory release requirements, no change to the allocation policy. Rechecked tracker at integration candidate `aa930f3d6b5d`; still 2 formally accepted, 60 open. Many open rows are verification rather than construction.

**Do not keep developing merely because a row is open.** No new rooms, maps, characters, quests, mechanics, rewards, dialogue expansions or cosmetic revisions to finished features unless correcting a reproducible defect, implementing an already approved missing requirement, or responding to explicit author feedback. Do not treat generic "polish", "improve architecture", "develop arc" or stale next-step prose as new work. A specific visual rejection stays open until fixed and reviewed. Existing accepted and tested features are frozen against unsolicited changes.

### GPT closeout batches (finite, existing scope)

| Batch | Current disposition and last deliverable |
|---|---|
| Mournhollow / Forsaken Parish | Freeze construction. Existing agreed technical checklists are green; one earned arrival each, author map/narrative review. Reopen implementation only for a specific rejected visual or actual defect. |
| Alderwatch / Blackmere / Forgotten Gaol / Veilrest | Freeze functioning quests, layouts and rewards. Verify only missing branch/arrival evidence: Round125 guard Mind Read, outstanding free-slot gift retry, remaining interior collision review; Blackmere alternate Mind Read/family readback; Gaol connected arrival and missing prop/dialogue readbacks (verify Warded Vest effect if evidence absent); Veilrest provisioner and lookout Mind Read. One linked route per location plus author review. |
| Kalay Survey Cavern / Buried Observatory | Freeze existing five-room and three-lens designs. Survey actual defeat/retry, crew handover and representative victory; Observatory unaligned-to-aligned lens route and return, representative victory. Observatory defeat and inventory retry already evidenced in Round62; Survey retry and Observatory circlet equip previously recorded. Do not redo as new assignments. |
| Rift / Wraith / Forbidden Sanctum / Heart / ??? | Single connected optional progression where possible, with branch checkpoints: guardian encounters, Wraith post-canon-change victory/reward, four unseeded rites and Sanctum guardian, actual paired formation389 victory/aftermath, persistence and representative tactics. One visual review of each existing map. Fix pre-dialogue light overlap or portrait lifecycle only if reproducible. No further expansion of archive/maze/throne or extra recurring encounters. |
| Aja / Ash Jenna / Kegare / Sarah | Freeze existing optional scenes. Complete only missing connected report/witness/quest chains, native old-save migration where outstanding, representative battles and specific staging defects. Credit Round122 Aja worker branches, Round121 Vale defeat/retry, Round75/85 Kegare victory, Round104/111 Sarah victory/aftermath. No new regional callbacks just to make an open row look active. |
| Existing optional areas | Vault Cave existing timed pillar/Frost/Whirlwind/Vambrace path, Lunpa existing key/rescue/Tonic path, Crossbone Catch Nut interaction and connected route. Round106 guard and Deadbeard checks are complete diagnostically. No new dungeon floors. |
| Combat, portraits, dialogue, engineering | Consolidate remaining representative tactical/gear/ability tests into above runs, verify missing native dialogue and portraits once; original editor recovery is limited to identifying exact existing version and proving export/build/play if prior evidence cannot be recovered. No unsolicited tool rewrites. |
| Maritime | Gameplay ownership/marker/persistence and existing Port Veylan consequences only, after stable Claude terrain. No new geography/region construction by GPT. |

Music is explicitly deferred across all batches, but its release-completion requirement remains. Author owns mandatory progression; use earned campaign saves and coordinate shared crossings rather than duplicating the full campaign. Claude reservations and current CI repairs remain untouched. Hold Hollow Roots until ownership is settled.

### Stop conditions

- One agreed natural arrival per location; credit previously verified diagnostic mechanics unless state-dependent or regressed.
- One recorded native screenshot per map and consolidated author review at the established quality standard. Do not iterate aesthetics after approval absent a regression or new author request.
- A failed harness or time-limited attempt is not itself a source defect. Preserve historical reports and cite passing replacements; only unresolved behavior gets a new test or fix.
- Once the agreed finite checklist passes and the author accepts, mark accepted in the master tracker with evidence, remove from active scheduling, and reopen only for a documented regression. Keep deferred obligations visible separately.
- If existing evidence is missing, recover the original report first; run the smallest replacement check only if necessary. Do not require repeating every historical diagnostic on every build.
- This is not a new expansion plan. Proposed additional requirements belong in backlog and need explicit author authorization before becoming active.

Evidence boundary: reviewed all master rows, open-failure notes for GPT-owned content, both agreed checklist files, Round71 Alderwatch and Round62 Observatory evidence indexes and canon/music policies. Many later round evidence paths were not available at the checked source ref; their tracker summaries are credited provisionally, not independently replayed. Native ROM and emulator are not present in this session. No acceptance or gameplay-source change.

## Scheduling rules

- Mandatory campaign and natural mandatory playthrough are author-owned; do not independently change them.
- Claude reservations: Ossuary, Sunken Aqueduct, Northern Waystation collision, Nythera exterior/fog/environment, maritime Worldforge terrain/coasts and imported enemy alignment (including formation 405). Hold Hollow Roots pending explicit coordination. These reservations override generic board ownership.
- Use current explicit handoffs before work; if unclear select an independent task. Keep existing six-workstream allocation and native acceptance policy.
- Completed subtests are not fresh assignments; retain evidence and rerun only for regression or connected acceptance. Do not confuse diagnostic completion with whole-location acceptance.
- Retire these superseded or duplicate standalone tasks: Mystery Blade Wraith reward (replaced by Kikuichimonji; keep actual reward and freed-slot requirements); Alderwatch exterior isolated-area repair probes (all ten pass Round71); Blackmere no-Garet and low/zero-purse standalone arrival/resolution cases (Round120 passes; Mind Read alternative and natural arrival remain); Mournhollow Hard Nut claim/retry/consumption (Round106 diagnostic pass); Forsaken Parish full-bag same-session retry (Round4 diagnostic pass); Sarah Lalivero standalone victory, refusal/retry and staging (Round111 diagnostic pass); Rift Archive freed-slot retry, Memory choice and old record-anchor migration (Rounds118–119 diagnostic passes; approach overlap and natural route remain); Crossbone Isle previously interrupted guard/Deadbeard reruns (Round106 complete; Catch Nut and connected dungeon remain).
- Heart and ??? retain separate character arcs, but use one shared paired-battle/aftermath evidence run for overlapping acceptance requirements. Do not duplicate the already verified throne-audience framing except on regression or author feedback.
- Campaignforge branch reconciliation and the nine Goma save-file storage-policy repair are historical completed integration subtasks per the PR #23 record, not new assignments. The current failing validation gate, ROM build and native acceptance remain open.
- No new scope or main merge beyond the existing author-approved gates. This board changes scheduling only. Update this view after verified shared integration.

Coverage: 62 canonical entries, 2 retired, 1 verification-only, 3 deferred, 1 conditional closeout, 4 embedded obligations, 51 active canonical entries represented by 47 scheduling lanes. No evidence or unresolved acceptance criterion is removed.
