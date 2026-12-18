# R650 — full tracker reconciliation

Base R649 `5ba66240481192184047a3c214bff118d512ec99`. Tracker-only review: all 72 assignment records examined against recorded requirements, current checkout, retained native reports, Claude R560–561 and R563 handoff archives, the R562 Ossuary handoff, R584 lower-world handoff and later integrated evidence. Not an exhaustive fresh ROM replay or review of inaccessible Claude branches. No gameplay, ROM, terrain, or forge acceptance change. Original 456/open457 formal historical acceptance checkpoint stays; working round 650.

## Author decision

R650: no separate ship acquisition. `AshfallWorlds_Enter` already sets `FLAG_LOWER_WORLD_SHIP_OWNED` on Lower Weyard entry; R584 native arrival/Continue readback confirms. E1 obsolete acquisition requirements retired, not marked passed. Navigation, docking, independent ship state, legacy and natural route remain.

## All 72 assignments

Open requirements shown as D/N/R (development/natural/review). Met component entries are precise scoped credits, not full assignment acceptance. Unchanged rows still retain all earlier met requirements and open findings. No owner changes.

| Assignment | Owner | Development | Release | Open D/N/R before → after | Active native failures before → after |
|---|---|---|---|---|---|
| alderwatch | GPT | complete | pending | 0/1/1 → 0/1/1 | 0 → 0 |
| blackmere | GPT | complete | pending | 0/1/1 → 0/1/1 | 7 → 7 |
| waystation | Claude | active | pending | 1/1/1 → 1/1/1 | 1 → 0 |
| mournhollow | GPT | active | pending | 1/1/1 → 1/1/1 | 8 → 8 |
| parish | GPT | deferred | pending | 0/0/0 → 0/0/0 | 6 → 4 |
| veilrest | GPT | deferred | pending | 0/0/0 → 0/0/0 | 13 → 13 |
| survey | GPT | active | pending | 1/1/1 → 1/1/1 | 6 → 4 |
| gaol | GPT | active | pending | 1/1/1 → 1/1/1 | 24 → 24 |
| ossuary | Claude | active | pending | 1/1/1 → 1/1/1 | 8 → 8 |
| aqueduct | Claude | active | pending | 1/1/1 → 1/1/1 | 2 → 2 |
| observatory | GPT | active | pending | 1/1/1 → 1/1/1 | 0 → 0 |
| hollow-roots | Claude | active | pending | 1/1/1 → 1/1/1 | 0 → 0 |
| forbidden-sanctum | GPT | active | pending | 1/1/1 → 1/1/1 | 0 → 0 |
| aja | GPT | active | pending | 4/1/2 → 4/1/2 | 0 → 0 |
| ash-jenna | GPT | active | pending | 4/1/2 → 5/1/2 | 3 → 3 |
| kegare | GPT | active | pending | 3/1/1 → 3/1/1 | 5 → 5 |
| sarah | GPT | active | pending | 1/1/2 → 1/1/2 | 4 → 4 |
| heart | GPT | active | pending | 2/1/3 → 2/1/3 | 9 → 9 |
| mystery | GPT | active | pending | 2/2/1 → 2/2/1 | 9 → 9 |
| vale | Author | active | pending | 0/1/1 → 0/1/1 | 22 → 22 |
| sol | Author | complete | accepted | 0/0/0 → 0/0/0 | 0 → 0 |
| vault | Author | complete | accepted | 0/0/0 → 0/0/0 | 0 → 0 |
| goma | Author | active | pending | 0/1/1 → 0/1/1 | 14 → 14 |
| bilibin | Author | complete | pending | 0/1/1 → 0/1/1 | 6 → 6 |
| tret | Author | active | pending | 1/1/1 → 1/1/1 | 1 → 1 |
| mercury | Author | active | pending | 1/1/1 → 1/1/1 | 2 → 2 |
| mogall | Author | active | pending | 0/1/1 → 0/1/1 | 0 → 0 |
| fuchin | Author | active | pending | 0/1/1 → 0/1/1 | 2 → 2 |
| altin | Author | active | pending | 1/1/1 → 1/1/1 | 3 → 3 |
| lamakan | Author | active | pending | 0/1/1 → 0/1/1 | 3 → 3 |
| kalay | Author | active | pending | 0/1/1 → 0/1/1 | 2 → 2 |
| tolbi | Author | active | pending | 0/1/1 → 0/1/1 | 2 → 2 |
| altmiller | Author | complete | pending | 0/1/1 → 0/1/1 | 9 → 9 |
| babi | Author | complete | pending | 0/1/1 → 0/1/1 | 6 → 6 |
| gondowan | Author | active | pending | 1/1/1 → 1/1/1 | 0 → 0 |
| lalivero | Author | active | pending | 0/1/1 → 0/1/1 | 0 → 0 |
| venus | Author | active | pending | 0/1/1 → 0/1/1 | 0 → 0 |
| ending | Author | deferred | pending | 0/0/0 → 0/0/0 | 0 → 0 |
| formations | GPT | active | pending | 1/1/0 → 1/1/0 | 8 → 8 |
| gear | GPT | active | pending | 1/1/0 → 1/1/0 | 5 → 5 |
| abilities | GPT | active | pending | 1/1/0 → 1/1/0 | 0 → 0 |
| architecture | GPT | active | pending | 5/0/0 → 5/0/0 | 3 → 3 |
| music | GPT | deferred | pending | 0/0/0 → 0/0/0 | 0 → 0 |
| sprites | GPT | active | pending | 1/2/0 → 1/2/0 | 3 → 3 |
| dialogue | GPT | active | pending | 10/1/0 → 10/1/0 | 6 → 6 |
| native | GPT | active | pending | 18/0/0 → 18/0/0 | 73 → 73 |
| integration | Claude | complete | pending | 0/0/1 → 0/0/1 | 0 → 0 |
| continuity | GPT | active | pending | 9/1/0 → 9/1/0 | 3 → 3 |
| tracker | GPT | active | pending | 1/0/0 → 1/0/0 | 19 → 19 |
| rift | GPT | active | pending | 1/1/1 → 1/1/1 | 21 → 21 |
| wraith | GPT | active | pending | 1/1/0 → 1/1/0 | 5 → 5 |
| side-areas | GPT | active | pending | 1/1/0 → 1/1/0 | 1 → 1 |
| map-editor | GPT | active | pending | 2/0/0 → 2/0/0 | 0 → 0 |
| legacy-audit | GPT | active | pending | 1/0/0 → 1/0/0 | 0 → 0 |
| release | Author | deferred | pending | 0/0/0 → 0/0/0 | 0 → 0 |
| maritime-e1 | GPT | complete | pending | 1/1/0 → 0/1/0 | 6 → 4 |
| maritime-e2 | GPT | active | pending | 1/2/0 → 1/2/0 | 2 → 2 |
| maritime-e3 | GPT | active | pending | 2/2/1 → 2/2/1 | 1 → 1 |
| maritime-e4 | Claude | active | pending | 2/2/1 → 2/2/1 | 0 → 0 |
| maritime-e5 | Claude | active | pending | 2/1/0 → 2/1/0 | 0 → 0 |
| maritime-e6 | Claude | active | pending | 1/1/1 → 1/1/1 | 0 → 0 |
| maritime-e7 | GPT | deferred | pending | 0/0/0 → 0/0/0 | 0 → 0 |
| nythera | Claude | active | pending | 2/1/1 → 2/1/1 | 0 → 0 |
| imported-enemies | Claude | active | pending | 1/1/1 → 1/1/1 | 0 → 0 |
| eldermere | GPT | active | pending | 2/1/1 → 2/1/1 | 1 → 1 |
| caer-vareth | GPT | active | pending | 4/1/1 → 4/1/1 | 2 → 2 |
| dunrath-citadel | GPT | active | pending | 2/1/1 → 2/1/1 | 0 → 0 |
| hollow-crown | GPT | active | pending | 2/1/1 → 2/1/1 | 0 → 0 |
| sepulcher-of-kings | GPT | active | pending | 2/1/1 → 2/1/1 | 0 → 0 |
| spectator-duel | GPT | active | pending | 2/0/1 → 2/0/1 | 0 → 0 |
| atmosphereforge | GPT | active | pending | 26/1/1 → 26/1/1 | 2 → 2 |
| another-vale | GPT | active | pending | 8/1/1 → 7/1/1 | 0 → 0 |

## Credited scoped components

- **waystation**: Claude raised-shelf redesign, stairs and blocked-position rescue installed; refuge/storehouse/home gate round trips verified on combined R562 ROM. (`waystation-r650-claude-terrace`). Evidence: docs/round562-evidence/townforge-world/summary.json, docs/round562-evidence/townforge-world/waystation-home-roundtrip.json, docs/round562-evidence/townforge-world/waystation-refuge-roundtrip.json, docs/round562-evidence/townforge-world/waystation-storehouse-roundtrip.json
- **mournhollow**: Tam account, family reunion and medicine/conditional drawing and father-grave callbacks installed; five R609 native seeded routes, repeat and Continue pass. (`mournhollow-r650-reunion`). Evidence: docs/ashfall-round609-mournhollow-reunion.md
- **survey**: Survey Golem actual defeat cleanup, level-30 victory, full-bag refusal, freed-slot retry, exact coin/XP reward and duplicate prevention/Continue native verified R483. (`survey-r650-golem-reward`). Evidence: docs/ashfall-round483-survey-reward.md
- **gaol**: Installed detention floor battle, rescue, escort, reward, repeat, reciprocal stairs and Continue; R497 native ground-layer lock/drain walkovers and 18 cardinal desk contacts pass. (`gaol-r650-detention-route`). Evidence: docs/ashfall-round495-gaol-combat.md, docs/ashfall-round497-gaol-priority.md
- **ossuary**: Author-approved darker, Claude-built two-room architecture and private palette installed; both tomb Reveal routes and the revised Vigil Ring claim, repeat prevention and Continue native-tested on R562. (`ossuary-r650-claude-rebuild`). Evidence: docs/ashfall-round562-claude-coordination.md, docs/ashfall-round563-reconciliation.md
- **aqueduct**: Claude gallery redesign integrated; western waterfall native diagnostic passed on R562 combined build. (`aqueduct-r650-claude-waterfall`). Evidence: docs/round562-evidence/townforge-world/aqueduct-redesign-waterfall-west.json, docs/round562-evidence/townforge-world/summary.json
- **aqueduct**: Claude Cistern Beast installed, with native eight-turn rhythm, Psynergy Bind, PP depletion, connected escape/rematch, defeat/reload/rematch, reward and Save/Continue diagnostic passes. (`aqueduct-r650-cistern-guardian`). Evidence: docs/round562-evidence/cistern-rhythm/summary.json
- **observatory**: R474 collimator, twin drive, powered conduit, upper chart, state strips and earned/locked native routes installed; original summit, chest and Continue preserved. (`observatory-r650-optical-state`). Evidence: docs/ashfall-round474-observatory-furnishing.md
- **hollow-roots**: Claude floor-two Frost crossing bank/perimeter corrections installed; R562 native floor-two to floor-three transition passed. (`hollow-roots-r650-claude-floor2`). Evidence: docs/round562-evidence/townforge-world/hollow-roots-floor2-to-3.json
- **aja**: R559 mandatory Kalay confrontation installed and native tested: first/recall, tactical victory, ticket handover and Save/Continue; defensive defeat leaves flags clear. (`aja-r650-kalay-fight`). Evidence: docs/ashfall-round559-aja-kalay.md
- **aja**: R562 mandatory post-Venus downfall scene installed; native seeded new/legacy branches reach original farewell, one Black Orb, movement and Continue. Physical seal/grave and visual staging still open. (`aja-r650-downfall-route`). Evidence: docs/ashfall-round562-aja-downfall.md
- **ash-jenna**: R558 compulsory Bilibin Cave fight installed; native level-8 tactical victory, level-10/11 attack victory, legacy and defeat routing, village callback and Continue. (`ash-jenna-r650-cave-gate`). Evidence: docs/ashfall-round558-ash-bilibin.md
- **ash-jenna**: R598 author-approved mandatory Suhalla confrontation and medicine consequence installed, with fresh, legacy, defeat and retry seeded native passes. (`ash-jenna-r650-suhalla-gate`). Evidence: docs/ashfall-round598-suhalla-confrontation.md
- **ash-jenna**: R581 native TLA leap cells and R582 corrected facing dispatcher installed; reproduced-angle 42 airborne samples select correct rear cell, native return preserved. Full angles and author review remain. (`ash-jenna-r650-leap-facing`). Evidence: docs/ashfall-round581-ash-jenna-native-leap.md, docs/ashfall-round582-ash-jenna-facing.md
- **kegare**: R648 separate Mogall victory flag and legacy/Altin/Lalivero knowledge branches; actual Mogall victory and Save/Continue plus seeded legacy branches verified. (`kegare-r650-earned-continuity`). Evidence: docs/ashfall-round648-kegare-continuity.md
- **kegare**: R556 Mogall and R560 Altin compulsory fights installed; actual diagnostic victory, defeat, legacy skip, ordinary exit and Continue passes, including Mogall retry and Altin tactical challenge. Natural balance and broader staging remain. (`kegare-r650-early-battles`). Evidence: docs/ashfall-round556-kegare-mogall.md, docs/ashfall-round560-kegare-altin.md
- **sarah**: R528 Sarah Vault victory relocated off railing and staged departure; actual victory/150 coins, refusal, defeat and native Continue verified. (`sarah-r650-vault-staging`). Evidence: docs/ashfall-round528-sarah-victory.md
- **heart**: R561 compulsory Gondowan Heart fight and merged guard dispatch installed; actual seeded level-21 victories, both guard decisions, reward, world departure and native Continue pass; underlevel defeat and legacy skip verified. (`heart-r650-gondowan-fight`). Evidence: docs/ashfall-round561-heart-gondowan.md
- **native**: Claude 33-file forge integration R546: linked +3416 bytes northroad headroom, 44 equivalent seeded arrivals and six paired 600-frame night effect tests; R563 subsequent integrated fixes and R606 focused Eventforge/Worldforge/Battleforge suite receipts. Not whole-SDK certification. (`native-r650-claude-forges`). Evidence: docs/round546-evidence/summary.json, docs/ashfall-round563-reconciliation.md, docs/ashfall-round606-forge-regression.md
- **rift**: R471 installed western Vale memory fragment and earned return bridge; native both-direction crossing, closed controls and Save/Continue pass. (`rift-r650-western-return`). Evidence: docs/ashfall-round471-rift-west-return.md
- **side-areas**: R538 keyed Lunpa eastern passage transition repaired; eight exact-build seeded native route and visibility controls pass. Full rescue and Catch route still open. (`side-areas-r650-lunpa-threshold`). Evidence: docs/ashfall-round538-lunpa-display.md
- **maritime-e1**: Lower Weyard arrival grants its separate ship immediately; existing native arrival and Continue confirm lower ownership while surface flags remain independent. (`maritime-e1-r650-immediate-ship`). Evidence: games/tbs/src/field/ashfall_worlds.c, docs/ashfall-round584-lower-world-integration.md, docs/round584-evidence/native-report.json
- **maritime-e2**: Lower-world origin-aware ordinary defeat recovery to recorded shore or Veylan berth and surface isolation verified in R613, with two native cold Continue cases and synthetic stale-save fallback. (`maritime-e2-r650-below-defeat`). Evidence: docs/ashfall-round613-lower-world-recovery.md
- **maritime-e3**: R589 actual Port Veylan inn threshold correction, both warehouse leaves, five registered building return routes and Jezera Vial/full-bag/repeat/Continue pass. (`maritime-e3-r650-veylan-threshold`). Evidence: docs/ashfall-round589-veylan-threshold.md
- **maritime-e4**: Claude Lower Weyard terrain, six landmasses, Sunless Sea/abyss, reciprocal stair and six Varethian registered accesses installed; Claude reported all six entries/returns and 13-point voyage; independent R584 stair/Continue and R617 conservative geography checked. Not natural or final regional art acceptance. (`maritime-e4-r650-claude-world`). Evidence: docs/round584-evidence/Claude-handoff.md, docs/ashfall-round584-lower-world-integration.md, docs/ashfall-round617-lower-weyard-geography.md, games/tbs/src/scene/lower_world.c
- **maritime-e5**: Claude Namaris landmass is installed in Lower Weyard; landing intentionally disabled until Varethia complete. This credits placement of the existing below-world terrain, not final local access or gameplay. (`maritime-e5-r650-claude-landmass`). Evidence: docs/round584-evidence/Claude-handoff.md, docs/ashfall-round617-lower-weyard-geography.md
- **maritime-e6**: Claude installed two-bank Lower Weyard map and native R-map; R617 decoded all 4,128,768 samples and verified conservative reachable Varethian returns. Remaining imported-art and generalized landing review open. (`maritime-e6-r650-claude-map`). Evidence: docs/round584-evidence/Claude-handoff.md, docs/ashfall-round617-lower-weyard-geography.md
- **nythera**: Claude Nythera five stairs, both bridges, five building doors and facility reciprocal entrance tested in 18 R562 diagnostic routes; cave entrance patch installed and native checked. (`nythera-r650-claude-stairs`). Evidence: docs/round562-evidence/nythera-traversal/results.json, docs/round562-evidence/nythera-cave/facility.json
- **nythera**: Claude corrected cloak reveal and approved 12-string story patch integrated R604; seeded receiver/village/Lalivero, reveal cleanup and Continue diagnostics pass. (`nythera-r650-claude-jezera`). Evidence: docs/ashfall-round604-jezera-integration.md
- **eldermere**: Claude Eldermere land rebuild and forge integration R563, six registered doors and synthetic old-position migration; Claude Eventforge named/sealed motion refinements integrated and independently native-verified R595. (`eldermere-r650-claude-land-motion`). Evidence: docs/ashfall-round563-reconciliation.md, docs/ashfall-round595-eventforge-reconciliation.md
- **eldermere**: R588 repaired author-reported centered shop threshold and teleport, native six door returns; named/sealed branch persistence and repeat pass. (`eldermere-r650-door-motion`). Evidence: docs/ashfall-round588-eldermere-defects.md
- **caer-vareth**: R621 proof-to-court and R649 post-verdict mother testimony, NPC relocation and persistent named/sealed consequences passed native connected diagnostic routes. (`caer-vareth-r650-civilian-consequence`). Evidence: docs/ashfall-round621-varethia-connected.md, docs/ashfall-round649-caer-testimony.md
- **dunrath-citadel**: R620 connected Force rescue, world-aware departure independent of surface dusk, Move annex, three-floor records and reward, Save/Continue and reciprocal lower gate native verified. (`dunrath-citadel-r650-underground-rescue`). Evidence: docs/ashfall-round620-dunrath-below.md
- **hollow-crown**: R596 actual reciprocal lower entrance/exit and corrected visible southern corridor; both sides of F1/F2 threshold passed native diagnostic. (`hollow-crown-r650-lower-threshold`). Evidence: docs/ashfall-round596-dungeon-entrances.md
- **sepulcher-of-kings**: R622 eastern wing, R623 paired Move sockets and offering with full-bag refusal and persistence, R624 optional Royal Sentinel installed. (`sepulcher-of-kings-r650-burial-wing`). Evidence: docs/ashfall-round622-sepulcher-wing.md, docs/ashfall-round623-sepulcher-sockets.md, docs/ashfall-round624-royal-sentinel.md
- **sepulcher-of-kings**: R647 level-30 tactical victory and level-35 escape/connected rematch victory; 1800 coins and Save/Continue verified. Not natural balance acceptance. (`sepulcher-of-kings-r650-sentinel-rematch`). Evidence: docs/ashfall-round647-sentinel-diagnostic.md
- **atmosphereforge**: Claude lower-world independent light policies installed; R618 preserves them and removes grassland battle moon/star indices, verifies 600 native frames and surface/Port Veylan phase/Continue controls. Dedicated cavern backdrops and broad policy review remain open. (`atmosphereforge-r650-lower-lighting`). Evidence: docs/ashfall-round618-lower-weyard-lighting.md
- **another-vale**: Ayre-owned approved 13-shot opening with native-size Wise One, cohesive perspective, palette, animation, memory and performance; native evidence and author visual approval. (`another-vale-renderer`). Evidence: docs/ashfall-round574-combat-verification.md, docs/round574-evidence/report.json, docs/round574-evidence/after-start.png, docs/ashfall-round575-wise-one-open-eye.md, docs/round575-evidence/report.json, docs/round575-evidence/eye-check.png, docs/ashfall-round577-wise-one-directions.md, docs/round577-evidence/report.json, docs/round577-evidence/sweep-report.json, docs/round577-evidence/Wise-One-R577-native-camera.png, docs/ashfall-round579-wise-one-barrier.md, docs/round579-evidence/prologue-report.json, docs/round579-evidence/psynergy-report.json, docs/ashfall-round601-barrier-progression.md, docs/round601-evidence/full-opening.json, docs/round601-evidence/comparison.png, docs/round601-evidence/motion-trace.json, docs/ashfall-round602-environment.md, docs/round602-evidence/full-opening.json, docs/round602-evidence/debris.png, docs/ashfall-round607-impact-and-departure.md, docs/round607-evidence/full-opening.json, docs/round607-evidence/impact-review.png, docs/ashfall-round625-opening-repair.md, docs/round625-evidence/full-opening.json, docs/ashfall-round626-ash-people.md, docs/round626-evidence/native.json, docs/ashfall-round627-pond-reflection.md, docs/round627-evidence/native.json, docs/ashfall-round628-aerial-cinematics.md, docs/round628-evidence/native.json, docs/round628-evidence/comparison.png, docs/round628-evidence/host.log, docs/ashfall-round629-wise-one-cinematic.md, docs/round629-evidence/native.json, docs/round629-evidence/native-review.png, docs/round629-evidence/host.log, docs/ashfall-round630-rain-title.md, docs/round630-evidence/native.json, docs/round630-evidence/native-review.png, docs/round630-evidence/host.log, docs/ashfall-round634-full-opening.md, docs/round634-evidence/summary.json, docs/ashfall-round635-opening-defects.md, docs/round635-evidence/summary.json, docs/ashfall-round636-cinematic-quality.md, docs/round636-evidence/route.json, docs/round636-evidence/burning.json, docs/round636-evidence/grey.json, docs/ashfall-round637-origin-dialogue-and-recoil.md, docs/round637-evidence/replay.json, docs/ashfall-round641-flight-polish.md, docs/round641-evidence/burn-audit.json, docs/round641-evidence/grey-audit.json, docs/round641-evidence/visual-review.json, docs/ashfall-round643-named-opening.md, docs/round643-evidence/visual-review.json, docs/ashfall-round644-opening-sound-fire.md, docs/round644-evidence/native-audio-fire.json, docs/ashfall-round645-final-ui.md, docs/round645-evidence/replay.json, docs/ashfall-round646-opening-acceptance.md
- **another-vale**: Native voluntary Meteor, Flare, Aura, HP-zero/Defend-only and original bedroom return demonstrated R632; no forced summon or timed shell deterioration. (`another-vale-r650-player-agency`). Evidence: docs/ashfall-round632-battle-agency.md
- **another-vale**: R633 twelve ordinary-input skip/cancel/control cases reached original bedroom; resumed film frame hashes matched; sampled persistent regions identical. (`another-vale-r650-field-skip`). Evidence: docs/ashfall-round633-cinematic-skip.md
- **another-vale**: Approved native TLA Doom Dragon sequence and instruments installed; native song activity and post-Meteor silence verified R571; final AV capture R645 retained. (`another-vale-r650-native-score`). Evidence: docs/ashfall-round571-prologue-music-healing.md, docs/ashfall-round645-final-ui.md
- **another-vale**: Temporary Aura/Healing Aura/Cool Aura abilities, costs, native casts and ordinary campaign removal verified R571. Exact TLA effect and full class-state/balance verification remain separate. (`another-vale-r650-aura-runtime`). Evidence: docs/ashfall-round571-prologue-music-healing.md
- **another-vale**: Tisiphone Edge native Vengeance implementation compared to original TLA mGBA reference; later mirrored Ash Jenna and comprehensive regression remain open. (`another-vale-r650-vengeance-reference`). Evidence: docs/ashfall-round639-native-tla-comparison.md

## Retired requirements

- `maritime-e1-r145-01`, `maritime-e1-r145-02`: obsolete acquisition quest and natural acquisition gate retired by author. Voyage checks remain separate.

## Historical test dispositions

- waystation: `waystation-connected` — Historical fixture already contained one Nut; corrected 95-step Pass459 diagnostic passed according to retained row history. Current redesigned-layout quest check remains open. Evidence: docs/ashfall-pass459-round10-closure.md, docs/ashfall-pass459-closure-evidence.json
- parish: `R491 full-bag` — Superseded menu-input attempts; corrected native actual discard, retry, Vial and Continue passed R491. Evidence: docs/ashfall-round491-parish-architecture.md
- parish: `R491 full-bag-item-menu` — Superseded menu-input attempts; corrected native actual discard, retry, Vial and Continue passed R491. Evidence: docs/ashfall-round491-parish-architecture.md
- survey: `Pass457 Survey low-level defeat with bounded native controller inputs` — R483 actual diagnostic defeat completed and pending cleared. Connected retreat/retry not closed. Evidence: docs/ashfall-round483-survey-reward.md
- survey: `Pass457 Survey actual defeat from two-member 1HP diagnostic fixture` — R483 actual diagnostic defeat completed and pending cleared. Connected retreat/retry not closed. Evidence: docs/ashfall-round483-survey-reward.md
- maritime-e1: `acquire` — Superseded by author removal of separate acquisition progression; not a passing rerun. Other dock/navigation failures retained. Evidence: docs/ashfall-round584-lower-world-integration.md
- maritime-e1: `acquire-with-battle` — Superseded by author removal of separate acquisition progression; not a passing rerun. Other dock/navigation failures retained. Evidence: docs/ashfall-round584-lower-world-integration.md

Original records retained under `audit.reconciled_native_failures`; remaining open failures retained. No inferred resolution from age alone.

## Remaining development, by owner

This is the actual open D worklist; N (natural) and R (review) gates remain in the canonical tracker. Claude and author scope stays reserved. Cross-cutting engineering is not a new game feature.

### GPT


**Mournhollow** (`mournhollow`) — 1 open development requirements
- `mournhollow-r562-family-story`: Remaining physical gaol departure, drawing prop and memorial aftermath, actor/furniture staging, full connected earned family route; preserve installed Tam account, reunion, medicine and all legacy reward behavior.

**Kalay Survey Cavern** (`survey`) — 1 open development requirements
- `survey-r145-01`: Remaining documented connected retreat/retry, representative balance and art/collision findings only; preserve approved architecture and verified R478 cadence/R483 reward and defeat cleanup.

**Forgotten Gaol** (`gaol`) — 1 open development requirements
- `gaol-r145-01`: Remaining meaningful interconnected prison expansion and shortcut/puzzle depth beyond installed intake, ward, archive, service and detention routes; address three retained H6 candidates and unresolved diagonal/visual findings. Preserve existing Force rescue, battles, rewards and state. No recreation of installed floors.

**Buried Observatory** (`observatory`) — 1 open development requirements
- `observatory-r233-01`: Add substantive vertical puzzle exploration and interactive animated optical machinery/light beams, not a duplicate calibration gallery; review all four maps and triage 76 static audit candidates (55 exterior, 0 hall, 14 ascent, 7 summit). Preserve current architecture, icon, flags and existing reward.

**Forbidden Sanctum** (`forbidden-sanctum`) — 1 open development requirements
- `forbidden-sanctum-r145-01`: Finish unresolved convergence architecture, furnishing/elevation and distinct environmental presentation; preserve installed four-rite guardian behavior and connected route verified in R194.

**Aja** (`aja`) — 4 open development requirements
- `aja-r145-01`: Address Claude N9 and midgame absence: deepen personal voice and political arc without premature identity revelation; preserve approved battle assets.
- `aja-r256-02`: Review direct east talk targeting and author acceptance of courtyard staging; natural linked progression and further independent character relationships remain open.
- `aja-r559-01`: Verify natural mandatory Kalay confrontation, fair stage-specific difficulty, full connected retry and boarding, legacy ticket saves, portrait/staging and broader menu/combat regressions. Preserve Alderwatch and optional Xian.
- `aja-r562-captain`: Remaining captain strike/Isaac kneeling, physical seal/grave, help-dependent witness staging and camera/portrait polish; preserve R562 native downfall/farewell, one Black Orb and legacy/Continue diagnostic coverage.

**Ash Jenna** (`ash-jenna`) — 5 open development requirements
- `ash-jenna-r145-01`: Connect Lamakan and Tolbi motivations and address midgame absence with author-coordinated scenes; preserve optional Vale superboss.
- `ash-jenna-r558-01`: Verify natural early compulsory Bilibin Cave encounter, representative fair difficulty and connected progression; resolve portrait overlap, backdrop review and broader ordinary battle/menu regression. Preserve optional Vale superboss.
- `ash-jenna-r577-tisiphone`: Author-approved shared signature weapon Tisiphone Edge and authentic native TLA Vengeance unleash for the same alternate Jenna in Another Vale and later Ash Jenna encounters. Audit allocations, equipment graphics, enemy AI and representative balance; preserve Meteor-only outcome, concealed identity, original Jenna inventory and campaign isolation.
- `ash-jenna-r579-native-leap`: Remaining normal strike and all-camera native contact/pose regressions and author visual review; retain installed TLA leap cells, fixed R582 camera-relative facing and signature weapon. Do not reopen approved Another Vale without actual regression.
- `ash-jenna-r650-choice-reveal`: Implement later earned revelation of her conscious choice of evil after loss changes her worldview, through interaction with Isaac. Red eye is effect, not cause; precise physical mechanism not yet decided. Preserve loneliness, ambiguity about Wise One and approved Another Vale opening.

**Kegare** (`kegare`) — 3 open development requirements
- `kegare-r145-01`: Address remaining midgame gap and Mia agency without duplicating Round131/134 revisions or disclosing hidden lore.
- `kegare-r556-01`: Verify natural early compulsory Mogall battle on intended campaign route, representative fair difficulty with normal equipment/Djinn, ordinary battle regression, and earned later Kegare continuity. Preserve legacy completion and name reveal.
- `kegare-r560-01`: Verify natural mandatory Altin rematch and realistic balance, full relief-to-Kegare chain, old-save compatibility, connected defeat retry, dialogue staging and ordinary battle regression; preserve existing late Kegare identity reveal and progression.

**Sarah** (`sarah`) — 1 open development requirements
- `sarah-r145-01`: Address remaining investigation gap and unresolved consequences; preserve existing spar and final Lalivero diagnostic.

**Heart** (`heart`) — 2 open development requirements
- `heart-r145-01`: Dramatize fear of ??? and preserve exact concealed name, disfigurement, canon and protected lines; Round144 partial improvement.
- `heart-r561-01`: Verify naturally progressed compulsory Heart encounter, fair stage-specific difficulty, full-inventory Courier Boots recovery, true legacy saves, complete defeat retry, guard and portrait staging, later recognition and ordinary combat regression.

**???** (`mystery`) — 2 open development requirements
- `mystery-r145-01`: Strengthen authority and setup for protected Venus speech; preserve exact name ??? and author-approved dialogue.
- `mystery-r256-02`: Review direct east talk targeting and author acceptance of courtyard staging; natural linked progression and further independent character relationships remain open.

**Bosses and formations** (`formations`) — 1 open development requirements
- `formations-r145-01`: Resolve outstanding optional formation tactics and balance; exclude Claude imported-enemy presentation and author mandatory campaign.

**Equipment and rewards** (`gear`) — 1 open development requirements
- `gear-r145-01`: Resolve remaining optional equipment acquisition/effect or balance defects; retain verified Hard Nut and superseded Mystery Blade history.

**Physical techniques / Psynergy / summons** (`abilities`) — 1 open development requirements
- `abilities-r145-01`: Finish outstanding optional combat/Psynergy/summon tactics and representative balance; no scope expansion.

**Architecture and collision** (`architecture`) — 5 open development requirements
- `architecture-r145-01`: Cross-cutting duty: per-location forge-based architectural and collision review only for active locations or documented regressions; no separate redesign of approved settlements.
- `architecture-r255-puzzle-clues`: Author requires a retrospective review of every new and modified puzzle. Use the Round 255 register to classify all reused-scene candidates, add discoverable in-world goals, Psynergy/target and directional cues, verify legitimately earned abilities, retry, PP/inventory recovery and no softlocks. Native clue-led verification is required; seeded diagnostics/static solvers are not natural discovery evidence. Coordinate ownership and preserve author-only mandatory natural playthroughs. Future puzzles must meet this gate before acceptance.
- `architecture-r261-dedicated-world-sites`: Author requires every new standalone town and dungeon to have its own geographic position, recognizable native-scale overworld icon, reciprocal public entrance and safe return, and where appropriate pause-map visit marker. Nested interiors/floors belong to parent site. Inventory existing new locations, respect approved content and Claude geography ownership, validate actor/trigger capacity and native round trips, Save/Continue and natural route before crediting access.
- `architecture-r262-modern-tool-review`: Author requires every existing original/modified location to undergo current relevant forge/editor review, repair of visible tile seams and architecture defects, and exact-build native verification; maintain per-map modernization evidence (111 added rows audited statically; reused-map and other scope still open). Preserve prior approvals, ownership and balanced rotation. No credit for unrelated preview or read-only render.
- `architecture-r265-whole-assets-boundaries`: Before presenting a playable exterior, inspect complete placed native donor assets and all layers; reject clipped or adjacent fragments and overlapped scenery; require solid non-exit boundaries and mapped reciprocal gate openings, verify cardinal/diagonal native movement and foreground/trunk footprints. Apply to modernization queue; no static-only completion. R405: spatial heuristics implemented; full semantic/native review remains outstanding.

**Sprites and voices** (`sprites`) — 1 open development requirements
- `sprites-r145-01`: Resolve outstanding Aja/Kegare/Heart portraits, voice routing and character staging; Claude owns imported enemy alignment.

**Dialogue presentation** (`dialogue`) — 10 open development requirements
- `dialogue-r145-01`: Continue Claude N1/N2/N6 voice remediation using the Round144 guide; selectively restore paraphrase-only vanilla lines, preserve protected canon and coordinate author-owned scenes.
- `dialogue-r145-02`: Address unresolved N5/N7/N8/N10 selectively; no new dialogue in approved settlements without author permission.
- `dialogue-r382-n01`: Outstanding Claude narrative review N1 — Relentless bleakness: Restore contextual warmth, humor, ordinary life, relief and contrast across complete existing routes; review optional regions and transitions. Progress: R373, R375–378 localized tonal restoration; whole-region literary review remains. No closure from static or seeded tests alone.
- `dialogue-r382-n02`: Outstanding Claude narrative review N2 — Indistinct character voices / natural speech: Review complete spoken exchanges and individual character voices; triage 1,079 remaining modified/new unprotected dialogue-range candidates; preserve intentional formality and protected canon. Progress: R372 Heart and R375–381 editorial work; 166 dedicated R380–381 revisions; candidates are not all defects. No closure from static or seeded tests alone.
- `dialogue-r382-n03`: Outstanding Claude narrative review N3 — Repetition: Audit adjacent exchanges and cross-region repeated arguments, stock phrases, revelations and exposition; remove genuine redundancy without losing needed information. Progress: R346 Wraith fix and R373, R376–381 targeted edits retained; complete exchange review remains. No closure from static or seeded tests alone.
- `dialogue-r382-n08`: Outstanding Claude narrative review N8 — Pacing: Review complete exchanges, scene density, event delivery and connected chronological pacing, including Venus and optional routes. Author exclusively owns natural mandatory playthrough. Progress: R375–381 selected dialogue compression; generated excerpts and seeded diagnostics not full cinematic/natural review. No closure from static or seeded tests alone. R386 native cinematic reviewer available; unresolved OAM identity, branch/movement alignment and full cinematic acceptance remain open.
- `dialogue-r382-n09`: Outstanding Claude narrative review N9 — Vanilla dependence: Compare existing rewritten dialogue with original Golden Sun; restore weaker paraphrases while retaining distinct Ashfall identity and purposeful deviations. Progress: R373 and R375–378 exact restorations; whole-campaign seam review remains. No closure from static or seeded tests alone.
- `dialogue-r383-literary-tool`: Use Narrativeforge 2.0 contextual findings and actual Eventforge branches for N1–N9. R384 shared lossless reader migrated and tested; 26 ordered candidate scopes, five partial, one path-budget limit; finish unresolved helpers/large branch coverage, speaker/knowledge contracts, semantic/editorial dispositions and native evidence. No automatic rewrites or closure from static gates. R386 native cinematic reviewer available; unresolved OAM identity, branch/movement alignment and full cinematic acceptance remain open. R402: Live literary regression adapter implemented; open candidates, N1–N9 and native acceptance remain open. Resolve Aja reserve evidence findings without suppressing them.
- `dialogue-r561-remediation`: Implement and verify author-approved Claude F1–F19 narrative remediation, Story Draft 2, approved cuts and merges, and Mournhollow storyline; audit rewards, chronology and legacy saves. Preserve existing protected scenes except explicitly approved edits. No development freeze.
- `dialogue-r562-saturos-menardi`: Develop Saturos and Menardi as distinct original antagonists through demonstrated actions, convictions, contrasting tactics and their relationship across existing mandatory encounters; preserve pursuit gap, earned knowledge and Mia rivalry. R562 departure and solo confrontation candidate implemented; native dialogue/continuity review and broader campaign development open.

**Native QA / tools** (`native`) — 18 open development requirements
- `native-r145-01`: Cross-cutting: exact-build QA of own optional content, collision, transitions, reward and save checks; support Claude on agreed handoff only.
- `native-r262-modernization-evidence`: For each modernized feature, run actual relevant tool operations and exact-build native QA, inspect moving footage, collision boundaries, actors, clues, reciprocal entrances, rewards and save state. R262 static 111/111 Ashcol audits (1,997 candidates) are triage only; do not claim new native acceptance.
- `native-r384-forge-quality`: Targeted forge upgrades approved: Eventforge native cinematic delivery, Forge Director integrated evidence/ownership/freeze gates; remaining visual, battle, quest, progression and save validation weaknesses reviewed in dependency order after N1–N9. No blanket acceptance or rebaseline; preserve Claude scope and author-owned natural campaign. R386 native cinematic reviewer available; unresolved OAM identity, branch/movement alignment and full cinematic acceptance remain open. R391: opaque principal masks disjoint in 31/32 Tolbi beats; one identity ambiguity and environmental occlusion remain open. Historical map audit finds ten blocked movement contracts. R402: Live literary regression adapter implemented; open candidates, N1–N9 and native acceptance remain open. Resolve Aja reserve evidence findings without suppressing them.
- `native-r387-cinematic-rejection`: R386 Tolbi cinematic rejected: repair composition, civilian interference, sprite appearance, reaction timing and departure/shadow; implement explicit artistic acceptance gate and repeat native capture. R388 Tolbi departure replaced and seeded native evidence saved; remaining full cinematic review and other relevant encounters open. R389: Tolbi gait regression repaired; native four-route walk cycle evidence recorded. Full acceptance remains open. R390: tighter Tolbi composition, restored civilian behavior and native gait/proximity review demonstrated on all four approaches. Padded sprite intersections and one ambiguous OAM identity remain unresolved; no author acceptance. R391: opaque principal masks disjoint in 31/32 Tolbi beats; one identity ambiguity and environmental occlusion remain open. Historical map audit finds ten blocked movement contracts.
- `native-r388-scene-map-and-departure`: Enforce native scene/map identity and review actual departure trajectory, actor and shadow removal; extend to other cinematics. R388 Tolbi scoped repair demonstrated, broader automated motion/elevation and visual acceptance remain open. R389: Tolbi gait regression repaired; native four-route walk cycle evidence recorded. Full acceptance remains open. R390: tighter Tolbi composition, restored civilian behavior and native gait/proximity review demonstrated on all four approaches. Padded sprite intersections and one ambiguous OAM identity remain unresolved; no author acceptance. R391: opaque principal masks disjoint in 31/32 Tolbi beats; one identity ambiguity and environmental occlusion remain open. Historical map audit finds ten blocked movement contracts.
- `native-r389-motion-gait`: Verify actual walking animation and moving pose changes on visible actors, not just translation. R389 readback and Empyror regression demonstrated; generalized fail-closed gait acceptance and remaining actors/scenes open. R390: tighter Tolbi composition, restored civilian behavior and native gait/proximity review demonstrated on all four approaches. Padded sprite intersections and one ambiguous OAM identity remain unresolved; no author acceptance.
- `native-r391-actual-map-retrospective`: Repair nine Xian blocked departure endpoints and one Suhalla blocked initial anchor on their actual maps; rebind all historical current scene plans with provenance, verify actual native cinematic routes and resolve Sarah OAM ambiguity in Altin; preserve rejected evidence. Require explicit scene/map binding for production Eventforge plans. No static-only acceptance. R392: all ten corrected-map plans pass; nine Xian approach replays reach new endpoint at constant ground elevation with walk animation, Suhalla blocked fixture corrected and Save/Continue passes. 17 window-overlap beats and visible despawn near building remain open; other historic rebinding and native cinematic acceptance unresolved. R393: native departure gate holds 19 observed interior removals. Opaque OBJ/window intersection review narrows 17 padded flags to one actual intersection (south Jezera/??? scene). All ten exact routes re-reviewed; no source changes or acceptance. R394: ten corrected seeded routes pass; 2699 frames, 29 RGB matches, all 68 dialogue beats clear opaque window masks, zero sampled departure elevations. 10/19 strict offscreen removal candidates, nine southbound Xian OAM-cull review holds (three earlier zero masks; six not established). First elevated route and blind-input failures preserved. No cinematic or natural acceptance. See docs/ashfall-round394-cinematic-departures.md.
- `r429-event-authoring`: Scene generation, parallel movement, camera/window control, branches, dialogue and scene map identity — finite delivery: Use existing Altin, Gaol and Dunrath scene plans as three named contracts for generation, branches, parallel movement, camera/window and map identity; build and native replay each affected route. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-event-movement-composition`: Collision-free choreography, actor gait, exits/shadows, camera and dialogue framing — finite delivery: Resolve R482 Altin window conflict and unresolved masks in the retained replay; verify Heart entry/exit at two approach angles and Dunrath farewell corridor. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-event-native-identity`: Frame-aligned OAM and complete native visual evidence — finite delivery: Frame-aligned identity and occlusion readback for the three affected Altin, Heart and Dunrath scene contracts; unresolved masks explicitly classified, no synthetic-as-natural claims. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-event-environmental-cues`: Atmosphereforge cinematic reactions — finite delivery: Share the two named cinematic-environment fixtures (optical and weather/light) with Eventforge generated start/stop/abort code and native readback. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-battle-combat-math`: Source-backed damage, elemental effects and recovery — finite delivery: Compare source prediction to native samples of physical, elemental, status, heal and recovery actions in Survey Golem and one principal battle; retain observed damage/RNG range. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-battle-ai-order`: AI decisions/retries, RNG, ordinary and special turn ordering — finite delivery: Accept scoped Golem/Heart refusal fallback and guard slot contract, supported by R478/R496 exhaustive host checks and native samples. Follow-up: one isolated native refused-technique replay, then one new principal AI policy with target/item/special priority checks when authored. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-battle-status-djinn-summon`: Statuses, Djinn/class interactions, summons and special battle mechanics — finite delivery: One optimized Aja Xian replay using existing custom Djinn/classes: hostile status, summon, recovery, heal/consumable and victory or defeat/retry, with source/native readbacks. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-battle-progression-integration`: Tactical difficulty and reward feedback with Progressionforge — finite delivery: One representative stage-appropriate principal rematch and one Survey/Gaol reward route, using earned-gear model and optimized tactics; compare native difficulty and rewards with Progressionforge. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-progression-economy-xp`: Campaign-wide staged economy, XP and levels — finite delivery: Accept existing measured Survey reward contract (750 coins and 1380 XP per hero), plus Gaol/Heart coin outcomes in named fixtures. Follow-up: one early-, mid- and late-stage budget model and native purchase/consumption sample at each stage as content reaches it. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-progression-equipment-rewards`: Equipment and reward access, availability, consumables, purchases and resource management — finite delivery: Accept existing Gaol, Survey and Sepulcher full-bag/retry/duplicate-prevention/Continue contracts. Follow-up: native equip/effect/access check for the next new reward and one representative consumable purchase/use route. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-progression-difficulty`: Difficulty curve, classes/Djinn, Battleforge tactical feedback and native calibration — finite delivery: Two stage-appropriate optimized-party native fights (Aja Xian and next approved principal rematch), two RNG seeds each, with earned gear/class/custom Djinn model and fair counterplay. Retain authored natural-run review separately. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.

**Narrative continuity audit** (`continuity`) — 9 open development requirements
- `continuity-r145-01`: Address Claude structural N3/N4 and remaining original findings; convergence and midgame scene planning subject to author approval, using the beat ledger.
- `continuity-r145-02`: Keep optional knowledge gated; preserve pursuit gap and concealed identities; N11 source-gate verified Round144.
- `continuity-r233-01`: Develop genuinely new optional Jezera actions/independent relationships after her guarded first meeting and existing R45–47 recurring appearances; preserve pride, concealed name, no romance or new lore. Coordinate environment/mandatory scope and use encounter ledger.
- `continuity-r256-02`: Review direct east talk targeting and author acceptance of courtyard staging; natural linked progression and further independent character relationships remain open.
- `continuity-r382-n04`: Outstanding Claude narrative review N4 — Paperwork-driven storytelling: Review existing Varethia and administrative quests against visible actions, environmental evidence and human consequences; preserve earned gates. Progress: R373 hearing split and R376 cargo wording; prior Eldermere/Dunrath material consequences retained. No closure from static or seeded tests alone.
- `continuity-r382-n05`: Outstanding Claude narrative review N5 — Superficial choices: Inventory existing choices; verify distinct meaningful persistent consequences, both branches, independent paths and save/reload; do not add mandatory gates. Progress: R373 named/sealed hearing and R374 Heart confidentiality materially differentiated; wider choice audit and earned routes open. No closure from static or seeded tests alone. R405: abstract connected chain earned from empty internal state; no natural/native or literary closure.
- `continuity-r382-n06`: Outstanding Claude narrative review N6 — Isolated antagonists: Review significance, emotional progression and earned callbacks in existing 21/21 principal relationships; do not add pairings by quota. Progress: All 21 principal pairs indexed; R374 consequence and R377–381 localized dialogue work; full arc and broader coverage review remain. No closure from static or seeded tests alone.
- `continuity-r382-n07`: Outstanding Claude narrative review N7 — Mystery without payoff: Review late Venus ending and existing optional discoveries for meaningful partial answers and consequences; preserve concealed identity, foreknowledge and pursuit gap. Progress: R373 convergence/evidence and R374 Heart clue; Imil recovery/Babi setup and existing late-campaign work; full payoff review open. No closure from static or seeded tests alone. R402: Two Aja reserve callback knowledge assertions remain failed; source guard present, verify model and native branches before closure.
- `continuity-r612-lower-campaign`: Review separate Lower Weyard campaign framework (Isaac post-Venus, before TLA reunion); reconcile chronological gates, previous character outcomes, protected Heart and source binding audit before implementing new story. Preserve existing 72 assignments. New region requirements provisional in lower-weyard-campaign-plan.json.

**Master tracker** (`tracker`) — 1 open development requirements
- `tracker-r145-01`: Maintain schema-2 tracker content and regenerate STATUS.md after every round; integrate validated tracker PR with author authorization.

**Umbral Rift** (`rift`) — 1 open development requirements
- `rift-r145-01`: Finish unresolved world-convergence architecture and gameplay beyond already-installed Nexus bridge and retreat; preserve current bridge, narrative landmarks and approved subcomponents.

**Vengeful Wraith** (`wraith`) — 1 open development requirements
- `wraith-r145-01`: Finish genuinely outstanding Wraith battle/aftermath balance and presentation; preserve canon that young Ivan does not know future Karis.

**Existing Golden Sun optional areas** (`side-areas`) — 1 open development requirements
- `side-areas-r145-01`: Finish documented optional Vault Cave/Lunpa puzzle and reward defects, coordinated with author campaign ownership.

**Map editor and export acceptance** (`map-editor`) — 2 open development requirements
- `map-editor-r145-01`: Verify exact editor version and disposable map export/build/play only for remaining known editor defect; preserve accepted tools.
- `map-editor-r262-full-coverage`: Generalize reviewed v0.7.1 compatibility beyond Veylan-only guarded staging with Claude; resolve eight nested Alderwatch map discovery failures, shared palettes, held animation scripts and legacy overworld reader before supported writeback. 103/111 added map rows rendered, all 111 inspected through editor/Map Factory fallback; no writeback or full GUI export proof.

**Historical technical worklist** (`legacy-audit`) — 1 open development requirements
- `legacy-audit-r145-01`: Conditional closeout: reconcile only unique unresolved historical defects and retain prior evidence; retire when no distinct active issue remains.

**Maritime E2: ownership and save persistence** (`maritime-e2`) — 1 open development requirements
- `maritime-e2-r145-01`: Resolve remaining ship/marker/mooring persistence and scripted-exclusion defects; preserve Gaia Falls boundary.

**Maritime E3: Port Veylan harbor** (`maritime-e3`) — 2 open development requirements
- `maritime-e3-r145-01`: Finish Port Veylan gameplay and harbor transitions, coordinating any terrain changes with Claude.
- `maritime-e3-r245-01`: Author-rejected Veylan exterior: eliminate visible square grass/vegetation stamps, repeated road-edge pieces, mismatched ground and abrupt wharf joins. Use current Map Factory/Townforge/Assetforge substantively; protect all doors, actor lanes, quest donors and berth, coordinate shared coast changes with Claude. Review native donor composition, provenance and locked pixels.

**Eldermere — Varethia** (`eldermere`) — 2 open development requirements
- `eldermere-r233-02`: Polish existing settlement, agricultural life and resident/Isaac staging; substantive petition consequences and actual port-to-capital lead; no repeat generic levy quest.
- `eldermere-r233-03`: Coordinate Worldforge placement, unique Assetforge overworld icon, reciprocal world routes and collision with Claude; install only agreed geography.

**Caer Vareth — Varethia** (`caer-vareth`) — 4 open development requirements
- `caer-vareth-r233-02`: Remaining capital architecture, service and full hearing-to-Dunrath narrative/presentation review; preserve implemented R621 proof chain and R649 named/sealed civilian testimony and relocation.
- `caer-vareth-r233-03`: Coordinate and install unique overworld icon, reciprocal entry and approach with Claude; no unapproved geography.
- `caer-vareth-r262-ground-rejection`: Author rejected visible repeated ground tiles in R261 court-to-family GIF. Reconstruct actual capital streets, ground transitions and architecture using current validated tools; verify palette ownership, collision/actors/door/quest state, native movement and author approval. 73 exterior static candidates and 150 across capital rows remain for adjudication; these are not confirmed bugs.
- `caer-vareth-r485-local-perimeter`: Enclose current capital exterior with matching visible solid boundaries, verify all eight native approaches and nine reciprocal doors; review remaining inn/camera visual defects and coordinated public entrance separately.

**Dunrath Citadel — Varethia** (`dunrath-citadel`) — 2 open development requirements
- `dunrath-citadel-r233-01`: Deepen detention and divided allegiance with physical Psynergy gates, rescues, meaningful combat, shortcuts, rich fortress-specific art and additional NPCs; add court return callback/Hollow Crown and regional public routing after Claude coordination. Inspect all approaches, diagonal/dynamic collision and natural progression. Preserve implemented three floors and record quest; do not rebuild them as absent.
- `dunrath-citadel-r233-02`: Coordinate unique overworld icon and reciprocal route with Claude; actual Dunforge, Map Factory, Assetforge, Quest Factory, Eventforge, Battleforge, Worldforge and Campaignforge utilization; preserve existing live Gaol formation 419 and duel reservation 421.

**Hollow Crown — Varethia** (`hollow-crown`) — 2 open development requirements
- `hollow-crown-r233-01`: Develop substantial interconnected ruin and physical consequences of royal collapse; regional quests connect Citadel and Sepulcher, no premature identity revelations.
- `hollow-crown-r233-02`: Coordinate unique overworld icon and reciprocal route with Claude; actual Dunforge, Map Factory, Assetforge, Quest Factory, Eventforge, Battleforge, Worldforge and Campaignforge utilization; preserve existing live Gaol formation 419 and duel reservation 421.

**Sepulcher of Kings — Varethia** (`sepulcher-of-kings`) — 2 open development requirements
- `sepulcher-of-kings-r233-01`: Remaining deeper royal burial exploration, final two-kings disclosure and court payoff, freed-slot offering retry and connected defeat/rematch, original-rite regression and visual/balance review. Preserve installed wing, paired Move sockets, proof and optional Royal Sentinel.
- `sepulcher-of-kings-r233-02`: Coordinate unique overworld icon and reciprocal route with Claude; actual Dunforge, Map Factory, Assetforge, Quest Factory, Eventforge, Battleforge, Worldforge and Campaignforge utilization; preserve existing live Gaol formation 419 and duel reservation 421.

**Heart vs Ash Jenna — isolated spectator cinematic** (`spectator-duel`) — 2 open development requirements
- `spectator-duel-r233-01`: Preserve isolated runtime 0d97924a76 and formation 421 reservation (production 419 remains live Gaol defense); await verified Claude-owned assets/choreography tool delivery, then integrate only agreed contract. No duplicate Claude implementation.
- `spectator-duel-r233-02`: Complete Heart/Ash Jenna scene runtime, action timing, native effects and camera, dialogue and field return; ordinary battle and save regressions. No other duel until this one accepted.

**Atmosphereforge — living world and visual effects** (`atmosphereforge`) — 26 open development requirements
- `atmosphereforge-r347-lighting`: Author approved emissive windows and lanterns, localized shadows and clock transitions; coordinate shared renderer and actual enabled build; native palette/VRAM/OAM/blend ownership, protect script tints, UI and accepted maps; initial Caer Vareth and Observatory showcases. R395: isolated capital transition timing and input corrected; broader palette and ownership coverage incomplete.
- `atmosphereforge-r347-fieldfx`: Reflections and reactive terrain: water ripples, footprints, dust, vegetation, character reflections and Psynergy reactions; native layering and collision; Claude water/fog coordination.
- `atmosphereforge-r347-life`: Regional profiles, ambient wildlife, particles, vegetation and machinery, weather and atmospheric depth/distortion; smooth bounded transitions and artistic restraint.
- `atmosphereforge-r347-worldstate`: Eventforge cinematic environmental reactions, persistent quest-driven visual change and resident routines; protect chronology, quest access and saves.
- `atmosphereforge-r347-sound-battle`: Native-compatible localized audio and ordinary battle atmosphere; preserve approved soundtrack, day/night and fixed superboss backgrounds, coordinate renderer.
- `atmosphereforge-r347-authoring-budget`: Reusable atmosphere placement/preview editor and automated performance governor; actual resource/frame checks and integration with existing forges; no standalone modernization freeze. R395: isolated capital transition timing and input corrected; broader palette and ownership coverage incomplete.
- `r429-atmos-emissive-lighting`: Emissive windows, lanterns, local shadows and reactive illumination — finite delivery: Caer Vareth six existing window masks, two lantern placements and one actor/local shadow sample; Observatory powered lens. Day/night and one dusk transfer, no UI/actor occlusion. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-reflections`: Water, building and character reflections — finite delivery: One approved GPT-owned waterside map: masked water reflection with building and walking actor, one camera pan, exit/reentry, no collision or palette conflict. Coordinate water renderer before editing. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-fieldfx`: Ripples, footprints in sand/snow/mud, movement dust, reactive grass and vegetation, environmental Psynergy responses — finite delivery: One existing route per surface (sand, snow, mud, grass, shallow water); show footprint/dust/ripple/rest restoration and one Psynergy-triggered response, then transfer. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-particles`: Smoke, embers, leaves, fireflies, floating dust — finite delivery: Keep smoke/firefly/dust pilots; add one ember and one leaf emitter on two suitable owned maps. Verify spawn, drift, expiry, camera, transfer and one pressure test. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-wildlife`: Birds, butterflies, fish, domestic animals and nonblocking ambient player reactions — finite delivery: One habitat-appropriate bird, butterfly, fish and domestic animal in suitable owned scenes; native walk-through/contact and exit/reentry checks for each. No wildlife in unsuitable habitats. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-weather`: Regional weather, drifting mist, wind, smooth weather/scene transitions — finite delivery: Two owned regional routes with rain, wind and mist presets; demonstrate clear-to-weather and weather-to-clear transitions, interior exit and no sprite/palette conflicts. No Nythera. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-ambient-animation`: Moving vegetation, animated machinery and ambient environmental activity — finite delivery: One Observatory machinery loop and one roadside vegetation loop; native motion/rest, camera and transfer under local effect load. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-depth-distortion`: Light shafts, canopy lighting, parallax, heat shimmer, reality distortion, local moonlight and bioluminescence — finite delivery: Observatory shaft, canopy shade, desert heat shimmer, one approved reality-distortion scene, local moonlight and bioluminescence samples; one background parallax pan. Fixed native scenes, protected UI and timing. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-worldstate`: Persistent quest-driven visual changes and restoration — finite delivery: Accept existing five quest contracts: Observatory power/cache (R474), Gaol victory latch (R495), Dunrath departure (R498), Sepulcher oath/reward (R500) and crypt rites (R503). Follow-up: add one reversible visual-state contract on the next new applicable quest, with before/after/Continue and legacy-save control. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-resident-routines`: Time/quest-sensitive civilian routines and ordinary life — finite delivery: Two residents on one owned town exterior: dawn/day/night locations, one quest-dependent route, unobstructed player path and door transfer. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-cinematic-environment`: Eventforge-controlled environmental reactions and transitions — finite delivery: One Eventforge optical cue and one weather/light cue, each with start/end/abort cleanup, transition and save-safe persistent outcome. Coordinate shared resources. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-soundscape`: Native-compatible localized sounds and regional ambience — finite delivery: Audition two native ambient families (water and wind) on one appropriate scene each; verify near/far attenuation, fade at exit and coexistence with scene music. No new music. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-battle-atmosphere`: Ordinary location-specific environmental effects and lighting — finite delivery: After timing fix: forest, desert and coastal ordinary battle fixtures; one ambient effect each, summon/spell overlap, exit and protected special-background comparison. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-regional-director`: Regional profiles, coordination, smooth transitions, artistic restraint — finite delivery: Two adjacent owned region profiles and one interior boundary; native day/night and weather blend through both transitions, without duplicate effects. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-authoring-editor`: Reusable effect placement, configuration, previews and visual validation — finite delivery: Extend R460 nine-adapter editor to the first newly scheduled effect family; edit placement/config, regenerate, validate resources and preview installed result in native mGBA. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-atmos-performance-governor`: Automated effect prioritization and measured native performance budget — finite delivery: One capital and one Observatory stress replay at admitted capacity, plus ordinary battle after timing fix; demonstrate deferral/recovery and invariant timing/UI/audio ownership. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-lighting-clock-coverage`: Always-on 30-minute clock (3 dawn, 15 day, 3 sunset, 9 night), all eligible outdoor scenes/world map and persistence — finite delivery: Accept registration contract for the existing 68 source policies and five bound optional routes, with prior sampled holds and pause/Continue evidence. Follow-up: one full clock cycle on a GPT-owned outdoor scene plus one world-map transfer and ordinary-battle entry/exit after timing repair; new scenes get their own registration checks. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-lighting-field-rendering`: Palette ownership, smooth regional transitions, emissive/local light integration — finite delivery: Blackmere and Caer Vareth: actor/environment dusk and night shading, protected bank invariance, one interior transition and one emissive window/lantern sample. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-lighting-battle-rendering`: Live transitions in all eligible ordinary battle biomes, sky composition, spells/summons and fixed special backgrounds — finite delivery: R509/R510 matched ordinary encounter: strict 600/600 held engine frames in dawn/dusk/night; active timing control and grade recovery after effect release; one summon, one Psynergy, KO, exit and fixed superboss backdrop comparison. Include heap budget and ordinary-battle regression. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.
- `r429-lighting-shared-integration`: Shared renderer/linker and resource coordination — finite delivery: Claude-reviewed palette/linker/heap ownership contract, integrated build, ordinary-battle regression and one field-to-battle-to-field transfer; no main merge. Historical criteria retained in docs/ashfall-five-forge-completion-register.json.

**Another Vale — playable cinematic opening** (`another-vale`) — 7 open development requirements
- `another-vale-battle-runtime`: Regression-only remaining ordinary-battle verification and untested command/seed cases. Preserve approved player-driven shell resolution, voluntary summons, hazard and departure; no speculative opening revision.
- `another-vale-isolation`: Isolate and restore SaveBlock, flags, stats, equipment, XP, coins, items, actor/scene snapshots, clock, RNG and transient engine state; prevent all flash writes during the prologue.
- `another-vale-flow`: Remaining full current-build existing-save title replay/Continue and field-only skip/boot regression as needed; integrated new-game and native skip/cancellation already verified. Artistically locked.
- `another-vale-music`: Remaining independent subjective audio review/regression only; preserve approved native score and ambient/title choices. No music rewrite.
- `another-vale-native`: Native mGBA start, pre-battle and field skip, unskippable battle, summon and HP-zero, timeout, replay, original opening, ordinary battle reward/defeat, existing save byte comparison, Continue and performance evidence.
- `another-vale-aura`: Remaining exact TLA effect equivalence and broader class-state/balance regression only; do not alter locked cinematic without a demonstrated defect or author request.
- `another-vale-r577-tisiphone`: Remaining later Ash Jenna mirrored Vengeance, enemy AI/representative balance and protected ordinary inventory/regression. Approved opening Tisiphone/Vengeance comparison already recorded; no opening art revision.

### Claude


**Northern Waystation** (`waystation`) — 1 open development requirements
- `waystation-02`: Claude: remaining native collision sweep (stairs, perimeter cardinal/diagonal, both exits, 22 targets and NPC footprints), old-save rescue and current-layout quest/Continue regression. Do not repeat three R562 gate/door loops absent regression.

**Ossuary** (`ossuary`) — 1 open development requirements
- `ossuary-04`: Verify Vigil Ring equipped effects/ability choice and memorial reward/choice on earned linked route. Revised Reveal-based claim and repeat/Continue already passed R562; preserve old-save compatibility.

**Sunken Aqueduct** (`aqueduct`) — 1 open development requirements
- `aqueduct-r145-01`: Claude: remaining complete gallery/water-animation and connected mechanism presentation review; preserve installed guardian and revised action-cycle logic. Representative combat balance and full earned route remain open.

**Hollow Roots** (`hollow-roots`) — 1 open development requirements
- `hollow-roots-r145-01`: Claude: remaining Growth/Reveal expansion, full Frost crossing native path and architectural polish; preserve existing combat and R562 floor-two corrections.

**Maritime E4: northern Varethia campaign** (`maritime-e4`) — 2 open development requirements
- `maritime-e4-r145-01`: Claude: preserve delivered final Lower Weyard coastlines and six registered Varethian approaches; resolve only remaining visible terrain joins/access defects with coordination and author review. No new coastline or geography without authorization.
- `maritime-e4-r584-01`: Complete Varethia lower-world narrative, all six locations, icons, encounters, and connected regional progression; preserve final coastline and surface copies until authorized.

**Maritime E5: southern Namaris campaign** (`maritime-e5`) — 2 open development requirements
- `maritime-e5-r145-01`: Claude: preserve the installed lower Namaris landmass and deliberate landing restriction; resolve future port/landing encoding and access with reviewed world plan after Varethia. Do not revive rejected surface placement.
- `maritime-e5-r584-01`: After Varethia completion, develop Namaris below with reciprocal access, native encounters, quests, lighting and save/return coverage.

**Maritime E6: TLA terrain import and overview** (`maritime-e6`) — 1 open development requirements
- `maritime-e6-r145-01`: Claude: resolve remaining terrain import, repetition and unknown native stacks; maintain shared Worldforge source.

**Nythera** (`nythera`) — 2 open development requirements
- `nythera-r145-01`: Claude: remaining exterior fog/occlusion, Moon Pool, arrival audiovisual and connected facility review. Preserve installed architecture and passed stair, bridge, doors and facility threshold diagnostics. Do not reopen desktop loading without regression.
- `nythera-r579-jezera-art`: Remaining unveiled battle sprite/pose integration and full native/earned story route; preserve approved field design, portrait, R597 saved-state routing and R604 integrated cloak reveal/name scene. Coordinate Claude-owned exterior/story work.

**Imported enemy battle presentation** (`imported-enemies`) — 1 open development requirements
- `imported-enemies-r145-01`: Claude: comprehensive imported enemy depth/pivot/ground contact audit; preserve accepted formation405 alignment.

### Author


**Kolima/Tret** (`tret`) — 1 open development requirements
- `tret-02`: Defeat then retry: no premature cure or duplicated water use.

**Imil/Mercury Lighthouse** (`mercury`) — 1 open development requirements
- `mercury-r562-aftermath-staging`: GPT support: improve post-Saturos party spacing and portrait occlusion; preserve verified disclosure and Mia-only transition. Author retains natural playthrough.

**Altin** (`altin`) — 1 open development requirements
- `altin-r560-01`: Verify natural mandatory Altin rematch and realistic balance, full relief-to-Kegare chain, old-save compatibility, connected defeat retry, dialogue staging and ordinary battle regression; preserve existing late Kegare identity reveal and progression.

**Gondowan/Suhalla** (`gondowan`) — 1 open development requirements
- `gondowan-r561-01`: Verify naturally progressed compulsory Heart encounter, fair stage-specific difficulty, full-inventory Courier Boots recovery, true legacy saves, complete defeat retry, guard and portrait staging, later recognition and ordinary combat regression.

## Remaining limitations

All other broad development, natural and review requirements remain as recorded, including Claude-owned native/perimeter/art review, incomplete regional content, 31 forge contracts, historical native failures, location-manifest findings, protected Heart hash mismatch and owner acceptance. No runtime tests rerun for this administrative pass. Dates corrected only where explicit retained reports support the historical work; no date refreshed to R650 to hide neglect.
