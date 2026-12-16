# CI failures on claude/forges-start, sorted (Dec 8, Claude)

The validation workflow had never run its host tests on these branches: test collection stopped on missing packages (numpy, scipy, scikit-image), installed since a6c9098a7f. With them, the full suite was run locally on dev/integration (688a071e72) and on claude/forges-start, and the failures compared.

| | dev/integration | claude/forges-start |
|---|---|---|
| failed / errors | 63 failed / 46 errors | 66 failed / 42 errors |

## New on claude/forges-start (3), from the rebuilt Aqueduct gallery
1. `test_pass457_aqueduct_access::test_reciprocal_and_label`: **a real defect.** The two exit-1 cells (15-16, 27) carried the exit trigger but no floor art; they drew black. Fixed in `map.txt` (floor pictures from the row above, behaviour 1, flat shape), and `gallery_build.py` now marks them floor. The assertion is updated from "shape index 1" to "a flat shape" because the rebuilt table numbers its flat shape 0; it now also requires the cells to have art.
2. `test_pass371_aqueduct::test_native_tileset_animation_and_valid_shapes_all_states`: an obsolete numbering assertion ("shape 1 is flat"). It is replaced by its intent, every control and exit cell on a flat shape, and passes. The water-animation checks are unchanged and pass.
3. `test_pass371_aqueduct::test_state_strips_and_routes`: **still failing, left as is.** It encodes the old gallery layout cell by cell: control positions, picture 0x41c6 at (21,25), intake columns. The approved redesign moved them. The spare-area assertion was updated to its intent (outside the three layer windows; was "sy >= 30"), but the route and state checks need a rewrite against the new layout with the same invariants. That is for GPT to agree on, not for Claude to write against Claude's own map:
   - before West, the regulator passage is unreachable;
   - each control is reachable only at its stage;
   - the permanent intakes are unchanged in every state;
   - no pipe art;
   - exit 2 exists only after East;
   - the regulator strip opens its cell.

## Inherited from dev/integration (also fail there; not caused by these branches)

```
      4 FAILED tools/qa/test_pass455_convergence.py
      4 ERROR tools/ashfall_devkit/runner/test_naval_terrain.py
      4 ERROR tools/ashfall_devkit/runner/test_naval_extended_world.py
      4 ERROR tools/ashfall_devkit/runner/test_naval_extended_ports.py
      3 FAILED tools/ashfall_devkit/runner/test_naval_continents.py
      3 ERROR tools/ashfall_devkit/runner/test_tla_terrain_donor.py
      3 ERROR tools/ashfall_devkit/runner/test_tla_geography_audit.py
      3 ERROR tools/ashfall_devkit/runner/test_naval_shoreline.py
      3 ERROR tools/ashfall_devkit/runner/test_naval_landmass.py
      3 ERROR tools/ashfall_devkit/runner/test_naval_extended_overview.py
      3 ERROR tools/ashfall_devkit/runner/test_naval_eastern_regions.py
      3 ERROR tools/ashfall_devkit/runner/test_naval_eastern_campaign.py
      3 ERROR tools/ashfall_devkit/runner/test_naval_campaign_ports.py
      2 FAILED tools/qa/test_pass454_continuity.py
      2 FAILED tools/qa/test_pass450_maze.py
      2 FAILED tools/qa/test_pass449_crossbone.py
      2 FAILED tools/qa/test_pass364_parish_gardens.py
      2 FAILED tools/qa/test_pass307_blackmere.py
      2 FAILED tools/qa/test_pass298_routes.py
      2 ERROR tools/ashfall_devkit/runner/test_naval_tolbi_channel.py
      2 ERROR tools/ashfall_devkit/runner/test_naval_region_capacity.py
      2 ERROR tools/ashfall_devkit/runner/test_naval_departure_audit.py
      1 FAILED tools/qa/test_validators.py
      1 FAILED tools/qa/test_pass457_veylan.py
      1 FAILED tools/qa/test_pass457_ossuary_escorts.py
      1 FAILED tools/qa/test_pass457_ossuary_access.py
      1 FAILED tools/qa/test_pass457_naval_ownership.py
      1 FAILED tools/qa/test_pass457_mournhollow_joint_review.py
      1 FAILED tools/qa/test_pass457_mournhollow_east_home.py
      1 FAILED tools/qa/test_pass457_maze_staging.py
      1 FAILED tools/qa/test_pass457_maze_courts.py
      1 FAILED tools/qa/test_pass457_karagol_duty.py
      1 FAILED tools/qa/test_pass457_heart_gate_watch.py
      1 FAILED tools/qa/test_pass457_gate_rift_consequences.py
      1 FAILED tools/qa/test_pass457_archive_wings.py
      1 FAILED tools/qa/test_pass453_maritime.py
      1 FAILED tools/qa/test_pass452_parish.py
      1 FAILED tools/qa/test_pass451_harmel_sarah.py
      1 FAILED tools/qa/test_pass444_xian_manifest_consequence.py
      1 FAILED tools/qa/test_pass433_caravan.py
      1 FAILED tools/qa/test_pass432_town_consequences.py
      1 FAILED tools/qa/test_pass431_resident_relay.py
      1 FAILED tools/qa/test_pass392_heart_combat.py
      1 FAILED tools/qa/test_pass390_vault_preparation.py
      1 FAILED tools/qa/test_pass363_parish_trees.py
      1 FAILED tools/qa/test_pass362_settlements.py
      1 FAILED tools/qa/test_pass361_dispatch_relief.py
      1 FAILED tools/qa/test_pass359_exact_battles.py
      1 FAILED tools/qa/test_pass350_continuity.py
      1 FAILED tools/qa/test_pass347_routes.py
      1 FAILED tools/qa/test_pass340_formation.py
      1 FAILED tools/qa/test_pass339_survey.py
      1 FAILED tools/qa/test_pass330_routes.py
      1 FAILED tools/qa/test_pass329_continuity.py
      1 FAILED tools/qa/test_pass299_mogall.py
      1 FAILED tools/qa/test_pass297_routes.py
      1 FAILED tools/qa/test_campaign_aja_orders.py
      1 FAILED tools/ashfall_devkit/runner/test_naval_extended_stability.py
      1 FAILED tools/ashfall_devkit/runner/test_naval_eastern_config.py
```

The naval runner errors are `ValueError: unexpected block table dimensions`: those tests expect the 320-row world block table, and dev/integration has 656 rows (the extended world). They are GPT's to update, once the extended table is confirmed intended.
dev/integration additionally fails to collect two Worldforge test modules; the stock-table fix for that is on claude/integration-setup (PR #19).
