# Ashfall local development kit (Claude batch 4)
Imported from `Ashfall-Runner-and-Generator-Fixes 3.zip`, based on Pass 245. The quest and scene examples and their older patches are disposable test fixtures, not campaign updates; never apply stale example patches to the live tree. Regenerate plans against the actual target checkout. Original README evidence is historical and not necessarily current.

Run generator tests with `ASHFALL_TREE="$PWD" python -m pytest -q tools/ashfall_devkit/{quest,scene}/test_*.py` from the repository root. Runner uses the `--rom`, `--elf`, `--appimage`, `--base-save`, `--out` paths explicitly; the original save fixture is in the recovery package, not source history. The upstream default isolated network mode requires permission to create a network namespace. In environments where this is unavailable, `ASHFALL_SINGLE_SESSION=1` opts in to one sequential local session with GDB on port 2345. Never run multiple sessions or reuse a port in that mode. The Xian scenarios are diagnostic screenshot checks, not whole quest tests. Neither uses memory writes during the steps. Do not equate diagnostic initial conditions with a natural campaign run.

Current limitations: quest generator rejects conditional multi-row NPC triggers, Mind Read and battle steps; scene generator reuses source map art and has no original geometry generation; audit generated music and native overlay growth before campaign integration. Full dialogue exit, natural starts, and runtime resource profiling remain open. No example content has been added to the campaign.


## Collision, reachability and traversal tools
`tools/qa/collision/` extends the map viewer (`tools/qa/map_graphics`) and this runner: visual collision editor (`ashcol.py serve`), artwork-vs-collision audit, native reachability graph, mGBA traversal tester that reads live actor coordinates, native textbox previewer and the permanent acceptance gate (`ashcol.py accept`). See `tools/qa/collision/README.md`.

## Round 268 toolchain hardening (opt-in settlement contracts)

Map Factory and `forge_qa.py` now accept `settlement_review` on an exterior spec. Declare the main arrival `entry_id`, the complete `edge_exits` list of `{ "cell": [x,y], "id": trigger }`, and optional review thresholds `max_open_square`, `min_occupied_share`, `max_aligned_fronts`. The terrain audit starts at that arrival only, requires every return and NPC anchor to be connected, and refuses non-wall perimeter cells not declared as exits. The stricter perimeter rule is for enclosed settlements, not oceans or intended state-gated dungeons. The composition metrics use ground behavior (wall versus non-wall), not sprite coverage; warnings require visual review and do not establish acceptance. Existing specs without this contract keep their Map Factory behavior. `forge_qa` exposes the detailed failures.

Assetforge validates footprint dimensions, distinct blocked/overhead cells and bounds before furnishing. For a manually reviewed native prop, `reviewed_art` is an optional exact list of `[layer, dx, dy]` visible upper-layer cells, with `source`, `origin`, and full blocked/overhead footprint. The check detects drift in the declared upper-layer coverage and native collision; it does not automatically identify or approve complete objects, or detect all visual contamination within a cell. Review the donor image before declaring it.

Campaignforge evidence registration treats standalone existing saves as unproven lineage, and rechecks archived live chain segment reports, build/scenario identities and reported save hash handoffs. Resumes need independent checkpoint-lineage review. It does not mark assignments complete or certify natural author playthroughs.

GS Map Editor opt-in raw block preservation patch and exact detached compiler round-trip are in `docs/round268-toolchain/`. This patch is a candidate for the existing external editor adapter, not an installed upstream release.

## Round 271 unified static review

`python tools/ashfall_devkit/forge_review.py MANIFEST --out /tmp/forge-review.json --timeout 45`
executes fixed, typed adapters to the actual existing Map Factory/Forge QA,
Quest Factory solver, Eventforge, Battleforge allocation, Worldforge site review,
and Ashcol audit. Example: `docs/round271-toolchain/review-suite.json` (its
external detached capital build must exist; rebuild it from the R267 recipe if
needed, never substitute the installed capital). Paths are relative to the
checkout or absolute; quest floor paths are relative to the puzzle plan.

Each named check retains command, output, exit code, result and explicit scope.
Missing resources, timeouts, parse errors and unresolved collision candidates
remain unverified. Battleforge allocation problems fail even when its CLI exits
zero. Map checks run both recipe QA and the actual disk check; disk damage,
reachability failures, manual edits and composition review cannot be silently
promoted by a structural-only pass. The report retains explicit input hashes,
Git HEAD/diff/dirty identities, and changed-input checks. It is not a hermetic
build attestation (ignored environment/tool dependencies are not fingerprinted).

Exit 0 = full declared six-kind static sample suite passed; 1 = at least one
reported failure; 2 = incomplete/unverified without a reported failure. A suite
of independent samples is NOT an integrated feature proof. A successful static
check has limited scope. Townforge/Dunforge/Assetforge generation provenance,
editor resource registration, live Campaignforge/Ashcol evidence, reciprocal
scene links, native gameplay and human visual approval remain independent and
must not be inferred from this report. Native and author acceptance are never
set to passed by this command. No source installation occurs.

`forge_qa.py --built DIR` now reports missing builds as unverified, propagates
full Map Factory failure rather than structural errors only, and reports a
puzzle checked with its gate artificially open as unverified. Composition
review thresholds are likewise unverified, not clean passes. `--maps-only`
explicitly excludes the legacy global flag ownership audit; it does not waive
flag checks. Callers must handle exit 2 as incomplete.

## Round 280 Battleforge source tactical review

`python tools/ashfall_devkit/battleforge/battleforge.py tactical-audit` resolves
source ability aliases against the current ability table for every enemy slot,
reads the actual three native selection-weight rows, and reports nominal PP
request budgets, distinct actions and candidate zero-PP pressure slots.
`... battleforge.py tactics docs/round280-evidence/Warden-Contract.json` checks
an explicit source-bound ability list, optional proposed HP bands covering
1..100 without gaps or overlaps, and non-item zero-cost damaging fallbacks.
Party comparisons use the existing plain-attack estimate and report the modeled
net damage after regeneration; stalled attrition has no finite estimate.
Fixture stat substitutions are hypothetical, not an item/equipment calculator.
The contract is a review-only design, not an AI compiler or runtime change.
The eight-pick budget assumes nominal ordered picks and starting-full PP;
actual target eligibility, status, item replacement, re-picks, overrides and
battle turn execution are not simulated. A candidate fallback is not proof
that native AI selects it. Native status stays unverified. Historical diagnostic
party fixtures do not establish natural balance. The optional `contract` field
on a `battle` Forge Review entry adds this check without replacing allocation.

### Forge Director (toolchain hold)

`python tools/ashfall_devkit/forge_director.py docs/round283-evidence/Director-Manifest.json --out /tmp/director-review.json --timeout 45`

Director orchestrates the existing `forge_review` adapters with a strict typed
DAG. A check has an ID, `depends_on` and a typed `check` (same fields as Forge
Review except the ID). A deferred gate has an ID, dependencies and a `gate`
(`editor_registration`, `native`, `visual` or `author`). Cycles, missing
prerequisites, duplicate gates and arbitrary command/receipt fields are refused.
Failed or unverified parents block dependent stages; independent branches still
run. Reports must be new files outside the checkout. The content-hold baseline
is the exact R267 `games/` tree; a dirty checkout or changed game tree blocks
execution. Source and adapter-declared input identities are rechecked throughout
execution. This does not discover all transitive resource dependencies or verify
semantic linkage between different fixtures. An adapter failure remains visible;
there is currently no successful full-pipeline exit because live editor/native,
visual review and author acceptance gates are not implemented. Exit 1 = failed,
2 = unverified. The demonstration uses the earlier detached R267 map build at
`/tmp/r267-final/map`; restore that fixture or rebuild it with the original
R267 recipe before running elsewhere. The sample checks are independent existing
features, not a single playable region or natural campaign route.

## Round 284 Visualforge — pinned visual contracts

`python tools/ashfall_devkit/visualforge.py MANIFEST --out /tmp/visual-review.json [--diff-dir /tmp/new-diff-directory]` compares single-frame PNGs at their original dimensions. Schema 1 requires `name` and `comparisons`, with optional `texture_reviews`; at least one check is required. Each comparison has a unique `id`, `kind` (`map_render`, `native_frame`, or `synthetic_frame`), an explicit aligned `context`, `baseline` and `candidate` objects containing `path` (relative to the manifest or absolute) and exact file `sha256`, and `limits` (`max_changed_pixels`, `max_channel_delta`). Optional `regions` contain `id`, `rect` (`x,y,width,height`) and independent `limits`. Required protected areas can fail even when the global comparison passes. Decoded RGB native frame hashing is shared with Campaignforge; native frames must be opaque 240x160, while map renders retain alpha. File hashes pin the supplied evidence separately from decoded hashes. Changed-pixel bounds are half-open pixel coordinates. Optional diff PNGs are white where any decoded channel changed, black elsewhere. No scaling, alignment inference, ignored regions or masks that can conceal changed artwork are provided.

Texture reviews require `id`, `kind`, pinned `image`, `rect`, `tile_size`, and an authored `max_dominant_share` and/or `max_seam_share` threshold to receive a bounded static pass. Identical tile signatures and aligned edge jumps relative to interior contrast are heuristics, not semantic judgments; legitimate texture repetition and architectural edges can trigger review. A low seam count does not establish attractive terrain or adequate variation. This complements Map Factory's source-donor audit, rather than replacing it. The report retains individual candidate joins and exact input file hashes. Exit 0 = bounded static pixel checks passed; 1 = explicit pixel contract failed; 2 = unverified/review required. `visual_pixels` is an optional live Forge Review/Director check using `plan`; the six required static adapters are unchanged and the Director's separate visual/native/author gates remain unimplemented. Source provenance, matched camera/lighting/frame context, actor recognition, actual layer priority and subjective quality require independent review. Historical or synthetic screenshots cannot attest native Ashfall execution. No changes to playable content.

### Environmentforge (R286)

`python tools/ashfall_devkit/environmentforge.py docs/round286-evidence/Environment-Manifest.json --out /tmp/environment-review.json`

Read-only schema-1 contracts pin a map row and label, specify ordered raw frame
sample ticks (0–600, starting at zero) and whether a visible tile animation is
expected in that sample window. The same contract can assert declared source
membership in the outdoor town/dungeon policy or exclusion from both. The
source macro default is reported separately from the actual build configuration.
The existing map renderer supplies sampled pixels and blend state. Deterministic
animation/blend control flow is walked through all waits to termination or a
repeated command state; initially paused channels are checked as well. A
zero-wait cycle, bad jump or alias is rejected, and shared tile destinations
require review. A static pass does not prove scene-level weather/fog, palette
ownership, global clock enablement, native timing or visual acceptance. Use the
optional `environment` check adapter in Forge Review/Director; native and author
approval remain separate.

### Progressionforge (Round 287)

`python tools/ashfall_devkit/progressionforge.py docs/round287-evidence/Progression-Manifest.json --out /tmp/progression.json`

Read-only source inventory of experience curves, item stats/effects, ordinary and
artifact shop stock, starting equipment definitions, enemy rewards and Djinn
slots. Direct named acquisition references are a partial index, not execution
or access proof. Explicit diagnostic budget steps model base (non-Djinn-bonus,
non-Sarah) enemy rewards at the current triple XP policy, coin cap and ordinary
purchases for a declared fixed living party. Equipment comparisons require the
same item type and both equip masks, and retain effects rather than invent a
single power score. No natural route, inventory, artifact, random drop, class,
reward-override or balance certification. Use the `progression` review adapter
with a plan in Forge Director. Deliberate negative control in round287-evidence.

## Round 289 bounded SDK regression sweep

Run from a clean toolchain checkpoint, with the frozen gameplay tree unchanged:

```
python tools/ashfall_devkit/regression_sweep.py --out /tmp/ashfall-sdk-regression --timeout 180
```

This selects every SDK and collision test file in separate deterministic shards
(the four map shards are assigned by sorted filename). `--shard NAME` can be
repeated for diagnostics; a partial run never certifies the complete sweep.
Collection and execution each have a separate timeout. Logs, JUnit XML and the
JSON report stay outside the source checkout. The report counts completed XML
cases, not progress dots, and records the exact source identity before and
after the sweep. Skipped tests, interrupted runs and collection failures leave
the scope unverified; any recorded failure/error fails it. The runner is
sequential to avoid contention and shared emulator ports. A host sweep is not
full GitHub CI, nor does a synthetic emulator test certify Ashfall gameplay.
Worldforge now attempts the same pinned stock commit used by CI before mutable
branch names, preserving the existing stock-table hash check. For offline
recovery without that commit, supply `ASHFALL_WORLDFORGE_REFERENCE` pointing to
an independently restored matching stock reference. No fetch is performed.

Round 290: pass `--fixture-tree "$PWD"` to exercise the documented current-source
scene/quest compatibility fixture instead of the unavailable historical Pass
245 checkout. The sweep records the fixture's clean Git HEAD and tree before
and after execution; this is not a reproduction of Pass 245. The collected
pytest node identities must match the JUnit module/class and case identities,
not merely the total count. Hidden `PYTEST_ADDOPTS` selection is cleared and a
mismatched `ASHFALL_ROOT` is refused. Untracked ignored data and external tool
dependencies are not a hermetic attestation.

## Round 295 — Reference-relative Visualforge and SDK coverage

Optional `composition_reviews` in the same schema-1 Visualforge manifest accept `id`, `context`, `reference` and `candidate` (each `{image: {path, sha256}, rect: [x,y,w,h]}`), `tile_size`, `window_size`, `max_window_unique`, and `limits: {dominant_share, low_variety_window_share}`. Both opaque map-render crops must be aligned to the same tile size and pixel scale; no resizing. The limits are maximum candidate-minus-reference fractions, not absolute thresholds. Counts, rates, grid sizes and every low-variety window origin are retained. The optional diff directory contains a tinted candidate crop showing the union of low-variety windows. Exact repeated rendered tiles are not semantic building/foliage recognition, and legitimate uniform terrain can be flagged; inspect authored crop selection and use independent art review. A threshold excess is `unverified`; a contract pass cannot confer artistic or native acceptance.

Forge Director accepts optional `profile: "full_sdk"`. It requires all six original review adapter kinds and all five new audit adapters, plus the four downstream gate declarations for full pipeline coverage. Missing adapters are recorded and prevent a static coverage pass; missing adapter or gate coverage blocks deferred gates. Scoped legacy workflows keep their previous behavior. The full SDK profile measures adapter coverage, not all seventeen tools' functionality or native/release readiness. It cannot certify absent live native/editor adapters.

### Environmentforge landscape generation (R296)

From the repository root, `python tools/ashfall_devkit/environmentforge.py docs/round296-evidence/Landscape-Plan.json --landscape --out /tmp/new-landscape` generates a detached Map Factory recipe and before/after static renders. The plan pins the input recipe by SHA-256, provides 1–8 section-only seeds, and defines 1–16 named clusters with explicit ground rectangle, tier, focal cell, Manhattan radius (measured from the lower middle of the donor rectangle), eligible terrain provenance names, placement count, minimum distinct reviewed donor fingerprints, and approved Assetforge prop pool. No implicit donor approvals or substitutions. A cluster's exact count and diversity are enforced during placement. Original section seeds, geometry, locked areas, entrances, residents and the previous furnishing records are retained. The final candidate must preserve the main-entry walking component minus the intended solid footprints, every ground shape, ground-only pixels, and all upper-layer pixels outside the new projected artwork. Failure records remain in the output report; failed candidates are not exported. The output must be a new directory outside `games/`. No automatic runtime registration, semantic ecosystem recognition, visual acceptance or native evidence is implied. Terrain provenance is a conservative eligibility gate, not botanical classification. Visualforge and Forge QA remain independent checks; a landscape-only static pass does not clear unrelated shoreline, density or collision findings. Preserve Claude's reserved geography and environmental runtime.

### Linked detached generation (Forge Director)

The optional `generate` stage supports `landscape` (`plan`), `map_build`
(`recipe`, `image`) and `composition_plan` (`template`, `image`). Use a direct
`depends_on` edge and `@producer:artifact` references, not paths to old builds.
A map build consumes `recipe` and `image` from the same landscape producer;
its outputs are `recipe`, `built` and `image`. A map check consumes `spec`
and `built` from that build. A composition-plan stage binds the build's `image`
into a single Visualforge composition item template whose candidate contains
only `rect`; the reference image must have an explicit SHA-256. Its output
`plan` feeds a `visual_pixels` check. The reference path is relative to the
template's directory. Existing non-generation manifests remain valid.

Run `python tools/ashfall_devkit/forge_director.py WORKFLOW.json --artifacts NEW_EXTERNAL_DIR --out NEW_REPORT.json --timeout 180`.
Artifacts and stage logs remain outside source; output folders must not exist.
Generation pass is detached/static only. Map and visual reviews are independent
consumers of the same freshly built fixture; neither can certify native play,
artistic approval or release. No arbitrary commands or source installation.

### Advanced Narrativeforge (R298)

Run `python tools/ashfall_devkit/narrativeforge.py docs/round298-evidence/Chronology-Manifest.json --out /tmp/chronology.json`.
The opt-in schema 2 retains scoped callbacks and adds a nonempty `chronology`
list and `voice_samples` list. A milestone declares `id`, indexed `encounter`,
registered persistent `flag`, exact indexed setter `anchors` (`scene:function`),
predecessor milestone IDs in `requires`, `required_flags`, `forbidden_flags`,
and boolean `one_shot`. Every selected reachable setter must establish these
true/false conditions directly; missing alternative anchors stay unverified,
extra setters or modeled clears fail, and dependencies must be acyclic. A
shared first-contact marker does not establish which alternative was witnessed.
Mixed simple-return predicates retain opaque runtime conditions instead of
discarding known flags; this is a bounded source model, not native execution.
Optional callback `speaker_bindings` map each message to approved scene:ACTOR
symbol alternatives, independently of witness flags. Unknown speakers remain
unverified. `voice_samples` explicitly map source actor tokens to indexed
participants in one indexed scene/function; unique resolved messages supply
word counts, short-line counts, exact repeats and shared three-word phrases.
These are small diagnostic samples, not voice quality or semantic judgments.
Source receipts include recursively inlined local .inc dependencies. Legacy
schema-1 plans and default C-flow behavior remain available. No global proof
of setters, clears, earned knowledge, chronology, or natural progression.

### Advanced Progressionforge (R299)

`python tools/ashfall_devkit/progressionforge.py docs/round299-evidence/Route-Manifest.json --out /tmp/route-review.json`
accepts opt-in schema 2 with the legacy `budgets`, `equipment`, plus 1–16
`routes`. Each route declares `name`, ordered `roster` (1–4 characters), `coins`,
`initial` character objects `{xp, bag}` and ordered `stages`. Bag entries are
`{item, quantity, equipped}` using source item IDs, max 15 slots and 30 per stack;
nonstackable items occupy one slot each. The model checks initial equipment
compatibility and distinct equipped types (except Psynergy items).
Stages declare `id`, earlier `requires`, `steps`, and `checkpoints`.
Supported steps: `{enemy,count,survivors}` (declared ordinary victories, no
random drops or bonus; explicitly reject Sarah override),
`{shop,item,quantity,recipient}` (ordinary stock, sufficient money and space,
atomic diagnostic purchase), `{grant:{source,line,item},expect}` (exact direct
indexed reward reference, expected `received` or `full`),
`{consume:character,item,quantity}` (declared successful consumption, only
source consumed items, no effects), `{equip:character,item}` (owned, eligible,
replacement allowed). Grant attempts use declared roster order, and a successful
reference is treated as one-time in the itinerary; a failed-full attempt does
not consume that reference. This is an authored diagnostic contract, not proof
of scene execution or of the game's actual one-shot flags. Checkpoints support
`{min_coins}`, `{character,min_level}` (optional `max_level`),
`{character,item,min_quantity}`, `{character,equipped}`. Failures are retained;
successful actions within a failed stage remain visible in its diagnostic ledger,
but dependent stages are blocked. Reports preserve before/after XP, levels,
coins, bags, raw equipment contributions and effects, and pre-victory nominal
party-minus-enemy table levels. No difficulty claim from level gaps or raw
bonuses. Native inventory operations, reward conditions, transfer/sale/discard,
class effects, actual survival and natural routes are outside this model.
Schema 1 remains available; Forge Review/Director reuse the progression adapter.

### Live pinned native boot (R302)

Forge Review/Director accepts `kind: native_boot, plan: PATH` (required by the
full SDK profile). The schema-1 plan pins `games_tree`, six file entries
`rom`, `elf`, `objcopy`, `header`, `nm`, `host` (each `path` and `sha256`), and
an ordered `frames` list of frame numbers and expected decoded RGB SHA256s.
Only use a trusted local tool kit. Two blank-cartridge sessions run without
controller input, independently of prior screenshots. The tool reconstructs
the ROM from the ELF first. A scoped pass is not provenance of a cold build,
native gameplay, native Save/Continue, migration, or author acceptance.
Native and author gates remain deferred. No game files or player saves are
modified; temporary ROM and blank saves are not evidence artifacts.

### Live scoped native scenarios (R303)

`python tools/ashfall_devkit/native_scenario.py PLAN --out NEW_EXTERNAL_DIR --report NEW_REPORT.json` or Forge Director check `{"kind":"native_scenario","plan":"..."}`. Schema 1 uses `mode`, `games_tree`, and the six pinned `files` of `native_boot`. In `title` mode, `steps` declare integer `wait` frames and expected decoded pixel `sha256`; a controller step also declares `key` and integer `hold` frames. Exactly one initial START; no A, no name confirmation. For `existing-save`, provide separate pinned `scenario` and `save` objects (`path`, `sha256`). Only explicit `existing-save` Campaignforge scenarios in scoped optional areas are supported; no patch/start/checkpoint directives, automatic battle handling, or mandatory-route scenes. Each scenario requires a unique screenshot and final explicit scene assertion; native saves require a paired conditional reload. Source, input, and native result identities are checked, and two independent live runs must agree. Raw cartridge and ROM copies are temporary. Only use trusted local plans and utilities. The latter path remains native-unverified until a trusted optional save is available. Both modes are narrow diagnostics, not general native, visual, migration, or author approval.

Round 315 adds opt-in `save_contracts` to the existing-save native scenario plan. The object maps every zero-based `native_save` step index (as a decimal string) to a Saveforge schema-1 persistence contract. For each native write, the previous exact flash hash and selected record counters must match the initial trusted cartridge or the previous write. Saveforge inspects the actual before/after flash bytes and independently checks the contract; the subsequent Continue must consume that same saved file. Both independent live runs must agree. Legacy scenarios without this field report persistence `not_evaluated`. Optional same-build Saveforge fields: `before_flags` (named boolean flags), `coin_delta` (signed integer), `item_deltas` (named signed packed-count changes), `require_items` (named absolute after counts). Item names are resolved from source and counts cover all eight serialized unit inventories, not active party or inventory capacity. Example: `{"before_flags":{"FLAG_SEPULCHER_PROOF":false},"require_flags":{"FLAG_SEPULCHER_PROOF":true},"coin_delta":40,"item_deltas":{"ITEM_SMOKE_BOMB":3}}`. This is a contract example, not a claim about a real quest reward. Cross-build reward contracts are refused; source migration and natural acceptance remain separate. Existing-save mode remains unverified on actual trusted native saves until such a fixture is supplied.

### Narrativeforge 2.0 — literary review (R383)
The existing `narrativeforge.py PLAN --out RECEIPT` continuity command remains supported. Full-catalogue literary analysis now preserves numeric anonymous messages instead of collapsing their common gettext context. The new commands are read-only and use the explicit `docs/narrative/literary-profiles.json` and `literary-scope.json` voice mappings.

```sh
python tools/ashfall_devkit/narrativeforge.py audit --event tools/ashfall_devkit/scene/plans/round371-sarah-empyror-east.json --out /tmp/literary.json
python tools/ashfall_devkit/narrativeforge.py speech --report /tmp/literary.json --out /tmp/speech.json
python tools/ashfall_devkit/narrativeforge.py voice --report /tmp/literary.json --character heart
python tools/ashfall_devkit/narrativeforge.py conversation --report /tmp/literary.json
python tools/ashfall_devkit/narrativeforge.py gate --report /tmp/literary.json --baseline /tmp/review-baseline.json --decisions /tmp/decisions.json
```

Other report filters: `repetition`, `emotion`, `exposition`, `continuity`, `timeline`, `pacing`, `payoff`, `choices`, `compare`, `dramatic`. Optional repeated `--scene FILE.c` narrows source analysis; use the same scene/event scope when comparing baselines. Decisions are a JSON list of objects with `id`, `fingerprint`, `disposition` (`intentional`, `defer`, `confirmed_defect`), and `reason`. Only intentional findings with exact current evidence are excluded from the review count. Changed evidence is reopened; stale source fingerprints and changed candidate scope fail the gate. Baseline a reviewed audit explicitly, not a blanket prose score. Full audit can be large; compress for recovery. Source-order groups and path constraints are not runtime dialogue order; unknown speakers and unmapped text require review. Existing author canon/contract, Eventforge and native checks still apply. No automatic rewriting or implied literary acceptance.

### Atmosphereforge 2 — detached authoring (R383)
Original exact emissive asset author remains `atmosphereforge.py SPEC --out DIRECTORY`. Schema-2 profiles describe authored incremental budgets, effect placements, phase policy, existing quest flags and cues, and conservative ownership. They do not register or render effects in the production game.

```sh
p=tools/ashfall_devkit/map_factory/specs/caer_vareth_atmosphere_v2.json
python tools/ashfall_devkit/atmosphereforge.py profile "$p"
python tools/ashfall_devkit/atmosphereforge.py preview "$p" --out /tmp/capital-preview
python tools/ashfall_devkit/atmosphereforge.py govern "$p" --phase 70200 --load strained
python tools/ashfall_devkit/atmosphereforge.py event-bind "$p" --event-plan tools/ashfall_devkit/scene/plans/round221-caer-vareth-square.json
python tools/ashfall_devkit/atmosphereforge.py compile "$p" --out /tmp/capital-c
```

Open `Editor.html` beside `Map.png` for local placement editing; exported JSON must pass CLI validation. `govern` supports `--flag`, `--event`, `--trigger`, `--owner`. `compile` exports detached C89 descriptor and governor headers, not runtime registration. `native-gate` checks actual exact-build native receipts (`--rom-hash`, `--elf-hash`) and required scenario coverage, never visual acceptance. No fake measured budget: the incremental work model and symbolic previews cannot certify GBA performance, sprite priority, save compatibility or art. See `docs/ashfall-round383-forge-upgrades.md` and prior R348 detached runtime blockers before integration.

### Active development regression sweep (R651)

Use `python tools/ashfall_devkit/regression_sweep.py --checkpoint FULL_VERIFIED_HEAD --fixture-tree "$PWD" --out /tmp/ashfall-sdk-active --timeout 100` on a clean verified checkout. The explicit full hash must match HEAD exactly. Source/game and fixture identity must remain stable; selected shards do not certify the full suite. Without `--checkpoint` the original historical freeze gate remains. Recover pinned Worldforge/legacy references rather than substituting modified source. See `docs/ashfall-round651-forge-initiative.md`.

### Staging QA scanner

`python tools/ashfall_devkit/narrativeforge.py qa --by-character --out qa.json`
scans the effective PO for custom dialogue contraction candidates and unverified
headcounts, exports source-bound character spines using encounter-ledger order
where available, and checks registered custom town exit pairs and bidirectional
tile approaches. Unbound speaker/chronology and roof/camera review are explicit,
not treated as successful native or author acceptance. The checker leaves
dialogue and maps unchanged. The standalone focused suite is
`PYTHONPATH=tools/ashfall_devkit python -m unittest test_ashfall_qa`.

## Before every save: `watch/checkall.py`
Looks at the game as a player sees it. `watch/` holds one check each: `scenewatch.py` (scenes, from `scenes.json`), `beforeafter.py` (every map before and after a change of art), `cutpictures.py`,
`places.py` (both world maps), `copycats.py`, `leaveearly.py` (`leaveearly.json`), `oldsaves.py`; what the author found is in `tools/qa/test_author_found.py`. The files ending in `_known.json` list
what is still to be put right; they only get shorter. A new scene goes into `scenes.json`, a new optional fight into `leaveearly.json`.
Also there: `sweep.py` plays every place we made (talks to everybody, steps on everything, examines everything, fights what it meets); `story.py` is the player it uses, and can also start a new game;
`walktest.py`, `battlepictures.py`, `musiccheck.py`, `whoknows.py` (`whoknows.json`: every line that asks who somebody is), `balance.py`.
