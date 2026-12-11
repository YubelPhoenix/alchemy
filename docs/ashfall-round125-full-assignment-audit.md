# Round 125 — Full assignment re-audit (2026-12-10)

Source: master tracker at cab5116a1a536a2a9ec4e20c186500826dfee0d0 (draft PR #23), current active-board cleanup, agreed first-ten and next-ten checklists, Round125 separate Alderwatch fix, and latest author ownership instructions. This is a scheduling/evidence reconciliation, not a fresh native run or source-wide playtest. Historical statuses/last-known passes and all evidence remain unchanged. Formal acceptance still requires the agreed finite checklist and author approval. Music deferral is not final acceptance.

## Findings

- Sol Sanctum and Vault are the only formally accepted assignments. Mournhollow and Forsaken Parish are closeout candidates, not ongoing construction projects: first-ten remaining items are natural arrival and author review.
- Use one earned arrival per location and credit passing diagnostic mechanisms; do not require duplicates unless campaign-state dependent. Do not equate old failure reports with open source defects after a documented corrected rerun.
- Real remaining work: optional bosses' representative tactics and defeat/retry/rewards; Forbidden Sanctum four rites/guardian; Rift approach/presentation and connected progression; missing optional branches and Crossbone Catch Nut; original editor recovery.
- Nythera and Jezera are not standalone IDs in the 62-row register. They appear in architecture/sprites/dialogue; Nythera exterior/fog/environment is Claude-reserved. Jezera's later arc requires explicit ownership coordination and existing-scope review, not an automatic new assignment.
- Acceptance tooling discrepancy for Claude's investigation: tools/acceptance/board.py parses numbered `### N. id` headings and emoji checkbox syntax, while first-ten.md uses `## id` and Markdown [x]/[ ] checkboxes. Its parser may miss the agreed first-ten checklist. Do not trust generated counts until checked against both formats. No validator edits made.
- PR #23 reconciliation/storage substeps are completed according to the integration record, but current CI is failing. No merge or source changes here.
- Treat prior general development suggestions as review tasks unless a specific defect, approved unfinished feature or missing acceptance criterion is established.

## Every canonical assignment

| ID | Owner/coordination | Disposition | Credited work | Remaining finite work |
|---|---|---|---|---|
| alderwatch | GPT | Targeted repair/verification | Round71 all ten exterior probes; Round81 Aja victory/gift/repeat. Round125 separate Mind Read routing fix, native unverified. | Native Mind Read/freed-slot retry, representative Aja difficulty, earned arrival, remaining interior collision and author review. |
| blackmere | GPT | Targeted verification/review | Round120 ten cases include low/zero purse, absent Garet and both theft outcomes. | Mind Read alternative, remaining family readback and linked Gaol/settlement route; inspect architecture before proposing changes. |
| waystation | Claude collision; coordinate other checks | Verification/review | Firewood, services, doors and snow dialogue already evidenced; agreed waystation-01 green. | Remaining collision targets, earned arrival and four-map review; use first-ten checklist. |
| mournhollow | GPT | Acceptance queue | All three diagnostic items green in first-ten; Round106 Hard Nut consumption and Round107 burial court verified. | Earned archive-to-village arrival; six-map visual/animation/narrative review. Music deferred. No further rebuild without actual defect. |
| parish | GPT | Acceptance queue | First-ten border repair green; all five interiors and reward retry evidenced; Round123 pantry verified. | Earned post-Kolima arrival and six-map author review. Music deferred. No further construction unless review reveals defect. |
| veilrest | GPT | Targeted verification/review | Round84 connected 195-step aid/garden chain; eight flags earned, Vial duplicate guard. | Provisioner reward with earned aid, lookout Mind Read, concealed world arrival/return, architecture review. |
| survey | GPT | Targeted verification/balance | Round95 five-room route, actual victory, reward and freed-slot retry passed. | Actual defeat/retry, crew handover, representative party, earned arrival and map review. Do not repeat chest retry as separate task. |
| gaol | GPT | Acceptance/review | Round77 chain and Round110 reward/legacy reload/register presentation verified. | Earned Blackmere arrival and linked route; remaining optional text/prop approach readbacks and architectural review. |
| ossuary | Claude | Reserved | First-ten both Reveals green; actual formation405 victory and Spirit Armlet; later ring tests exist. | Claude reconciles remaining ring effects, memorial, representative AI/balance, earned return and visual review. |
| aqueduct | Claude | Reserved implementation | Native state/exit/water diagnostics exist; full puzzle and layout not accepted. | Claude resolves layout, animation, west drain/feedback, connected run and review. |
| observatory | GPT | Targeted verification/balance | Round62 defeat return and reward retry; Round74 actual Astral Circlet equip/unequip and persistence. | Unaligned hall to all three lenses to summit and return, earned arrival, tactical party and visual review. Retire repeated standalone circlet test. |
| hollow-roots | Hold; Claude coordination | Reserved/unclear | Three floors, Move/Frost and Root Warden reward diagnostic passes. | Resolve owner first; connected natural run, full bag, approved Growth/Reveal, balance and polish. |
| forbidden-sanctum | GPT | Priority gameplay completion | Round103 annex, Wraith-gated entry, clue callbacks and reciprocal path verified; earlier seeded rite controls. | Four rites from unseeded state, actual guardian victory/retry/reward, legacy Continue, review architecture. One combined Rift run where possible. |
| aja | GPT optional; author mandatory | Priority character verification | Round122 correct worker/caravan callbacks, refusals and persistence; Alderwatch gift/victory. | Natural cargo/merchant/Iodem/Suhalla chain, independent visual review (railing/spacing), representative fight and native Round125 Mind Read. |
| ash-jenna | GPT optional; author mandatory | Priority character verification/balance | Round121 Vale optional victory/defeat/retry/Continue passes; earlier warning routes tested in parts. | Native old-save migration, representative superboss difficulty, linked Manticore-to-Tolbi-to-Suhalla consequences; verify portrait staging. Coordinate campaign crossings. |
| kegare | GPT optional; author mandatory | Targeted character verification | Round85 refusal/rechallenge/victory/farewell passes; Round75 combined northern route passes. | Reconcile old north-approach checklist against Round75/85; connected Xian/Altin/Kalay/Lalivero evidence, representative battle, author visual review. |
| sarah | GPT optional; author mandatory | Targeted character verification | Rounds104/111 later spar victories, refusal, framing, departure and legacy save; report mechanics exist. | Connected optional private list/oil/report and rematch chain, representative difficulty, review. Do not redo standalone Lalivero victory. |
| heart | GPT optional; author mandatory | Priority combat/aftermath | Round108 audience framing passed; paired fight defeat, no victory evidence. | Shared formation389 tactical victory/aftermath, reward/Continue, representative balance; portrait lifecycle and author review. |
| mystery | GPT optional; author mandatory | Priority combat/aftermath | Same Round108 shared scene evidence; distinct character identity remains concealed. | Use same formation389 run as Heart; individual optional Venus outcome, dialogue/identity review; no duplicate audience test. |
| vale | Author | Campaign | Both earned storm branches and Vale-to-Sol checkpoints. | First-ten late return/inn dialogue and author review. |
| sol | Author | Retired | Natural acceptance signed Dec8. | Regression only. |
| vault | Author | Retired | Natural acceptance signed Dec8. | Regression only; optional Sarah work remains separate. |
| goma | Author | Campaign | Bridge fight and Move crate green in next-ten; earned interior checkpoint. | Full-bag reward retry and ordinary cave crossing to Bilibin. |
| bilibin | Author; GPT optional villain callbacks | Campaign | Witness reward variants and Goma-linked evidence exist; Round122 Aja worker branches now pass. | Reconcile worker checkbox with Round122; continuous west-road encounter/cache/report, readback and earned arrival. |
| tret | Author | Campaign | Root defense/cure diagnostics; tactical control victory reported. | Earned clue-to-cure chain, actual defeat/retry and difficulty signoff. |
| mercury | Author | Campaign | Pipe states and byte-exact Mia interlude segments. | Healed-Imil readbacks, complete natural Mercury/Mia consequences. |
| mogall | Author; GPT optional Sarah/Kegare | Campaign | Escort and freight, 16 callback combinations. | Herb/Ply, earned rescue route and Sarah relay on one save. |
| fuchin | Author | Campaign | Ape and Nyunpa diagnostic passes. | Complete natural sequence incl. Heart portrait timing. |
| altin | Author; GPT optional character callbacks | Campaign | First-ten supply reward retry and defeat green. | Earned Altin-to-Kalay boarding chain and review; no repeated standalone reward test. |
| lamakan | Author; GPT optional Ash Jenna | Campaign | Guard/Reveal survey and optional refusal/victory diagnostics. | Connected Manticore/detour/crossing, defeat retry and pacing review. |
| kalay | Author; GPT optional character callbacks | Campaign | Ticket/docket and independent warning controls. | Connected Altin filing/ticket/boarding, privacy/witness readbacks and review. |
| tolbi | Author; GPT optional character callbacks | Campaign | Mast, tourist and dock evidence; merchant branches. | Earned voyage/Colosso/Iodem, connected report and portrait review. |
| altmiller | Author; Claude if collision needs coordination | Verification only | 136-step puzzle, Draught acquisition and Babi consumption verified diagnostically; author says implementation fixed. | Natural arrival and unpatched return, two revised line readbacks; old (570.3,204.5) collision note only if reproducible. |
| babi | Author; GPT optional Aja | Campaign | Reserve-order combinations host tested. | Earned audience/road crew/release and remaining readbacks. |
| gondowan | Author; GPT optional villain callbacks | Campaign | Search readback and Heart warning checklist green. | Actual Suhalla battle outcome and natural testimony. |
| lalivero | Author; GPT optional character callbacks | Campaign | Kegare victory and Sarah shore-watch reward diagnostics. | Natural pre/post-Venus/wharf/ending; coordinate optional evidence routes rather than duplicate campaign. |
| venus | Author | Campaign | Registered dialogue changes and successful build. | Native finale readback and natural progression. |
| ending | Author | Embedded | Retired standalone per latest author instruction. | Within mandatory campaign; preserve sequel continuity. |
| formations | GPT outside Claude enemy alignment | Priority balance | Many scripted encounters diagnostic victories; boosted parties not representative. | Normal-level tactical tests for open optional bosses; linker/bank checks coordinated with Claude; don't modify formation405. |
| gear | GPT | Targeted verification/balance | Hard Nut consumption and Astral Circlet effect proven; ring diagnostics exist. | Unverified gear effects, ring multi-round/KO and representative acquisition/balance; keep Claude-owned ring scene untouched. |
| abilities | GPT | Targeted verification/balance | Ember Burst actual cast PP/damage/debuff verified at diagnostic level35. | Normal-level technique/target checks, healing, defensive Psynergy, Djinn and summons; reconcile only real framework defects. |
| architecture | Shared per location; Claude reservations | Embedded | Multiple maps rebuilt and tested; not blanket visual acceptance. | 68-map inventory/provenance and per-location visual gates. Nythera fog/terrain Claude; Jezera arc coordinate explicitly. |
| music | Deferred by author | Deferred | Existing themes retained, candidate scores not approved. | No composition/installation until author resumes. |
| sprites | GPT within character scope | Targeted verification | Alderwatch elder voice fixed; several portraits/staging verified; Heart portrait evidence inconclusive. | Check genuinely unresolved voice/portrait/lifecycle and donor NPC identities; use same native character runs. |
| dialogue | Shared; GPT optional only | Consolidated | Registered revisions and static guard passes; native contextual readbacks incomplete. | Batch missing optional dialogue readbacks, canon and fit; author owns mandatory edits. |
| native | Shared; GPT own test targets | Consolidated | Headless tactical queue confirmation works, victory not established for pair. | Actual target/Djinn/summon execution and normal-stat tactical plans; Qt parity/old saves as required. Avoid competing runner edits. |
| integration | Claude current CI | Conditional closeout | Round124 branch reconciliation and .sav storage repair complete; current gate fails. | Claude resolves validation/build; no source merge from this audit. Preserve full native/CI gates. |
| continuity | Shared; GPT optional only | Consolidated | Static checks and several knowledge gates reconciled. | Semantic review of actual remaining optional branches, not repeated global rewrite; merge scheduling with dialogue. |
| tracker | Shared routine | Embedded | All 62 IDs and history retained. | Maintain on substantive work only. |
| rift | GPT | Priority completion/review | Round119 archive 15 diagnostic cases, reward/retry/legacy migration and reading framing pass. | Connected Rift arrival/guardian/Wraith/Sanctum progression, pre-dialogue approach light overlap and author atmosphere review. |
| wraith | GPT | Priority combat/continuity | Round67 boosted victory and reward diagnostics; Round94 corrected future Karis dialogue. | Representative tactics, post-canon-change battle/aftermath and freed-slot retry; Kikuichimonji only. No recurring extra encounter expansion. |
| side-areas | GPT optional | Priority remaining mechanics | Round106 all 12 Crossbone guard/Deadbeard diagnostics pass; Catch Nut attempted fix reverted. | Catch Nut interaction/full-bag safety; Vault Cave timed pillar/Frost/Whirlwind and Vambrace; Lunpa key/rescue/Tonic route. |
| map-editor | GPT recovery; Claude generator work | Recovery/provenance | Tracker says disposable export/build/play exists but exact version not recorded. | Locate exact original editor and existing export evidence; no replacement by Map Factory, no rebuilding tools blindly. |
| legacy-audit | Shared engineering | Embedded | Historical source/ROM audits exist; unresolved checks retained. | Reconcile unique flag/null table/message/Djinn/budget/collision issues; no separate recurring round. |
| release | Deferred final release; shared merge gates | Deferred | Current candidate not release-ready. | Final profile/portability later; current CI/native/save gates remain. |
| maritime-e1 | GPT gameplay; Claude terrain | Targeted verification | Diagnostic acquisition/boarding/voyage/return passed. | Earned pre-Venus acquisition after terrain stable; coordinate with E2. |
| maritime-e2 | GPT gameplay; Claude terrain | Targeted verification | Mainland and registered beach mooring, marker/reboard/Continue diagnostic passes. | Other ordinary entrances, scripted exclusions, multi-town same-hull route and natural acquisition; do not alter coast. |
| maritime-e3 | Coordinate GPT gameplay/Claude terrain | Targeted verification/review | Veylan register/pilot choice, voyage and berth diagnostics exist. | Earned voyage and local consequences, architecture review after terrain stable; music deferred. |
| maritime-e4 | Claude terrain; campaign owner coordinates | Reserved/dependency | Varethia registered shore diagnostic passed; other west-facing cases rejected. | Approve terrain/shore fixes before gameplay route checks. |
| maritime-e5 | Claude terrain; campaign owner coordinates | Reserved/dependency | Namaris prior placement rejected; art not accepted. | Approved Gaia-interior placement and registered routes first. |
| maritime-e6 | Claude terrain | Reserved | Terrain previews, collision samples and existing chart marker evidence. | Resolve terrain/stack visual issues; GPT does not change geography. |
| maritime-e7 | Deferred | Deferred | Veylan side requests exist. | Resume regional side content/balance after sailing and terrain stable. |

## GPT scheduling order (independent of current integration)

1. After exact build/native environment is available: native proof of Round125 Alderwatch Mind Read routing fix, and close targeted missing optional branch checks.
2. Finish the connected Rift/Wraith/Sanctum rites/guardian and shared Heart/??? battle aftermath; use normal-stat tactical plans before tuning.
3. Close Mournhollow and Parish natural-arrival/review gates from earned checkpoints; survey and Observatory defeat/return/route gaps; Veilrest provisioner and lookout.
4. Batch optional character evidence chains and remaining portraits/dialogue; do not repeat already verified standalone sparring, theft, or reward checks.
5. Existing optional areas, with explicit Catch Nut defect investigation; editor recovery and non-conflicting engineering.
6. Ship ownership/marker/persistence only once the relevant Claude terrain is stable. No new landmass work.
 
All 62 IDs mapped once. No formal acceptance promoted. No change to source, test expectations, master tracker, Claude branch or main. Proposed order is a prioritization within existing scope, not a new allocation policy.
