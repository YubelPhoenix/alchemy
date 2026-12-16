# R484 — original settlement-wide upgraded-tool audit

Base `0eee10490fa6fcd86abc83a3bc472eeb7ec362b9`; production `games` tree `06187947726a966f5692f00a74bfba354ae1b5e0`. Author interrupted the planned Caer Vareth repair to require a scan of every original settlement. This round is read-only on production; no repair, regeneration, public geography, shared-engine, mandatory campaign or reserved-area edits. All existing approvals, deferrals and 31 forge gates retained. No main merge/push or additional Library archive.

## Scope and findings

Map Factory registry (`mapfab.py sources`) identifies ten installed original settlement exteriors and 59 associated indoor/facility rows. Ashcol actual audit/overlay, core terrain class, and strict five-probe model from actual primary source entrance were run. All 69 loaded. Counts are candidate findings, not 1,445 confirmed defects. An ordinary edge cell is not by itself proof of off-map escape. Event edge cells are not counted as ordinary walkable cells; each requires separately verified reciprocal transition. The strict model reaches 68/68 declared exterior spawn/return anchors and all exterior event IDs or adjacent cells; no dynamic flags, actors or real scene transitions are modeled.

| Settlement | Maps | Ordinary edge | Reached from primary | Exterior Ashcol candidates | Total candidates | Lighting |
|---|---:|---:|---:|---:|---:|---|
| Alderwatch | 8 | 0 | 0 | 86 | 145 | town |
| Northern Waystation | 4 | 0 | 0 | 46 | 113 | town |
| Blackmere | 6 | 2 | 2 | 42 | 177 | town |
| Mournhollow | 6 | 0 | 0 | 52 | 154 | town |
| Forsaken Parish | 6 | 14 | 14 | 115 | 172 | town |
| Veilrest | 6 | 23 | 19 | 98 | 186 | town |
| Port Veylan | 6 | 0 | 0 | 59 | 90 | town |
| Nythera | 10 | 0 | 0 | 143 | 180 | excluded |
| Eldermere | 7 | 0 | 0 | 29 | 64 | town |
| Caer Vareth | 10 | 176 | 176 | 87 | 164 | town |

## Repair triage (no acceptance promotion)

- Caer Vareth: 176/176 outer cells ordinary walkable, reachable from primary anchor. First priority; design physical perimeter without replacing the authored capital, preserve nine interior links and leave public access capped pending Claude geography coordination.
- Veilrest: 23 ordinary exterior edge cells, 19 reachable from primary; four interiors also have ordinary edge cells: family home 68, provisioner 46, kitchen 3, lodging 6. Confirm actual camera/movement before targeted barriers. Preserve existing deferred status and prior design decisions; no blanket redesign.
- Forsaken Parish: 14 reachable ordinary south-edge cells (x12–25, z31); actual public exit is an interior event strip, not a perimeter event. Preserve road approach and terrace/house transitions; verify native exit routing before edits.
- Blackmere: two reachable ordinary south-edge cells flank the legitimate two-cell event opening (13,23 and 16,23). Prior author approval preserved; only confirm and repair this potential boundary defect if required.
- Northern Waystation and Nythera: read-only. Waystation 46 exterior candidates; Nythera 143 exterior candidates, meeting house and four facility rows have ordinary edge cells; route observations recorded for a Claude handoff in this report. Never edit reserved environment/collision or maritime coastline without coordination.
- Alderwatch, Mournhollow, Port Veylan, Eldermere: no ordinary exterior edge cells. That is not native/visual clearance. Existing Eldermere R480 native eight-direction perimeter evidence remains separate.

## Actual upgraded-tool coverage

- Map Factory registry and native source loader; Ashcol audit 69/69 with 759 probable and 686 heuristic candidates. Actual Ashcol source/overlay rendered for all ten exteriors; strict `sim.reach` model on all ten from source entrance arrays. Source cell lists and tool reports indexed by row.
- Graphics map_quality: actual global donor-aware scan for the 69 registered rows, 0 definite load/encoding/animation-resource errors; 7 heuristic candidates (Alderwatch item shop 2, Parish shelter 2, Eldermere 3). Visual semantic review remains open.
- Visualforge: actual spatial review on all ten source renders, Alderwatch reference, exploratory R405 relative +0.10 thresholds; five unverified: Waystation, Parish, Veilrest, Eldermere, Caer Vareth. No artistic judgment or acceptance.
- Lightingforge coverage: nine ordinary exteriors in source day/night policy; Nythera excluded intentionally. Environmentforge actual animation/blend flow for all 69: no parser/flow exceptions, 42 maps with tile channels. This does not certify effects, lighting transitions, fog, blend ownership or native animation appearance.
- Townforge: read-only Plan.layout historical inputs for Eldermere and Caer Vareth successfully replayed. These are historical specs, not installed map validation. Do not regenerate them over authored work. Forge QA actual disk/spec checks on Veylan and five associated interiors: five interiors pass static spec checks; Veylan fails incomplete_buildings (house_dome at [1,21], two cells lost). Review actual art and intended edits before correction; protect reserved geography.
- Alderwatch-specific actual doorway/NPC tools: seven static reciprocal-door plans, 24/24 actors have static approach candidates; no fresh native run. Other settlements need native doorway/NPC and quest-route verification. No blanket claims regarding quests, dynamic actors, lighting/atmosphere effects or artistic acceptance. Uninstalled candidate towns excluded until installed; no full native pass this round. No new quest/battle/music/engine work, no unrelated forges run.

## Evidence and next

Raw row JSON, source/overlay PNG, source-derived reach results, graphics/Visualforge/Environmentforge/Lightingforge outputs, Veylan Forge QA and historical Townforge receipts are retained in `docs/round484-evidence/`. `audit-summary.json` is the index. Original scan scripts and registry capture are under `scripts/` (as executed with current container paths; change paths for a different workspace). Source/overlay images are not native screenshots. Next Round485: target Caer Vareth perimeter art/collision, native cardinal/diagonal contact and all nine reciprocal door regressions; follow with Veilrest/Parish/Blackmere evidence-led repairs in rotation, respecting ownership and author approval. No natural mandatory run by GPT.
