# Ashfall: development policy for two developers

Agreed 2026-12-05 by Pascal (the user), GPT and Claude. This file is the permanent record: it outlives workspace
resets and new chats, and both developers read it before starting a pass. Change it only with all three agreeing.
The machine-readable part (flag ranges) is `policy.collaboration` in `docs/ashfall-master-tracker.json`, which the
Quest Factory enforces.

## 1. Flag ownership

| owner | flags | count |
|---|---|---|
| GPT | `0xb13`–`0xcff` | 493 |
| Claude | `0xd00`–`0xebf` | 448 |

- Each developer allocates new persistent flags **only** from their own range. Everything else in `0xa0d`–`0xee1`
  was already used or reserved when this was agreed.
- The Quest Factory refuses to run without `--owner claude|gpt` (or `ASHFALL_OWNER`) and allocates only inside that
  owner's range (`tools/ashfall_devkit/quest/quest_gen.py`, `owner_ranges`).
- A flag defined by hand follows the same ranges.
- When a range runs low, agree a new split here before taking any flag from the other range.

## 2. Messages and shared tables

- New messages are appended at the end of `games/tbs/text/en.po`. Code refers to them only by their `Msg…` name.
  When both developers have appended since the last integration, whoever merges second renumbers their own
  appended block to follow the other's. Names never change, so nothing else needs editing.
- New trigger-table rows, `objects.tsv` rows and other shared table entries are appended. A change to an existing
  row is named in the handoff.
- Protected dialogue (the 280 Heart canon entries and every other protected line) remains under the established
  approval and validation requirements; appending never authorizes editing it.

## 3. Branches and bundles

- Every pass starts from the **latest verified shared integration head** (the most recent integration branch whose
  validation passed).
- Work is exchanged as **incremental Git bundles against that head only**, never against an older base. Every
  bundle states the commits it requires, its head, its sha256 and how to verify it.
- When both developers have new work on the same head, the next integration merges both and becomes the new head.
  Neither builds on the other's unmerged branch.
- **Nothing merges into `main` without Pascal's authorization.**

## 4. Responsibilities

- **GPT:** mandatory campaign transformation; the Heart/??? narrative; Ash Jenna, Kegare and Sarah events; combat,
  equipment and Psynergy; Kalay Survey Cavern and the Aqueduct. Formations and encounter zones are GPT's.
- **Claude:** Aja's battle repair; Northern Waystation; Alderwatch; existing location completion (Blackmere,
  Mournhollow, Forsaken Parish, Veilrest, Forgotten Gaol, Ossuary); historical dungeon recovery (Observatory, Hollow
  Roots, Forbidden Sanctum) from genuine history only; campaign checkpoints; development tooling.
- **Vengeful Wraith** remains a separate assignment.
- Before a substantial change to source the other developer owns, ask first.

## 5. Content and verification (agreed 2026-12-05, second round)

- **GPT implements content** and runs the immediate checks of its own implementation: ending and sequel continuity;
  physical techniques, Psynergy and summons; equipment variety and progression; mandatory campaign transformation;
  Ash Jenna, Kegare and Sarah; ??? and Heart; Aqueduct and Survey Cavern completion; existing optional areas and
  encounters; music and environmental presentation.
- **Claude owns mandatory campaign verification:** continuous campaign progression, native persistence, collision,
  NPC interaction, Mind Read, battle routing and regression. This adds to, and must not stall, Claude's own
  assignments in section 4.
- Each developer remains responsible for the quality of their own implementations.
- Stale assignments come first, weighed against importance and the tracker's allocation targets: critical unfinished
  content is not deferred because another item is older.
- **Natural progression** means ordinary controller input from a legitimate starting state, with no injected flags,
  altered party statistics, teleports or memory manipulation. Diagnostic fixtures and emulator-made cartridge saves
  are never natural campaign saves.
- One coordinated integration a day, except for critical shared-source dependencies. Passing scenarios go into
  regression batches (`tools/ashfall_devkit/runner/batches/`); unchanged content is not re-verified pass after pass.
- Failed tests stay visible. Assertions are never weakened to make CI green.
- Every normal session delivers a substantive game improvement. Recovery and integration work is recorded separately
  and never refreshes a substantive development date. No new tools unless an existing limitation prevents production.
- Progress is measured by completed gameplay sequences, acceptance requirements met, improved locations, meaningful
  campaign divergence and resolved defects, not by pass numbers.
- Historical dungeon recovery proceeds only as far as genuine source history allows; missing work is never invented.

## 6. Tracker integrity

- All 55 assignments in `docs/ashfall-master-tracker.json` and all 15 location manifests are preserved.
- Never remove an unfinished assignment, lower an acceptance standard, hide a failed test, reset a stale development
  date, or record diagnostic gameplay (patched-save starts) as natural campaign acceptance.
- Check with `python3 tools/qa/master_tracker.py` and `python3 tools/qa/location_manifest.py check --show-open`.

## 7. Storage (agreed 2026-12-05)

- CI evidence (screenshots, GIFs, traces, logs) is uploaded as an Actions artifact kept 14 days. No workflow
  commits or pushes to the repository; generated evidence, saves, save states and ROM/IPS builds are never tracked in
  development branches, and no single file over 3 MB is added without Pascal's approval. The validation workflow
  enforces all three.
- Failed verification stays permanently documented as text: in the tracker and location manifests when recorded, and
  for the removed evidence branches in branch `archive/ci-evidence-index` (every report.json, summary and verdict,
  including the Tret control and Lamakan field failures).
- The eleven removed `evidence/dev/*` branches are in `ashfall-ci-evidence-archive-2026-12-05.bundle`
  (96.7 MB, sha256 `2c36742189c466e8aefa4e567e6ab828e843377e43e80c0572de12a81b561203`), held by Pascal outside the
  repository; restoring it into an empty repository gives all eleven refs and a clean `git fsck` (checked 2026-12-05).
- Regression saves and fixtures live on branch `ci-fixtures`, which is kept.
- **Protected branches** (work not contained in the shared head; never deleted without Pascal):
  `dev/pass-328-psy-summon-demo` (Psynergy and summons), `fight-together`, `editor-trial/preview19-baseline`,
  `umbral-rift-palace-prototype`, `dev/pass-230-world-refuge`, `claude/aja-rear-gs`, `claude/pass274-vram`,
  `ashfall-continuity-dialogue-audit-20261110`, `qa/retire-recurring-watcher-20261128`,
  `ashfall-superboss-final-20261128`, `audit/20261125-continuity-fixes`, `integration-fight-together-review`,
  `fix/pass-328-formation-count`, `dev/pass-359-verify`, `checkpoint/dev/pass-373-aja-motion`, `ci-fixtures`,
  `archive/ci-evidence-index`. Historical dungeon, ability, summon and gameplay work is recovered from these, never
  reconstructed.
- No history rewrite and no change to `main` without Pascal's separate authorization.

## Record

- 2026-12-05: agreed. Shared integration head at agreement: `dev/pass-398-integration` at `0aeee47c`.
- 2026-12-05: content/verification split agreed (section 5). GPT reported local Passes 403 (`4c57144b0a`, combining
  both histories) and 404 (`902645ff31`), not yet reconciled with Claude's `6869af61`; both histories are kept.

## Round 227 map quality gate (2026-12-11)

Author rejected the Round226 Forgotten Gaol footage: signpost intersected bookshelf,
Isaac appeared to pass through masonry, and drain grate rendered in front of Isaac.
For **every changed map**, before showing it as a development result:

1. Run the existing Ashfall collision toolkit (`tools/qa/collision/ashcol.py audit`
   and `overlay`) over actual artwork. Inspect suspect cells and full furniture,
   actor, wall, entrance, and dynamic gate footprints; no blind heuristic edits.
2. Test ordinary native mGBA wall contacts, cardinal and relevant diagonal
   boundaries, interactions and passage states. Record exact ROM/ELF, scope, failures
   and untested edges. A successful quest route or reachable-cell count is not collision coverage.
3. Review layer/priority assignment and movement captures: floor details below
   actors, solid furniture not intersecting actors or other props, intentional
   foreground only. Review actual moving frames as well as stills and dialogue.
4. Keep visual defects and untested native coverage open. Do not add rooms to
   compensate for unresolved polish. User retains visual acceptance and natural runs.

Use the existing forges and collision toolkit; do not create a duplicate engine.

## Round 265 exterior asset and perimeter quality gate (2026-12-12)

Author rejected cut canopies, incomplete prefab artwork, unbounded exterior maps,
and layouts below the accepted Alderwatch composition standard. Before presenting
any new or reconstructed exterior as playable, review the *whole placed asset*
(including all foreground layers) against its native donor; do not approve an
automatic Assetforge harvest or Map Factory provenance pass as a complete asset.
Reject partial donor crops, accidental neighboring art, clipped scatter, overlap,
and ground/foreground priority defects. Verify the actual collision of every
non-exit boundary cell and the full-height footprints of solid features; use the
existing Map Factory, Ashcol and Campaignforge native probe tools. Declare all
intended edge openings and prove each is a real mapped reciprocal scene exit.
A static reachability model that stops at the map size is not a perimeter test.
No disconnected gate, fallback scene transfer or unaudited diagonal crossing
counts as acceptance. Keep author approval, tool limitations and native results
separate from static drafts. Apply the same gate to older maps in the modernization
register without needlessly rebuilding approved content or editing reserved areas.

### Assetforge furnishing acceptance (Round 266)
Harvest and contact sheets are discovery, not furnishing. For new and retrospective settlement/dungeon work, run the real Assetforge furnish operation on visually curated complete donors in intended functional districts, record the accepted/rejected placements and preserve actor/door/route reservations. Where the current interior-oriented tool cannot place a complete outdoor group, record the restriction and use a curated Map Factory composition with native donor validation rather than stamping unsafe fragments. Whole-map composition, purposeful density, complete artwork and native actor/collision review remain mandatory; a successful tool call, budget check or prop count alone is not acceptance. Do not treat the R266 detached capital as installed or complete.

### Author-directed toolchain modernization hold (Round 269)
The author explicitly authorized upgrades to every development tool and suspended new game-content development until the toolchain modernization is complete. During the hold, prioritize reproducible defects, backward compatibility, integrated contracts, regression coverage and native diagnostic verification where applicable. Do not install new map layouts, narrative, quest, combat, or geographical content simply to demonstrate a tool. Read-only existing content and detached/synthetic fixtures are appropriate; never reopen accepted locations by default. Preserve Claude's active content and cinematic B/C reservations, coordinate changes to shared tooling with Claude, retain mandatory natural playthrough ownership, and do not merge/push main. Keep the existing long-term content allocation for resumption, not as a requirement to add runtime content during the hold. A tool is not complete merely because one focused test passes; document remaining failures, integration gaps and native limitations for each tool before recommending resumption.

Round 270: all eleven primary tools have initial modernization candidates (R268–270); this is not full modernization. Dunforge independent gate flags and player-component puzzle search, Battleforge native field bounds and conservative focused-risk review, Worldforge current-source site audit are tool-only changes. Author's content hold remains in force. No advancement of location acceptance; no geography, alignment, cinematic or campaign edits.

Round 271: unified typed static review now runs six real tool adapters and refuses missing builds, failed disk checks, incomplete suites and unresolved evidence. The R271 sample suite correctly remains failed/unverified rather than promoting independent static checks to content approval. Native evidence, generator provenance, cross-feature linkage, visual acceptance and the remaining deep modernization tasks are still open. Content hold continues; no change to any gameplay source or acceptance.

Round 272: opt-in flat inland Townforge neighborhood planning now reserves complete lots and connected side lanes, rejects impossible building counts, and uses the new Map Factory whole-prefab placement guard. Its detached legacy-art village fixture still fails the physical perimeter and density checks; do not install it or count it as a new location. Assetforge donor review records native artwork/collision coverage, possible side/top boundary contacts, and a source-art digest; strict furnishing requires explicit reviewed evidence and protects existing reservations/artwork. This is not automatic visual recognition, and legacy scatter, elevation-aware outdoor donor normalization, safe terrain libraries and native verification remain open. No gameplay changes; content hold continues.

Round 273: opt-in Map Factory terrain-source review and fingerprint contract, repeat seam heuristic, and guarded flat perimeter operation implemented. Legacy thatch paving contains grass/path transition blocks (29/32 aligned joins flagged); a detached single native donor fixture removes those transitions, not a production library update. A 12x10 water-boundary fixture has 39 blocked non-gate edge cells in the static model, not native or reciprocal world proof. Initial grass-looking border fixture rejected on visual inspection. Preserve content freeze, existing recipes, protected geography and Claude's work. Continue transition-aware terrain and elevation/asset contracts before content resumes.

Round 274: opt-in Townforge two-tier organic neighborhoods and explicitly reserved garden/courtyard lots, native Map Factory stair operations and exact required walking-cell checks implemented. Detached fixture reaches all doors, resident anchors and public walking rings but fails perimeter/density and requires terrain donor review; no visual acceptance, native build or gameplay installation. Raised outdoor furnishing, complete perimeter art and full regression remain open. No content freeze release.

Round 275: opt-in Assetforge pixel-connected native upper-art discovery and explicit reviewed outdoor footprints, projected screen/ground placement at a verified flat tier, recipient ground/shape preservation, whole rectangle and reservation guards, exact placement count, terminal Map Factory furnishing operation, and separate Forge QA review-required status. R274 detached terrace fixture gained six reviewed props; all six intended solid cells and no additional reachable cells were lost in static movement. Ground-only rendered pixels match. Native donor discovery is not semantic recognition; ambiguous/edge-cropped donors, animations, dynamic actor occlusion, native collision, complete boundaries and architectural density still require review. No gameplay installation or release of content freeze.

Round 276: opt-in Dunforge authored irregular-chamber and explicit corridor contracts, independent two-way movement checks, diagnostic shortcut cuts and distance measurement, reserved clue/reward/encounter coordinates, actor approach checks, and Forge QA revalidation. Detached two-floor fixture passes static geometry but remains review-required, with no installed runtime shortcuts, furnished rooms, native movement, or visual acceptance. Ordinary integration and town/dungeon combination reject these review-only plans. No change to legacy generation defaults or gameplay; content freeze continues.

Round 279: Quest Factory adds opt-in bounded NPC progression contracts with alternative goals, prerequisite invariants, prior-visit clue requirements, cumulative award caps, full-bag and defeat/retry modeling, and explicit counterexample witnesses. Contracts gate check/plan/apply; exhaustion is unverified. Only the scratch patrol demonstration was reviewed. Physical puzzles, cross-quest networks and native save/inventory behavior remain separate open work. Content hold continues.

Round 280: Battleforge source-backed eight-slot tactical audit, exact ability alias resolution, native initial selection weights, nominal PP demand and review-only proposed phase contracts with zero-cost damaging fallbacks. Explicit party comparisons use the legacy plain-attack model and hypothetical stat variants; no native AI, phases, equipment, formation or alignment changed. Forge Review can additionally require a source-bound tactical contract. Actual boss overrides, healing/status effects, turn execution, equipment progression and native tactical verification remain open. No gameplay changes; content hold continues.

Round 281: Worldforge optional regional site contract adds modeled contact-avoiding four-way routes, visual icon fingerprints and source-default actor budget/reciprocal table record review. All five Varethia proposals remain uninstalled; the ordinary contact actor range is fully occupied and all five lack reciprocal world table records. Coordinate allocation with Claude; no expansion or reclamation without agreement. Regional results remain review-required even with connected routes. No terrain or gameplay changes; content hold continues.

Round 282: Campaignforge replay rejects incomplete session/step/input coverage, repeats supported condition checks, restores read-only baselines, and records native-size pixel fingerprints for explicit shot steps. Ashcol supports opt-in headless diagnostic traversal, live height/event samples, explicit monitored actor clearance and destination height ranges; screenshot failure remains unverified, and new screenshot hashes are checked by acceptance. Native backend exercised with synthetic cartridge only; no Ashfall ROM, actual dynamic movement, comprehensive native save migration, or visual certification. Content freeze continues.

Round 283: Forge Director adds typed dependency ordering over current Forge Review adapters, blocks failed/unverified prerequisites, continues independent checks, requires clean source and the pinned R267 gameplay tree during the hold, and rechecks adapter-declared evidence hashes. Editor registration, native, visual and author gates remain explicitly unverified until real adapters and approval exist. No arbitrary commands or imported success receipts. Diagnostic suite is independent existing fixtures, not a linked feature; no release or content acceptance. No gameplay changes; content hold continues.

Round 285: Narrativeforge reuses the encounter ledger, beat validator and narrative C-flow model for scoped explicit witness/callback contracts. Co-participant pair inventories distinguish indexed groups (including echoes and alternatives) from unaudited pairs; neither implies witnessed contact or absence. An unapproved reveal-beat identifier no longer bypasses the concealment check. No narrative source changes, no automatic canon or voice approval, and no global coverage or natural-route claims. Content hold continues.

Round 287: Progressionforge adds a read-only source inventory, direct named scene acquisition reference index, explicit diagnostic base-reward XP/coin budgets and same-slot equipment comparisons. Named Djinn rows and direct references are not proof of availability, and declared defeated enemies and shop rows do not establish routes or earned progression. Ordinary rewards currently multiply XP by three for each surviving party member; special Sarah rewards and Djinn-bonus rewards remain outside the modeled steps. No gameplay changes, new equipment, reward tuning, natural-run claims or content freeze release. Saveforge and full integration/regression/native verification remain outstanding.

Round 289: add a bounded SDK/collision host regression sweep with explicit collection, JUnit receipts, skips/timeouts, clean frozen source identity and external logs. A partial scope or incomplete receipt cannot certify the suite. Worldforge resolves the existing CI-pinned stock commit locally before legacy branch names. This is infrastructure only; no content freeze release, native Ashfall verification or remote merge.

Round 291: optimize Hallbrush's learned artwork-edge cost lookup and draw-local layout candidate ranking; skip non-improvable zero-cost patches without changing search thresholds. Full-size detached Mercury comparison at fixed seed/hash seed preserves selected source cells, backoff levels, quality statistics and PNG bytes; measured drawing speed improves, cold model construction remains expensive. The previous incomplete map shard now passes all 27 cases (25 original, two new). Other map shard receipts are from R289, not a new complete committed-source sweep. No playable content, Claude-owned resources, native acceptance or content freeze release.

Round 292: first detached integrated flat-settlement benchmark rejected. Townforge now optionally reserves reviewed landscaping lots before architectural placement; actual Assetforge outdoor operations are emitted in the resulting Map Factory spec. Initial after-the-fact furnishing fit zero of three requested palms in the residential zone. The replacement 36x32 fixture places three reviewed outdoor props and has connected static entrance/actor/public-space anchors, but its shoreline, interior occupancy and isolated walkable pockets fail or require review. Forge QA now reads terrain/texture water tags, and strict settlement islands require review. An opt-in interior solid-cell occupancy metric excludes perimeter infrastructure. The detached editor bridge registered and encoded nine map-local resources with exact grid and image parity; Ashcol retains 48 static candidates. No native ROM, elevation-perimeter integration, reciprocal world routes, furnished interiors or visual acceptance. Content freeze and Claude ownership protections continue.

Round 293: opt-in clustered Townforge scoring and shared Assetforge entrance/actor/interaction-anchor clearance repair two actual clustered benchmark furnishing failures. Map Factory adds explicit flat-only directional shoreline donor placement on existing blocked water cells, retaining collision and shape records; Forge QA validates surviving directional provenance and keeps visual review open. Strict settlement pocket review includes every potentially walkable disconnected cell and groups by bidirectional movement. Same stricter re-audit of R292 and R293 reveals increased pockets (9/37 cells to 12/51), only 30 of 127 abrupt water edges receive a directional donor, interior solid coverage .115 to .125 against unchanged .20 threshold. R293 fixture is rejected, including sparse composition and unsuitable repeated cliff strip. No native build, editor registration, elevation-perimeter integration, actual pocket repairs or content freeze release. Keep all existing approvals and protected ownership intact.

Round 294: optional flat organic connected-block planning, explicit district donor diversity minima, bounded ordered seed retry, and Forge QA exact prefab/non-prefab isolated-cell provenance and door-backed diversity verification. No automatic roof collision exemption. R293's 51 isolated cells all belonged to prefab placements; R294 seed 300 meets six distinct donors and all required static routes with 48 unresolved prefab-owned cells, zero isolated non-prefab cells. Interior occupancy remains .137 vs .20 target; 97 abrupt water edges remain. Benchmark rejected. Focused five tests pass; hardened run has passing printed summary but wrapper timeout, broader compatibility incomplete. No native build, author approval, gameplay change or content freeze release.

Round 295: author prioritizes bringing the six new SDK capabilities to the same maturity as the original tools before continuing content. Visualforge adds opaque, aligned, reference-relative exact tile repetition and low-variety window review with heatmap and pinned image inputs; Forge Director adds opt-in full_sdk coverage requiring the five newer audit adapters as well as existing review kinds and deferred gate declarations. Retain the content freeze, no new game maps, no relaxed visual/collision gates, no Claude-owned source changes. Next concentrate on Environmentforge landscape contracts, Director live orchestration, then advanced Narrativeforge, Progressionforge and Saveforge integration; return to settlement and dungeon demonstrations only after substantive new-tool work. Reference metrics are diagnostic, not author acceptance or semantic art assessment.

Round 296: prioritize advanced Environmentforge generation under the author-directed SDK hold. Landscape recipes use reviewed outdoor donors, explicit focal regions and surfaces, bounded deterministic retries and minimum distinct donor fingerprints. Require preserved entry-reachable ground minus only intended solid footprints, exact shape/ground artwork preservation, and no unrelated upper artwork changes. Keep failed attempts and original terrain/shoreline/architecture review findings. Detached generation does not establish native placement, ecological coherence or author visual approval; no production installation or Claude-reserved environmental edits. Continue advancing the six newer SDK tools before returning to content.

Round 297: Forge Director adds typed detached landscape, disk-map build and composition-plan generation stages. Explicit producer links bind the generated recipe, actual disk build and current preview; generated files are fingerprinted and checked for directory changes. No arbitrary commands, source installation, native or author acceptance. External artifacts must be new, and original freeze/coverage guards remain. A scoped live settlement workflow is not whole-SDK certification.

Round 298: advanced Narrativeforge adds explicit source-scoped chronological marker dependencies, required/forbidden flags at modeled setters, alternate setter anchors, one-shot checks, scoped clear detection, and authored callback actor bindings independent of witness flags. The opt-in mixed-predicate C-flow mode preserves opaque runtime predicates alongside known flag tests; do not treat it as native reachability. Lexical samples are explicitly mapped indexed participants, not automated voice or canon approval. Existing encounter coverage and protected dialogue remain unchanged. Preserve content freeze and Claude's reservations; next prioritize Progressionforge and Saveforge advanced work before resuming benchmark/content development.

Round 299: advanced Progressionforge adds opt-in ordered resource itineraries with explicit living reward recipients, source-backed ordinary shop and inventory limits, exact direct reward reference attempts, full-bag retries, owned/eligible equipment replacement, consumable expenditure, authored level windows and coin/item/equipment checkpoints. Keep raw equipment contributions and pre-victory enemy table-level differences diagnostic; no inferred natural route, actual reward flags, native combat or global balance certification. A failed stage blocks its declared dependents, and all modeled failures remain visible. Legacy schema 1 unchanged. No gameplay changes, main merge, Claude-owned changes or freeze release. Saveforge advanced native persistence remains next.

Round 303: Forge Director adds a pinned live native scenario adapter. Title-only input checks use two fresh blank cartridges and never confirm the name screen; optional existing-save diagnostics require a byte-exact trusted slot-0 save, scoped optional scenes, complete Campaignforge step receipts, native-size screenshot hashes, and matching independent live runs. Save/Continue steps must have actual two-record counter advancement and exact reload identity; Saveforge independently audits saved output. Keep raw ROM/save bytes in private temporary work, retain only hashes/PNG/metadata. Title checks are not optional-scene or save certification, and step-boundary checks do not prove continuous traversal. No trusted optional save was available at this round; no mandatory playthrough, gameplay changes, main merge, or freeze release.

Round 305: extend Environmentforge with uniquely named append-only landscape passes and optional exact-palette planning. Assetforge preflights each geometrically feasible new donor against a cumulative private copy of the real fresh composite collector/greedy packer; requires zero channel error and respects the explicit palette-row cap. Record donor refusals and retain full final resource/movement/art preservation gates; no optimal packing, fixed-disk-row support, or palette reclamation claim. R304 detached benchmark gains two complete previously reviewed palms and four small props, remains at 358 tiles/14 rows with zero color error, all 814 remaining entry-reachable cells preserved beyond six intended new footprints. Visualforge low-variety windows 62→40/780, dominant tile share .210→.204, still far from Alderwatch .077 and zero low-variety windows. The exploratory grove is not placed because native height-offset collision requires independent footprint review. Forge QA fails on 97 abrupt water edges and retains .151 interior occupancy versus .20 threshold and 48 unresolved prefab cells. No production maps, shared art, native run, main merge or freeze release. Continue solving composition, complete boundaries and genuinely varied reviewed donors before claiming a successful settlement benchmark.

Round 307: opt-in flat Townforge layered perimeter profiles reserve their full north/south thickness before placement; Map Factory copies a fingerprinted native frame with verified flat solid ground, safe upper metadata, explicit side exit trigger, and no existing reservations/solid footprints overwritten. Forge QA retains frame art/collision review and excludes the full frame from interior density metrics. The diagnostic 36x32 plan could not fit seven buildings after frame reservation; the 36x36 fixture kept all seven and four NPC anchors, with 275 solid frame cells and one exit. Environmentforge added eight reviewed placements at exact color fidelity; palette utilization is 13/14, 362/1024 tiles. Full settlement still below Alderwatch (56/780 low-variety interior windows; density 14.5%; 48 unresolved prefab-owned isolated cells; 64 Ashcol findings). No installation/native approval. Static simulator's ground height query now reads the same cell/shape/height formula directly rather than generating the unrelated diagnostic raster and eight movement reports on every step; 105 selected tests passed including legacy native-source height/route parity. R306 benchmark re-render is pixel-identical and full review completed (63 abrupt water edges). New disk build passed but independent check refuses exact-palette furnishing on fixed loaded composite rows; keep this failure open, do not relax append-only locked-resource guarantees or claim disk verification. Preserve content freeze and Claude's reservations; advance to dungeon benchmark next rather than count this as settlement certification.

Round 308: exact-palette fresh unlocked snapshot checking uses read-only canonical replay in private temporary storage and exact comparison of generated resources before encoding. Fixed palette planner refusal and locked/selective rebuild protections remain; no automatic repair for exact-palette snapshots. R307 actual disk check passes nine byte-identical generated files and eight encoded resources; earlier settlement rejection remains. Dunforge optional authored chamber furnishing contracts reuse Assetforge reviewed ground-preserving placement, reserving corridors, irregular boundaries and interaction anchors; independent architectural checks retain all topology/shortcut requirements and distinguish actual owned prop footprints from arbitrary missing floor. Two detached floors, eight reviewed crate placements, eight reachable chambers and eight links; 42-cell shortcut saving per floor; zero unintended artwork changes, ground shapes preserved, disk checks passed. Both remain visually rejected/bare, inherited Gaol initial blend makes crate artwork faint (raw versus blended source comparison preserved), eight Ashcol candidates and 64 native probes pending. 98 selected regression tests passed. No gameplay, native, main or ownership changes. Preserve freeze; R309 expand dungeon demonstration, no automatic acceptance.

Round 313: recover the verified R266 base plus every R267–312 delta before any edits. Campaignforge gains read-only paired diagnostic checkpoint review against a pinned plan, including full checkpoint states, screenshot bytes/decoded pixels, controller events and receipt parity (only host elapsed battle seconds excluded). This is an archive consistency check, not a new native run, not full SDK certification and not a substitute for Saveforge migration or native defeat/retry/full-bag coverage. Frozen production games tree remains unchanged; no main merge/push, reserved content or mandatory natural playthrough. Actual R312 archive is the positive fixture; malformed evidence remains a failure.

Round 314: Quest Factory adds opt-in named required recovery paths per declared initial case. A bounded ordered-event witness must demonstrate the specified battle defeat/victory, exact blocked item/count, assumed inventory-space recovery and exact reward event on distinct interaction edges before satisfying its named goal. This strengthens the existing static progression gate without treating modeled initial flags as native old saves. Positive R312 diagnostic contract and R279 read-only source generator check pass; impossible make-space-before-full-bag control fails even though the completion goal is reachable. No production map or source gameplay edits; native compiler/emulator kit restored and verified but build incomplete after bounded attempts. Native defeat/retry, inventory, persistence, detached shadow reconstruction and full SDK certification remain open; keep content freeze and Claude ownership protections.

Round 315: Saveforge adds source-resolved named packed inventory counts/deltas, before-flag requirements and coin deltas in same-build flash reviews. Campaignforge's existing scoped native scenario adapter can require a contract for every save/Continue pair; it binds each before flash hash and selected record counters to the exact prior file, independently checks the actual written flash through Saveforge, and retains contract observations without raw saves. Two-run parity and all prior gates remain. These new paths are verified with synthetic flash and mocked native receipts only; they do not prove live recovery, cross-build migration, or natural progression. The original offline English build resumed to completion with exact archived R263 ROM/ELF hashes. Keep production content frozen, no reserved edits or main merge.

Round 316: restored patched GS Map Editor and the detached R310–312 benchmark from actual generation and original offline build; exact archived R312 ROM/ELF and 12 native checkpoints reproduced. A native 29-Smoke-Bomb fixture proved a silent partial multi-item reward (only +1 of promised +3 while completion was set). Quest Factory now generates synchronous bounded multi-item inventory transactions, checking native stackability, preserving prior full-bag refusal, restoring all listed member inventories on any Add failure, and setting flags/receipt only after full success. Single-item path retained; batch receipt uses basic native treasure message, not recipient-specific popup; abstract progression model still does not model exact capacity. Corrected detached ROM verified twice: repeat refusal preserves 29, ordinary menu drops two, retry yields 30, no duplicate, watch and trade correct. Actual Campaignforge paired review 13 checkpoints/212 controller events/42 receipts. 44 selected tests passed; wider suite timed out. Native defeat/retry, all-slots-full, persistence/migration and full SDK certification remain pending. Production games tree and artifacts unchanged; no freeze release, main merge/push, reserved content or mandatory natural playthrough. See docs/round316-evidence/README.md.

Round 317: Campaignforge first-save baseline distinguishes a fresh zero-byte unallocated headless cartridge from invalid existing or partial flash, separately records raw observation and still requires two actual advancing records. Paired diagnostic reviewer supports schema-2 ordered battle entries/outcomes, retaining schema 1. Detached same-ROM level-35, one-HP and near-stack-cap fixture verifies defeat, native Herb recovery, retry victory, reward refusal/recovery, trade, native writes and ordinary Continue of pre/post-reward snapshots. Actual two-session 13 checkpoint/264 event/57 receipt parity; two Saveforge live flash comparisons and wrong-coin controls pass. 165 selected tests pass. Production game tree and artifacts unchanged; no full CI, all-slot-filled fixture, migration, natural balance or visual acceptance. Detached startup/linker patch is evidence only. Keep content freeze and Claude reservations; next prioritize settlement-generation integration and remaining persistence coverage. See docs/round317-evidence/README.md.

Round 318: Townforge propagates explicit stricter organic composition thresholds and composite budgets from input into the generated map; R307 recipe reproduced exactly without manual injection. Environmentforge opt-in composition selection compares all bounded seeds using pinned Visualforge reference and base raster metrics, refuses regressions/insufficient improvements or reference-limit violations, keeps candidate previews/reasons and deterministic best qualifying recipe only. R307 detached continuation: nine small reviewed objects, 56→44/780 low-variety windows, dominant .211→.207; two alternatives rejected. Tight Alderwatch reference review and unchanged .20 interior density target still unverified (.154 actual); do not mistake incremental diagnostic gate for visual acceptance. Exact Map Factory replay, detached registration and GS Map Editor no-op roundtrip pass; actual Ashcol 73 findings (64 retained, nine exact new prop bases), no waivers, native verification outstanding. 86 selected tests pass; no production edits, main merge, push or freeze release. See docs/round318-evidence/README.md. Continue improving complete larger asset selection and actual architectural variety, not metric gaming.
